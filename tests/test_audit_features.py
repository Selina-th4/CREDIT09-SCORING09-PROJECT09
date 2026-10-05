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
            "\npreviously accepted baseline: 5\n")
    assert AF.tally(text) == (0, 6, 8, 5)
    assert AF.tally("governance baseline drift: 6\n") == (-1, 6, -1, -1)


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
