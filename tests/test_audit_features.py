import copy
import importlib.util
import json

import numpy as np
import pyarrow as pa
import pytest

from src import config
from src.paths import PROJECT_ROOT
from src.pipeline import evidence as ev
from src.pipeline import regression as rg
from src.pipeline import splits

ID = config.ID_COLUMN
LABEL = config.TARGET_COLUMN
NAN = float("nan")
CURRENT = (59, 11, 8)
MOVED = (60, 12, 8)


def _script():
    spec = importlib.util.spec_from_file_location("audit_features", PROJECT_ROOT / "scripts/audit_features.py")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


AF = _script()


@pytest.fixture(scope="module")
def doc():
    return AF.draft_document()


@pytest.mark.parametrize("code", ["G20", "A0", "A15", "A15.1"])
def test_the_determinism_summary_accepts_g_and_a_codes(code):
    m = rg.DETERMINISM_SUMMARY.match(f"{code} FAIL — two builds disagree")
    assert m and m[1] == code and m[2] == "FAIL"


@pytest.mark.parametrize("line", ["B2 PASS — x", "A15.1.2 PASS — x", "G20.1 PASS — x", "a15.1 PASS — x",
                                  "A15.1 PASS - x", "A15.1 DONE — x", "determinism PASS — x", " A15.1 PASS — x"])
def test_the_determinism_summary_rejects_other_lines(line):
    assert rg.DETERMINISM_SUMMARY.match(line) is None


def _determinism_stdout(code, status="PASS"):
    return f"verdict: PASS\nverdict: PASS\n  {status}  M a\n  {status}  E b\n\n{code} {status} — builds agree\n"


def test_an_a_code_summary_is_read_with_unchanged_semantics():
    layers, verdicts, problems = rg.determinism_run(0, _determinism_stdout("A15.1"), "", "A15.1")
    assert problems == [] and verdicts == ["PASS", "PASS"] and len(layers) == 2
    assert rg.determinism_run(0, _determinism_stdout("A15.1"), "", "G20")[2] == ["summary line missing or malformed"]
    assert "exit status 0 does not match FAIL" in rg.determinism_run(0, _determinism_stdout("A15.1", "FAIL"), "",
                                                                     "A15.1")[2]
    assert rg.determinism_run(0, _determinism_stdout("A15.1"), "warning\n", "A15.1")[2] == ["stderr is not empty"]


def _stop(title, counts):
    return f"STOP - {title}:\n  governance counts {counts}\n"


@pytest.mark.parametrize("step,title", [("STEP 2.6", "checks before the Holdout write"),
                                        ("STEP 2.4", "checks before the Holdout write"),
                                        ("STEP 2.7", "preconditions")])
def test_both_builds_stopped_only_by_moved_counts_is_a_governance_snapshot(step, title):
    assert rg.governance_only_stop(step, 1, _stop(title, MOVED) * 2, MOVED)


@pytest.mark.parametrize("returncode,stderr,current", [
    (1, _stop("preconditions", CURRENT) * 2, CURRENT),
    (0, _stop("preconditions", MOVED) * 2, MOVED),
    (1, _stop("preconditions", MOVED), MOVED),
    (1, _stop("preconditions", MOVED) * 3, MOVED),
    (1, _stop("preconditions", (61, 12, 8)) * 2, MOVED),
    (1, "STOP - preconditions:\n  governance counts (60, 12, 8)\n  evidence 13 is not PASS\n" * 2, MOVED),
    (1, _stop("raw integrity before the build", MOVED) * 2, MOVED),
    (1, _stop("preconditions", MOVED) * 2 + "Traceback (most recent call last):\n", MOVED),
])
def test_any_other_stop_stays_an_implementation_failure(returncode, stderr, current):
    assert not rg.governance_only_stop("STEP 2.7", returncode, stderr, current)


def _a0(detail):
    return [("FAIL", "A0", "preconditions: raw integrity, pins, membership, governance consistent", detail)]


def test_a0_failing_only_on_moved_counts_is_governance_drift():
    out = rg.classify(AF.BASELINE, "STEP 2.7", _a0(str([f"governance counts {MOVED}"])), MOVED, CURRENT,
                      AF.ALLOWED_STATUS, [], 9)
    assert [(f["item"], f["reason"]) for f in out[rg.CLASSES[1]]] == [("STEP 2.7 A0", "GOVERNANCE_SNAPSHOT")]
    assert not out[rg.CLASSES[0]]


@pytest.mark.parametrize("detail,current", [
    (str([f"governance counts {CURRENT}"]), CURRENT),
    (str([f"governance counts {MOVED}", "staging evidence is not PASS"]), MOVED),
    (str(["docs/evidence/13-pos-card-aggregation/evidence.json"]), MOVED),
    (str(["governance counts (61, 12, 8)"]), MOVED),
    (f"governance counts {MOVED}", MOVED),
])
def test_a0_with_any_other_detail_is_an_implementation_regression(detail, current):
    out = rg.classify(AF.BASELINE, "STEP 2.7", _a0(detail), current, CURRENT, AF.ALLOWED_STATUS, [], 9)
    assert [f["item"] for f in out[rg.CLASSES[0]]] == ["STEP 2.7 A0"] and not out[rg.CLASSES[1]]


def test_the_step_rows_and_the_validator_order():
    assert rg.GOVERNANCE_GATES["STEP 2.7"][:2] == ("A15.4", CURRENT) and rg.SCOPE_GATES["STEP 2.7"] == "A15.3"
    assert rg.PRECONDITION_GATES == {"STEP 2.7": "A0"}
    assert list(AF.BASELINE.validators) == ["STEP 2.7", "STEP 2.6", "STEP 2.5 INST", "STEP 2.5 PREV", "STEP 2.4",
                                            "STEP 2.3", "STEP 2.2", "STEP 2.1", "STEP 1.8"]
    assert AF.DETERMINISM_GATES == {"STEP 2.7": ("scripts/assemble_features.py", "A15.1"),
                                    "STEP 2.6": ("scripts/aggregate_pos_card.py", "G20"),
                                    "STEP 2.5 INST": ("scripts/aggregate_installments.py", "G20"),
                                    "STEP 2.5 PREV": ("scripts/aggregate_previous.py", "G20"),
                                    "STEP 2.4": ("scripts/aggregate_bureau.py", "G20")}


def test_the_step_scope_gate_accepts_only_changes_of_this_step():
    changes = ["unexpected change: ?? scripts/audit_features.py", "unexpected change:  M src/pipeline/regression.py"]
    gate = [("FAIL", "A15.3", "writes only in the allowed paths", str(changes))]
    out = rg.classify(AF.BASELINE, "STEP 2.7", gate, CURRENT, CURRENT, AF.ALLOWED_STATUS, [], 9)
    assert [f["item"] for f in out[rg.CLASSES[2]]] == ["STEP 2.7 A15.3"] and not out[rg.CLASSES[0]]
    stray = [("FAIL", "A15.3", "writes only in the allowed paths", str(["unexpected change: ?? notes.txt"]))]
    out = rg.classify(AF.BASELINE, "STEP 2.7", stray, CURRENT, CURRENT, AF.ALLOWED_STATUS, [], 9)
    assert [f["reason"] for f in out[rg.CLASSES[0]]] == ["CAUSE_NOT_PROVEN"]


def test_the_tally_is_read_from_the_printed_tables():
    text = ("\nimplementation regression: 0\n\ngovernance baseline drift: 6\n  x\n\nlater-STEP scope baseline: 8\n"
            "\npreviously accepted baseline: 5\n\nhistorical checkpoint boundary: 0\n")
    assert AF.tally(text) == (0, 6, 8, 5, 0)
    assert AF.tally("governance baseline drift: 6\n") == (-1, 6, -1, -1, -1)


def _entry(name, kind, dtype, semantics, transform="identity"):
    return {"name": name, "kind": kind, "dtype": dtype, "missing_semantics": semantics, "transform_ref": transform}


ENTRIES = [_entry(ID, "key", "int64", "NOT_APPLICABLE"), _entry(LABEL, "label", "int64", "NOT_APPLICABLE"),
           _entry("N_COUNT", "predictor", "int64", "NOT_APPLICABLE", "aggregate.count"),
           _entry("N_PRESENT", "predictor", "int64", "NOT_APPLICABLE", "aggregate.presence"),
           _entry("X", "predictor", "double", "UNRESOLVED")]


def _table(ids=(1, 2, 3, 4), **override):
    ids = np.asarray(ids, dtype=np.int64)
    columns = {ID: ids, LABEL: ids % 2, "N_COUNT": ids % 3, "N_PRESENT": np.asarray(ids % 3 > 0, dtype=np.int64),
               "X": np.where(ids % 2 == 0, NAN, ids * 1.5)}
    columns.update(override)
    return pa.table(columns)


