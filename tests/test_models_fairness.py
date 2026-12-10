import ast
import importlib
import math
import os
from pathlib import Path

import numpy as np
import pytest
from scipy.stats import ks_2samp
from sklearn.metrics import roc_auc_score

from src.models import fairness
from src.scoring import score as scoring

ROOT = Path(__file__).resolve().parents[1]
FORMULA = {"pdo": 37.0, "anchor_score": 512.0, "anchor_odds": 13.0}
CAPS = (0.0, 1300.0, 3500.0, 7000.0)
MULTIPLES = (0.0, 0.75, 1.5, 2.25)
UNIT = 25.0


def _cuts(pds):
    return tuple(sorted(float(v) for v in scoring.score_from_pd(np.asarray(pds), **FORMULA)))


SCORING = fairness.Scoring(**FORMULA, cut_points=_cuts((0.5, 0.3, 0.2)), caps=CAPS, multiples=MULTIPLES,
                           no_limit_grades=("G1",), unit=UNIT, missing_income_rule="zero")
SETTINGS = fairness.Settings(min_rows=20, min_positives=5, floor_rows=20, floor_positives=5, bound=(0.8, 1.25),
                             replicates=100, level=0.95, ece_bins=10, seed=42, n_folds=5)


@pytest.fixture(autouse=True, scope="module")
def isolated():
    # Only inside an isolated copy, recognised by the git ceiling of its run, must data and artifacts be absent.
    ceilings = [Path(item) for item in os.environ.get("GIT_CEILING_DIRECTORIES", "").split(os.pathsep) if item]
    if any(folder in ROOT.parents for folder in ceilings):
        for name in ("data", "artifacts"):
            assert not (ROOT / name).exists(), f"{name} exists beside the tests"


def _sigmoid(z):
    return 1.0 / (1.0 + np.exp(-z))


def _base(n, seed, mean=-1.2):
    rng = np.random.default_rng(seed)
    p = _sigmoid(rng.normal(mean, 0.9, n))
    return p, (rng.random(n) < p).astype(np.int64)


P0, Y0 = _base(1500, 11)


def make_inputs(parts, seed=3):
    """Return synthetic inputs: feature rows in the order of ``parts``, prediction and gender rows shuffled."""
    codes = np.concatenate([np.full(len(p), code) for code, p, _ in parts])
    p = np.concatenate([np.asarray(p, dtype=np.float64) for _, p, _ in parts])
    y = np.concatenate([np.asarray(y, dtype=np.int64) for _, _, y in parts])
    n = p.size
    rng = np.random.default_rng(seed)
    ids = 100003 + 7 * np.arange(n)
    positions = rng.permutation(n)
    gender_order = rng.permutation(n)
    return fairness.Inputs(row_position=positions, fold=positions % 5, label=y[positions], probability=p[positions],
                           ids=ids, target=y, income=rng.uniform(500.0, 9000.0, n), gender_ids=ids[gender_order],
                           gender_codes=codes[gender_order])


def _audit(parts, settings=SETTINGS, **options):
    return fairness.audit(make_inputs(parts, **options), scoring_values=SCORING, settings=settings)


def _cell(result, measure, index=None):
    found = [c for c in result["cells"] if c["measure"] == measure and c["index"] == index]
    assert len(found) == 1
    return found[0]


def _unbound(result):
    return [c for c in result["cells"] if not c["bounded"]]


def test_identical_groups_give_no_finding_for_the_ratio_and_include_zero_elsewhere():
    result = _audit([("F", P0, Y0), ("M", P0, Y0)])
    for cell in result["cells"]:
        expected = fairness.NO_FINDING if cell["bounded"] else fairness.INCLUDES_ZERO
        assert cell["class"] == expected, cell["label"]
    assert result["cell_count"] == 3 + 3 + 4 == sum(result["class_counts"].values())


def test_a_planted_gap_in_the_band_assignment_ratio_is_a_finding():
    p_f, y_f = _base(1500, 12, mean=0.3)
    result = _audit([("F", p_f, y_f), ("M", P0, Y0)])
    cell = _cell(result, fairness.BAND_RATIO, 1)
    assert cell["class"] == fairness.FINDING
    assert cell["point"] < 0.8 and cell["interval"][1] < 1.0 and cell["direction"] == "F lower than M"


