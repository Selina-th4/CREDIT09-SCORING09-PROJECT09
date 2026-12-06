import ast
import hashlib
import importlib.util
import json
import math
import os
import pickle
import re
import sys
from pathlib import Path
from types import SimpleNamespace

import numpy as np
import pytest

from src.api import constants
from src.explain import reason_codes, tree_shap
from src.explain.locked_model import ExplanationRefused
from src.models import opening, pipeline_common
from src.models.opening import OpeningRefused
from src.pipeline import scoring_runs
from src.scoring import assessment, grades, limit, score
from src.scoring.score import ScoringRefused

ROOT = Path(__file__).resolve().parents[1]
SERVED = {item["code"] for item in constants.CODES}
# The sources that raise or serve a code; constants.py adds only its module-level strings, not its code lists.
CONSTANTS_SOURCE = "src/api/constants.py"
CODE_SOURCES = (
    *(path.relative_to(ROOT).as_posix() for path in sorted((ROOT / "src" / "api").glob("*.py"))
      if path.relative_to(ROOT).as_posix() != CONSTANTS_SOURCE),
    "src/explain/whatif.py", "src/explain/tree_shap.py", "src/explain/reason_codes.py", "src/explain/locked_model.py",
    *(path.relative_to(ROOT).as_posix() for path in sorted((ROOT / "src" / "scoring").glob("*.py"))),
    "src/pipeline/scoring_runs.py", "src/pipeline/whatif_runs.py", "src/pipeline/display_labels.py",
    "src/pipeline/demo_profiles.py", "src/models/opening.py", "src/models/platt_calibration.py",
)
# A pattern from an f-string or a joined prefix counts only with this much fixed text, so ".+" alone matches nothing.
MINIMUM_FIXED_TEXT = 8
PLANTED_NAME = "planted-renamed-reason"
PLANTED_CODE = "zz-planted-code-in-no-source"
LIMIT_CELLS = {"caps": (1300.0, 3500.0, 7000.0), "multiples": (0.75, 1.5, 2.25), "no_limit_grades": ("G1",),
               "unit": 25.0, "missing_income_rule": "zero"}
SCORE_CELLS = {"pdo": 37.0, "anchor_score": 512.0, "anchor_odds": 13.0}


def _helper():
    # Loaded by file path: under --import-mode=importlib the package ``tests`` is not importable by name.
    if "api_synthetic" not in sys.modules:
        spec = importlib.util.spec_from_file_location("api_synthetic", Path(__file__).with_name("api_synthetic.py"))
        module = importlib.util.module_from_spec(spec)
        sys.modules["api_synthetic"] = module
        spec.loader.exec_module(module)
    return sys.modules["api_synthetic"]


api = _helper()
syn = api.syn


@pytest.fixture(autouse=True, scope="module")
def isolated():
    # Only inside an isolated copy, recognised by the git ceiling of its run, must data and artifacts be absent.
    ceilings = [Path(item) for item in os.environ.get("GIT_CEILING_DIRECTORIES", "").split(os.pathsep) if item]
    if any(folder in ROOT.parents for folder in ceilings):
        for name in ("data", "artifacts"):
            assert not (ROOT / name).exists(), f"{name} exists beside the tests"


def served(code) -> str:
    assert code in SERVED, code
    return code


def refusal_of(error, call) -> list:
    with pytest.raises(error) as refused:
        call()
    return refused.value.reasons


class _Booster:
    """A booster whose contribution matrix has ``columns`` columns."""

    def __init__(self, columns):
        self.columns = columns

    def predict(self, data, pred_contribs=False, output_margin=False, iteration_range=None):
        rows = data.num_row()
        return np.zeros((rows, self.columns)) if pred_contribs else np.zeros(rows)


def _estimator(columns):
    return SimpleNamespace(get_booster=lambda: _Booster(columns))


def test_a_contribution_matrix_of_another_shape_is_refused():
    matrix = np.zeros((3, 2))
    assert refusal_of(ExplanationRefused, lambda: tree_shap.margin_contributions(_estimator(2), matrix, (0, 1))) == [
        served("contribution-shape-differs")]
    phi0, phi, margin = tree_shap.margin_contributions(_estimator(3), matrix, (0, 1))
    assert phi.shape == (3, 2) and phi0.shape == (3,) and margin.shape == (3,)