def test_a_clean_table_passes_every_quality_gate():
    table = _table()
    assert AF.key_problems(table, [4, 3, 2, 1]) == []
    assert AF.target_problems(table, ENTRIES) == AF.schema_problems(table, ENTRIES) == []
    assert AF.structural_problems(table, ENTRIES) == []


def test_broken_tables_fail_their_quality_gates():
    assert AF.key_problems(_table((1, 1, 2, 3)), [1, 2, 3, 4]) == ["duplicate key",
                                                                     "keys differ from the Development membership"]
    assert AF.target_problems(_table(**{LABEL: np.asarray([0, 1, 2, 0])}), ENTRIES) == ["label outside {0, 1}"]
    assert AF.target_problems(_table(), [*ENTRIES, _entry("Y", "label", "int64", "NOT_APPLICABLE")])
    missing = _table(N_COUNT=pa.array([1, None, 0, 1], pa.int64()))
    assert AF.structural_problems(missing, ENTRIES) == ["N_COUNT: missing value under NOT_APPLICABLE"]
    assert AF.structural_problems(_table(N_COUNT=np.asarray([1, -1, 0, 1])), ENTRIES) == ["N_COUNT: negative count"]
    flag = AF.structural_problems(_table(N_PRESENT=np.asarray([1, 2, 0, 1])), ENTRIES)
    assert flag == ["N_PRESENT: presence flag outside {0, 1}"]
    swapped = _table().select([ID, LABEL, "N_PRESENT", "N_COUNT", "X"])
    assert AF.schema_problems(swapped, ENTRIES)[0] == "column order differs from the contract"
    assert AF.schema_problems(_table(X=np.asarray([1, 2, 3, 4])), ENTRIES) == ["X: dtype differs from the contract"]


def _p6_table():
    ids = np.arange(1, 7, dtype=np.int64)
    return pa.table({
        ID: ids, LABEL: ids % 2,
        "DAYS_EMPLOYED": np.asarray([365243, -10, 365243, -20, -30, -40], dtype=np.int64),
        "ORGANIZATION_TYPE": ["XNA", "Bank", "XNA", "Bank", "Bank", "Bank"],
        "NAME_INCOME_TYPE": ["Pensioner", "Working", "Pensioner", "Working", "Pensioner", "Working"],
        "FLAG_OWN_CAR": ["N", "Y", "N", "Y", "N", "Y"],
        "OWN_CAR_AGE": [NAN, 3.0, NAN, 5.0, NAN, NAN],
        "PREV_DAYS_DECISION_MAX": [-5.0, 0.0, NAN, -1.0, -2.0, -3.0],
        "C": np.full(6, 7.0),
        "M": np.full(6, NAN),
        "A": [1.0, NAN, 3.0, 4.0, 5.0, 5.0],
        "B": [1.0, NAN, 3.0, 4.0, 5.0, 5.0],
    })


def test_observations_report_flags_and_lists_without_changing_the_table():
    table = _p6_table()
    entries = [_entry(n, "predictor", "double", "UNRESOLVED") for n in table.column_names[2:]]
    obs = AF.observations(table, [ENTRIES[0], ENTRIES[1], *entries])
    assert table.to_pandas().equals(_p6_table().to_pandas())
    assert sorted(obs["columns"]) == sorted(table.column_names[2:])
    assert obs["columns"]["C"]["constant"] and obs["columns"]["M"]["all_missing"]
    assert obs["columns"]["M"]["missing_band"] == "all" and obs["columns"]["C"]["missing_band"] == "none"
    assert obs["identical_column_groups"] == [["A", "B"]] and obs["columns"]["A"]["identical_to"] == ["B"]
    assert obs["columns"]["DAYS_EMPLOYED"]["value_365243"] and obs["columns"]["DAYS_EMPLOYED"]["positive_days_values"]
    assert not obs["rows_identical_on_every_feature"]
    p6 = obs["step_2_3_p6"]
    assert p6["days_employed_365243_rows_with_organization_xna"] == "all"
    assert p6["income_types_of_days_employed_365243_rows"] == ["Pensioner"]
    assert p6["flag_own_car_y_rows_with_own_car_age_present"] == "some"
    assert p6["previous_days_decision_maximum_equal_to_0_present"] is True
    assert AF.exposure_problems({"data_quality": {"observations": obs}}) == []


def test_rows_identical_on_every_feature_are_reported_not_dropped():
    table = _p6_table()
    rows = table.take([0, 1, 2, 3, 4, 4]).set_column(0, ID, pa.array(np.arange(1, 7, dtype=np.int64)))
    entries = [_entry(n, "predictor", "double", "UNRESOLVED") for n in table.column_names[2:]]
    obs = AF.observations(rows, [ENTRIES[0], ENTRIES[1], *entries])
    assert obs["rows_identical_on_every_feature"] and rows.num_rows == 6


@pytest.mark.parametrize("part,found", [
    ({"data_quality": {"observations": {"columns": {"X": {"missing_band": "1–10%"}}}}}, []),
    ({"data_quality": {"observations": {"columns": {"X": {"missing": 1234}}}}},
     ["number at observations.columns.X.missing"]),
    ({"data_quality": {"observations": {"columns": {"X": {"share": 0.0123}}}}},
     ["number at observations.columns.X.share"]),
    ({"data_quality": {"observations": {}}, "extra": {"missing_count": "1"}}, ["evidence holds missing_count"]),
    ({"data_quality": {"observations": {}}, "extra": {"target_rate": "x"}}, ["evidence holds target_rate"]),
])
def test_exposure_allows_flags_and_bands_only(part, found):
    assert AF.exposure_problems(part) == found


def test_the_missing_band_never_returns_a_count():
    assert [AF.band(k, 1000) for k in (0, 5, 10, 50, 500, 999, 1000)] == [
        "none", "up to 1%", "up to 1%", "1–10%", "10–50%", "50–100%", "all"]


def test_the_draft_statuses_and_audit_records_are_intact(doc):
    expected = AF.expected_assessments()
    assert len(expected) == 80 and AF.status_problems(doc, expected) == []
    assert len(AF.audit_features(doc)) == 19 and AF.audit_problems(doc) == []


def _first(doc, status):
    return next(e for e in doc["entries"] if isinstance(AF._direct(e), list)
                and any(a["status"] == status for a in AF._direct(e)))


def test_a_merged_or_changed_status_fails_g9(doc):
    expected = AF.expected_assessments()
    merged = copy.deepcopy(doc)
    _first(merged, "NOT_ASSESSABLE")["leakage"]["direct"][0]["status"] = "NOT_ASSESSABLE/SIGNAL_NOT_EXCLUDED"
    assert any("is not a STEP 1.7 status" in p for p in AF.status_problems(merged, expected))
    changed = copy.deepcopy(doc)
    entry = _first(changed, "SIGNAL_NOT_EXCLUDED")
    next(a for a in entry["leakage"]["direct"] if a["status"] == "SIGNAL_NOT_EXCLUDED")["status"] = "NOT_ASSESSABLE"
    assert any("differs from STEP 1.7" in p for p in AF.status_problems(changed, expected))


def test_a_signal_not_excluded_feature_without_an_audit_record_fails_g10(doc):
    broken = copy.deepcopy(doc)
    name = _first(broken, "SIGNAL_NOT_EXCLUDED")["name"]
    for h in broken["header"]["evidence"]:
        h["audit_record_features"] = [f for f in h["audit_record_features"] if f != name]
    assert f"{name}: SIGNAL_NOT_EXCLUDED source without an audit record" in AF.audit_problems(broken)


def test_every_tracked_carry_forward_has_a_status():
    records = AF.carry_forward_records(ev.read_json(PROJECT_ROOT / rg.HANDOFF_EVIDENCE_REL))
    assert AF.carry_forward_problems(records) == []
    assert [r["item"] for r in records] == [*AF.TRACKED_CF, "CS-09"]
    assert len(next(r for r in records if r["item"] == "CF-QUESTIONS")["source_records"]) == 34
    threshold = next(r for r in records if r["item"] == "CF-THRESHOLD")
    assert threshold["status"].startswith("OPEN") and "CP4/CP5" in threshold["destination"]
    assert AF.carry_forward_problems(records[1:]) == ["CF-NA: no status"]
    blank = copy.deepcopy(records)
    blank[-1]["status"] = ""
    assert AF.carry_forward_problems(blank) == ["CS-09: no status"]