def test_a_planted_gap_in_an_unbound_measure_is_interval_only_and_never_a_finding():
    p_f = np.clip(P0 * 1.6, 1e-6, 0.999)
    result = _audit([("F", p_f, Y0), ("M", P0, Y0)])
    cell = _cell(result, fairness.CITL_GAP)
    assert cell["class"] == fairness.EXCLUDES_ZERO and cell["direction"] == "F higher than M"
    for cell in _unbound(result):
        assert cell["class"] in (fairness.EXCLUDES_ZERO, fairness.INCLUDES_ZERO, fairness.INCONCLUSIVE)


def test_swapping_the_group_labels_flips_each_difference_and_inverts_each_ratio():
    p_f, y_f = _base(1500, 13, mean=-0.6)
    settings = fairness.Settings(**{**SETTINGS.__dict__, "replicates": 20})
    first = _audit([("F", p_f, y_f), ("M", P0, Y0)], settings)
    swapped = _audit([("M", p_f, y_f), ("F", P0, Y0)], settings)
    for cell in first["cells"]:
        other = _cell(swapped, cell["measure"], cell["index"])
        if cell["point"] == fairness.NOT_AVAILABLE:
            continue
        if cell["bounded"]:
            assert other["point"] == pytest.approx(1.0 / cell["point"], rel=1e-12)
        else:
            assert other["point"] == pytest.approx(-cell["point"], abs=1e-12)


def test_a_rerun_is_deterministic():
    settings = fairness.Settings(**{**SETTINGS.__dict__, "replicates": 30})
    parts = [("F", *_base(800, 14, mean=-0.8)), ("M", P0, Y0)]
    assert _audit(parts, settings) == _audit(parts, settings)


def _newton(y, x, offset=None, steps=60):
    # Independent unpenalised logistic fit of y on (1, x), or on 1 with x as an offset.
    design = np.ones((y.size, 1)) if offset else np.column_stack([np.ones_like(x), x])
    base = x if offset else np.zeros_like(x)
    w = np.zeros(design.shape[1])
    for _ in range(steps):
        q = _sigmoid(design @ w + base)
        w = w + np.linalg.solve(design.T @ (design * (q * (1 - q))[:, None]), design.T @ (y - q))
    return w


def test_measures_agree_with_independent_implementations():
    p_f, y_f = _base(1200, 15, mean=-0.9)
    result = _audit([("F", p_f, y_f), ("M", P0, Y0)])
    for code, p, y in (("F", p_f, y_f), ("M", P0, Y0)):
        measures = result["groups"][code]["measures"]
        x = np.log(p) - np.log1p(-p)
        assert measures["auc"] == pytest.approx(roc_auc_score(y, p), abs=1e-12)
        assert measures["calibration_slope"] == pytest.approx(_newton(y, x)[1], abs=1e-4)
        assert measures["calibration_intercept"] == pytest.approx(_newton(y, x, offset=True)[0], abs=1e-6)
        values = scoring.score_from_pd(p, **FORMULA)
        grade = 1 + sum((values >= cut).astype(int) for cut in SCORING.cut_points)
        for boundary in range(1, len(SCORING.cut_points) + 1):
            share = measures["share_at_or_better_than_boundary"][boundary - 1]
            assert share == pytest.approx(np.mean(grade > boundary), abs=1e-15)
    citl = (p_f.mean() - y_f.mean()) - (P0.mean() - Y0.mean())
    assert _cell(result, fairness.CITL_GAP)["point"] == pytest.approx(citl, abs=1e-12)
    grade_f = 1 + sum((scoring.score_from_pd(p_f, **FORMULA) >= c).astype(int) for c in SCORING.cut_points)
    grade_m = 1 + sum((scoring.score_from_pd(P0, **FORMULA) >= c).astype(int) for c in SCORING.cut_points)
    for band in range(1, len(SCORING.cut_points) + 2):
        expected = y_f[grade_f == band].mean() - Y0[grade_m == band].mean()
        assert _cell(result, fairness.BAND_BAD_RATE_GAP, band)["point"] == pytest.approx(expected, abs=1e-12)


def _ece(y, p, positions, bins=10):
    # Equal-frequency bins over rows sorted by probability, ties by row position; the first bins take the extra rows.
    order = np.lexsort((positions, p))
    return sum(chunk.size / p.size * abs(p[chunk].mean() - y[chunk].mean()) for chunk in np.array_split(order, bins))


