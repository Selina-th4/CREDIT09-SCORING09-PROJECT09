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
