import importlib.util
import os
import sys
import types
from pathlib import Path

import numpy as np
import pyarrow as pa
import pyarrow.parquet as pq
import pytest

from src.models import artifacts, development_evaluation
from src.pipeline import scoring_runs as runs
from src.scoring.score import ScoringRefused

ROOT = Path(__file__).resolve().parents[1]
SEED = 42
P6_PROTOCOL_TEXT = b"# synthetic scorecard protocol\n"
SCORE_TOKEN = ("[P6 SCORE CELLS: OWNER-APPROVED; PDO: 37; ANCHOR-SCORE: 512; ANCHOR-ODDS: 13; DECIMALS: 0; "
               "RANGE: 101, 977]")
GRADE_TOKEN = "[P6 GRADE CELLS: OWNER-APPROVED; N-GRADES: 3; QUANTILES: 0.31, 0.67; MIN-GRADES: 2]"
LIMIT_TOKEN = ("[P6 LIMIT CELLS: OWNER-APPROVED; CAPS: 1300, 3500, 7000; MULTIPLES: 0.75, 1.5, 2.25; "
               "INCOME-FIELD: INCOME_SYN; NO-LIMIT: G1; UNIT: 25; MISSING-INCOME: zero; MISSING-INCOME-AMOUNT: NONE]")
CONFIG = {
    "SCORE_PDO": 37.0, "SCORE_ANCHOR_SCORE": 512.0, "SCORE_ANCHOR_ODDS": 13.0, "SCORE_DECIMALS": 0,
    "SCORE_LOW": 101.0, "SCORE_HIGH": 977.0, "GRADE_COUNT": 3, "GRADE_QUANTILES": (0.31, 0.67),
    "LIMIT_CAPS": (1300.0, 3500.0, 7000.0), "LIMIT_MULTIPLES": (0.75, 1.5, 2.25), "LIMIT_INCOME_FIELD": "INCOME_SYN",
    "LIMIT_NO_LIMIT_GRADES": ("G1",), "LIMIT_UNIT": 25.0, "LIMIT_MISSING_INCOME": "zero",
    "LIMIT_MISSING_INCOME_AMOUNT": None, "GRADE_MIN_COUNT": 2, "SCORE_CUT_POINTS": None,
    "SCORE_MERGED_GRADE_MAP": None,
}
# Sentences of the committed contract and protocol that describe the token form without being tokens.
DESCRIPTIVE = (
    "STEP 6.1: the citation table and the named cells C-1 to C-14 of protocol section 16, each by a token "
    "`[P6 …: OWNER-APPROVED; …]`; STEP 6.2: the read and edit of `src/config.py`",
    "Token grammar (Q6): option (a), three tokens named SCORE CELLS, GRADE CELLS and LIMIT CELLS, then CUT POINTS and "
    "MERGED GRADES at STEP 6.3, each opening with the prefix of protocol section 16",
    "Each cell is filled by a committed `OD-P6-n` row carrying a token whose prefix starts with `[P6 `, which records "
    "the approval of each value",
)


def _helper():
    # Loaded by file path: under --import-mode=importlib the package ``tests`` is not importable by name.
    if "explain_synthetic" not in sys.modules:
        spec = importlib.util.spec_from_file_location("explain_synthetic",
                                                      Path(__file__).with_name("explain_synthetic.py"))
        module = importlib.util.module_from_spec(spec)
        sys.modules["explain_synthetic"] = module
        spec.loader.exec_module(module)
    return sys.modules["explain_synthetic"]


syn = _helper()


@pytest.fixture(autouse=True, scope="module")
def isolated():
    # Only inside an isolated copy, recognised by the git ceiling of its run, must data and artifacts be absent.
    ceilings = [Path(item) for item in os.environ.get("GIT_CEILING_DIRECTORIES", "").split(os.pathsep) if item]
    if any(folder in ROOT.parents for folder in ceilings):
        for name in ("data", "artifacts"):
            assert not (ROOT / name).exists(), f"{name} exists beside the tests"


def config(**changes):
    return types.SimpleNamespace(**{**CONFIG, **changes})


def register_row(text=P6_PROTOCOL_TEXT):
    return ("OD-P6-2", f"synthetic approval, SHA-256 {syn.sha256_bytes(text)} "
                       "[AG-P6-0: OWNER-APPROVED; PROTOCOL: VERSION 1]")


