import importlib.util
import json
import os
import sys
import types
from pathlib import Path

import numpy as np
import pandas as pd
import pyarrow.parquet as pq
import pytest

from src.explain import whatif
from src.explain.whatif import WhatifRefused
from src.models import artifacts
from src.pipeline import scoring_runs
from src.pipeline import whatif_runs as runs

ROOT = Path(__file__).resolve().parents[1]
P6_PROTOCOL_TEXT = b"# synthetic scorecard protocol\n"
P7_PROTOCOL_TEXT = b"# synthetic what-if protocol\n"
CROSS = {"n1-above-n2": {"edited_field": "N1", "base_field": "N2"}}
RULES = {"N1": {"integer": False, "sign": "positive"}, "N2": {"integer": False, "sign": "positive"}}
WARNING_RULE = {"lower_level": 0.1, "upper_level": 0.9, "significant_digits": 2, "quantile_method": "linear"}
HARD_RULE = {"lower_factor": 3, "upper_factor": 3, "significant_digits": 2}
HARD_ENDS = {"N1": (0.01, 10.0), "N2": (0.01, 10.0)}
WHATIF_CONFIG = {
    "WHATIF_EDITABLE_FIELDS": ("N1", "N2"), "WHATIF_STRUCTURAL_RULES": RULES, "WHATIF_ALLOWED_LEVELS": {},
    "WHATIF_WARNING_RANGE_RULE": WARNING_RULE, "WHATIF_HARD_RANGE_RULE": HARD_RULE, "WHATIF_CROSS_FIELD_RULES": CROSS,
    "WHATIF_REFUSAL_CODES": whatif.REFUSAL_CODES, "WHATIF_WARNING_CODES": whatif.warning_codes(CROSS),
    "WHATIF_WARNING_RANGES": {"N1": (0.5, 3.0), "N2": (0.5, 3.0)},
    "WHATIF_HARD_RANGES": HARD_ENDS,
}
SCORE_CONFIG = {
    "SCORE_PDO": 37.0, "SCORE_ANCHOR_SCORE": 512.0, "SCORE_ANCHOR_ODDS": 13.0, "SCORE_DECIMALS": 0,
    "SCORE_LOW": 101.0, "SCORE_HIGH": 977.0, "GRADE_COUNT": 3, "GRADE_QUANTILES": (0.31, 0.67),
    "LIMIT_CAPS": (1300.0, 3500.0, 7000.0), "LIMIT_MULTIPLES": (0.75, 1.5, 2.25), "LIMIT_INCOME_FIELD": "N1",
    "LIMIT_NO_LIMIT_GRADES": ("G1",), "LIMIT_UNIT": 25.0, "LIMIT_MISSING_INCOME": "zero",
    "LIMIT_MISSING_INCOME_AMOUNT": None, "GRADE_MIN_COUNT": 2, "SCORE_CUT_POINTS": (360.0, 480.0),
    "SCORE_MERGED_GRADE_MAP": None,
}
CHOICE = {"run_id": "step73-whatif-check-01", "percentiles": (10.0, 50.0, 90.0), "method": "linear",
          "tie": runs.TIE_WORDS, "rows": runs.ROWS_WORDS}
FIELD_TOKEN = ("[P7 FIELD CELLS: OWNER-APPROVED; EDITABLE: N1, N2; INTEGER: False, False; SIGN: positive, positive; "
               "LEVELS: NONE]")
RANGE_TOKEN = ("[P7 RANGE RULE CELLS: OWNER-APPROVED; WARNING-LEVELS: 0.1, 0.9; WARNING-DIGITS: 2; "
               "QUANTILE-METHOD: linear; HARD-FACTORS: 3, 3; HARD-DIGITS: 2]")
CROSS_TOKEN = "[P7 CROSS-FIELD CELLS: OWNER-APPROVED; RULES: n1-above-n2; N1-ABOVE-N2: N1, N2]"