@pytest.fixture(scope="module")
def register(doc):
    groups = [{"group": gid, "features": names} for gid, _, names in AF.group_register(doc)]
    return groups, [e["name"] for e in doc["entries"] if e["kind"] == "predictor"]


def test_every_predictor_is_in_exactly_one_group(register):
    groups, predictors = register
    assert len(predictors) == 506 and AF.eligibility_problems(groups, predictors, {}) == []
    assert [g["group"] for g in groups[:8]] == [f"E0{i}" for i in range(1, 9)]
    assert all(g["features"] for g in groups) and AF.eligibility_status({}) == "AWAITING_CP2"


def test_a_predictor_in_no_group_or_two_groups_fails_g12(register):
    groups, predictors = register
    dropped = [{**g, "features": g["features"][1:]} if g["group"] == "E01" else g for g in groups]
    twice = [{**g, "features": [*g["features"], predictors[0]]} if g["group"] == "E02" else g for g in groups]
    for broken in (dropped, twice):
        assert AF.eligibility_problems(broken, predictors, {}) == ["predictors are not each in exactly one group"]


def test_decisions_need_a_known_group_one_of_four_states_and_a_reference(register):
    groups, predictors = register
    ids = [g["group"] for g in groups]
    every = {gid: ("ELIGIBLE", "DEC-000") for gid in ids}
    assert AF.eligibility_problems(groups, predictors, every) == [] and AF.eligibility_status(every) == "RECORDED"
    assert AF.eligibility_problems(groups, predictors, {**every, "E01": ("EXCLUDED", "DEC-000")}) == [
        "E01: invalid state or missing reference"]
    assert AF.eligibility_problems(groups, predictors, {**every, "E01": ("INELIGIBLE", "")}) == [
        "E01: invalid state or missing reference"]
    assert AF.eligibility_problems(groups, predictors, {"E01": ("OWNER_DEFERRED", "DEC-000")}) == [
        "some groups have no decision"]
    assert "decisions name unknown groups" in AF.eligibility_problems(groups, predictors,
                                                                      {**every, "E99": ("ELIGIBLE", "DEC-000")})


OVERDUE_SOURCES = {"bureau.csv:AMT_CREDIT_MAX_OVERDUE", "bureau.csv:CREDIT_DAY_OVERDUE",
                   "bureau.csv:CNT_CREDIT_PROLONG"}


def test_the_bureau_residual_is_split_into_overdue_and_other_parts(doc):
    groups = {gid: names for gid, _, names in AF.group_register(doc)}
    entries = {e["name"]: e for e in doc["entries"]}
    assert list(groups) == [*(f"E0{i}" for i in range(1, 9)), "R01", "R02", "R03", "R04a", "R04b",
                            *(f"R{i:02d}" for i in range(5, 11))]
    assert len(groups["R04a"]) == 12 and len(groups["R04b"]) == 30
    assert all(OVERDUE_SOURCES & set(entries[n]["source_columns"]) for n in groups["R04a"])
    assert not any(OVERDUE_SOURCES & set(entries[n]["source_columns"]) for n in groups["R04b"])


def _records(doc):
    observed = {"columns": {e["name"]: {} for e in doc["entries"]}}
    return {gid: AF.group_record(gid, title, names, doc, observed, [])
            for gid, title, names in AF.group_register(doc)}


def test_r04a_and_r04b_record_their_refinement_of_r04_at_cp2(doc):
    records = _records(doc)
    for part, rule in (("R04a", "a source column in"), ("R04b", "every other predictor of R04")):
        lineage = records[part]["refinement"]
        assert lineage["refined_from"] == "R04" and lineage["reference"] == "CP2-2026-10-05"
        assert lineage["rule"].startswith(rule)
    assert all(r["refinement"] is None for gid, r in records.items() if gid not in ("R04a", "R04b"))


def test_the_audit_basis_never_reads_a_missing_assessment_as_a_direct_one(doc):
    records = _records(doc)
    assert records["E07"]["audit_basis"] == ("no direct STEP 1.7 assessment or audit record; structural provenance "
                                             "only: CS-07.C1.AVAILABILITY SIGNAL_NOT_EXCLUDED")
    assert records["R04a"]["audit_basis"] == "no direct STEP 1.7 assessment or audit record"
    assert records["E01"]["audit_basis"] == "4 STEP 1.7 audit records"
    assert records["R01"]["audit_basis"] == "direct STEP 1.7 assessments; no audit record"


def test_the_owner_decisions_cover_every_group_with_the_approved_tally(register):
    groups, predictors = register
    decisions = AF.ELIGIBILITY_DECISIONS
    assert set(decisions) == {g["group"] for g in groups}
    assert AF.eligibility_problems(groups, predictors, decisions) == []
    assert AF.eligibility_tally(groups, decisions) == AF.EXPECTED_ELIGIBILITY == {
        "ELIGIBLE": 460, "ELIGIBLE_WITH_AUDIT": 43, "INELIGIBLE": 3, "OWNER_DEFERRED": 0}
    assert all(reference == f"CP2-2026-10-05/{gid}" for gid, (_, reference) in decisions.items())
    assert [gid for gid, (state, _) in decisions.items() if state == "INELIGIBLE"] == ["E05"]
    changed = {**decisions, "R04a": ("ELIGIBLE", "CP2-2026-10-05/R04a")}
    assert AF.eligibility_tally(groups, changed) != AF.EXPECTED_ELIGIBILITY
    assert AF.eligibility_status(decisions) == "RECORDED"


def test_the_named_groups_hold_the_reviewed_sources(doc):
    groups = {gid: names for gid, _, names in AF.group_register(doc)}
    entries = {e["name"]: e for e in doc["entries"]}
    assert groups["E01"] == ["OBS_30_CNT_SOCIAL_CIRCLE", "DEF_30_CNT_SOCIAL_CIRCLE", "OBS_60_CNT_SOCIAL_CIRCLE",
                             "DEF_60_CNT_SOCIAL_CIRCLE"]
    assert groups["E02"] == ["EXT_SOURCE_1", "EXT_SOURCE_2", "EXT_SOURCE_3"]
    assert all("previous_application.csv:DAYS_DECISION" in entries[n]["source_columns"] for n in groups["E08"])
    assert set(AF.feature_blocks(doc)[n] for n in groups["E07"]) == {"bureau_balance"}


@pytest.mark.parametrize("source,found", [
    ("def group_record(doc):\n    return LABEL\n", "names the label"),
    ("def eligibility_problems(g):\n    return roc_auc_score(g, g)\n", "call roc_auc_score"),
    ("from sklearn.metrics import roc_curve\n", "import sklearn"),
    ("def f(t):\n    return t.fillna(0)\n", "call fillna"),
    ("def f(a):\n    return splits.assemble_sealed(a)\n", "reference assemble_sealed"),
])
def test_the_scan_catches_labels_metrics_fits_and_boundary_calls(source, found):
    assert any(found in p for p in AF.scan_problems("x.py", source))


def test_new_code_holds_no_sealed_literal_gated_name_metric_or_fit():
    for rel in ("scripts/audit_features.py", "tests/test_audit_features.py", "src/pipeline/regression.py"):
        assert splits.scan_source(rel, (PROJECT_ROOT / rel).read_text(encoding="utf-8")) == []
    assert AF.scope_scan() == []


def _part(root, verdict="PASS"):
    part = {"verdict": verdict, "eligibility": {"status": "AWAITING_CP2"},
            "inputs": {"draft_contract": {"path": "artifacts/x.json", "sha256": "0" * 64}},
            "governance": {"dec": 59, "dec_049_plus": 11, "chua_chot": 8}}
    ev.write_json(root / AF.PART_REL, part)
    ev.write_json(root / AF.PACKAGE_REL, AF.package_index(root))
    return part


def test_the_package_index_lists_the_part_and_stays_partial(tmp_path):
    _part(tmp_path)
    index = ev.read_json(tmp_path / AF.PACKAGE_REL)
    assert index["state"] == "PARTIAL" and index["pending"] == ["threshold", "feature_contract"]
    assert index["parts"][0]["sha256"] == ev.sha256_bytes((tmp_path / AF.PART_REL).read_bytes())
    assert not index["frozen_contract"]["created"] and AF.package_problems(tmp_path) == []


def test_a_changed_part_or_a_frozen_contract_breaks_the_partial_package(tmp_path):
    part = _part(tmp_path)
    ev.write_json(tmp_path / AF.PART_REL, {**part, "verdict": "STOP"})
    assert AF.package_problems(tmp_path) == ["quality-leakage: SHA-256 differs from the package index"]
    _part(tmp_path)
    (tmp_path / AF.FROZEN_CONTRACT_REL).write_text("{}")
    assert AF.package_problems(tmp_path) == ["a PARTIAL package must have no frozen contract"]
    (tmp_path / AF.FROZEN_CONTRACT_REL).unlink()
    index = ev.read_json(tmp_path / AF.PACKAGE_REL)
    ev.write_json(tmp_path / AF.PACKAGE_REL, {**index, "state": "FINAL"})
    assert AF.package_problems(tmp_path) == ["a PARTIAL package must have no frozen contract"]