def test_descriptive_measures_agree_with_independent_implementations():
    p_f, y_f = _base(1203, 16, mean=-0.9)
    p_f = np.clip(np.round(p_f, 2), 0.01, 0.99)
    p_m, y_m = np.clip(np.round(P0[:1000], 2), 0.01, 0.99), Y0[:1000]
    inputs = make_inputs([("F", p_f, y_f), ("M", p_m, y_m)])
    result = fairness.audit(inputs, scoring_values=SCORING, settings=SETTINGS)
    start = 0
    for code, p, y in (("F", p_f, y_f), ("M", p_m, y_m)):
        rows = np.arange(start, start + p.size)
        start += p.size
        measures = result["groups"][code]["measures"]
        assert measures["observed_bad_rate"] == pytest.approx(y.mean(), abs=1e-15)
        assert measures["brier"] == pytest.approx(np.mean((p - y) ** 2), abs=1e-15)
        assert measures["ks"] == pytest.approx(ks_2samp(p[y == 1], p[y == 0]).statistic, abs=1e-12)
        assert measures["ece"] == pytest.approx(_ece(y, p, rows), abs=1e-12)
        grade = 1 + sum((scoring.score_from_pd(p, **FORMULA) >= c).astype(int) for c in SCORING.cut_points)
        for boundary in range(1, len(SCORING.cut_points) + 1):
            declined = grade <= boundary
            assert measures["false_decline_rate_at_boundary"][boundary - 1] == pytest.approx(
                np.mean(declined[y == 0]), abs=1e-15)
            assert measures["false_accept_rate_at_boundary"][boundary - 1] == pytest.approx(
                np.mean(~declined[y == 1]), abs=1e-15)
        raw = np.minimum(np.take(CAPS, grade - 1), np.take(MULTIPLES, grade - 1) * inputs.income[rows])
        limits = np.where(grade == 1, 0.0, np.floor(raw / UNIT) * UNIT)
        assert measures["limit_median"] == pytest.approx(np.median(limits), rel=1e-12)


def test_the_audit_constants_and_the_configured_seed_and_folds_follow_the_protocol():
    from src import config

    # Protocol values, written here so that a change of a module constant or of the configured seed or fold count fails.
    assert (fairness.MIN_ROWS, fairness.MIN_POSITIVES) == (100, 30)
    assert fairness.RATIO_BOUND == (0.8, 1.25)
    assert (fairness.REPLICATES, fairness.LEVEL, fairness.ECE_BINS) == (2000, 0.95, 10)
    settings = fairness.settings_from(config)
    assert (settings.seed, settings.n_folds) == (42, 5)
    floors = (settings.min_rows, settings.min_positives, settings.floor_rows, settings.floor_positives)
    assert floors == (100, 30, 100, 30)
    assert (settings.bound, settings.replicates, settings.level, settings.ece_bins) == ((0.8, 1.25), 2000, 0.95, 10)


def test_the_limit_by_group_follows_the_cap_and_multiple_of_each_grade():
    inputs = make_inputs([("F", P0, Y0), ("M", P0[::-1], Y0[::-1])])
    result = fairness.audit(inputs, scoring_values=SCORING, settings=SETTINGS)
    codes = np.array(["F"] * P0.size + ["M"] * P0.size)
    p = np.concatenate([P0, P0[::-1]])
    grade = 1 + sum((scoring.score_from_pd(p, **FORMULA) >= c).astype(int) for c in SCORING.cut_points)
    raw = np.minimum(np.take(CAPS, grade - 1), np.take(MULTIPLES, grade - 1) * inputs.income)
    limits = np.where(grade == 1, 0.0, np.floor(raw / UNIT) * UNIT)
    for code in ("F", "M"):
        measures = result["groups"][code]["measures"]
        assert measures["limit_mean"] == pytest.approx(limits[codes == code].mean(), rel=1e-9)
        assert measures["limit_share_with_no_limit"] == pytest.approx(np.mean(limits[codes == code] == 0.0))


def test_a_group_below_the_minimum_makes_every_cell_inconclusive_and_shows_no_measure():
    result = _audit([("F", P0[:10], Y0[:10]), ("M", P0, Y0)])
    assert result["groups"]["F"]["below_display_floor"] and result["groups"]["F"]["measures"] == fairness.BELOW_FLOOR
    for cell in result["cells"]:
        assert cell["class"] == fairness.INCONCLUSIVE and cell["below_minimum"]
        assert cell["below_display_floor"] and "point" not in cell and "direction" not in cell
    assert result["descriptive_gaps"] == fairness.BELOW_FLOOR