def cell_rows(*extra):
    return [register_row(), ("OD-P6-5", SCORE_TOKEN), ("OD-P6-6", GRADE_TOKEN), ("OD-P6-7", LIMIT_TOKEN), *extra]


def phase6_files(rows, protocol=P6_PROTOCOL_TEXT):
    return {runs.CONTRACT: syn.contract(rows), runs.PROTOCOL: protocol}


def commit_phase6(root, rows):
    (Path(root) / runs.CONTRACT).write_bytes(syn.contract(rows))
    syn.git(root, "add", "-A")
    syn.git(root, "commit", "-q", "-m", "synthetic rows")


def write_d2(artifacts_root, n=3001):
    rng = np.random.default_rng(SEED)
    p = rng.uniform(0.02, 0.6, size=n)
    table = pa.table({"row_position": np.arange(n, dtype=np.int64), "fold": np.arange(n, dtype=np.int64) % 5,
                      "label": (rng.random(n) < p).astype(np.int64), "probability": p},
                     schema=development_evaluation.CALIBRATED_SCHEMA)
    sink = pa.BufferOutputStream()
    pq.write_table(table, sink)
    data = sink.getvalue().to_pybytes()
    folder = Path(artifacts_root) / runs.D2_MANIFEST.parent
    (folder / runs.D2_FILE).parent.mkdir(parents=True)
    (folder / runs.D2_FILE).write_bytes(data)
    manifest = artifacts.canonical_json({"run_kind": runs.D2_RUN_KIND, "files": {runs.D2_FILE: syn.sha256_bytes(data)}})
    (folder / runs.D2_MANIFEST.name).write_bytes(manifest)
    return syn.sha256_bytes(manifest)


def simple_repository(tmp_path, rows, lock_cell="synthetic lock row", protocol=P6_PROTOCOL_TEXT):
    return syn.repository(tmp_path / "repo", lock_cell, syn.phase5_tokens(), files=phase6_files(rows, protocol))


@pytest.fixture
def environment(tmp_path):
    fitted, rows = syn.fitted_model()
    rows = rows.copy()
    income = np.random.default_rng(SEED).uniform(150.0, 9100.0, size=len(rows))
    income[::17] = np.nan
    rows["INCOME_SYN"] = income
    manifest, refit_sha, manifest_sha = syn.write_refit(tmp_path / "refit", fitted)
    calibrator = tmp_path / "calibrator.json"
    calibrator_sha = syn.write_calibrator(calibrator)
    artifacts_root = tmp_path / "artifacts"
    d2_sha = write_d2(artifacts_root)
    split, sink, committed = syn.development_files(rows[syn.ID].to_numpy(), rows)
    lock_cell = syn.lock_token(refit_sha, manifest_sha, calibrator_sha) + f" calibration manifest {d2_sha}"
    root = syn.repository(tmp_path / "repo", lock_cell, syn.phase5_tokens(tau=0.001, global_rows="ALL"),
                          files={**committed, **phase6_files(cell_rows())})
    syn.place_development(root, split, sink)
    return {"root": root, "artifacts": artifacts_root, "manifest": manifest, "calibrator": calibrator}


def test_full_tokens_are_read_and_match_the_configuration(tmp_path):
    tokens = runs.phase6_tokens(simple_repository(tmp_path, cell_rows()))
    assert tokens["missing"] == [] and tokens["cut_points"] is None and tokens["merged_grades"] is None
    cells = runs.compare_with_tokens(runs.config_cells(config()), tokens)
    assert cells.caps == (1300.0, 3500.0, 7000.0) and tokens["cells"].no_limit_grades == ("G1",)


def test_descriptive_lines_of_the_contract_and_protocol_are_not_taken_for_tokens(tmp_path):
    rows = [register_row(), *[(f"OD-P6-{index}", text) for index, text in enumerate(DESCRIPTIVE, start=3)]]
    tokens = runs.phase6_tokens(simple_repository(tmp_path, rows))
    assert tokens["cells"] is None and tokens["cut_points"] is None and tokens["merged_grades"] is None
    assert tokens["missing"] == ["score-cells-token-missing", "grade-cells-token-missing", "limit-cells-token-missing"]


@pytest.mark.parametrize("extra", [
    [("OD-P6-8", "[P6 SCORE CELLS: PDO: 37; OWNER-APPROVED]")],
    [("OD-P6-8", SCORE_TOKEN)],
])
def test_a_malformed_or_repeated_token_refuses(tmp_path, extra):
    rows = cell_rows(*extra) if extra[0][1] == SCORE_TOKEN else [register_row(), *extra]
    with pytest.raises(ScoringRefused, match="score-cells-token-malformed-or-repeated"):
        runs.phase6_tokens(simple_repository(tmp_path, rows))