def test_the_report_is_unchanged_by_a_json_round_trip_of_its_evidence(doc):
    table = _p6_table()
    entries = [ENTRIES[0], ENTRIES[1],
               *(_entry(n, "predictor", "double", "UNRESOLVED") for n in table.column_names[2:])]
    groups = [AF.group_record(gid, title, names, doc, {"columns": {n: {} for n in names}}, [])
              for gid, title, names in AF.group_register(doc)[:3]]
    expected = AF.expected_assessments()
    built = {
        "verdict": "PASS",
        "notes": dict(AF.NOTES),
        "inputs": {k: {"path": k, "sha256": "0" * 64, "provenance": ev.REUSED, "source": "e14"}
                   for k in ("feature_table", "draft_contract")} | {"development_rows": {"value": 246008}},
        "data_quality": {"gates": {"target": "PASS", "key": "PASS"}, "observations": AF.observations(table, entries)},
        "leakage": {"assessments": [expected[k] for k in sorted(expected)], "status_problems": [],
                    "audit_record_features": AF.audit_features(doc), "audit_problems": [],
                    "signal_not_excluded_features": ["B", "A"]},
        "carry_forward": AF.carry_forward_records(ev.read_json(PROJECT_ROOT / rg.HANDOFF_EVIDENCE_REL)),
        "eligibility": {"states": list(AF.STATES), "status": "RECORDED", "groups": groups, "problems": [],
                        "tally": dict(reversed(list(AF.EXPECTED_ELIGIBILITY.items())))},
        "scope_scan": [], "access_scan": {"violations": []},
        "governance": {"dec": 59, "dec_049_plus": 11, "chua_chot": 8},
        "provenance": {"python": "3", "pandas": "2", "pyarrow": "1", "numpy": "1"},
    }
    assert list(built["notes"]) != sorted(built["notes"])
    assert AF.render(built) == AF.render(json.loads(ev.canonical_json(built)))


FOUR_CLASSES = ("implementation regression", "governance baseline drift", "later-STEP scope baseline",
                "previously accepted baseline")
GOV = rg.GOVERNANCE_FILES
PLAN = "plans/260925-roadmap-phase-0-10/plan.md"
LISTING = ["docs/00-pham-vi-du-an.md", "docs/quyet-dinh-da-chot.md", PLAN, *(f"scripts/s{i:02d}.py" for i in range(12))]
ACCEPTED = ["docs/quyet-dinh-da-chot.md", PLAN, *(f"scripts/s{i:02d}.py" for i in range(11))]
EVOLVED = (60, 12, 7)


def _state(**changes):
    files = {p: "0" * 64 for p in [*LISTING, *rg.HANDOFF_FILES.values(), *rg.HANDOFF_OUTPUTS]}
    files.update({p.replace("__", "/"): v for p, v in changes.items()})
    return {"files": files, "raw_problems": [], "listing": ["evidence.json"], "manifest_sha256": rg.MANIFEST_SHA256}


def _changed(*paths, base=None):
    state = copy.deepcopy(base or _state())
    for path in paths:
        state["files"][path] = "1" * 64
    return state


def _checkpoint_gates():
    return [["PASS", "L1.1", "raw integrity", None],
            ["FAIL", "L1.3", "pinned inputs", str([PLAN, "docs/quyet-dinh-da-chot.md"])],
            ["FAIL", "L1.4", "immutable paths", str([p for p in LISTING if p in ACCEPTED][:rg.PRINTED_PATHS])],
            ["FAIL", "L1.5", "frozen module", None],
            ["PASS", "L1.6", "boundary listing", None],
            ["FAIL", "L3.20", "readiness", "stored=READY WITH CARRY-FORWARD recomputed=BLOCKED"],
            ["FAIL", "L3.21", "governance counts 48 / 0 / 8", "{'dec': 59, 'dec_049_plus': 11, 'chua_chot': 8}"],
            ["PASS", "L3.23", "recomputation", None],
            ["PASS", "L4.9", "images", None],
            ["FAIL", "L4.19", "artifact provenance", None]]


def _record(gates=None, regressions=0, state=None):
    return rg.checkpoint_record(gates or _checkpoint_gates(), regressions, CURRENT, state or _state(),
                                {"base_commit": "6682940649df1ceaccb884ccaa09d5c517560e57"}, "a" * 40)


def _evolved_gates(anchor_removed=True):
    gates = copy.deepcopy(_checkpoint_gates())
    by = {g[1]: g for g in gates}
    by["L1.3"][3] = str([PLAN, "docs/00-pham-vi-du-an.md", "docs/quyet-dinh-da-chot.md"])
    by["L1.4"][3] = str([p for p in LISTING if p in ACCEPTED or p in GOV][:rg.PRINTED_PATHS])
    by["L3.21"][3] = "{'dec': 60, 'dec_049_plus': 12, 'chua_chot': 7}"
    if anchor_removed:
        for code in ("L3.20", "L3.21", "L4.9", "L4.19"):
            by[code][0], by[code][3] = "FAIL", rg.STOPPED_EFFECT
        by["L3.23"][0], by["L3.23"][3] = "FAIL", rg.ANCHOR_EFFECT
    return gates


def _cause(record, state, gates, current=EVOLVED, expected=EVOLVED):
    return rg.checkpoint_cause(record, state, gates, current, expected, LISTING, ACCEPTED)


def _classified(codes):
    out = {k: [] for k in rg.CLASSES}
    for code in codes:
        out[rg.CLASSES[0]].append(rg.finding(f"STEP 1.8 {code}", "unproven", "detail changed"))
    out[rg.CLASSES[3]].append(rg.finding("STEP 1.8 L1.5", "accepted", "unchanged"))
    return out


def test_t4_01_governance_delta_with_the_dcl1_anchor_effect_is_a_historical_checkpoint_boundary():
    problems, delta, changed = _cause(_record(), _changed(*GOV), _evolved_gates())
    assert problems == [] and changed == set(GOV)
    assert delta == {"L1.3", "L1.4", "L3.20", "L3.21", "L3.23", "L4.9", "L4.19"}
    out = rg.apply_checkpoint(_classified(sorted(delta)), "STEP 1.8", delta)
    assert sorted(f["item"] for f in out[rg.CLASSES[4]]) == sorted(f"STEP 1.8 {c}" for c in delta)
    assert {f["reason"] for f in out[rg.CLASSES[4]]} == {"GOVERNANCE_AFTER_CHECKPOINT"}
    assert not out[rg.CLASSES[0]] and [f["item"] for f in out[rg.CLASSES[3]]] == ["STEP 1.8 L1.5"]


def test_t4_01_l14_accepts_an_accepted_path_pushed_out_of_the_printed_list_only_by_the_governance_path():
    gates = _evolved_gates()
    pushed = _literal_list(_checkpoint_gates()[2][3])[-1]
    assert pushed not in _literal_list(next(g for g in gates if g[1] == "L1.4")[3])
    assert _cause(_record(), _changed(*GOV), gates)[0] == []
    other = copy.deepcopy(gates)
    wrong = [p for p in LISTING if (p in ACCEPTED or p in GOV) and p != PLAN][:rg.PRINTED_PATHS]
    next(g for g in other if g[1] == "L1.4")[3] = str(wrong)
    assert any("L1.4" in p for p in _cause(_record(), _changed(*GOV), other)[0])


def _literal_list(text):
    return json.loads(text.replace("'", '"'))


def test_t4_02_another_dependency_file_changed_is_not_a_boundary():
    problems, _, _ = _cause(_record(), _changed(*GOV, "scripts/s03.py"), _evolved_gates())
    assert any("beyond the governance documents" in p for p in problems)


@pytest.mark.parametrize("mutate", [
    lambda s: s.update(manifest_sha256="f" * 64),
    lambda s: s["files"].update({rg.HANDOFF_FILES["script"]: "2" * 64}),
    lambda s: s["files"].update({rg.FROZEN_MODULE: "2" * 64}),
    lambda s: s["files"].update({"docs/evidence/07-phase-1-handoff/evidence.json": "2" * 64}),
    lambda s: s.update(raw_problems=["bureau.csv: SHA-256 differs"]),
    lambda s: s.update(listing=["evidence.json", "figure.png"]),
])
def test_t4_03_a_non_governance_historical_pin_mismatch_is_not_a_boundary(mutate):
    state = _changed(*GOV)
    mutate(state)
    problems, _, _ = _cause(_record(), state, _evolved_gates())
    assert problems