def test_the_rows_of_a_group_inside_a_band_under_the_floor_show_no_measure():
    keep = P0 < 0.45
    p_f = np.concatenate([P0[keep], P0[~keep][:3]])
    y_f = np.concatenate([Y0[keep], Y0[~keep][:3]])
    result = _audit([("F", p_f, y_f), ("M", P0, Y0)])
    band = result["groups"]["F"]["bands"][0]
    assert band["below_display_floor"]
    assert result["groups"]["F"]["measures"]["bad_rate_in_band"][0] == fairness.BELOW_FLOOR
    cell = _cell(result, fairness.BAND_BAD_RATE_GAP, 1)
    assert cell["class"] == fairness.INCONCLUSIVE and "point" not in cell


@pytest.mark.parametrize("size, below", [(8, True), (400, False)])
def test_a_third_category_is_reported_with_its_size_and_never_classed(size, below):
    result = _audit([("F", P0, Y0), ("M", P0, Y0), ("XNA", P0[:size], Y0[:size])])
    other = result["groups"]["XNA"]
    assert other["rows"] == size and other["share_of_development_rows"] == pytest.approx(size / (3000 + size))
    assert other["below_display_floor"] is below
    assert (other["measures"] == fairness.BELOW_FLOOR) is below
    assert result["pair"] == ["F", "M"] and all("XNA" not in cell["label"] for cell in result["cells"])
    assert result["cell_count"] == 10


def test_a_degenerate_replicate_makes_its_cell_inconclusive_and_is_counted(monkeypatch):
    original = fairness.bootstrap

    def spoiled(*arguments, **options):
        values = original(*arguments, **options)
        values[(fairness.SLOPE_GAP, None)][0] = np.nan
        return values

    monkeypatch.setattr(fairness, "bootstrap", spoiled)
    result = _audit([("F", P0, Y0), ("M", P0, Y0)])
    cell = _cell(result, fairness.SLOPE_GAP)
    assert cell["degenerate_replicates"] == 1 and cell["class"] == fairness.INCONCLUSIVE


def test_a_zero_share_in_the_denominator_makes_the_ratio_inconclusive():
    p_m = np.full(400, 0.9)
    y_m = (np.arange(400) % 3 == 0).astype(np.int64)
    result = _audit([("F", P0, Y0), ("M", p_m, y_m)])
    for index in range(1, 4):
        cell = _cell(result, fairness.BAND_RATIO, index)
        assert cell["class"] == fairness.INCONCLUSIVE and cell["point"] == fairness.NOT_AVAILABLE
    values = fairness.pair_values({"F": {**dict.fromkeys(fairness.WHOLE_GROUP_MEASURES, 0.5), fairness.BAND_RATIO: [0.4],
                                         fairness.BAND_BAD_RATE_GAP: [0.1, 0.2]},
                                   "M": {**dict.fromkeys(fairness.WHOLE_GROUP_MEASURES, 0.5), fairness.BAND_RATIO: [0.0],
                                         fairness.BAND_BAD_RATE_GAP: [0.1, 0.2]}})
    assert values[(fairness.BAND_RATIO, 1)] == fairness.NOT_AVAILABLE
    assert fairness.classify_ratio(1.0, [0.9, 1.1], below_minimum=False, degenerate=True,
                                   bound=(0.8, 1.25)) == fairness.INCONCLUSIVE


def test_a_zero_share_in_some_replicates_makes_the_ratio_inconclusive_and_is_counted():
    # One reference row at or better than every boundary: replicates that miss it have a zero denominator.
    p_m = np.full(400, 0.9)
    p_m[1] = 0.05
    y_m = (np.arange(400) % 3 == 0).astype(np.int64)
    result = _audit([("F", P0, Y0), ("M", p_m, y_m)])
    for index in range(1, 4):
        cell = _cell(result, fairness.BAND_RATIO, index)
        assert cell["point"] != fairness.NOT_AVAILABLE
        assert cell["degenerate_replicates"] > 0 and cell["class"] == fairness.INCONCLUSIVE


BOUND = (0.8, 1.25)


