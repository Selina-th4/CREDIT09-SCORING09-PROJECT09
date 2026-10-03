import copy

import pytest

from src.contracts import feature_contract as fc
from src.contracts import leakage_audit as la
from src.features import application, bureau
from src.paths import PROJECT_ROOT
from src.pipeline import evidence as ev

APP = "application_train.csv"
REFS = {"CS-01": "P7 (2026-10-01)", "CS-02": "W7 (2026-10-01)"}


def _constituent(cid, column, table=APP, column_set=False):
    return {"candidate_id": cid.rsplit(".", 1)[0], "constituent_id": cid, "column": column, "table": table,
            "column_set": column_set}


def _assessment(cid, dimension, status):
    return {"assessment_id": f"{cid}.{dimension}", "constituent_id": cid, "dimension": dimension,
            "leakage_assessment_status": status}


def _evidence():
    pairs = [
        ("CS-01.C1", "EXT", "NOT_ASSESSABLE", "NOT_ASSESSABLE"),
        ("CS-02.C1", "SOCIAL", "SIGNAL_NOT_EXCLUDED", "NOT_ASSESSABLE"),
        ("CS-03.C1", "ENQUIRY", "NOT_ASSESSABLE", "NO_SIGNAL_OBSERVED"),
        ("CS-14.C1", "SK_ID_CURR", "NOT_ASSESSABLE", "NOT_ASSESSABLE"),
        ("CS-16.C1", "SK_ID_CURR", "NOT_ASSESSABLE", "NOT_ASSESSABLE"),
    ]
    constituents = [_constituent(c, col) for c, col, _, _ in pairs]
    constituents.append(_constituent("CS-15.C1", "", column_set=True))
    constituents.append(_constituent("CS-16.C2", "SK_ID_BUREAU", table="bureau.csv"))
    assessments = []
    for c, _, outcome, availability in pairs:
        assessments += [_assessment(c, "OUTCOME", outcome), _assessment(c, "AVAILABILITY", availability)]
    assessments += [_assessment("CS-15.C1", "OUTCOME", "NOT_ASSESSABLE"),
                    _assessment("CS-15.C1", "AVAILABILITY", "NOT_ASSESSABLE"),
                    _assessment("CS-16.C2", "OUTCOME", "NOT_ASSESSABLE")]
    return {"constituents": constituents, "assessments": assessments,
            "cs15_column_set": {"columns": ["EXT", "SOCIAL", "ENQUIRY", "OTHER", "CODE_GENDER"]}}


COLUMNS = ["SK_ID_CURR", "TARGET", "EXT", "SOCIAL", "ENQUIRY", "OTHER"]


def _entries(assessments):
    return [{"name": c, "leakage": la.feature_leakage(assessments, c, application.kind_of(c))} for c in COLUMNS]


def test_assessments_are_split_by_level_and_other_tables_ignored():
    a = la.application_assessments(_evidence())
    assert set(a["feature"]) == {"EXT", "SOCIAL", "ENQUIRY", "SK_ID_CURR"}
    assert [b["constituent_id"] for b in a["block"]] == ["CS-15.C1"]
    assert len(a["block"][0]["assessments"]) == 2


def test_statuses_are_kept_verbatim_and_multiple_constituents_survive():
    a = la.application_assessments(_evidence())
    enquiry = la.feature_leakage(a, "ENQUIRY", "predictor")["direct"]
    assert [x["status"] for x in enquiry] == ["NOT_ASSESSABLE", "NO_SIGNAL_OBSERVED"]
    key = la.feature_leakage(a, "SK_ID_CURR", "key")
    assert [x["constituent_id"] for x in key["direct"]] == ["CS-14.C1", "CS-14.C1", "CS-16.C1", "CS-16.C1"]
    assert key["block_references"] == []


def test_set_level_assessment_only_adds_references():
    a = la.application_assessments(_evidence())
    other = la.feature_leakage(a, "OTHER", "predictor")
    assert other == {"direct": fc.NO_STATUS, "block_references": ["CS-15.C1"]}
    assert la.feature_leakage(a, "EXT", "predictor")["block_references"] == ["CS-15.C1"]
    assert la.feature_leakage(a, "TARGET", "label") == fc.NOT_APPLICABLE