@pytest.mark.parametrize("slope", [0.0, -1.0])
def test_a_platt_slope_that_is_not_positive_is_refused(slope):
    calibrator = SimpleNamespace(a=slope, b=0.0)
    assert refusal_of(ExplanationRefused, lambda: tree_shap.calibrated_parts(calibrator, np.zeros(2),
                                                                             np.zeros((2, 3)))) == [
        served("platt-slope-not-positive")]


def test_a_positive_platt_slope_gives_the_calibrated_parts():
    base, parts = tree_shap.calibrated_parts(SimpleNamespace(a=1.0, b=0.0), np.zeros(2), np.zeros((2, 3)))
    assert base.shape == (2,) and parts.shape == (2, 3)


@pytest.fixture(scope="module")
def entry(tmp_path_factory):
    return syn.locked_entry(tmp_path_factory.mktemp("engine-codes"))[0]


def test_contributions_of_another_length_than_the_names_are_refused(entry):
    names = ["N1", "N2"]
    assert refusal_of(ExplanationRefused, lambda: reason_codes.reason_codes(entry, names, [0.1], names, 1)) == [
        served("contributions-differ-from-the-names")]
    assert len(reason_codes.reason_codes(entry, names, [0.1, 0.2], names, 1)) == 1


def test_a_cell_object_of_another_type_is_refused():
    assert refusal_of(ScoringRefused, lambda: assessment.validate_cells(object())) == [served("cells-malformed")]
    assert assessment.validate_cells(scoring_runs.config_cells(api.config_source())) is None


@pytest.mark.parametrize("cut_points", [[], [["x"]], [1.0, math.nan]], ids=["empty", "not-numbers", "not-finite"])
def test_malformed_cut_points_are_refused(cut_points):
    assert refusal_of(ScoringRefused, lambda: grades.check_cut_points(cut_points)) == [served("cut-points-malformed")]


@pytest.mark.parametrize("cut_points", [[2.0, 2.0], [3.0, 1.0]], ids=["equal", "decreasing"])
def test_equal_or_decreasing_cut_points_are_refused(cut_points):
    assert refusal_of(ScoringRefused, lambda: grades.check_cut_points(cut_points)) == [
        served("cut-points-equal-or-decreasing")]


def test_increasing_finite_cut_points_are_kept():
    assert grades.check_cut_points([1.0, 2.0]) == (1.0, 2.0)


@pytest.mark.parametrize("value", [math.nan, math.inf])
def test_a_contribution_that_is_not_finite_is_refused(value):
    assert refusal_of(ScoringRefused, lambda: score.points(0.0, [value], **SCORE_CELLS)) == [
        served("contribution-not-finite")]


def test_finite_contributions_give_points():
    base_points, part_points = score.points(0.0, [0.5], **SCORE_CELLS)
    assert np.isfinite(base_points) and np.isfinite(part_points).all()


@pytest.mark.parametrize("value", [math.nan, math.inf])
def test_a_score_that_is_not_finite_is_refused(value):
    assert refusal_of(ScoringRefused, lambda: score.clip([value], score_low=1.0, score_high=2.0)) == [
        served("score-not-finite")]


def test_a_finite_score_is_clipped():
    clipped, flags = score.clip([1.5], score_low=1.0, score_high=2.0)
    assert clipped.tolist() == [1.5] and flags.tolist() == [False]


@pytest.mark.parametrize("grade_list", [[0], [1.5], [[1]]], ids=["below-one", "not-integer", "two-dimensional"])
def test_malformed_grades_are_refused(grade_list):
    assert refusal_of(ScoringRefused, lambda: limit.limits(grade_list, [1.0], **LIMIT_CELLS)) == [
        served("grades-malformed")]


def test_an_income_that_is_not_a_number_is_refused():
    assert refusal_of(ScoringRefused, lambda: limit.limits([2], ["x"], **LIMIT_CELLS)) == [served("income-malformed")]


def test_an_income_of_another_length_than_the_grades_is_refused():
    assert refusal_of(ScoringRefused, lambda: limit.limits([2], [1.0, 2.0], **LIMIT_CELLS)) == [
        served("income-differs-from-the-grades")]