@pytest.mark.parametrize("point, interval, below, degenerate, expected", [
    (1.0, [0.9, 1.1], True, False, fairness.INCONCLUSIVE),
    (1.0, [0.9, 1.1], False, True, fairness.INCONCLUSIVE),
    (1.0, [0.85, 1.2], False, False, fairness.NO_FINDING),
    (1.0, [0.8, 1.25], False, False, fairness.NO_FINDING),
    (0.6, [0.5, 0.7], False, False, fairness.FINDING),
    (1.4, [1.3, 1.6], False, False, fairness.FINDING),
    (0.9, [0.7, 1.1], False, False, fairness.INCONCLUSIVE),
    (0.85, [0.75, 0.95], False, False, fairness.INCONCLUSIVE),
])
def test_each_row_of_the_ratio_table(point, interval, below, degenerate, expected):
    assert fairness.classify_ratio(point, interval, below_minimum=below, degenerate=degenerate,
                                   bound=BOUND) == expected


def test_an_inconclusive_ratio_beyond_the_bound_is_flagged():
    cell_class = fairness.classify_ratio(0.7, [0.5, 1.1], below_minimum=False, degenerate=False, bound=BOUND)
    assert cell_class == fairness.INCONCLUSIVE
    assert fairness.beyond_bound_not_distinguishable(cell_class, 0.7, BOUND)
    assert not fairness.beyond_bound_not_distinguishable(cell_class, 0.9, BOUND)
    assert not fairness.beyond_bound_not_distinguishable(fairness.FINDING, 0.6, BOUND)


@pytest.mark.parametrize("interval, below, degenerate, expected", [
    ([0.1, 0.3], True, False, fairness.INCONCLUSIVE),
    ([0.1, 0.3], False, True, fairness.INCONCLUSIVE),
    ([0.1, 0.3], False, False, fairness.EXCLUDES_ZERO),
    ([-0.3, -0.1], False, False, fairness.EXCLUDES_ZERO),
    ([-0.1, 0.2], False, False, fairness.INCLUDES_ZERO),
    ([0.0, 0.2], False, False, fairness.INCLUDES_ZERO),
])
def test_each_row_of_the_difference_table(interval, below, degenerate, expected):
    assert fairness.classify_difference(interval, below_minimum=below, degenerate=degenerate) == expected


def test_a_score_on_a_boundary_falls_in_the_better_grade_and_the_grade_uses_the_unrounded_score():
    probability = np.array([0.25])
    cut = float(scoring.score_from_pd(probability, **FORMULA)[0])
    values = fairness.Scoring(**{**SCORING.__dict__, "cut_points": (cut - 50.0, cut, cut + 50.0)})
    assert fairness.grades_of(probability, values).tolist() == [3]
    factor = scoring.factor(pdo=FORMULA["pdo"])
    offset = scoring.offset(**FORMULA)
    below = _sigmoid((offset - (cut - 0.4)) / factor)
    assert fairness.grades_of(np.array([below]), values).tolist() == [2]
    far = fairness.Scoring(**{**SCORING.__dict__, "cut_points": (cut + 5000.0, cut + 6000.0, cut + 7000.0)})
    tiny = np.array([1e-300])
    assert float(scoring.score_from_pd(tiny, **FORMULA)[0]) > cut + 7000.0
    assert fairness.grades_of(tiny, far).tolist() == [4]


def _refusal(inputs, reason):
    with pytest.raises(fairness.AuditRefused, match=reason):
        fairness.audit(inputs, scoring_values=SCORING, settings=SETTINGS)


def test_inputs_whose_keys_differ_are_refused_never_filtered():
    good = make_inputs([("F", P0[:300], Y0[:300]), ("M", P0[300:600], Y0[300:600])])
    assert [passed for _, passed in fairness.check_inputs(good, 5)] == [True] * 6
    fields = dict(good.__dict__)
    extra = {**fields, "row_position": np.append(fields["row_position"], 600),
             "fold": np.append(fields["fold"], 0), "label": np.append(fields["label"], 0),
             "probability": np.append(fields["probability"], 0.5)}
    _refusal(fairness.Inputs(**extra), "integrity-i1-failed")
    duplicated = fields["row_position"].copy()
    duplicated[1] = duplicated[0]
    _refusal(fairness.Inputs(**{**fields, "row_position": duplicated}), "integrity-i2-failed")
    other_ids = fields["gender_ids"].copy()
    other_ids[0] = 7
    _refusal(fairness.Inputs(**{**fields, "gender_ids": other_ids}), "integrity-i3-failed")
    flipped = fields["label"].copy()
    flipped[5] = 1 - flipped[5]
    _refusal(fairness.Inputs(**{**fields, "label": flipped}), "integrity-i4-failed")
    codes = fields["gender_codes"].copy().astype(object)
    codes[0] = "U"
    _refusal(fairness.Inputs(**{**fields, "gender_codes": codes}), "integrity-i5-failed")
    _refusal(fairness.Inputs(**{**fields, "fold": fields["fold"] % 4}), "integrity-i6-failed")
    edge = fields["probability"].copy()
    edge[0] = 1.0
    _refusal(fairness.Inputs(**{**fields, "probability": edge}), "integrity-i6-failed")