def test_coverage_is_complete_and_detects_loss_or_duplication():
    a = la.application_assessments(_evidence())
    entries = _entries(a)
    cov = la.coverage(a, entries, a["block"])
    assert (cov["expected"], cov["feature_level"], cov["block_level"]) == (12, 10, 2)
    assert cov["missing"] == [] and cov["duplicated"] == []
    dropped = copy.deepcopy(entries)
    dropped[2]["leakage"]["direct"] = dropped[2]["leakage"]["direct"][:1]
    assert la.coverage(a, dropped, a["block"])["missing"] == ["CS-01.C1.AVAILABILITY"]
    assert la.coverage(a, entries, [])["missing"] == ["CS-15.C1.AVAILABILITY", "CS-15.C1.OUTCOME"]
    doubled = copy.deepcopy(entries)
    doubled[5]["leakage"]["direct"] = [dict(doubled[2]["leakage"]["direct"][0])]
    assert la.coverage(a, doubled, a["block"])["duplicated"] == ["CS-01.C1.OUTCOME"]


def test_audit_records_cover_only_the_decided_candidates():
    a = la.application_assessments(_evidence())
    records = la.records_from_step17(a, COLUMNS, REFS, "evidence.json")
    assert [r["feature"] for r in records] == ["EXT", "SOCIAL"]
    assert la.validate(records, a) == []
    assert records[1]["step17_assessments"][0]["status"] == "SIGNAL_NOT_EXCLUDED"


@pytest.mark.parametrize("change", ["drop_signal", "word", "ref_word", "status", "field"])
def test_audit_validation_detects_faults(change):
    a = la.application_assessments(_evidence())
    records = la.records_from_step17(a, COLUMNS, REFS, "evidence.json")
    if change == "drop_signal":
        records = records[:1]
    elif change == "word":
        records[0]["finding"] = "Feature is SAFE to keep."
    elif change == "ref_word":
        records[0]["owner_decision_ref"] = "KEEP"
    elif change == "status":
        records[0]["step17_assessments"][0]["status"] = "NOT ASSESSABLE"
    else:
        records[0]["whatif_editable"] = False
    assert la.validate(records, a)


def test_real_step17_evidence_is_fully_reflected():
    e06 = ev.read_json(PROJECT_ROOT / "docs/evidence/06-leakage-evidence/evidence.json")
    e08 = ev.read_json(PROJECT_ROOT / "docs/evidence/08-input-staging/evidence.json")
    columns = application.block_columns(e08["tables"]["application_train.csv"]["csv"]["ordered_columns"])
    a = la.application_assessments(e06)
    entries = [{"name": c, "leakage": la.feature_leakage(a, c, application.kind_of(c))} for c in columns]
    cov = la.coverage(a, entries, a["block"])
    assert (cov["expected"], cov["feature_level"], cov["block_level"]) == (32, 30, 2)
    assert cov["missing"] == [] and cov["duplicated"] == []
    records = la.records_from_step17(a, columns, REFS, "evidence.json")
    assert len(records) == 7
    assert sum(len(r["step17_assessments"]) for r in records) == 14
    assert la.validate(records, a) == []
    statuses = {x["status"] for x in a["feature"]["AMT_REQ_CREDIT_BUREAU_YEAR"]}
    assert statuses == {"NOT_ASSESSABLE", "NO_SIGNAL_OBSERVED"}
    assert len(a["block"][0]["columns"]) == 120


E06 = PROJECT_ROOT / "docs/evidence/06-leakage-evidence/evidence.json"
E02 = PROJECT_ROOT / "docs/evidence/02-khao-sat-bureau/evidence.json"


def _real():
    vocab = bureau.vocabularies(ev.read_json(E02))
    by_column = la.table_assessments(ev.read_json(E06), (bureau.BUREAU, bureau.BALANCE))
    return vocab, by_column


def test_real_contract_entries_validate_with_expected_shape():
    vocab, by_column = _real()
    bur = bureau.contract_entries("bureau", vocab, by_column)
    bb = bureau.contract_entries("bureau_balance", vocab, by_column)
    assert len(bur) == 73 and len(bb) == 18
    assert fc.validate(bur) == [] and fc.validate(bb) == []
    by = {e["name"]: e for e in bur + bb}
    assert by["BUR_ROW_COUNT"]["source_columns"] == [] and by["BUR_ROW_COUNT"]["missing_semantics"] == "NOT_APPLICABLE"
    assert by["BUR_DAYS_CREDIT_MEAN"]["missing_semantics"] == "NO_SOURCE_ROWS"
    assert "bureau.csv:CREDIT_CURRENCY" in by["BUR_AMT_CREDIT_SUM_CUR1_SUM"]["source_columns"]
    assert by["BB_STATUS_C_COUNT"]["grain_path"] == ["SK_ID_BUREAU", "MONTHS_BALANCE", "SK_ID_CURR"]
    assert by["BB_STATUS_C_COUNT"]["ablation_groups"] == ["B", "D"]