def test_well_formed_grades_and_income_give_a_limit():
    assert limit.limits([2], [1000.0], **LIMIT_CELLS)["limits"].shape == (1,)


def test_a_preprocessing_without_predictor_lists_is_refused():
    assert refusal_of(OpeningRefused, lambda: opening.predictor_columns(object())) == [
        served("predictor-lists-missing")]


def test_an_excluded_column_among_the_predictors_is_refused():
    excluded = sorted(pipeline_common.EXCLUDED_COLUMNS)[0]
    preprocessing = SimpleNamespace(numeric_predictors=[excluded], string_predictors=[])
    assert refusal_of(OpeningRefused, lambda: opening.predictor_columns(preprocessing)) == [
        served("excluded-column-among-predictors")]


def test_predictor_lists_without_an_excluded_column_are_returned():
    preprocessing = SimpleNamespace(numeric_predictors=["N1"], string_predictors=["S1"])
    assert opening.predictor_columns(preprocessing) == ["N1", "S1"]


@pytest.fixture(scope="module")
def fitted_parts(tmp_path_factory):
    fitted, rows = syn.fitted_model()
    path = tmp_path_factory.mktemp("calibrator") / "calibrator.json"
    calibrator, _ = opening.load_calibrator(path, syn.write_calibrator(path))
    return {"fitted": fitted, "rows": rows.head(5), "calibrator": calibrator}


@pytest.mark.parametrize("eps_rf", [None, 0.6], ids=["bound-missing", "bound-outside"])
def test_a_model_without_a_margin_and_without_a_clipping_bound_is_refused(fitted_parts, monkeypatch, eps_rf):
    monkeypatch.setattr(opening.fold_procedure, "raw_margin", lambda *arguments: None)
    assert refusal_of(OpeningRefused, lambda: opening.calibrated_predictions(
        "rf", fitted_parts["fitted"], fitted_parts["calibrator"], eps_rf, fitted_parts["rows"])) == [
        served("forest-clipping-bound-missing")]


def test_a_booster_with_a_margin_needs_no_clipping_bound(fitted_parts):
    probabilities = opening.calibrated_predictions("xgboost", fitted_parts["fitted"], fitted_parts["calibrator"], None,
                                                   fitted_parts["rows"])
    assert np.isfinite(probabilities).all()


def _written(path, data) -> str:
    path.write_bytes(data)
    return hashlib.sha256(data).hexdigest()


@pytest.mark.parametrize("content", [{"estimator": None}, ["preprocessing", "estimator"],
                                     {"preprocessing": None, "estimator": None, "other": None}],
                         ids=["key-missing", "not-a-mapping", "extra-key"])
def test_a_refit_that_is_not_the_two_part_mapping_is_refused(tmp_path, content):
    path = tmp_path / "refit.pickle"
    digest = _written(path, pickle.dumps(content))
    assert refusal_of(OpeningRefused, lambda: opening.load_locked_model(path, digest)) == [served("refit-malformed")]


def test_a_refit_of_the_two_parts_is_loaded(tmp_path):
    path = tmp_path / "refit.pickle"
    digest = _written(path, pickle.dumps({"preprocessing": None, "estimator": None}))
    assert set(opening.load_locked_model(path, digest)) == {"preprocessing", "estimator"}


def test_a_calibrator_that_did_not_converge_is_refused(tmp_path):
    path = tmp_path / "calibrator.json"
    digest = _written(path, json.dumps({"a": syn.PLATT_A, "b": syn.PLATT_B, "converged": False}).encode("utf-8"))
    assert refusal_of(OpeningRefused, lambda: opening.load_calibrator(path, digest)) == [served("platt-not-converged")]


def test_a_converged_calibrator_is_loaded(tmp_path):
    path = tmp_path / "calibrator.json"
    fit, eps_rf = opening.load_calibrator(path, syn.write_calibrator(path))
    assert fit.a == syn.PLATT_A and eps_rf is None


def code_sources() -> dict:
    return {name: (ROOT / name).read_text(encoding="utf-8") for name in (*CODE_SOURCES, CONSTANTS_SOURCE)}