@pytest.mark.parametrize("code,detail", [
    ("L3.23", "AnchorError: DCL-2 anchor"),
    ("L3.23", "AnchorError: DCL-1 anchor in docs/00-pham-vi-du-an.md found 2 times"),
    ("L3.20", "recomputation stopped: KeyError: 'records'"),
    ("L4.9", "['figure.png']"),
])
def test_t4_04_an_unexpected_exception_or_anchor_is_not_a_boundary(code, detail):
    gates = _evolved_gates()
    next(g for g in gates if g[1] == code)[3] = detail
    problems, _, _ = _cause(_record(), _changed(*GOV), gates)
    assert any(code in p for p in problems)


@pytest.mark.parametrize("record", [None, {}, {k: v for k, v in _record().items() if k != "state"}])
def test_t4_05_without_a_complete_checkpoint_there_is_no_boundary(record):
    problems, delta, _ = _cause(record, _changed(*GOV), _evolved_gates())
    assert problems == ["no complete STEP 1.8 checkpoint"] and delta == set()


def test_t4_06_a_checkpoint_holding_implementation_regressions_is_not_valid():
    problems, _, _ = _cause(_record(regressions=1), _changed(*GOV), _evolved_gates())
    assert "the checkpoint holds implementation regressions" in problems


def test_t4_07_files_outside_the_step18_dependency_set_never_take_part():
    manifest = ev.read_json(PROJECT_ROOT / rg.MANIFEST_REL)
    paths = rg.dependency_paths(manifest)
    assert set(paths) == {f["path"] for f in manifest["files"]} | set(rg.HANDOFF_FILES.values()) | set(
        rg.HANDOFF_OUTPUTS)
    outside = ["src/pipeline/leakage_baseline.py", "scripts/audit_features.py", "tests/test_audit_features.py",
               "docs/evidence/15-quality-leakage-audit/threshold/evidence.json", "docs/15-leakage-threshold.md",
               "src/pipeline/regression.py"]
    assert not set(outside) & set(paths)
    assert set(GOV) <= set(paths)


def test_t4_08_governance_delta_with_the_anchor_kept_moves_only_the_changed_details():
    problems, delta, _ = _cause(_record(), _changed(*GOV), _evolved_gates(anchor_removed=False))
    assert problems == [] and delta == {"L1.3", "L1.4"}
    out = rg.apply_checkpoint(_classified(["L1.3", "L1.4"]), "STEP 1.8", delta)
    assert [f["item"] for f in out[rg.CLASSES[4]]] == ["STEP 1.8 L1.3", "STEP 1.8 L1.4"]
    assert [f["item"] for f in out[rg.CLASSES[3]]] == ["STEP 1.8 L1.5"]


def test_t4_no_change_since_the_checkpoint_classifies_nothing_new():
    assert _cause(_record(), _state(), _checkpoint_gates(), CURRENT, CURRENT) == ([], set(), set())


def test_t4_governance_files_changed_without_reconciled_counts_is_not_a_boundary():
    problems, _, _ = _cause(_record(), _changed(*GOV), _evolved_gates(), current=CURRENT, expected=CURRENT)
    assert any("not a reconciled change" in p for p in problems)


def test_t4_manifest_problems_of_the_governance_files_alone_are_left_out_of_the_accepted_causes(monkeypatch):
    found = ["docs/quyet-dinh-da-chot.md: SHA-256 differs from the pinned value",
             "docs/00-pham-vi-du-an.md: classification unchanged does not match the base blob",
             "scripts/s01.py: SHA-256 differs from the pinned value"]
    monkeypatch.setattr(rg, "manifest_problems", lambda *a: list(found))
    manifest = {"files": [], "base_commit": "x", "handoff_provenance": []}
    earlier = rg.earlier_baseline(manifest, {}, None, {}, rg.MANIFEST_SHA256, rg.HANDOFF_EVIDENCE_SHA256, GOV)
    assert all(problems[:1] == ["scripts/s01.py: SHA-256 differs from the pinned value"]
               for _, problems in earlier.values())
    plain = rg.earlier_baseline(manifest, {}, None, {}, rg.MANIFEST_SHA256, rg.HANDOFF_EVIDENCE_SHA256)
    assert all(problems[:3] == found for _, problems in plain.values())


def test_t4_no_commit_sha_rule_in_the_classifier():
    import ast
    import inspect
    names = ("checkpoint_cause", "_expected_shape", "apply_checkpoint", "handoff_classes", "dependency_state",
             "dependency_paths")
    for name in names:
        tree = ast.parse(inspect.getsource(getattr(rg, name)))
        constants = {n.value for n in ast.walk(tree) if isinstance(n, ast.Constant) and isinstance(n.value, str)}
        assert not {c for c in constants if c in ("provenance_commit", "base_commit", "rev-parse", "diff", "git")}
        assert not [n for n in ast.walk(tree) if isinstance(n, ast.Attribute) and n.attr in ("run", "check_output")]
    record = _record()
    other = {**copy.deepcopy(record), "provenance_commit": "0" * 40, "base_commit": "f" * 40}
    assert _cause(record, _changed(*GOV), _evolved_gates()) == _cause(other, _changed(*GOV), _evolved_gates())


def test_tally_schema_appends_the_fifth_class_and_keeps_the_four_existing_ones():
    assert rg.CLASSES[:4] == FOUR_CLASSES and rg.CLASSES[4] == "historical checkpoint boundary"
    assert len(rg.CLASSES) == 5 and AF.EXPECTED_TALLIES[(59, 11, 8)] == (0, 6, 8, 5, 0)
    assert {k: rg.REASONS[k] for k in ("execution", "unproven", "unknown", "mismatch", "governance", "scope",
                                        "accepted", "rendering")} == {
        "execution": "EXECUTION_FAILURE", "unproven": "CAUSE_NOT_PROVEN", "unknown": "NO_ACCEPTED_CAUSE",
        "mismatch": "DETERMINISM_MISMATCH", "governance": "GOVERNANCE_SNAPSHOT", "scope": "LATER_STEP_OUTPUTS",
        "accepted": "KNOWN_CAUSE_UNCHANGED", "rendering": "GOVERNANCE_RENDERING_ONLY"}
    assert AF.tally("historical checkpoint boundary: 2\n") == (-1, -1, -1, -1, 2)


def _baseline_frame(n=400, seed=0):
    rng = np.random.default_rng(seed)
    import pandas as pd
    x = rng.normal(size=n)
    frame = pd.DataFrame({
        "NUM": x,
        "DAYS": np.where(rng.random(n) < 0.1, 365243.0, -rng.integers(1, 5000, n).astype(float)),
        "CAT": pd.Series(rng.choice(["a", "b", None], n), dtype="string"),
    })
    labels = (x + rng.normal(size=n) > 0.5).astype(np.int64)
    folds = np.arange(n) % 5
    return frame, labels, folds


def test_baseline_refuses_without_b4_or_with_another_configuration():
    from src.pipeline import leakage_baseline as lb
    frame, labels, folds = _baseline_frame()
    with pytest.raises(lb.BaselineRefused, match="not recorded"):
        lb.run_baseline(frame, labels, folds, ["NUM", "DAYS"], ["CAT"], None)
    other = copy.deepcopy(lb.B4)
    other["model"]["n_estimators"] = 200
    with pytest.raises(lb.BaselineRefused, match="differs"):
        lb.run_baseline(frame, labels, folds, ["NUM", "DAYS"], ["CAT"], other)


def test_baseline_fits_each_fold_train_only_and_is_deterministic():
    from src.pipeline import leakage_baseline as lb
    frame, labels, folds = _baseline_frame()
    frame.loc[folds == 2, "CAT"] = "only_in_fold_2"
    first = lb.run_baseline(frame, labels, folds, ["NUM", "DAYS"], ["CAT"], lb.B4)
    second = lb.run_baseline(frame, labels, folds, ["NUM", "DAYS"], ["CAT"], lb.B4)
    assert lb.sha256_le(first["oof"], "<f8") == lb.sha256_le(second["oof"], "<f8")
    assert first["metrics"] == second["metrics"] and not np.isnan(first["oof"]).any()
    by_fold = {f["fold"]: f for f in first["folds"]}
    assert "only_in_fold_2" not in by_fold[2]["categories"]["CAT"]
    assert all("only_in_fold_2" in by_fold[k]["categories"]["CAT"] for k in (0, 1, 3, 4))
    assert by_fold[0]["categories"]["CAT"][-1] == lb.MISSING_CATEGORY
    assert all(f["resolved"] == lb.expected_resolved() for f in first["folds"])
    aucs = np.array(first["metrics"]["fold_auc"])
    assert first["metrics"]["std"] == float(np.sqrt(((aucs - aucs.mean()) ** 2).sum() / 4))
    assert frame["DAYS"].eq(365243.0).sum() > 0