def test_inheritance_follows_substantive_columns_only():
    vocab, by_column = _real()
    by = {e["name"]: e for e in bureau.contract_entries("bureau", vocab, by_column)
          + bureau.contract_entries("bureau_balance", vocab, by_column)}
    assert by["BB_STATUS_C_COUNT"]["leakage"]["direct"] == fc.NO_STATUS
    assert by["BB_ROW_COUNT"]["leakage"]["direct"] == fc.NO_STATUS
    months = [a["constituent_id"] for a in by["BB_MONTHS_BALANCE_MIN"]["leakage"]["direct"]]
    assert months == ["CS-07.C1", "CS-07.C1"]
    money = {a["constituent_id"] for a in by["BUR_AMT_CREDIT_SUM_OVERDUE_CUR1_MAX"]["leakage"]["direct"]}
    assert money == {"CS-06.C4"}
    statuses = [a["status"] for a in by["BUR_DAYS_CREDIT_UPDATE_MIN"]["leakage"]["direct"]]
    assert statuses == ["NOT_ASSESSABLE", "SIGNAL_NOT_EXCLUDED"]
    assert all("CS-16" not in a["constituent_id"] for e in by.values() if isinstance(e["leakage"]["direct"], list)
               for a in e["leakage"]["direct"])


def test_structural_provenance_coverage_and_audit_records():
    vocab, by_column = _real()
    entries = bureau.contract_entries("bureau", vocab, by_column) + bureau.contract_entries("bureau_balance", vocab,
                                                                                             by_column)
    structural = (la.structural_provenance(by_column, bureau.STRUCTURAL_KEYS["bureau"])
                  + la.structural_provenance(by_column, bureau.STRUCTURAL_KEYS["bureau_balance"]))
    cov = la.inheritance_coverage(by_column, entries, structural)
    assert cov["expected"] == 20 and cov["missing"] == [] and cov["altered"] == []
    keys = {s["key"]: [a["constituent_id"] for a in s["assessments"]] for s in structural}
    assert keys["bureau.csv:SK_ID_BUREAU"] == ["CS-16.C2", "CS-16.C2"]
    assert keys["bureau_balance.csv:MONTHS_BALANCE"] == ["CS-07.C1", "CS-07.C1"]
    records = la.derived_records(entries, "evidence.json")
    assert len(records) == 12 and la.validate_derived(records, entries) == []
    assert all(r["owner_decision_ref"] == "DEC-058" for r in records)
    assert la.validate_derived(records[1:], entries)
    without_days = [dict(e, leakage={"direct": fc.NO_STATUS, "block_references": []})
                    if e["name"].startswith("BUR_DAYS_CREDIT_") and "UPDATE" not in e["name"]
                    and "ENDDATE" not in e["name"] else e for e in entries]
    assert la.inheritance_coverage(by_column, without_days, structural)["missing"] == ["CS-08.C1.AVAILABILITY",
                                                                                       "CS-08.C1.OUTCOME"]


def test_coverage_detects_an_assessment_missing_from_both_levels():
    vocab, by_column = _real()
    entries = bureau.contract_entries("bureau", vocab, by_column)
    cov = la.inheritance_coverage(by_column, entries, [])
    assert "CS-16.C2.OUTCOME" in cov["missing"] and "CS-07.C1.OUTCOME" in cov["missing"]


@pytest.mark.parametrize("change", ["unknown", "not_required", "duplicate"])
def test_derived_audit_rejects_records_outside_the_contract(change):
    vocab, by_column = _real()
    entries = bureau.contract_entries("bureau", vocab, by_column)
    records = la.derived_records(entries, "evidence.json")
    if change == "unknown":
        records.append(dict(records[0], feature="BUR_NOT_A_FEATURE"))
    elif change == "not_required":
        records.append(dict(records[0], feature="BUR_ROW_COUNT"))
    else:
        records.append(dict(records[0]))
    assert la.validate_derived(records, entries)