def code_token(refusals=whatif.REFUSAL_CODES, warnings=whatif.warning_codes(CROSS)):
    return f"[P7 CODE CELLS: OWNER-APPROVED; REFUSALS: {', '.join(refusals)}; WARNINGS: {', '.join(warnings)}]"


def row_token(choice=None):
    choice = CHOICE if choice is None else choice
    percentiles = ", ".join(repr(item) for item in choice["percentiles"])
    return (f"[P7 ROW CHOICE CELLS: OWNER-APPROVED; RUN: {choice['run_id']}; PERCENTILES: {percentiles}; "
            f"METHOD: {choice['method']}; TIE: {choice['tie']}; ROWS: {choice['rows']}]")


ENDS_TOKEN = ("[P7 RANGE ENDS: OWNER-APPROVED; RUN: step73-whatif-ranges-01; N1: 0.5, 3, 0.01, 10; "
              "N2: 0.5, 3, 0.01, 10]")
P6_TOKENS = (
    "[P6 SCORE CELLS: OWNER-APPROVED; PDO: 37; ANCHOR-SCORE: 512; ANCHOR-ODDS: 13; DECIMALS: 0; RANGE: 101, 977]",
    "[P6 GRADE CELLS: OWNER-APPROVED; N-GRADES: 3; QUANTILES: 0.31, 0.67; MIN-GRADES: 2]",
    "[P6 LIMIT CELLS: OWNER-APPROVED; CAPS: 1300, 3500, 7000; MULTIPLES: 0.75, 1.5, 2.25; INCOME-FIELD: N1; "
    "NO-LIMIT: G1; UNIT: 25; MISSING-INCOME: zero; MISSING-INCOME-AMOUNT: NONE]",
    "[P6 CUT POINTS: OWNER-APPROVED; RUN: step63-boundaries-01; CUTS: 360.0, 480.0]",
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
    return types.SimpleNamespace(**{**SCORE_CONFIG, **WHATIF_CONFIG, **changes})


def p7_rows(*tokens, register=P7_PROTOCOL_TEXT):
    register_row = ("OD-P7-4", f"synthetic approval, SHA-256 {syn.sha256_bytes(register)} "
                               "[AMENDMENT: OWNER-APPROVED; PROTOCOL: VERSION 2]")
    return [register_row, *[(f"OD-P7-{index}", token) for index, token in enumerate(tokens, start=5)]]


def full_tokens():
    return (FIELD_TOKEN, RANGE_TOKEN, CROSS_TOKEN, code_token(), ENDS_TOKEN)


def p7_files(rows, protocol=P7_PROTOCOL_TEXT):
    return {runs.CONTRACT: syn.contract(rows), runs.PROTOCOL: protocol}


def p7_repository(tmp_path, rows, protocol=P7_PROTOCOL_TEXT):
    return syn.repository(tmp_path / "repo", "no lock row", syn.phase5_tokens(), files=p7_files(rows, protocol))


def contract_entries(**changes):
    def identity(name):
        return {"name": name, "kind": "predictor", "transform_ref": "identity", "is_raw_input": True,
                "derived_from": [], "source_tables": [runs.APPLICATION_TABLE], "source_columns": [name]}

    entries = {name: identity(name) for name in syn.SOURCES}
    entries.update(changes)
    return {"entries": list(entries.values())}


def environment(tmp_path, entries=None, tokens=None, plant=None):
    frame = syn.frame()
    # Positive fields, so that the identity edit of every row passes the sign rule of the synthetic cells.
    frame["N1"] = frame["N1"].abs() + 0.1
    frame["N2"] = frame["N2"].abs() + 0.1
    fitted, rows = syn.fitted_model(rows=frame)
    # Values planted after the fit reach only the Development file, never the synthetic model.
    rows = rows if plant is None else plant(rows.copy())
    manifest, refit_sha, manifest_sha = syn.write_refit(tmp_path / "refit", fitted)
    calibrator = tmp_path / "calibrator.json"
    calibrator_sha = syn.write_calibrator(calibrator)
    split, sink, committed = syn.development_files(rows[syn.ID].to_numpy(), rows)
    p6_rows = [("OD-P6-2", f"synthetic approval, SHA-256 {syn.sha256_bytes(P6_PROTOCOL_TEXT)} "
                           "[AG-P6-0: OWNER-APPROVED; PROTOCOL: VERSION 1]"),
               *[(f"OD-P6-{index}", token) for index, token in enumerate(P6_TOKENS, start=5)]]
    files = {**committed, scoring_runs.CONTRACT: syn.contract(p6_rows), scoring_runs.PROTOCOL: P6_PROTOCOL_TEXT,
             **p7_files(p7_rows(*(full_tokens() if tokens is None else tokens))),
             runs.FEATURE_CONTRACT: json.dumps(entries or contract_entries()).encode("utf-8")}
    root = syn.repository(tmp_path / "repo", syn.lock_token(refit_sha, manifest_sha, calibrator_sha),
                          syn.phase5_tokens(tau=0.001, global_rows="ALL"), files)
    syn.place_development(root, split, sink)
    return {"root": root, "manifest": manifest, "calibrator": calibrator, "artifacts": tmp_path / "artifacts"}


def check(env, artifacts_root=None, source=None, choose=None):
    return runs.check_run(env["root"], artifacts_root or env["artifacts"], refit_manifest_path=env["manifest"],
                          calibrator_path=env["calibrator"],
                          choose=choose or runs.percentile_rule((10.0, 50.0, 90.0)), config_source=source or config())


def main_arguments(root, artifacts_root, manifest, calibrator):
    return ["check", "--repository-root", str(root), "--artifacts-root", str(artifacts_root),
            "--refit-manifest", str(manifest), "--calibrator", str(calibrator)]


def plant_refused_rows(rows):
    # The first four rows get a missing, a non-positive, an above-range and a below-range editable value.
    rows.loc[0, "N1"] = np.nan
    rows.loc[1, "N2"] = 0.0
    rows.loc[2, "N1"] = 20.0
    rows.loc[3, "N2"] = 0.005
    return rows


def test_full_tokens_are_read_and_match_the_configuration(tmp_path):
    tokens = runs.phase7_tokens(p7_repository(tmp_path, p7_rows(*full_tokens())))
    assert tokens["missing"] == [] and [key for key, _ in tokens["range_ends"]] == ["RUN", "N1", "N2"]
    cells = runs.compare_whatif_cells(config(), tokens, with_ends=True)
    assert cells["editable"] == ("N1", "N2") and cells["hard_ends"] == {"N1": (0.01, 10.0), "N2": (0.01, 10.0)}


def test_descriptive_lines_are_not_taken_for_tokens(tmp_path):
    rows = p7_rows("the `[P7 …]` tokens of cells W-1 to W-7", "a row filled by `[P7 …]` tokens")
    tokens = runs.phase7_tokens(p7_repository(tmp_path, rows))
    assert tokens["missing"] == ["field-cells-token-missing", "range-rule-cells-token-missing",
                                 "cross-field-cells-token-missing", "code-cells-token-missing"]
    assert tokens["range_ends"] is None


@pytest.mark.parametrize("tokens, reason", [
    (("[P7 FIELD CELLS: EDITABLE: N1, N2; OWNER-APPROVED]",), "field-cells-token-malformed-or-repeated"),
    ((FIELD_TOKEN, FIELD_TOKEN), "field-cells-token-malformed-or-repeated"),
    ((FIELD_TOKEN, "[P7 RANGE ENDS: N1: 1, 2, 3, 4]"), "range-ends-token-malformed-or-repeated"),
])
def test_a_malformed_or_repeated_token_refuses(tmp_path, tokens, reason):
    with pytest.raises(WhatifRefused, match=reason):
        runs.phase7_tokens(p7_repository(tmp_path, p7_rows(*tokens)))


def test_a_protocol_that_differs_from_its_register_or_a_register_without_its_token_refuses(tmp_path):
    with pytest.raises(WhatifRefused, match="phase7-protocol-differs-from-the-register"):
        runs.phase7_tokens(p7_repository(tmp_path / "a", p7_rows(*full_tokens()), protocol=b"# another\n"))
    rows = [("OD-P7-4", f"synthetic approval, SHA-256 {syn.sha256_bytes(P7_PROTOCOL_TEXT)}"),
            *p7_rows(*full_tokens())[1:]]
    with pytest.raises(WhatifRefused, match="protocol-register-row-missing-or-malformed"):
        runs.phase7_tokens(p7_repository(tmp_path / "b", rows))


@pytest.mark.parametrize("name, reason", [
    ("WHATIF_EDITABLE_FIELDS", "cell-W-1-unset"), ("WHATIF_STRUCTURAL_RULES", "cell-W-3-unset"),
    ("WHATIF_ALLOWED_LEVELS", "cell-W-5-unset"), ("WHATIF_WARNING_RANGE_RULE", "cell-W-4-unset"),
    ("WHATIF_HARD_RANGE_RULE", "cell-W-2-unset"), ("WHATIF_CROSS_FIELD_RULES", "cell-W-6-unset"),
    ("WHATIF_REFUSAL_CODES", "cell-W-7-unset"), ("WHATIF_WARNING_CODES", "cell-W-7-unset"),
    ("WHATIF_WARNING_RANGES", "cell-W-4-unset"), ("WHATIF_HARD_RANGES", "cell-W-2-unset"),
])
def test_an_absent_cell_refuses(tmp_path, name, reason):
    tokens = runs.phase7_tokens(p7_repository(tmp_path, p7_rows(*full_tokens())))
    source = config()
    delattr(source, name)
    with pytest.raises(WhatifRefused, match=reason):
        runs.compare_whatif_cells(source, tokens, with_ends=True)


@pytest.mark.parametrize("changes, reason", [
    ({"WHATIF_EDITABLE_FIELDS": ("N2", "N1")}, "cell-W-1-differs"),
    ({"WHATIF_STRUCTURAL_RULES": {**RULES, "N1": {"integer": True, "sign": "positive"}}}, "cell-W-3-differs"),
    ({"WHATIF_STRUCTURAL_RULES": {**RULES, "N1": {"integer": 0, "sign": "positive"}}}, "cell-W-3-differs"),
    ({"WHATIF_STRUCTURAL_RULES": {**RULES, "N2": {"integer": False, "sign": "non-negative"}}}, "cell-W-3-differs"),
    ({"WHATIF_ALLOWED_LEVELS": {"S1": ("alpha",)}}, "cell-W-5-differs"),
    ({"WHATIF_WARNING_RANGE_RULE": {**WARNING_RULE, "lower_level": 0.2}}, "cell-W-4-differs"),
    ({"WHATIF_WARNING_RANGE_RULE": {**WARNING_RULE, "significant_digits": 3}}, "cell-W-4-differs"),
    ({"WHATIF_WARNING_RANGE_RULE": {**WARNING_RULE, "quantile_method": "nearest"}}, "cell-W-4-differs"),
    ({"WHATIF_WARNING_RANGE_RULE": {**WARNING_RULE, "extra": 1}}, "cell-W-4-differs"),
    ({"WHATIF_HARD_RANGE_RULE": {**HARD_RULE, "upper_factor": 4}}, "cell-W-2-differs"),
    ({"WHATIF_HARD_RANGE_RULE": {**HARD_RULE, "lower_factor": 3.0}}, "cell-W-2-differs"),
    ({"WHATIF_HARD_RANGE_RULE": {**HARD_RULE, "lower_factor": True}}, "cell-W-2-differs"),
    ({"WHATIF_CROSS_FIELD_RULES": {"n1-above-n2": {"edited_field": "N1", "base_field": "S1"}}}, "cell-W-6-differs"),
    ({"WHATIF_REFUSAL_CODES": tuple(reversed(whatif.REFUSAL_CODES))}, "cell-W-7-differs"),
    ({"WHATIF_WARNING_RANGES": {"N1": (0.5, 3.5), "N2": (0.5, 3.0)}}, "cell-W-4-differs"),
    ({"WHATIF_HARD_RANGES": {"N1": (0.01, 10), "N2": (0.01, 10.0)}}, "cell-W-2-differs"),
])
def test_a_differing_cell_refuses(tmp_path, changes, reason):
    tokens = runs.phase7_tokens(p7_repository(tmp_path, p7_rows(*full_tokens())))
    with pytest.raises(WhatifRefused) as refused:
        runs.compare_whatif_cells(config(**changes), tokens, with_ends=True)
    assert reason in refused.value.reasons


def test_a_missing_cell_token_or_ends_token_refuses(tmp_path):
    tokens = runs.phase7_tokens(p7_repository(tmp_path / "a", p7_rows(FIELD_TOKEN, RANGE_TOKEN, CROSS_TOKEN)))
    with pytest.raises(WhatifRefused, match="code-cells-token-missing"):
        runs.compare_whatif_cells(config(), tokens, with_ends=False)
    tokens = runs.phase7_tokens(p7_repository(tmp_path / "b", p7_rows(*full_tokens()[:4])))
    assert runs.compare_whatif_cells(config(), tokens, with_ends=False)["editable"] == ("N1", "N2")
    with pytest.raises(WhatifRefused, match="range-ends-token-missing"):
        runs.compare_whatif_cells(config(), tokens, with_ends=True)


def test_an_ends_token_of_another_form_refuses(tmp_path):
    other = "[P7 RANGE ENDS: OWNER-APPROVED; RUN: w4; N1: 0.5, 3, 0.01, 10; N2: 0.5, 3, 0.01, 10]"
    tokens = runs.phase7_tokens(p7_repository(tmp_path, p7_rows(*full_tokens()[:4], other)))
    with pytest.raises(WhatifRefused, match="range-ends-token-differs"):
        runs.compare_whatif_cells(config(), tokens, with_ends=True)


def test_code_lists_that_differ_from_the_engine_refuse_even_when_they_match_their_token(tmp_path):
    shorter = whatif.REFUSAL_CODES[:-1]
    rows = p7_rows(FIELD_TOKEN, RANGE_TOKEN, CROSS_TOKEN, code_token(refusals=shorter), ENDS_TOKEN)
    tokens = runs.phase7_tokens(p7_repository(tmp_path, rows))
    with pytest.raises(WhatifRefused, match="engine-codes-differ-from-W-7"):
        runs.compare_whatif_cells(config(WHATIF_REFUSAL_CODES=shorter), tokens, with_ends=True)


def test_a_row_choice_cell_equal_to_its_token_is_returned(tmp_path):
    tokens = runs.phase7_tokens(p7_repository(tmp_path, p7_rows(*full_tokens(), row_token())))
    assert runs.compare_row_choice(config(WHATIF_CHECK_ROW_CHOICE=CHOICE), tokens) == CHOICE


@pytest.mark.parametrize("changes", [
    {"run_id": "step73-whatif-check-02"}, {"run_id": "step73-whatif-ranges-01"},
    {"percentiles": (10.0, 90.0, 50.0)}, {"percentiles": (10, 50, 90)}, {"percentiles": [10.0, 50.0, 90.0]},
    {"method": "nearest"}, {"tie": "last-in-split-record-order"}, {"rows": "all-development-rows"}, {"extra": "x"},
])
def test_a_row_choice_cell_that_differs_from_its_token_refuses(tmp_path, changes):
    tokens = runs.phase7_tokens(p7_repository(tmp_path, p7_rows(*full_tokens(), row_token())))
    with pytest.raises(WhatifRefused, match="cell-W-8-differs"):
        runs.compare_row_choice(config(WHATIF_CHECK_ROW_CHOICE={**CHOICE, **changes}), tokens)


def test_a_row_choice_token_without_a_field_refuses(tmp_path):
    shorter = row_token().replace(f"; ROWS: {runs.ROWS_WORDS}", "")
    tokens = runs.phase7_tokens(p7_repository(tmp_path, p7_rows(*full_tokens(), shorter)))
    with pytest.raises(WhatifRefused, match="cell-W-8-differs"):
        runs.compare_row_choice(config(WHATIF_CHECK_ROW_CHOICE=CHOICE), tokens)


@pytest.mark.parametrize("changes", [
    {"method": "nearest"}, {"tie": "last-in-split-record-order"}, {"rows": "all-development-rows"},
])
def test_a_row_choice_equal_to_its_token_but_not_supported_refuses(tmp_path, changes):
    choice = {**CHOICE, **changes}
    tokens = runs.phase7_tokens(p7_repository(tmp_path, p7_rows(*full_tokens(), row_token(choice))))
    with pytest.raises(WhatifRefused, match="row-choice-cell-not-supported"):
        runs.compare_row_choice(config(WHATIF_CHECK_ROW_CHOICE=choice), tokens)


def test_a_row_choice_equal_to_its_token_with_malformed_percentiles_refuses(tmp_path):
    choice = {**CHOICE, "percentiles": (50.0, 10.0)}
    tokens = runs.phase7_tokens(p7_repository(tmp_path, p7_rows(*full_tokens(), row_token(choice))))
    with pytest.raises(WhatifRefused, match="row-choice-rule-malformed"):
        runs.compare_row_choice(config(WHATIF_CHECK_ROW_CHOICE=choice), tokens)


@pytest.mark.parametrize("tokens", [
    ("[P7 ROW CHOICE CELLS: RUN: step73-whatif-check-01; OWNER-APPROVED]",), (row_token(), row_token()),
])
def test_a_malformed_or_repeated_row_choice_token_refuses(tmp_path, tokens):
    with pytest.raises(WhatifRefused, match="row-choice-token-malformed-or-repeated"):
        runs.phase7_tokens(p7_repository(tmp_path, p7_rows(*full_tokens(), *tokens)))


def test_the_row_choice_rule_takes_the_rows_closest_to_each_percentile_and_the_first_on_a_tie():
    choose = runs.percentile_rule((10.0, 50.0, 90.0))
    log_odds = np.log(np.asarray([0.1, 0.2, 0.3, 0.3, 0.5, 0.7, 0.9]) / (1 - np.asarray([0.1, 0.2, 0.3, 0.3, 0.5,
                                                                                          0.7, 0.9])))
    positions = choose(np.arange(7), log_odds)
    assert positions[1] == 2 and len(set(positions)) == 3
    with pytest.raises(WhatifRefused, match="row-choice-rows-repeated"):
        choose(np.arange(3), np.zeros(3))


@pytest.mark.parametrize("percentiles", [(), (50.0, 10.0), (0.0, 50.0), (50.0, 100.0), [10.0, 50.0], (True,)])
def test_a_malformed_row_choice_rule_refuses(percentiles):
    with pytest.raises(WhatifRefused, match="row-choice-rule-malformed"):
        runs.percentile_rule(percentiles)


def test_a_row_passes_the_identity_checks_only_when_every_editable_field_is_present_positive_and_inside_w2():
    rows = pd.DataFrame({"N1": [1.0, np.nan, 1.0, 1.0, 20.0, 1.0, np.inf, 0.01],
                         "N2": [1.0, 1.0, 0.0, -2.0, 1.0, 0.005, 1.0, 10.0]})
    mask = runs.identity_eligible(rows, ("N1", "N2"), RULES, HARD_ENDS)
    assert mask.tolist() == [True, False, False, False, False, False, False, True]


def test_an_integer_rule_refuses_a_row_whose_field_is_not_whole():
    rules = {**RULES, "N1": {"integer": True, "sign": "positive"}}
    rows = pd.DataFrame({"N1": [1.5, 2.0], "N2": [1.0, 1.0]})
    assert runs.identity_eligible(rows, ("N1", "N2"), rules, HARD_ENDS).tolist() == [False, True]


def test_an_editable_field_without_a_numeric_rule_refuses_the_row_choice():
    rows = pd.DataFrame({"N1": [1.0], "S1": ["alpha"]})
    with pytest.raises(WhatifRefused, match="row-choice-field-not-numeric"):
        runs.identity_eligible(rows, ("N1", "S1"), RULES, HARD_ENDS)


def test_equality_is_exact_with_missing_floats_equal():
    assert runs.same({"a": [1.0, float("nan")], "b": np.asarray([1.0, np.nan])},
                     {"a": [1.0, float("nan")], "b": np.asarray([1.0, np.nan])})
    assert not runs.same({"a": 1}, {"a": True}) and not runs.same([1.0], (1.0,))
    assert not runs.same(np.asarray([1.0]), np.asarray([1.0 + 1e-15]))


def test_the_check_run_is_label_blind_equal_on_every_chosen_row_and_written_once(tmp_path):
    env = environment(tmp_path)
    outcome = check(env)
    assert outcome["lines"] == [f"row {i} {kind}: equal" for i in (1, 2, 3) for kind in ("base", "identity")] + [
        "equal 3 of 3"]
    assert runs.LABEL not in outcome["manifest"]["columns_read"] and "label" not in outcome["manifest"]["columns_read"]
    assert outcome["manifest"]["columns_read"][0] == syn.ID
    directory = env["artifacts"] / runs.PHASE_DIRECTORY / runs.STEP / runs.CHECK_RUN_ID
    assert sorted(path.name for path in directory.iterdir()) == sorted([runs.CHECK_NAME, artifacts.MANIFEST_NAME])
    with pytest.raises(WhatifRefused, match="run-directory-exists"):
        check(env)


def test_the_check_run_never_offers_a_row_whose_identity_edit_is_refused(tmp_path):
    env = environment(tmp_path, plant=plant_refused_rows)
    offered = []
    rule = runs.percentile_rule((10.0, 50.0, 90.0))

    def choose(identifiers, log_odds):
        offered.append([int(item) for item in identifiers])
        return rule(identifiers, log_odds)

    outcome = check(env, choose=choose)
    planted = set(int(item) for item in syn.frame()[syn.ID].iloc[:4])
    assert outcome["lines"][-1] == "equal 3 of 3"
    assert not planted & set(offered[0]) and len(offered[0]) == len(syn.frame()) - 4


def test_the_check_run_refuses_when_no_row_passes_the_identity_checks(tmp_path):
    env = environment(tmp_path, plant=lambda rows: rows.assign(N1=np.nan))
    with pytest.raises(WhatifRefused, match="row-choice-no-eligible-row"):
        check(env)
    assert not env["artifacts"].exists()


def test_a_short_circuit_that_returns_the_base_as_the_identity_is_not_equal(tmp_path, monkeypatch):
    env = environment(tmp_path)
    original = whatif.run_scenario

    def short_circuit(*arguments, **options):
        result = original(*arguments, **options)
        return {**result, "scenario": result["base"]}

    monkeypatch.setattr(whatif, "run_scenario", short_circuit)
    lines = check(env)["lines"]
    assert lines[1] == "row 1 identity: identity-returned-the-base" and lines[-1] == "equal 0 of 3"


def test_a_base_that_differs_from_the_scoring_composition_is_not_equal(tmp_path, monkeypatch):
    env = environment(tmp_path)
    original = runs.phase6_composition

    def shifted(*arguments, **options):
        reference = original(*arguments, **options)
        reference["assessed"]["rows"][0]["score"] += 1.0
        return reference

    monkeypatch.setattr(runs, "phase6_composition", shifted)
    lines = check(env)["lines"]
    assert lines[0] == "row 1 base: base-differs-from-the-scoring-composition" and lines[-1] == "equal 0 of 3"


def test_the_check_run_refuses_a_contract_with_a_predictor_derived_from_an_editable_field(tmp_path):
    derived = {"name": "N1", "kind": "predictor", "transform_ref": "aggregate.sum", "is_raw_input": False,
               "derived_from": ["X"], "source_tables": [runs.APPLICATION_TABLE], "source_columns": ["X"]}
    env = environment(tmp_path, entries=contract_entries(N1=derived))
    with pytest.raises(WhatifRefused, match="editable-field-not-an-identity-predictor"):
        check(env)
    assert not env["artifacts"].exists()


def test_the_check_run_refuses_without_the_committed_ends(tmp_path):
    env = environment(tmp_path)
    source = config()
    delattr(source, "WHATIF_HARD_RANGES")
    with pytest.raises(WhatifRefused, match="cell-W-2-unset"):
        check(env, source=source)


def test_the_development_rows_refuse_a_requested_or_present_label(tmp_path):
    env = environment(tmp_path)
    with pytest.raises(WhatifRefused, match="label-column-requested"):
        runs._development_rows(env["root"], ["N1", runs.LABEL], None)

    def reader(path, columns):
        frame = pq.read_table(path, columns=columns).to_pandas()
        frame[runs.LABEL] = 0
        return frame

    with pytest.raises(WhatifRefused, match="label-column-present"):
        runs._development_rows(env["root"], ["N1"], reader)


def test_main_refuses_the_check_while_the_row_choice_cell_is_unset(tmp_path, capsys, monkeypatch):
    root = p7_repository(tmp_path, p7_rows(*full_tokens(), row_token()))
    monkeypatch.setattr(runs, "config", config())
    code = runs.main(main_arguments(root, tmp_path / "artifacts", tmp_path / "m.json", tmp_path / "c.json"))
    assert code == 2 and capsys.readouterr().out.strip().splitlines() == ["REFUSED: cell-W-8-unset"]


def test_main_refuses_the_check_until_the_row_choice_token_exists(tmp_path, capsys, monkeypatch):
    root = p7_repository(tmp_path, p7_rows(*full_tokens()))
    monkeypatch.setattr(runs, "config", config(WHATIF_CHECK_ROW_CHOICE=CHOICE))
    code = runs.main(main_arguments(root, tmp_path / "artifacts", tmp_path / "m.json", tmp_path / "c.json"))
    assert code == 2 and capsys.readouterr().out.strip().splitlines() == ["REFUSED: row-choice-token-missing"]


def test_main_runs_the_check_by_the_committed_row_choice_and_prints_only_its_lines(tmp_path, capsys, monkeypatch):
    env = environment(tmp_path, tokens=(*full_tokens(), row_token()))
    monkeypatch.setattr(runs, "config", config(WHATIF_CHECK_ROW_CHOICE=CHOICE))
    code = runs.main(main_arguments(env["root"], env["artifacts"], env["manifest"], env["calibrator"]))
    expected = [f"row {i} {kind}: equal" for i in (1, 2, 3) for kind in ("base", "identity")] + ["equal 3 of 3"]
    assert code == 0 and capsys.readouterr().out.strip().splitlines() == expected
    assert (env["artifacts"] / runs.PHASE_DIRECTORY / runs.STEP / CHOICE["run_id"] / runs.CHECK_NAME).is_file()