def test_baseline_encoder_turns_an_unseen_category_into_zeros_and_keeps_missing_as_a_column():
    from src.pipeline import leakage_baseline as lb
    import pandas as pd
    train = pd.DataFrame({"CAT": pd.Series(["a", None, "b"], dtype="string")})
    encoder = lb._encoder().fit(lb.string_matrix(train, ["CAT"]))
    held = pd.DataFrame({"CAT": pd.Series(["c", None], dtype="string")})
    assert encoder.transform(lb.string_matrix(held, ["CAT"])).tolist() == [[0.0, 0.0, 0.0], [0.0, 0.0, 1.0]]
    assert lb.encoded_columns(["CAT"], encoder.categories_) == [["CAT=a", "CAT"], ["CAT=b", "CAT"],
                                                                 [f"CAT={lb.MISSING_CATEGORY}", "CAT"]]


def test_resolved_configuration_mismatch_is_reported():
    from src.pipeline import leakage_baseline as lb
    params = dict(lb.expected_resolved())
    assert lb.resolved_problems(params, 100, type("M", (), {"class_weight": None})()) == []
    params["num_iterations"], params["early_stopping_round"] = "99", "10"
    found = lb.resolved_problems(params, 99, type("M", (), {"class_weight": "balanced"})())
    assert len(found) == 4


def test_oof_hash_follows_the_canonical_serialization():
    from src.pipeline import leakage_baseline as lb
    import hashlib
    values = np.array([0.25, 0.5, 0.125])
    assert lb.sha256_le(values, "<f8") == hashlib.sha256(values.astype("<f8").tobytes()).hexdigest()
    assert lb.sha256_le(values[::-1], "<f8") != lb.sha256_le(values, "<f8")
    assert lb.sha256_le(values.astype(np.float32), "<f8") != lb.sha256_le(values.astype(np.float32), "<f4")
    assert lb.sha256_le(np.array([3, 1]), "<i8") == hashlib.sha256(np.array([3, 1], "<i8").tobytes()).hexdigest()


@pytest.mark.parametrize("source,found", [
    ("from sklearn.model_selection import StratifiedKFold\n", "import"),
    ("def f(m, x, y):\n    m.fit(x, y, eval_set=[(x, y)])\n", "keyword eval_set"),
    ("def f(m):\n    return m.feature_importances_\n", "reference feature_importances_"),
    ("import optuna\n", "import optuna"),
    ("import lightgbm\nlightgbm.early_stopping(10)\n", "reference early_stopping"),
])
def test_the_baseline_scan_catches_tuning_early_stopping_folds_and_importance(source, found):
    assert any(found in p for p in AF.baseline_scan_problems("x.py", source))


def test_the_baseline_module_passes_its_scan_and_holds_no_sealed_literal():
    assert AF.baseline_scan() == []
    rel = "src/pipeline/leakage_baseline.py"
    assert splits.scan_source(rel, (PROJECT_ROOT / rel).read_text(encoding="utf-8")) == []


def test_source_level_eligibility_rejects_a_foreign_or_ineligible_encoded_column(doc):
    part = ev.read_json(PROJECT_ROOT / AF.PART_REL)
    sources = AF.eligible_sources(doc, part)
    dtypes = {e["name"]: e["dtype"] for e in doc["entries"]}
    strings = [n for n in sources if dtypes[n] == "string"]
    categories = {s: ["x"] for s in strings}
    from src.pipeline import leakage_baseline as lb
    e = {"features": {"sources": sources, "string": strings, "eligible": 460, "with_audit": 43,
                      "excluded_ineligible": AF.ineligible_sources(part),
                      "folds": [{"fold": 0, "categories": categories,
                                 "encoded": lb.encoded_columns(strings, [categories[s] for s in strings])}]}}
    assert len(sources) == 503 and AF.source_level_problems(e, doc, part) == []
    bad = copy.deepcopy(e)
    bad["features"]["folds"][0]["encoded"].append(["BUR_DAYS_CREDIT_UPDATE_MAX=1", "BUR_DAYS_CREDIT_UPDATE_MAX"])
    assert AF.source_level_problems(bad, doc, part)
    used = copy.deepcopy(e)
    used["features"]["sources"] = [*sources, "BUR_DAYS_CREDIT_UPDATE_MAX"]
    assert "source features differ from the eligible set" in AF.source_level_problems(used, doc, part)


def _threshold_evidence(mean=0.777282):
    return {"metrics": {"mean": mean}, "threshold": AF.threshold_record(mean)}


def test_the_cp4_trigger_is_recorded_with_its_reference_and_semantics():
    record = AF.threshold_record(0.777282)
    assert record["rule"] == "mean_5fold_development_roc_auc >= 0.90"
    assert (record["operator"], record["value"]) == (">=", 0.90)
    assert record["reference"] == "CP4-2026-10-09/leakage-warning-trigger"
    assert record["kind"] == "project-specific investigation trigger"
    text = " ".join(record["semantics"])
    for phrase in ("not that leakage is confirmed", "does not establish that leakage is absent", "Holdout",
                   "not a model-selection criterion", "not changed after model results",
                   "Owner-selected internal governance rule", "no statistical validity"):
        assert phrase in text
    assert [s["proposal"] for s in record["supersedes"]] == ["CV AUC above 0.82 read as leakage",
                                                              "Holdout AUC of at least 0.75 as a minimum PASS gate"]
    assert AF.threshold_problems(_threshold_evidence()) == []


@pytest.mark.parametrize("mean,activated", [(0.777282, False), (0.899999, False), (0.90, True), (0.95, True)])
def test_the_trigger_activates_at_or_above_090_and_only_asks_for_an_investigation(mean, activated):
    observed = AF.threshold_record(mean)["baseline_observation"]
    assert observed["activated"] is activated
    assert "does not establish that leakage is absent" in observed["note"]


@pytest.mark.parametrize("mutate,found", [
    (lambda r: r.update(value=0.82), "differs from the CP4 decision"),
    (lambda r: r.update(rule="mean_5fold_development_roc_auc >= 0.82"), "rule text"),
    (lambda r: r.update(operator=">"), "rule text"),
    (lambda r: r.update(reference=""), "reference"),
    (lambda r: r["semantics"].pop(), "semantics"),
    (lambda r: r["baseline_observation"].update(activated=True), "differs from the CP4 decision"),
])
def test_g24_rejects_a_changed_or_incomplete_threshold_record(mutate, found):
    e = _threshold_evidence()
    mutate(e["threshold"])
    assert any(found in p for p in AF.threshold_problems(e))


def test_g24_rejects_a_missing_threshold_record():
    assert AF.threshold_problems({"metrics": {"mean": 0.777282}, "threshold": "pending CP4"}) == [
        "no threshold decision recorded"]


def test_the_threshold_report_renders_the_trigger_and_survives_a_round_trip():
    e = json.loads(ev.canonical_json(_threshold_evidence()))
    record = e["threshold"]
    assert AF.THRESHOLD_DECISION["rule"] in json.dumps(record)
    assert AF.threshold_record(0.777282) == record


def test_expected_tallies_keep_the_historical_snapshot_and_add_the_reconciled_one():
    assert AF.EXPECTED_TALLIES == {(59, 11, 8): (0, 6, 8, 5, 0), (60, 12, 7): (0, 11, 8, 1, 36)}
    assert AF.EXPECTED_GOVERNANCE in AF.EXPECTED_TALLIES
    assert all(len(t) == len(rg.CLASSES) for t in AF.EXPECTED_TALLIES.values())
    assert not hasattr(AF, "EXPECTED_TALLY")


def test_g24_requires_the_reserved_dec_number():
    assert AF.threshold_record(0.777282)["dec"] == "DEC-060"
    e = _threshold_evidence()
    del e["threshold"]["dec"]
    assert "the reserved DEC number is missing" in AF.threshold_problems(e)


SCRIPT = "import os\nEXPECTED_GOVERNANCE = (59, 11, 8)\nVALUE = 1\n"