def _module_strings(tree) -> dict:
    """Return the module-level names bound to one string, also inside a tuple assignment of strings."""
    found = {}
    for node in tree.body:
        if not isinstance(node, ast.Assign):
            continue
        for target in node.targets:
            pairs = [(target, node.value)]
            if isinstance(target, ast.Tuple) and isinstance(node.value, ast.Tuple):
                pairs = list(zip(target.elts, node.value.elts))
            for name, value in pairs:
                if (isinstance(name, ast.Name) and isinstance(value, ast.Constant)
                        and isinstance(value.value, str)):
                    found[name.id] = value.value
    return found


def _piece(node, strings):
    """Return the fixed text of ``node`` when it is a string constant or a name bound to one, else None."""
    if isinstance(node, ast.Constant) and isinstance(node.value, str):
        return node.value
    if isinstance(node, ast.Name):
        return strings.get(node.id)
    if isinstance(node, ast.Attribute) and isinstance(node.value, ast.Name):
        return strings.get(node.attr)
    return None


def _pattern(parts):
    """Return a full-match pattern of the pieces, None standing for any text, when enough text is fixed."""
    fixed = "".join(part for part in parts if part is not None)
    if len(fixed) < MINIMUM_FIXED_TEXT:
        return None
    return re.compile("".join(".+" if part is None else re.escape(part) for part in parts))


def source_codes(name, source, strings) -> tuple:
    """Return the string literals and the code patterns of one source."""
    tree = ast.parse(source)
    if name == CONSTANTS_SOURCE:
        return set(_module_strings(tree).values()), []
    literals, patterns = set(), []
    for node in ast.walk(tree):
        if isinstance(node, ast.Constant) and isinstance(node.value, str):
            literals.add(node.value)
        elif isinstance(node, ast.JoinedStr):
            parts = []
            for value in node.values:
                if isinstance(value, ast.FormattedValue):
                    parts.append(_piece(value.value, strings) if value.format_spec is None else None)
                else:
                    parts.append(_piece(value, strings))
            patterns.append(_pattern(parts))
        elif isinstance(node, ast.BinOp) and isinstance(node.op, ast.Add):
            parts = [_piece(node.left, strings), _piece(node.right, strings)]
            if any(part is not None for part in parts):
                patterns.append(_pattern(parts))
    return literals, [pattern for pattern in patterns if pattern is not None]


def missing_codes(sources, codes) -> list:
    """Return each code that is neither a literal of a source nor matched by a pattern of one."""
    strings = {}
    for source in sources.values():
        strings.update(_module_strings(ast.parse(source)))
    literals, patterns = set(), []
    for name, source in sources.items():
        found, made = source_codes(name, source, strings)
        literals |= found
        patterns += made
    return [code for code in codes if code not in literals and not any(p.fullmatch(code) for p in patterns)]


def test_every_served_code_is_written_in_a_source_of_the_engine_or_the_api():
    missing = missing_codes(code_sources(), [item["code"] for item in constants.CODES])
    assert missing == []


def _literal_only_code(sources) -> tuple:
    """Return a served code written as a literal in exactly one source and matched by no pattern, with that source."""
    strings = {}
    for source in sources.values():
        strings.update(_module_strings(ast.parse(source)))
    found = {name: source_codes(name, source, strings) for name, source in sources.items()}
    patterns = [pattern for _, made in found.values() for pattern in made]
    for item in constants.CODES:
        code = item["code"]
        holders = [name for name, (literals, _) in found.items() if code in literals]
        if len(holders) == 1 and holders[0] != CONSTANTS_SOURCE and not any(p.fullmatch(code) for p in patterns):
            return code, holders[0]
    return None, None


def test_a_planted_rename_of_a_reason_literal_fails_the_check():
    sources = code_sources()
    code, holder = _literal_only_code(sources)
    assert code is not None
    renamed = sources[holder].replace(f'"{code}"', f'"{PLANTED_NAME}"').replace(f"'{code}'", f"'{PLANTED_NAME}'")
    missing = missing_codes({**sources, holder: renamed}, [item["code"] for item in constants.CODES])
    assert code in missing


def test_a_planted_code_in_no_source_fails_the_check():
    missing = missing_codes(code_sources(), [*(item["code"] for item in constants.CODES), PLANTED_CODE])
    assert missing == [PLANTED_CODE]
