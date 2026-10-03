import copy

import pyarrow as pa
import pytest

from src.contracts import feature_contract as fc
from src.contracts import leakage_audit as la
from src.features import application

ASSESSMENTS = {
    "feature": {"SK_ID_CURR": [{"assessment_id": "CS-14.C1.OUTCOME", "constituent_id": "CS-14.C1",
                                "dimension": "OUTCOME", "status": "NOT_ASSESSABLE"}]},
    "block": [{"constituent_id": "CS-15.C1", "columns": ["AMT"], "assessments": []}],
}
SCHEMA = pa.schema([("SK_ID_CURR", pa.int64()), ("TARGET", pa.int64()), ("AMT", pa.float64()),
                    ("NAME", pa.string())])


def _entries():
    return application.contract_entries(SCHEMA, ASSESSMENTS)


def test_entries_follow_the_fourteen_field_schema():
    entries = _entries()
    assert fc.validate(entries) == []
    assert all(tuple(e) == fc.FIELDS for e in entries) and len(fc.FIELDS) == 14
    assert "whatif_editable" not in fc.FIELDS
    assert [e["kind"] for e in entries] == ["key", "label", "predictor", "predictor"]
    assert all(e["categories"] is None and e["transform_ref"] == "identity" and e["is_raw_input"] is True
               and e["derived_from"] == [] for e in entries)
    assert fc.TRANSFORMS["identity"] == "NONE"
    assert entries[1]["leakage"] == fc.NOT_APPLICABLE
    assert entries[2]["leakage"] == {"direct": fc.NO_STATUS, "block_references": ["CS-15.C1"]}


def _break(entries, change):
    e = entries[2]
    if change == "missing_field":
        del e["derived_from"]
    elif change == "whatif":
        e["whatif_editable"] = False
    elif change == "categories":
        e["categories"] = ["a"]
    elif change == "kind":
        e["kind"] = "numeric"
    elif change == "duplicate":
        e["name"] = "TARGET"
    elif change == "order":
        e["order"] = 7
    elif change == "status":
        entries[0]["leakage"]["direct"][0]["status"] = "SAFE"
    elif change == "status_in_refs":
        e["leakage"]["block_references"] = ["NOT_ASSESSABLE"]
    elif change == "na_on_predictor":
        e["leakage"] = fc.NOT_APPLICABLE
    elif change == "label_status":
        entries[1]["leakage"] = {"direct": fc.NO_STATUS, "block_references": []}
    elif change == "missing_semantics":
        e["missing_semantics"] = "NOT_APPLICABLE"
    elif change == "excluded":
        e["name"] = "CODE_GENDER"
    elif change == "derived":
        e["derived_from"] = ["X"]
    return entries


@pytest.mark.parametrize("change", ["missing_field", "whatif", "categories", "kind", "duplicate", "order", "status",
                                    "status_in_refs", "na_on_predictor", "label_status", "missing_semantics",
                                    "excluded", "derived"])
def test_validation_rejects_contract_faults(change):
    assert fc.validate(_break(copy.deepcopy(_entries()), change))


def test_fairness_column_is_never_a_contract_entry():
    schema = pa.schema([("SK_ID_CURR", pa.int64()), ("CODE_GENDER", pa.string()), ("TARGET", pa.int64())])
    names = application.block_columns(schema.names)
    assert names == ["SK_ID_CURR", "TARGET"]
    assert "CODE_GENDER" in fc.EXCLUDED_SOURCE_COLUMNS
    assert la.feature_leakage(ASSESSMENTS, "TARGET", "label") == fc.NOT_APPLICABLE


def _derived_entries():
    key = {"name": "SK_ID_CURR", "order": 0, "dtype": "int64", "categories": None, "kind": "key",
           "source_tables": ["bureau.csv"], "source_columns": ["bureau.csv:SK_ID_CURR"], "transform_ref": "identity",
           "grain_path": ["SK_ID_CURR"], "ablation_groups": ["A"],
           "leakage": {"direct": fc.NO_STATUS, "block_references": []},
           "missing_semantics": fc.NOT_APPLICABLE, "is_raw_input": True, "derived_from": []}
    count = dict(key, name="ROWS", order=1, kind="predictor", source_columns=[], transform_ref="aggregate.count",
                 grain_path=["SK_ID_BUREAU", "SK_ID_CURR"], is_raw_input=False, derived_from=["bureau.csv rows"])
    total = dict(count, name="TOTAL", order=2, dtype="double", source_columns=["bureau.csv:AMT_CREDIT_SUM"],
                 transform_ref="aggregate.sum", missing_semantics=fc.NO_SOURCE_ROWS,
                 derived_from=["bureau.csv:AMT_CREDIT_SUM"])
    return [key, count, total]


def test_derived_block_without_label_is_valid():
    assert fc.validate(_derived_entries()) == []


@pytest.mark.parametrize("change", ["sum_without_source", "count_missing", "sum_not_applicable", "no_derivation",
                                    "unknown_transform", "derived_identity"])
def test_derived_rules_are_enforced(change):
    entries = copy.deepcopy(_derived_entries())
    count, total = entries[1], entries[2]
    if change == "sum_without_source":
        total["source_columns"] = []
    elif change == "count_missing":
        count["missing_semantics"] = fc.NO_SOURCE_ROWS
    elif change == "sum_not_applicable":
        total["missing_semantics"] = fc.NOT_APPLICABLE
    elif change == "no_derivation":
        total["derived_from"] = []
    elif change == "unknown_transform":
        total["transform_ref"] = "aggregate.median"
    else:
        total["transform_ref"] = "identity"
    assert fc.validate(entries)