def test_the_masked_hash_ignores_only_the_governance_line():
    masked = AF.masked_sha256(SCRIPT)
    assert masked == AF.masked_sha256(SCRIPT.replace("(59, 11, 8)", "(60, 12, 7)"))
    assert masked != AF.masked_sha256(SCRIPT.replace("VALUE = 1", "VALUE = 2"))
    assert AF.masked_sha256(SCRIPT.replace("EXPECTED_GOVERNANCE", "OTHER")) is None
    assert AF.masked_sha256(SCRIPT + "EXPECTED_GOVERNANCE = (1, 2, 3)\n") is None
    text = (PROJECT_ROOT / "scripts/audit_features.py").read_text(encoding="utf-8")
    assert AF.masked_sha256(text) is not None


def _registry(*numbers, entry=""):
    return "\n".join(f"## DEC-{n:03d} — title\n\nbody\n" for n in numbers) + entry + "\n## Chưa chốt\n"


DEC_060 = ("## DEC-060 — threshold\n\n- decision `CP4-2026-10-09/leakage-warning-trigger` in "
           "`docs/evidence/15-quality-leakage-audit/threshold/evidence.json`, key `threshold`\n")


@pytest.mark.parametrize("text,reconciled,ok", [
    (_registry(58, 59), False, True),
    (_registry(58), False, False),
    (_registry(58, 59, 60), False, False),
    (_registry(58, 59, entry=DEC_060), True, True),
    (_registry(58, 59), True, False),
    (_registry(58, 59, entry=DEC_060 + DEC_060), True, False),
    (_registry(58, 59, entry=DEC_060.replace("`CP4-2026-10-09/leakage-warning-trigger`", "CP4")), True, False),
    (_registry(58, 59, entry=DEC_060 + "- rule mean_5fold_development_roc_auc >= 0.90\n"), True, False),
    (_registry(58, 59, entry=DEC_060 + "- giá trị 0,90\n"), True, False),
])
def test_the_dec_number_is_reserved_before_the_governance_commit_and_present_after_it(text, reconciled, ok):
    assert (AF.dec_problems(text, reconciled) == []) is ok


def _fingerprints(audit="a", masked="m"):
    return {AF.CODE_FILES[0]: {"sha256": audit, "masked_sha256": masked}, AF.CODE_FILES[1]: {"sha256": "r"},
            AF.CODE_FILES[2]: {"sha256": "b"}}


def _reconciliation(monkeypatch, tmp_path, expected, counts, registry, now):
    (tmp_path / "docs").mkdir()
    (tmp_path / AF.DECISIONS_REL).write_text(registry, encoding="utf-8")
    monkeypatch.setattr(AF, "PROJECT_ROOT", tmp_path)
    monkeypatch.setattr(AF, "EXPECTED_GOVERNANCE", expected)
    monkeypatch.setattr(AF, "governance_counts", lambda: counts)
    monkeypatch.setattr(AF, "code_fingerprints", lambda: now)


def _r1():
    return {"governance": [59, 11, 8], "tally": [0, 6, 8, 5, 0], "code": _fingerprints()}


def test_g26_before_the_governance_commit_needs_unchanged_code_and_a_reserved_number(monkeypatch, tmp_path):
    _reconciliation(monkeypatch, tmp_path, (59, 11, 8), (59, 11, 8), _registry(58, 59), _fingerprints())
    assert AF.reconciliation_problems({"r1": _r1()}) == ("PASS", [])
    monkeypatch.setattr(AF, "code_fingerprints", lambda: _fingerprints(audit="changed"))
    status, found = AF.reconciliation_problems({"r1": _r1()})
    assert status == "FAIL" and found == ["scripts/audit_features.py differs from its R1 fingerprint"]
    assert AF.reconciliation_problems({"r1": {**_r1(), "code": None}})[0] == "FAIL"


def test_g26_after_the_reconciliation_is_pending_until_r4_and_then_checks_the_masked_hash(monkeypatch, tmp_path):
    r4 = {"governance": [60, 12, 7], "tally": [0, 11, 8, 1, 36]}
    registry = _registry(58, 59, entry=DEC_060)
    _reconciliation(monkeypatch, tmp_path, (60, 12, 7), (60, 12, 7), registry, _fingerprints(audit="new-line"))
    assert AF.reconciliation_problems({"r1": _r1()}) == ("PENDING", ["R4 is not recorded"])
    assert AF.reconciliation_problems({"r1": _r1(), "r4": r4}) == ("PASS", [])
    monkeypatch.setattr(AF, "code_fingerprints", lambda: _fingerprints(masked="other"))
    assert AF.reconciliation_problems({"r1": _r1(), "r4": r4})[0] == "FAIL"
    monkeypatch.setattr(AF, "code_fingerprints", lambda: _fingerprints())
    assert AF.reconciliation_problems({"r1": _r1(), "r4": {**r4, "tally": [0, 11, 8, 1, 35]}})[0] == "FAIL"
    monkeypatch.setattr(AF, "governance_counts", lambda: (60, 12, 8))
    assert AF.reconciliation_problems({"r1": _r1(), "r4": r4})[0] == "FAIL"


def test_the_frozen_contract_keeps_the_draft_entries_and_mirrors_the_threshold(doc):
    record = AF.threshold_record(0.777282)
    frozen = AF.frozen_contract(record)
    assert frozen["entries"] == doc["entries"] and frozen["fields"] == doc["fields"]
    assert all(set(e) == set(doc["fields"]) for e in frozen["entries"])
    header = frozen["header"]
    assert header["draft"]["sha256"] == ev.sha256_bytes((PROJECT_ROOT / AF.DRAFT_CONTRACT_REL).read_bytes())
    assert header["policies"]["categories"] == AF.F04_CATEGORIES != doc["header"]["policies"]["categories"]
    assert [c["frozen"] for c in header["corrections"]] == [AF.F04_CATEGORIES, AF.SAME_PERSON_DESTINATION]
    assert header["threshold"] == {"rule": record["rule"], "reference": record["reference"], "dec": "DEC-060",
                                   "authority": f"{AF.THRESHOLD_REL.as_posix()}, key threshold"}
    assert header["eligibility"]["tally"] == AF.EXPECTED_ELIGIBILITY
    assert {g["group"]: (g["state"], g["reference"]) for g in header["eligibility"]["groups"]} == \
        AF.ELIGIBILITY_DECISIONS
    assert "governance" not in frozen and "governance" not in header


def _frozen_root(tmp_path, record):
    frozen = AF.frozen_contract(record)
    ev.write_json(tmp_path / AF.FROZEN_CONTRACT_REL, frozen)
    ev.write_json(tmp_path / AF.PACKAGE_REL, {"frozen_contract": {
        "sha256": ev.sha256_bytes((tmp_path / AF.FROZEN_CONTRACT_REL).read_bytes())}})
    return frozen


def test_g25_accepts_the_rendered_contract_and_rejects_a_changed_mirror_or_entry(tmp_path):
    t = {"threshold": AF.threshold_record(0.777282)}
    frozen = _frozen_root(tmp_path, t["threshold"])
    assert AF.frozen_contract_problems(tmp_path, t) == []
    moved = {"threshold": {**t["threshold"], "rule": "mean_5fold_development_roc_auc >= 0.95"}}
    assert "the threshold mirror differs from the threshold evidence" in AF.frozen_contract_problems(tmp_path, moved)
    changed = copy.deepcopy(frozen)
    changed["entries"][0]["dtype"] = "string"
    ev.write_json(tmp_path / AF.FROZEN_CONTRACT_REL, changed)
    found = AF.frozen_contract_problems(tmp_path, t)
    assert "the fourteen-field entries differ from the draft" in found
    assert "the frozen contract SHA-256 is not pinned in the package index" in found
    assert AF.frozen_contract_problems(tmp_path / "missing", t) == ["the frozen contract does not exist"]


def test_the_package_records_its_frozen_contract_and_finalizes_only_after_r4(tmp_path):
    _part(tmp_path)
    ev.write_json(tmp_path / AF.THRESHOLD_REL, {"verdict": "PASS", "r1": {"governance": list(AF.EXPECTED_GOVERNANCE)}})
    ev.write_json(tmp_path / AF.FROZEN_CONTRACT_REL, {"step": "x"})
    index = AF.package_index(tmp_path)
    assert index["pending"] == [] and index["state"] == "PARTIAL"
    assert index["frozen_contract"] == {"path": AF.FROZEN_CONTRACT_REL.as_posix(), "created": True,
                                        "sha256": ev.sha256_bytes((tmp_path / AF.FROZEN_CONTRACT_REL).read_bytes())}
    ev.write_json(tmp_path / AF.PACKAGE_REL, index)
    assert AF.package_problems(tmp_path) == []
    ev.write_json(tmp_path / AF.FROZEN_CONTRACT_REL, {"step": "y"})
    assert AF.package_problems(tmp_path) == ["frozen contract: SHA-256 differs from the package index"]
    ev.write_json(tmp_path / AF.FROZEN_CONTRACT_REL, {"step": "x"})
    ev.write_json(tmp_path / AF.PACKAGE_REL, {**index, "state": "FINAL"})
    assert AF.package_state(tmp_path) == "FINAL" and AF.package_index(tmp_path)["state"] == "FINAL"
    assert AF.package_problems(tmp_path) == ["a FINAL package needs R4 and reconciled governance counts"]
    ev.write_json(tmp_path / AF.PACKAGE_REL, {**index, "state": "DRAFT"})
    assert AF.package_problems(tmp_path) == ["unknown package state DRAFT"]