def test_a_protocol_that_differs_from_its_register_refuses(tmp_path):
    with pytest.raises(ScoringRefused, match="phase6-protocol-differs-from-the-register"):
        runs.phase6_tokens(simple_repository(tmp_path, cell_rows(), protocol=b"# another protocol\n"))


@pytest.mark.parametrize("changes, rows, reason", [
    ({"SCORE_PDO": None}, None, "cell-C-1-unset"),
    ({"SCORE_PDO": 41.0}, None, "cell-C-1-differs"),
    ({"LIMIT_MISSING_INCOME": "exclude"}, None, "cell-C-13-differs"),
    ({}, "no-cells", "score-cells-token-missing"),
])
def test_an_unset_or_differing_cell_or_a_missing_token_refuses(tmp_path, changes, rows, reason):
    tokens = runs.phase6_tokens(simple_repository(tmp_path, [register_row()] if rows else cell_rows()))
    with pytest.raises(ScoringRefused, match=reason):
        runs.compare_with_tokens(runs.config_cells(config(**changes)), tokens)


def test_cut_points_and_the_grade_map_must_match_their_tokens(tmp_path):
    token = "[P6 CUT POINTS: OWNER-APPROVED; RUN: step63-boundaries-01; CUTS: 401.5, 512.25]"
    merged = "[P6 MERGED GRADES: OWNER-APPROVED; RUN: step63-grades-01; MAP: 1:1, 2:1, 3:2]"
    tokens = runs.phase6_tokens(simple_repository(tmp_path, cell_rows(("OD-P6-8", token), ("OD-P6-9", merged))))
    assert runs.committed_cut_points(config(SCORE_CUT_POINTS=(401.5, 512.25)), tokens) == (401.5, 512.25)
    assert runs.committed_grade_map(config(SCORE_MERGED_GRADE_MAP={1: 1, 2: 1, 3: 2}), tokens) == {1: 1, 2: 1, 3: 2}
    with pytest.raises(ScoringRefused, match="cut-points-differ"):
        runs.committed_cut_points(config(SCORE_CUT_POINTS=(401.5, 512.5)), tokens)
    with pytest.raises(ScoringRefused, match="cut-points-unset"):
        runs.committed_cut_points(config(), tokens)
    with pytest.raises(ScoringRefused, match="merged-grade-map-differs"):
        runs.committed_grade_map(config(), tokens)


def test_merged_cut_points_keep_the_boundaries_between_new_grades():
    assert runs.merged_cut_points((10.0, 40.0, 70.0), {1: 1, 2: 2, 3: 2, 4: 3}) == (10.0, 70.0)
    assert runs.merged_cut_points((10.0, 40.0), None) == (10.0, 40.0)
    with pytest.raises(ScoringRefused, match="merged-grade-map-malformed"):
        runs.merged_cut_points((10.0, 40.0), {1: 2, 2: 2, 3: 3})


def test_the_d2_check_passes_only_with_a_listed_manifest_and_an_equal_file(tmp_path):
    artifacts_root = tmp_path / "artifacts"
    d2_sha = write_d2(artifacts_root)
    root = simple_repository(tmp_path, cell_rows(), lock_cell=f"synthetic lock row {d2_sha} {'c' * 64}")
    assert runs.d2_check(root, artifacts_root) == "equal"
    other = simple_repository(tmp_path / "other", cell_rows(), lock_cell=f"synthetic lock row {'c' * 64}")
    with pytest.raises(ScoringRefused, match="d2-manifest-not-in-the-lock-row"):
        runs.d2_check(other, artifacts_root)
    with pytest.raises(ScoringRefused, match="d2-manifest-missing"):
        runs.d2_check(root, tmp_path / "empty")
    (artifacts_root / runs.D2_MANIFEST.parent / runs.D2_FILE).write_bytes(b"changed")
    with pytest.raises(ScoringRefused, match="d2-file-differs"):
        runs.d2_check(root, artifacts_root)