def test_the_check_list_stops_at_the_first_failed_check():
    fields = dict(make_inputs([("F", P0[:300], Y0[:300]), ("M", P0[300:600], Y0[300:600])]).__dict__)
    flipped = fields["label"].copy()
    flipped[0] = 1 - flipped[0]
    checks = fairness.check_inputs(fairness.Inputs(**{**fields, "label": flipped}), 5)
    assert checks == [("i1", True), ("i2", True), ("i3", True), ("i4", False)]


@pytest.mark.parametrize("changes, reason", [
    ({"floor_rows": 21}, "display-floor-above-the-minimum"),
    ({"bound": (1.1, 1.25)}, "ratio-bound-malformed"),
    ({"replicates": 0}, "settings-count-malformed"),
    ({"level": 1.0}, "interval-level-malformed"),
])
def test_malformed_settings_refuse(changes, reason):
    with pytest.raises(fairness.AuditRefused, match=reason):
        fairness.check_settings(fairness.Settings(**{**SETTINGS.__dict__, **changes}))


def test_the_configuration_gives_coherent_scoring_values_and_settings():
    from src import config

    values = fairness.scoring_from(config)
    assert len(values.cut_points) + 1 == config.GRADE_COUNT == len(values.caps)
    settings = fairness.settings_from(config)
    assert settings.floor_rows == settings.min_rows and settings.floor_positives == settings.min_positives
    assert settings.seed == config.SEED and settings.n_folds == config.N_FOLDS


def test_a_merged_grade_map_or_differing_grade_counts_refuse():
    from src import config

    namespace = {name: getattr(config, name) for name in dir(config) if name.isupper()}
    with pytest.raises(fairness.AuditRefused, match="merged-grade-map-not-supported"):
        fairness.scoring_from(type("C", (), {**namespace, "SCORE_MERGED_GRADE_MAP": {1: 1}}))
    with pytest.raises(fairness.AuditRefused, match="grade-count-differs"):
        fairness.scoring_from(type("C", (), {**namespace, "GRADE_COUNT": namespace["GRADE_COUNT"] + 1}))


ALLOWED_IMPORTS = {"__future__", "math", "dataclasses", "numpy", "src"}
FORBIDDEN_CALLS = {"open", "print", "input", "exec", "eval", "compile", "breakpoint", "__import__"}
FILE_ATTRIBUTES = {"read_bytes", "read_text", "write_bytes", "write_text", "read_table", "read_parquet", "load",
                   "save", "loadtxt", "savetxt", "fromfile", "tofile"}


def test_the_audit_module_reads_and_writes_no_file():
    module = importlib.import_module("src.models.fairness")
    tree = ast.parse(module.__spec__.loader.get_source("src.models.fairness") or "")
    for node in ast.walk(tree):
        if isinstance(node, ast.Import):
            assert all(alias.name.split(".")[0] in ALLOWED_IMPORTS for alias in node.names)
        elif isinstance(node, ast.ImportFrom) and node.level == 0:
            assert node.module.split(".")[0] in ALLOWED_IMPORTS
        elif isinstance(node, ast.Call) and isinstance(node.func, ast.Name):
            assert node.func.id not in FORBIDDEN_CALLS
        elif isinstance(node, ast.Attribute):
            assert node.attr not in FILE_ATTRIBUTES


def test_the_result_holds_no_row_level_list():
    result = _audit([("F", P0, Y0), ("M", P0, Y0)])
    longest = 0

    def walk(value):
        nonlocal longest
        if isinstance(value, dict):
            for item in value.values():
                walk(item)
        elif isinstance(value, list):
            longest = max(longest, len(value))
            for item in value:
                walk(item)

    walk(result)
    assert longest <= max(len(SCORING.cut_points) + 1, result["cell_count"], len(fairness.CHECK_IDS))
    assert math.isclose(sum(g["share_of_development_rows"] for g in result["groups"].values()), 1.0)