def test_report_headers_follow_the_package_state():
    part = ev.read_json(PROJECT_ROOT / AF.PART_REL)
    threshold = ev.read_json(PROJECT_ROOT / AF.THRESHOLD_REL)
    for state in ("PARTIAL", "FINAL"):
        assert AF.render(part, state).split("\n")[2] == (
            f"**Verdict: {part['verdict']}** · package state {state} · eligibility {part['eligibility']['status']}")
        assert AF.render_threshold(threshold, state).split("\n")[2].startswith(
            f"**Verdict: {threshold['verdict']}** · package state {state} · leakage-warning trigger")
    assert AF.render(part) == AF.render(part, "PARTIAL")
    assert AF.package_state(PROJECT_ROOT / "missing") == "PARTIAL"


NON_FITTING = ("record_threshold", "freeze_contract", "refresh_governance", "finalize_package", "record_r4",
               "record_checkpoint", "write_threshold", "frozen_contract")


def test_the_evidence_update_modes_never_fit_or_build():
    import ast
    tree = ast.parse((PROJECT_ROOT / "scripts/audit_features.py").read_text(encoding="utf-8"))
    bodies = {n.name: n for n in tree.body if isinstance(n, ast.FunctionDef)}
    for name in NON_FITTING:
        called = {c.func.attr if isinstance(c.func, ast.Attribute) else getattr(c.func, "id", None)
                  for c in ast.walk(bodies[name]) if isinstance(c, ast.Call)}
        assert not called & {"run_baseline", "build_threshold_part", "build_part", "build", "fit"}, name


def _copy_package(tmp_path):
    for rel in (AF.PART_REL, AF.THRESHOLD_REL, AF.PACKAGE_REL, AF.REPORT_REL, AF.THRESHOLD_REPORT_REL,
                AF.DRAFT_CONTRACT_REL, AF.FEATURE_EVIDENCE_REL):
        (tmp_path / rel).parent.mkdir(parents=True, exist_ok=True)
        (tmp_path / rel).write_bytes((PROJECT_ROOT / rel).read_bytes())


def _no_fit(*args, **kwargs):
    raise AssertionError("a baseline fit was attempted")


def test_freeze_and_refresh_write_evidence_without_fitting(tmp_path, monkeypatch):
    _copy_package(tmp_path)
    monkeypatch.setattr(AF, "PROJECT_ROOT", tmp_path)
    monkeypatch.setattr(AF.lb, "run_baseline", _no_fit)
    monkeypatch.setattr(AF, "build_threshold_part", _no_fit)
    t = ev.read_json(tmp_path / AF.THRESHOLD_REL)
    t["threshold"] = AF.threshold_record(t["metrics"]["mean"])
    ev.write_json(tmp_path / AF.THRESHOLD_REL, t)
    assert AF.freeze_contract() == 0
    assert ev.read_json(tmp_path / AF.PACKAGE_REL)["frozen_contract"]["created"] is True
    assert AF.frozen_contract_problems(tmp_path, ev.read_json(tmp_path / AF.THRESHOLD_REL)) == []
    resources = t["resources"]
    monkeypatch.setattr(AF, "EXPECTED_GOVERNANCE", (60, 12, 7))
    monkeypatch.setattr(AF, "governance_counts", lambda: (60, 12, 7))
    assert AF.refresh_governance() == 0
    for rel in (AF.PART_REL, AF.THRESHOLD_REL):
        g = ev.read_json(tmp_path / rel)["governance"]
        assert (g["dec"], g["dec_049_plus"], g["chua_chot"]) == (60, 12, 7)
    assert ev.read_json(tmp_path / AF.THRESHOLD_REL)["resources"] == resources
    monkeypatch.setattr(AF, "governance_counts", lambda: (60, 12, 8))
    assert AF.refresh_governance() == 1


def test_finalize_refuses_before_r4_under_reconciled_counts(tmp_path, monkeypatch):
    ev.write_json(tmp_path / AF.THRESHOLD_REL, {"r1": {"governance": [59, 11, 8]}})
    monkeypatch.setattr(AF, "PROJECT_ROOT", tmp_path)
    monkeypatch.setattr(AF, "validate", lambda root: 0)
    assert AF.finalize_package() == 1
    monkeypatch.setattr(AF, "EXPECTED_GOVERNANCE", (60, 12, 7))
    assert AF.finalize_package() == 1


def test_g23_rejects_an_eligibility_input_that_is_not_the_current_quality_part(tmp_path):
    (tmp_path / AF.PART_REL).parent.mkdir(parents=True)
    (tmp_path / AF.PART_REL).write_bytes((PROJECT_ROOT / AF.PART_REL).read_bytes())
    current = ev.sha256_bytes((tmp_path / AF.PART_REL).read_bytes())
    t = {"inputs": {"eligibility": {"path": AF.PART_REL.as_posix(), "sha256": current}}}
    assert AF.eligibility_input_problems(t, tmp_path) == []
    stale = {"inputs": {"eligibility": {"path": AF.PART_REL.as_posix(), "sha256": "0" * 64}}}
    assert AF.eligibility_input_problems(stale, tmp_path) == [
        "the eligibility input differs from the current quality part"]
    moved = {"inputs": {"eligibility": {"path": "elsewhere.json", "sha256": current}}}
    assert AF.eligibility_input_problems(moved, tmp_path) != []
    assert AF.eligibility_input_problems({}, tmp_path) != []


def _set_governance(root, counts):
    # Puts both copied parts at a chosen snapshot, keeping the eligibility input on the copied quality part.
    governance = {"dec": counts[0], "dec_049_plus": counts[1], "chua_chot": counts[2], "provenance": ev.NEW}
    part = ev.read_json(root / AF.PART_REL)
    ev.write_json(root / AF.PART_REL, {**part, "governance": governance})
    t = ev.read_json(root / AF.THRESHOLD_REL)
    t["governance"] = governance
    t["inputs"]["eligibility"]["sha256"] = ev.sha256_bytes((root / AF.PART_REL).read_bytes())
    ev.write_json(root / AF.THRESHOLD_REL, t)


def test_refresh_points_the_threshold_part_at_the_rewritten_quality_part(tmp_path, monkeypatch):
    start, target = (59, 11, 8), (60, 12, 7)
    assert start in AF.EXPECTED_TALLIES and target in AF.EXPECTED_TALLIES and start != target
    _copy_package(tmp_path)
    # A frozen but not yet finalized package, whatever state the real package is in.
    (tmp_path / AF.FROZEN_CONTRACT_REL).write_bytes((PROJECT_ROOT / AF.FROZEN_CONTRACT_REL).read_bytes())
    ev.write_json(tmp_path / AF.PACKAGE_REL, {**ev.read_json(tmp_path / AF.PACKAGE_REL), "state": "PARTIAL"})
    _set_governance(tmp_path, start)
    monkeypatch.setattr(AF, "PROJECT_ROOT", tmp_path)
    monkeypatch.setattr(AF.lb, "run_baseline", _no_fit)
    monkeypatch.setattr(AF, "build_threshold_part", _no_fit)
    before = ev.sha256_bytes((tmp_path / AF.PART_REL).read_bytes())
    assert AF.eligibility_input_problems(ev.read_json(tmp_path / AF.THRESHOLD_REL), tmp_path) == []
    monkeypatch.setattr(AF, "EXPECTED_GOVERNANCE", target)
    monkeypatch.setattr(AF, "governance_counts", lambda: target)
    assert AF.refresh_governance() == 0
    after = ev.sha256_bytes((tmp_path / AF.PART_REL).read_bytes())
    t = ev.read_json(tmp_path / AF.THRESHOLD_REL)
    assert after != before and t["inputs"]["eligibility"]["sha256"] == after
    assert AF.eligibility_input_problems(t, tmp_path) == []
    index = ev.read_json(tmp_path / AF.PACKAGE_REL)
    assert {p["part"]: p["sha256"] for p in index["parts"]} == {
        "quality-leakage": after, "threshold": ev.sha256_bytes((tmp_path / AF.THRESHOLD_REL).read_bytes())}
    assert AF.package_problems(tmp_path) == []