def test_a_manifest_that_does_not_list_the_file_refuses(tmp_path):
    artifacts_root = tmp_path / "artifacts"
    write_d2(artifacts_root)
    manifest = artifacts.canonical_json({"run_kind": runs.D2_RUN_KIND, "files": {}})
    (artifacts_root / runs.D2_MANIFEST).write_bytes(manifest)
    root = simple_repository(tmp_path, cell_rows(), lock_cell=f"synthetic lock row {syn.sha256_bytes(manifest)}")
    with pytest.raises(ScoringRefused, match="d2-manifest-does-not-list-the-file"):
        runs.d2_check(root, artifacts_root)


def test_the_label_column_is_refused_unless_allowed(tmp_path):
    write_d2(tmp_path)
    content = (tmp_path / runs.D2_MANIFEST.parent / runs.D2_FILE).read_bytes()
    with pytest.raises(ScoringRefused, match="label-column-requested"):
        runs.read_d2(content, runs.GRADE_COLUMNS, allow_label=False)
    assert sorted(runs.read_d2(content, runs.BOUNDARY_COLUMNS, allow_label=False)) == sorted(runs.BOUNDARY_COLUMNS)


def _run(kind, environment, run_id, source):
    return runs.run(kind, environment["root"], environment["artifacts"], run_id, config_source=source,
                    refit_manifest_path=environment["manifest"], calibrator_path=environment["calibrator"])


def _with_cut_points(environment, cuts):
    token = f"[P6 CUT POINTS: OWNER-APPROVED; RUN: step63-boundaries-01; CUTS: {', '.join(repr(c) for c in cuts)}]"
    commit_phase6(environment["root"], cell_rows(("OD-P6-8", token)))
    return config(SCORE_CUT_POINTS=tuple(cuts))


def test_the_runs_write_once_read_no_label_for_the_boundaries_and_apply_the_gate(environment):
    first = _run(runs.BOUNDARIES, environment, "step63-boundaries-01", config())
    assert first["manifest"]["columns_read"] == list(runs.BOUNDARY_COLUMNS)
    assert runs.LABEL not in first["manifest"]["columns_read"]
    assert sorted(first["manifest"]["files"]) == [runs.RESULTS_NAME]
    cuts = first["record"]["cut_points"]
    assert len(cuts) == 2 and cuts[0] < cuts[1]
    with pytest.raises(ScoringRefused, match="run-directory-exists"):
        _run(runs.BOUNDARIES, environment, "step63-boundaries-01", config())
    source = _with_cut_points(environment, cuts)
    second = _run(runs.GRADES, environment, "step63-grades-01", source)
    assert second["record"]["gate"] in ("PASS without merge", "PASS after 1 merges")
    assert len(second["record"]["per_fold_monotone"]) == 5
    third = _run(runs.DISTRIBUTION, environment, "step63-distribution-01", source)
    assert sorted(third["manifest"]["files"]) == sorted([runs.BANDS_NAME, runs.RESULTS_NAME])
    assert set(third["record"]) == {"d1", "d2", "d1_grade_shares", "d1_excluded_share", "d1_limits"}
    fourth = _run(runs.EXAMPLES, environment, "step63-examples-01", source)
    examples = fourth["record"]["examples"]
    assert len(examples) == 3
    for example in examples:
        assert example["grade"] in ("G1", "G2", "G3") and len(example["features"]) == 4
        if not example["approximate"]:
            total = example["base"] + sum(item["points"] for item in example["features"]) + example["other"]
            assert total == example["score"]
        assert example["limit"] == runs.NOT_SHOWN or isinstance(example["limit"], float)


def test_the_grades_run_refuses_without_committed_cut_points(environment):
    with pytest.raises(ScoringRefused, match="cut-points-unset"):
        _run(runs.GRADES, environment, "step63-grades-01", config())


@pytest.mark.parametrize("kind, run_id", [(runs.BOUNDARIES, "step63-grades-01"), (runs.BOUNDARIES, "boundaries"),
                                          ("other", "step63-boundaries-01")])
def test_a_malformed_run_id_or_kind_refuses(tmp_path, kind, run_id):
    with pytest.raises(ScoringRefused):
        runs.run(kind, tmp_path, tmp_path / "artifacts", run_id, config_source=config())


def test_main_prints_a_refusal_line_only(tmp_path, capsys):
    code = runs.main(["boundaries", "--repository-root", str(tmp_path / "none"), "--artifacts-root",
                      str(tmp_path / "artifacts"), "--run-id", "step63-boundaries-01"])
    out = capsys.readouterr().out.strip().splitlines()
    assert code == 2 and len(out) == 1 and out[0].startswith("REFUSED: ")
