import dataclasses
import hashlib
import importlib.util
import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd
import pyarrow as pa
import pyarrow.parquet as pq
import pytest

SCRIPT = Path(__file__).resolve().parents[1] / "scripts" / "phase3_intake.py"
SPEC = importlib.util.spec_from_file_location("phase3_intake_under_test", SCRIPT)
intake = importlib.util.module_from_spec(SPEC)
sys.modules[SPEC.name] = intake
SPEC.loader.exec_module(intake)

UNRESOLVED = "SEMANTICALLY UNRESOLVED"
ROWS = 50
IDS = np.arange(1000, 1000 + ROWS, dtype=np.int64)
FOLDS = IDS % 5
FIELDS = ["name", "order", "dtype", "categories", "kind", "source_tables", "source_columns", "transform_ref",
          "grain_path", "ablation_groups", "leakage", "missing_semantics", "is_raw_input", "derived_from"]
GROUPS = [
    {"group": "G1", "state": "ELIGIBLE",
     "features": ["NAME_A", "NAME_B", "DAYS_EMPLOYED", "FLAG_ZERO", "FLAG_ONE", "AMT_EMPTY", "AMT_PLAIN"]},
    {"group": "G2", "state": "ELIGIBLE_WITH_AUDIT", "features": ["EXT_SOURCE_1", "EXT_SOURCE_2", "EXT_SOURCE_3"]},
    {"group": "G3", "state": "INELIGIBLE", "features": ["BUR_DAYS_CREDIT_UPDATE_MEAN"]},
]
STATES = ["ELIGIBLE", "ELIGIBLE_WITH_AUDIT", "INELIGIBLE", "OWNER_DEFERRED"]
TALLY = {"ELIGIBLE": 7, "ELIGIBLE_WITH_AUDIT": 3, "INELIGIBLE": 1, "OWNER_DEFERRED": 0}
EXPECTED = {"predictors": 11, "tally": TALLY, "usable": 10, "strings": 2,
            "ablation_usable": {"A": 9, "B": 9, "C": 9, "D": 10},
            "ext_source": ("EXT_SOURCE_1", "EXT_SOURCE_2", "EXT_SOURCE_3")}
DESCRIPTIONS = {"DAYS_EMPLOYED": {"text": "synthetic description", "source": "synthetic source"}}
FOLDER_NAME = "owner-only-synthetic-folder-7f3a"
SECRET = "secret-message-7f3a"


def entry(name, kind="predictor", dtype="double", sources=None, derived=(), raw=True, groups="ABCD",
          table="application_train.csv", transform="identity", categories=None):
    return {"name": name, "order": 0, "dtype": dtype, "categories": categories, "kind": kind,
            "source_tables": [table], "source_columns": [name] if sources is None else list(sources),
            "transform_ref": transform, "grain_path": ["SK_ID_CURR"], "ablation_groups": list(groups),
            "leakage": "NOT_APPLICABLE", "missing_semantics": "UNRESOLVED", "is_raw_input": raw,
            "derived_from": list(derived)}


def contract_entries():
    return [
        entry("SK_ID_CURR", kind="key", dtype="int64"),
        entry("TARGET", kind="label", dtype="int64"),
        entry("NAME_A", dtype="string"),
        entry("NAME_B", dtype="string"),
        entry("DAYS_EMPLOYED", dtype="int64"),
        entry("EXT_SOURCE_1"),
        entry("EXT_SOURCE_2"),
        entry("EXT_SOURCE_3"),
        entry("FLAG_ZERO", dtype="int64"),
        entry("FLAG_ONE", dtype="int64"),
        entry("AMT_EMPTY"),
        entry("AMT_PLAIN", groups="D"),
        entry("BUR_DAYS_CREDIT_UPDATE_MEAN", sources=["bureau.csv:DAYS_CREDIT_UPDATE"],
              derived=["bureau.csv:DAYS_CREDIT_UPDATE"], raw=False, table="bureau.csv", transform="aggregate.mean"),
    ]


def named(entries, name):
    return next(item for item in entries if item["name"] == name)


def contract(entries=None):
    entries = contract_entries() if entries is None else entries
    predictors = [item for item in entries if item["kind"] == "predictor"]
    ablation = {group: {"predictors": sum(1 for item in predictors if group in item["ablation_groups"]),
                        "provenance": "DERIVED"} for group in "ABCD"}
    return {"fields": FIELDS, "entries": entries,
            "header": {"ablation": ablation, "eligibility": {"groups": GROUPS, "states": STATES, "tally": TALLY},
                       "policies": {"value_365243": "synthetic policy", "excluded": "synthetic"}}}


def feature_table(target=None):
    i = np.arange(ROWS)
    days = -100 * (i + 1)
    days[i % 10 == 0] = 365243
    name_a = ["x", "y", "z", "x", "y"] * 10
    name_a[7] = "w"
    name_b = ["p"] * ROWS
    name_b[3] = None
    return pa.table({
        "SK_ID_CURR": pa.array(IDS, pa.int64()),
        "TARGET": pa.array((i % 4 == 0).astype(np.int64) if target is None else target, pa.int64()),
        "NAME_A": pa.array(name_a, pa.string()),
        "NAME_B": pa.array(name_b, pa.string()),
        "DAYS_EMPLOYED": pa.array(days.astype(np.int64), pa.int64()),
        "EXT_SOURCE_1": pa.array(i / 100.0, pa.float64()),
        "EXT_SOURCE_2": pa.array(i / 200.0, pa.float64()),
        "EXT_SOURCE_3": pa.array(i / 300.0, pa.float64()),
        "FLAG_ZERO": pa.array(np.zeros(ROWS, dtype=np.int64), pa.int64()),
        "FLAG_ONE": pa.array(np.ones(ROWS, dtype=np.int64), pa.int64()),
        "AMT_EMPTY": pa.array([None] * ROWS, pa.float64()),
        "AMT_PLAIN": pa.array(i * 1.5, pa.float64()),
        "BUR_DAYS_CREDIT_UPDATE_MEAN": pa.array(-2.0 * i, pa.float64()),
    })


def closure_items():
    items = {}
    for cf_id, component, _, _ in intake.TRIAGE:
        items.setdefault(cf_id, []).append({"name": component, "state": UNRESOLVED})
    items.setdefault("CF-H-1.r3", []).append({"name": "other component", "state": "RESOLVED"})
    return [{"cf_id": cf_id, "components": parts} for cf_id, parts in items.items()]


def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def build(tmp_path, monkeypatch, table=None, entries=None):
    root, records, owner = tmp_path / "repo", tmp_path / "records", tmp_path / FOLDER_NAME
    for rel in intake.PINNED:
        (root / rel).parent.mkdir(parents=True, exist_ok=True)
    (records / "inputs").mkdir(parents=True)
    owner.mkdir()
    (root / intake.FROZEN_CONTRACT).write_text(json.dumps(contract(entries)), encoding="utf-8")
    pq.write_table(feature_table() if table is None else table, root / intake.FEATURE_TABLE)
    (root / intake.SPLITS).write_bytes(b'{"synthetic": true}\n')
    pins = [{"path": rel, "sha256": sha(root / rel)} for rel in intake.PINNED]
    pins.append({"path": "docs/evidence/other/evidence.json", "sha256": "0" * 64})
    extract = records / "inputs" / "extract.json"
    extract.write_text(json.dumps({"inputs": {"pins": pins}, "closure_matrix": {"items": closure_items()}}),
                       encoding="utf-8")
    monkeypatch.setattr(intake, "EXPECTED", EXPECTED)
    monkeypatch.setattr(intake, "OFFICIAL_DESCRIPTIONS", DESCRIPTIONS)
    return intake.Layout(root=root, records_dir=records, extract=extract, extract_sha256=sha(extract),
                         owner_folder=owner)


def loader_of(ids=IDS, folds=FOLDS):
    order = np.random.default_rng(7).permutation(len(ids))
    shuffled = (np.asarray(ids)[order], np.asarray(folds)[order])
    return lambda root: shuffled


def no_violation(root):
    return []


def evidence_of(layout):
    return json.loads((layout.root / intake.EVIDENCE).read_text(encoding="utf-8"))


def test_a_complete_synthetic_run_writes_the_evidence_the_report_and_both_records(tmp_path, monkeypatch):
    layout = build(tmp_path, monkeypatch)
    # Another test in the same process may already have loaded the splits module; start from a state without it.
    monkeypatch.delitem(sys.modules, "src.pipeline.splits", raising=False)
    if "src.pipeline" in sys.modules:
        monkeypatch.delattr(sys.modules["src.pipeline"], "splits", raising=False)
    assert intake.run(layout, loader_of(), no_violation) == 0
    evidence = evidence_of(layout)
    report = (layout.root / intake.REPORT).read_text(encoding="utf-8")
    assert {row["gate"]: row["status"] for row in evidence["gates"]} == {
        "I1": "PASS", "I2": "PASS", "I3": "PENDING", "I4": "PASS", "I5": "PASS", "I6": "PASS", "I7": "PENDING",
        "I8": "PASS", "I9": "PENDING", "I10": "PENDING", "I11": "PENDING", "I12-a": "PASS", "I12-b": "PASS",
        "I12": "PASS"}
    i3 = next(row for row in evidence["gates"] if row["gate"] == "I3")
    assert i3["parts"] == [{"part": "a", "status": "PASS"}, {"part": "b", "status": "PENDING"}]
    assert intake.allow_list_problems(evidence) == []
    assert [row["positive_rate"] for row in evidence["folds"]["positive_rates"]] == [0.3, 0.2, 0.2, 0.3, 0.3]
    assert all(row["result"] == "PASS" for row in evidence["folds"]["checks"])
    assert intake.CATEGORY_STATEMENT in report
    assert (layout.owner_folder / intake.CATEGORY_RECORD).is_file()
    assert (layout.owner_folder / intake.CONSTANT_RECORD).is_file()
    assert intake.validate(layout) == 0
    assert "src.pipeline.splits" not in sys.modules


def test_the_evidence_records_the_contract_lineage_and_365243_findings(tmp_path, monkeypatch):
    layout = build(tmp_path, monkeypatch)
    assert intake.run(layout, loader_of(), no_violation) == 0
    evidence = evidence_of(layout)
    facts = {fact["fact"]: fact["result"] for fact in evidence["input_contract"]["facts"]}
    assert facts["the positive class is 1"] == "VERIFIED"
    assert set(facts.values()) <= {"VERIFIED", "MATCH"}
    lineage = evidence["input_contract"]["ext_source_lineage"]
    assert lineage["drop_list"] == ["EXT_SOURCE_1", "EXT_SOURCE_2", "EXT_SOURCE_3"]
    assert lineage["derived_from_drop_list"] == [] and lineage["result"] == "VERIFIED"
    assert evidence["input_contract"]["binary_predictors"]["identified"] is False
    affected = evidence["cf_365243"]["affected"]
    assert [item["predictor"] for item in affected] == ["DAYS_EMPLOYED"]
    assert affected[0]["share_of_rows"] == 0.1
    assert [share["share"] for share in affected[0]["share_by_fold"]] == [0.5, 0.0, 0.0, 0.0, 0.0]
    assert [option["option"] for option in evidence["cf_365243"]["options"]] == [
        "keep", "to missing", "missing plus indicator", "keep plus indicator", "fold-fitted clip", "branch-specific"]
    inventory = {row["column"]: row["predictors"] for row in evidence["cf_h_6_r4_inventory"]["inventory"]}
    assert inventory == {"DAYS_EMPLOYED": ["DAYS_EMPLOYED"],
                         "bureau.csv:DAYS_CREDIT_UPDATE": ["BUR_DAYS_CREDIT_UPDATE_MEAN"]}
    assert len(evidence["triage"]["components"]) == 58 and len(evidence["obligations"]) == 8


def test_the_open_record_and_the_outputs_never_hold_the_folder_argument(tmp_path, monkeypatch, capsys):
    layout = build(tmp_path, monkeypatch)
    assert intake.run(layout, loader_of(), no_violation) == 0
    written = (layout.root / intake.EVIDENCE).read_bytes() + (layout.root / intake.REPORT).read_bytes()
    printed = capsys.readouterr()
    for form in (str(layout.owner_folder), str(layout.owner_folder.resolve()), FOLDER_NAME):
        assert form.encode("utf-8") not in written
        assert form not in printed.out + printed.err
    record = evidence_of(layout)["open_record"]
    assert [row for row in record if row["mode"] == "write; no hash"] == [
        {"path": f"<OWNER_FOLDER>/{intake.CATEGORY_RECORD}", "mode": "write; no hash"},
        {"path": f"<OWNER_FOLDER>/{intake.CONSTANT_RECORD}", "mode": "write; no hash"}]
    reads = [row for row in record if row["mode"] != "write; no hash" and not row["path"].startswith("docs/17")
             and row["path"] != intake.EVIDENCE]
    assert all(len(row["sha256"]) == 64 for row in reads)
    paths = [row["path"] for row in reads]
    assert paths[0].endswith("extract.json") and intake.FEATURE_TABLE in paths and intake.SPLITS in paths


def test_the_folder_check_compares_absolute_paths_only(tmp_path):
    folder = tmp_path / "records"
    folder.mkdir()
    assert intake.leaks_folder(folder, f"written to {folder.resolve()}".encode("utf-8"))
    assert not intake.leaks_folder(Path("records"), b"the two Owner-only records")


def test_an_output_holding_the_folder_argument_stops_the_run(tmp_path, monkeypatch):
    layout = build(tmp_path, monkeypatch)
    monkeypatch.setattr(intake, "PUBLICATION_RULE", f"see {layout.owner_folder.resolve()}")
    assert intake.run(layout, loader_of(), no_violation) == 1
    data = (layout.root / intake.EVIDENCE).read_bytes()
    assert json.loads(data)["stop"] == {"point": "C-2", "kind": "the folder argument appears in an output",
                                        "gate": "I9", "status": "FAIL"}
    assert str(layout.owner_folder.resolve()).encode("utf-8") not in data
    assert not (layout.root / intake.REPORT).exists()


def test_the_owner_records_hold_only_their_fixed_fields_and_nothing_of_them_is_published(tmp_path, monkeypatch):
    layout = build(tmp_path, monkeypatch)
    assert intake.run(layout, loader_of(), no_violation) == 0
    category = json.loads((layout.owner_folder / intake.CATEGORY_RECORD).read_text(encoding="utf-8"))
    constant = json.loads((layout.owner_folder / intake.CONSTANT_RECORD).read_text(encoding="utf-8"))
    assert set(category) == {"entries"} and len(category["entries"]) == 8
    assert all(set(item) == {"predictor", "t", "M", "S"} for item in category["entries"])
    assert set(constant) == {"records"} and len(constant["records"]) == 15
    by_case = {(row["fold_train"], row["case"]): row["predictors"] for row in constant["records"]}
    for label in "01234":
        assert by_case[(label, "all_0")] == ["FLAG_ZERO"]
        assert by_case[(label, "all_1")] == ["FLAG_ONE"]
        assert by_case[(label, "no_non_missing")] == ["AMT_EMPTY"]
    evidence = evidence_of(layout)
    assert evidence["constant_columns"] == {"status": intake.CONSTANT_STATUS}
    assert evidence["category_frequency"] == {"status": intake.CATEGORY_STATUS,
                                              "statement": intake.CATEGORY_STATEMENT}
    published = (layout.root / intake.EVIDENCE).read_text(encoding="utf-8") + \
        (layout.root / intake.REPORT).read_text(encoding="utf-8")
    for text in ("FLAG_ZERO", "FLAG_ONE", "AMT_EMPTY", "1–4", "≥ 20", '"t":'):
        assert text not in published


def test_validate_passes_on_the_written_report_and_fails_on_a_changed_one(tmp_path, monkeypatch):
    layout = build(tmp_path, monkeypatch)
    assert intake.run(layout, loader_of(), no_violation) == 0
    assert intake.main(["validate"], base=layout) == 0
    report = layout.root / intake.REPORT
    report.write_text(report.read_text(encoding="utf-8") + "changed\n", encoding="utf-8")
    assert intake.validate(layout) == 1
    assert intake.main(["validate"], base=layout) == 1


def test_validate_without_evidence_exits_3(tmp_path, monkeypatch, capsys):
    layout = build(tmp_path, monkeypatch)
    assert intake.main(["validate"], base=layout) == 3
    assert "error: FileNotFoundError" in capsys.readouterr().err


@pytest.mark.parametrize("pins, expected", [
    ([("a", "1" * 64)], "EQUAL"),
    ([("a", "2" * 64)], "DIFFERENT"),
    ([("b", "1" * 64)], "MISSING"),
    ([("a", "1" * 64), ("a", "1" * 64)], "REPEATED"),
])
def test_pin_results(pins, expected):
    assert intake.pin_result(pins, "a", "1" * 64) == expected


def test_a_different_pin_stops_before_any_further_read(tmp_path, monkeypatch):
    layout = build(tmp_path, monkeypatch)
    pq.write_table(feature_table(target=np.zeros(ROWS, dtype=np.int64)), layout.root / intake.FEATURE_TABLE)

    def loader(root):
        raise AssertionError("the loader must not be called")

    assert intake.run(layout, loader, no_violation) == 1
    assert evidence_of(layout)["stop"] == {"point": "I1", "kind": f"{intake.FEATURE_TABLE}: different", "gate": "I1",
                                           "status": "FAIL"}
    assert not (layout.root / intake.REPORT).exists()
    assert not (layout.owner_folder / intake.CATEGORY_RECORD).exists()


def test_an_extract_that_differs_from_its_record_blocks_the_run(tmp_path, monkeypatch):
    layout = dataclasses.replace(build(tmp_path, monkeypatch), extract_sha256="0" * 64)
    assert intake.run(layout, loader_of(), no_violation) == 2
    assert evidence_of(layout)["stop"] == {"point": "evidence 16 extract",
                                           "kind": "the SHA-256 differs from its record", "gate": "I1",
                                           "status": "BLOCKED"}


def results_of(checks):
    return {row["check"]: row["result"] for row in checks}


@pytest.mark.parametrize("table_ids, member_ids, folds, failing", [
    ([1, 2, 3, 4, 5], [5, 4, 3, 2, 1], [0, 1, 2, 3, 4], set()),
    ([1, 1, 2, 3, 4, 5], [1, 2, 3, 4, 5], [0, 1, 2, 3, 4], {"no duplicate SK_ID_CURR in the feature table"}),
    ([1, 2, 3, 4, 5], [1, 1, 2, 3, 4, 5], [0, 0, 1, 2, 3, 4],
     {"no duplicate SK_ID_CURR in the Development membership"}),
    ([1, 2, 3, 4], [1, 2, 3, 4, 5], [0, 1, 2, 3, 4],
     {"no Development ID missing from the feature table", "equal set sizes, compared internally and never published"}),
    ([1, 2, 3, 4, 5, 6], [1, 2, 3, 4, 5], [0, 1, 2, 3, 4],
     {"no feature-table ID outside the Development membership",
      "equal set sizes, compared internally and never published"}),
    ([1, 2, 3, 4, 5], [1, 2, 3, 4, 5], [0, 1, 2, 3, 3], {"five folds"}),
    ([1, 2, 3, 4, 5], [1, 2, 3, 4, 5], [0, 1, 2, 3], {"every Development ID has one fold", "five folds"}),
])
def test_identifier_checks(table_ids, member_ids, folds, failing):
    checks = intake.identifier_checks(pd.Series(table_ids, dtype="int64"), np.array(member_ids, dtype=np.int64),
                                      np.array(folds, dtype=np.int64))
    assert {check for check, result in results_of(checks).items() if result == "FAIL"} == failing


def test_a_missing_identifier_in_the_feature_table_fails():
    checks = intake.identifier_checks(pd.Series([1.0, None, 3.0]), np.array([1, 2, 3], dtype=np.int64),
                                      np.array([0, 1, 2], dtype=np.int64))
    assert results_of(checks)["no missing SK_ID_CURR in the feature table"] == "FAIL"


def test_a_feature_table_id_outside_the_membership_stops_the_run_without_naming_it(tmp_path, monkeypatch):
    layout = build(tmp_path, monkeypatch)
    keep = IDS != 1049
    assert intake.run(layout, loader_of(IDS[keep], FOLDS[keep]), no_violation) == 1
    data = (layout.root / intake.EVIDENCE).read_bytes()
    stop = json.loads(data)["stop"]
    assert (stop["point"], stop["gate"], stop["status"]) == ("I3", "I3", "FAIL")
    assert "no feature-table ID outside the Development membership" in stop["kind"]
    assert b"1049" not in data
    assert not (layout.owner_folder / intake.CATEGORY_RECORD).exists()


def test_membership_hashes_use_the_canonical_texts():
    hashes = intake.membership_hashes(np.array([3, 1, 2], dtype=np.int64), np.array([0, 1, 2], dtype=np.int64))
    assert hashes == {"development_ids_sha256": hashlib.sha256(b"1\n2\n3\n").hexdigest(),
                      "fold_assignment_sha256": hashlib.sha256(b"1,1\n2,2\n3,0\n").hexdigest()}


def test_the_ext_source_lineage_passes(monkeypatch):
    monkeypatch.setattr(intake, "EXPECTED", EXPECTED)
    status, record = intake.ext_source_lineage(intake.contract_view(contract()))
    assert status == "PASS" and record["result"] == "VERIFIED"
    assert record["drop_list"] == ["EXT_SOURCE_1", "EXT_SOURCE_2", "EXT_SOURCE_3"]
    assert record["derived_from_drop_list"] == []


@pytest.mark.parametrize("extra", [
    entry("EXT_MEAN", sources=["EXT_SOURCE_1"], raw=False, transform="aggregate.mean"),
    entry("EXT_MAX", sources=[], derived=["EXT_SOURCE_2 max"], raw=False, transform="aggregate.max"),
])
def test_an_eligible_predictor_derived_from_ext_source_fails_the_lineage(monkeypatch, extra):
    monkeypatch.setattr(intake, "EXPECTED", EXPECTED)
    status, record = intake.ext_source_lineage(intake.contract_view(contract(contract_entries() + [extra])))
    assert status == "FAIL" and record["result"] == "CONTRADICTED"
    assert record["derived_from_drop_list"] == [extra["name"]]


def test_a_different_drop_list_or_an_unknown_lineage_blocks(monkeypatch):
    monkeypatch.setattr(intake, "EXPECTED", EXPECTED)
    entries = [item for item in contract_entries() if item["name"] != "EXT_SOURCE_3"]
    assert intake.ext_source_lineage(intake.contract_view(contract(entries)))[1]["result"] == "DIFFERENT"
    unknown = contract_entries() + [entry("AGG_UNKNOWN", sources=[], raw=False, transform="aggregate.sum")]
    status, record = intake.ext_source_lineage(intake.contract_view(contract(unknown)))
    assert status == "BLOCKED" and record["result"] == "UNVERIFIABLE"


def test_a_missing_lineage_field_blocks_the_input_contract():
    entries = contract_entries()
    del named(entries, "EXT_SOURCE_1")["derived_from"]
    with pytest.raises(intake.Stop) as stop:
        intake.contract_view(contract(entries))
    assert (stop.value.gate, stop.value.status, stop.value.kind) == (
        "I2", "BLOCKED", "entries.derived_from: missing or of another type")
    broken = contract()
    del broken["header"]["policies"]["value_365243"]
    with pytest.raises(intake.Stop) as stop:
        intake.contract_view(broken)
    assert stop.value.kind == "header.policies: not the expected keys"


def test_lineage_columns_read_source_columns_and_derived_elements():
    item = entry("X", sources=["bureau.csv:AMT_X"], raw=False,
                 derived=["POS_CASH_balance.csv:CNT_X max per SK_ID_PREV", "bureau.csv rows", "EXT_SOURCE_1 mean"])
    assert intake.lineage_columns(item) == {"bureau.csv:AMT_X", "POS_CASH_balance.csv:CNT_X", "EXT_SOURCE_1"}
    assert intake.mentions(item, "AMT_X") and intake.mentions(item, "bureau.csv:AMT_X")
    assert not intake.mentions(item, "previous_application.csv:AMT_X")


def test_the_binary_predictor_record_when_absent_and_when_present():
    absent = intake.binary_record(intake.contract_view(contract()))
    assert absent["identified"] is False and absent["predictors"] == []
    assert "categories is null for every predictor" in absent["statement"]
    entries = contract_entries()
    named(entries, "FLAG_ZERO")["categories"] = [0, 1]
    present = intake.binary_record(intake.contract_view(contract(entries)))
    assert present["identified"] is True and present["predictors"] == ["FLAG_ZERO"]


def test_input_contract_facts_report_differences_and_contradictions(monkeypatch):
    monkeypatch.setattr(intake, "EXPECTED", EXPECTED)
    assert intake.facts_status(intake.input_contract_facts(intake.contract_view(contract()))) == "PASS"
    monkeypatch.setattr(intake, "EXPECTED", {**EXPECTED, "predictors": 12})
    assert intake.facts_status(intake.input_contract_facts(intake.contract_view(contract()))) == "BLOCKED"
    monkeypatch.setattr(intake, "EXPECTED", EXPECTED)
    facts = intake.input_contract_facts(intake.contract_view(contract(contract_entries() + [
        entry("CODE_GENDER", dtype="string")])))
    assert {fact["fact"]: fact["result"] for fact in facts}["CODE_GENDER is not a predictor"] == "CONTRADICTED"
    assert intake.facts_status(facts) == "FAIL"


@pytest.mark.parametrize("values, result", [
    ([0, 1, 1], "VERIFIED"),
    ([0, 1, None], "CONTRADICTED"),
    ([0, 2], "CONTRADICTED"),
    ([0, 0], "CONTRADICTED"),
])
def test_the_positive_class_fact(values, result):
    assert intake.positive_class_fact(pd.Series(values))["result"] == result


def test_a_target_outside_0_and_1_fails_the_input_contract(tmp_path, monkeypatch):
    layout = build(tmp_path, monkeypatch, table=feature_table(target=(np.arange(ROWS) % 3).astype(np.int64)))
    assert intake.run(layout, loader_of(), no_violation) == 1
    stop = evidence_of(layout)["stop"]
    assert (stop["point"], stop["gate"], stop["status"]) == ("I2", "I2", "FAIL")


def test_an_open_outside_the_allow_list_raises(tmp_path, monkeypatch):
    layout = build(tmp_path, monkeypatch)
    other = layout.root / "docs" / "other.json"
    other.write_text("{}", encoding="utf-8")
    opener = intake.Opener(layout)
    attempts = (lambda: opener.read(other), lambda: opener.hash_only("docs/other.json"),
                lambda: opener.write_output("docs/other.md", b"x"),
                lambda: opener._open(other, "rb", [layout.root / intake.FROZEN_CONTRACT]))
    for attempt in attempts:
        with pytest.raises(intake.Stop) as stop:
            attempt()
        assert (stop.value.gate, stop.value.status) == ("I9", "FAIL")
    assert opener.record == []
    assert not (layout.root / "docs" / "other.md").exists()


def test_an_owner_record_is_never_overwritten_or_written_inside_a_forbidden_folder(tmp_path, monkeypatch):
    layout = build(tmp_path, monkeypatch)
    opener = intake.Opener(layout)
    opener.write_owner_record("record.json", b"{}")
    with pytest.raises(intake.Refused) as refused:
        opener.write_owner_record("record.json", b"[]")
    assert refused.value.kind == "target: the record already exists"
    assert (layout.owner_folder / "record.json").read_bytes() == b"{}"
    for folder, kind in ((layout.root / "inside", "folder: inside the repository"),
                         (layout.records_dir / "inside", "folder: inside the implementer's records folder")):
        folder.mkdir()
        other = intake.Opener(dataclasses.replace(layout, owner_folder=folder))
        with pytest.raises(intake.Refused) as refused:
            other.write_owner_record("record.json", b"{}")
        assert refused.value.kind == kind
        assert not (folder / "record.json").exists()


def test_constant_column_cases_are_found_per_fold_train():
    folds = np.array([0, 1, 2, 3, 4] * 4)
    table = pa.table({
        "ALL0": pa.array(np.zeros(20)),
        "ALL1": pa.array(np.ones(20)),
        "EMPTY": pa.array([None] * 20, pa.float64()),
        "SPARSE": pa.array([5.0 if fold == 2 else None for fold in folds], pa.float64()),
        "MIXED": pa.array([0.0, 1.0] * 10),
        "ZERO_NAN": pa.array([0.0 if k % 2 else None for k in range(20)], pa.float64()),
    })
    numeric = ["ALL0", "ALL1", "EMPTY", "SPARSE", "MIXED", "ZERO_NAN"]
    records = intake.constant_column_cases(table, numeric, folds)
    by_case = {(row["fold_train"], row["case"]): (row["count"], row["predictors"]) for row in records}
    for label in "01234":
        assert by_case[(label, "all_0")] == (2, ["ALL0", "ZERO_NAN"])
        assert by_case[(label, "all_1")] == (1, ["ALL1"])
        assert by_case[(label, "no_non_missing")] == ((2, ["EMPTY", "SPARSE"]) if label == "2" else (1, ["EMPTY"]))
    assert intake.constant_schema_problem(records, numeric, list("01234")) == ""


def test_category_frequency_counts_the_categories_below_each_threshold():
    folds = np.repeat(np.arange(5), 12)
    q_counts = [1, 2, 3, 2, 3]
    edge = ["q" if j < q_counts[k] else "big" for k in range(5) for j in range(12)]
    missing = [None if j % 2 else "z" for _ in range(5) for j in range(12)]
    dictionary = pa.DictionaryArray.from_arrays(pa.array([j % 2 for j in range(60)], pa.int32()),
                                                pa.array(["a", "b", "c"]))
    table = pa.table({"EDGE": pa.array(edge), "ONE": pa.array(["same"] * 60), "MISS": pa.array(missing, pa.string()),
                      "DICT": dictionary})
    strings = ["EDGE", "ONE", "MISS", "DICT"]
    entries = intake.category_frequency(table, strings, folds)
    got = {(item["predictor"], item["t"]): (item["M"], item["S"]) for item in entries}
    assert got[("EDGE", 10)] == ("1–4", "differs")
    assert got[("EDGE", 50)] == ("1–4", "same")
    assert got[("ONE", 10)] == ("0", "same") and got[("ONE", 50)] == ("1–4", "same")
    assert got[("MISS", 10)] == ("0", "same") and got[("MISS", 50)] == ("1–4", "same")
    assert got[("DICT", 10)] == ("0", "same") and got[("DICT", 500)] == ("1–4", "same")
    assert intake.category_schema_problem(entries, strings) == ""
    assert [intake.class_of(n) for n in (0, 1, 4, 5, 19, 20)] == ["0", "1–4", "1–4", "5–19", "5–19", "≥ 20"]


@pytest.mark.parametrize("entries, problem", [
    ([{"predictor": "A", "t": 10, "M": "0", "S": "same", "count": 3}],
     "fields: an entry holds a field outside predictor, t, M and S"),
    ([{"predictor": "B", "t": 10, "M": "0", "S": "same"}], "predictor: not a string predictor of the frozen contract"),
    ([{"predictor": "A", "t": 20, "M": "0", "S": "same"}], "t: not a candidate threshold"),
    ([{"predictor": "A", "t": 10, "M": "7", "S": "same"}], "M: not a class"),
    ([{"predictor": "A", "t": 10, "M": "0", "S": "x"}], "S: neither same nor differs"),
    ([{"predictor": "A", "t": 10, "M": "0", "S": "same"}], "entries: not one entry per string predictor and threshold"),
])
def test_the_category_record_schema(entries, problem):
    assert intake.category_schema_problem(entries, ["A"]) == problem


def test_a_reserved_token_flag_is_one_yes_or_no_per_string_predictor():
    table = pa.table({"S1": pa.array(["x", "__RARE__", None]), "S2": pa.array(["x", "y", None])})
    assert intake.token_flags(table, ["S1", "S2"])["flags"] == [
        {"predictor": "S1", "reserved_token_present": True}, {"predictor": "S2", "reserved_token_present": False}]


def test_the_365243_scan_records_evidence_and_chooses_no_handling(monkeypatch):
    monkeypatch.setattr(intake, "OFFICIAL_DESCRIPTIONS", DESCRIPTIONS)
    folds = np.array([0, 1, 2, 3, 4] * 2)
    table = pa.table({
        "DAYS_EMPLOYED": pa.array([365243, -1, -2, -3, -4, 365243, -6, -7, -8, -9], pa.int64()),
        "NONE": pa.array(np.arange(10.0)),
        "EVERY": pa.array([365243] * 10, pa.int64()),
        "WITH_NAN": pa.array([365243.0, None, 1.0, None, 2.0, 3.0, 4.0, 5.0, 6.0, 7.0], pa.float64()),
    })
    by_name = {name: entry(name) for name in ("DAYS_EMPLOYED", "NONE", "EVERY", "WITH_NAN")}
    affected = intake.scan_365243(table, list(by_name), folds, by_name)
    got = {item["predictor"]: item for item in affected}
    assert list(got) == ["DAYS_EMPLOYED", "EVERY", "WITH_NAN"]
    assert got["DAYS_EMPLOYED"]["share_of_rows"] == 0.2
    assert [share["share"] for share in got["DAYS_EMPLOYED"]["share_by_fold"]] == [1.0, 0.0, 0.0, 0.0, 0.0]
    assert got["EVERY"]["share_of_rows"] == 1.0
    assert (got["WITH_NAN"]["share_of_rows"], got["WITH_NAN"]["share_missing"]) == (0.1, 0.2)
    assert all("handling" not in key for item in affected for key in item)
    assert got["DAYS_EMPLOYED"]["official_descriptions"] == [
        {"column": "DAYS_EMPLOYED", "text": "synthetic description", "source": "synthetic source"}]
    assert intake.check_365243(affected)[0] == "BLOCKED"
    assert intake.check_365243([got["DAYS_EMPLOYED"]]) == ("PASS", "")


def test_a_missing_official_description_blocks_before_any_owner_record(tmp_path, monkeypatch):
    layout = build(tmp_path, monkeypatch)
    monkeypatch.setattr(intake, "OFFICIAL_DESCRIPTIONS", {})
    assert intake.run(layout, loader_of(), no_violation) == 2
    stop = evidence_of(layout)["stop"]
    assert (stop["point"], stop["gate"], stop["status"]) == ("I6", "I6", "BLOCKED")
    assert not (layout.owner_folder / intake.CATEGORY_RECORD).exists()
    assert not (layout.owner_folder / intake.CONSTANT_RECORD).exists()


def test_the_triage_is_complete_and_keeps_every_recorded_state():
    assert len(intake.TRIAGE) == 58 and {row[2] for row in intake.TRIAGE} <= {"T1", "T2", "T3", "T4"}
    components = [(item["cf_id"], part["name"], part["state"]) for item in closure_items()
                  for part in item["components"]]
    status, record = intake.triage(components, intake.TRIAGE)
    assert status == "PASS" and record["complete"] and record["states_unchanged"]
    assert len(record["components"]) == 58
    assert intake.triage(components + [("CF-X", "new part", UNRESOLVED)], intake.TRIAGE)[0] == "BLOCKED"
    first = intake.TRIAGE[0][:2]
    changed = [(cf_id, name, "RESOLVED" if (cf_id, name) == first else state) for cf_id, name, state in components]
    assert intake.triage(changed, intake.TRIAGE)[0] == "FAIL"
    absent = [row for row in components if row[:2] != first]
    assert intake.triage(absent, intake.TRIAGE)[0] == "FAIL"


def test_the_obligation_rows_are_complete():
    status, rows = intake.check_obligations(intake.OBLIGATIONS)
    assert status == "PASS" and len(rows) == 8
    assert intake.check_obligations(intake.OBLIGATIONS[:7])[0] == "BLOCKED"
    broken = [dict(row) for row in intake.OBLIGATIONS]
    broken[0]["receiving_step"] = " "
    assert intake.check_obligations(broken)[0] == "BLOCKED"


@pytest.mark.parametrize("evidence", [
    {"folds": {"development_rows": 5}},
    {"cf_365243": {"affected": [{"predictor": "X", "share_of_rows": 0.123456}]}},
    {"token_flags": {"flags": [{"predictor": "X", "category_counts": {"a": 3}}]}},
    {"category_frequency": {"band_counts": [1, 2]}},
    {"category_frequency": {"share_class": "0.1–1 %"}},
    {"run": {"status": 3}},
    {"folds": {"positive_rates": [{"fold_label": "0", "positive_rate": 1.5}]}},
    {"pins": [{"path": "x", "sha256": "y", "rows": "3"}]},
])
def test_the_publication_allow_list_rejects_counts_unrounded_shares_and_classes(evidence):
    assert intake.allow_list_problems(evidence)


def test_the_publication_allow_list_accepts_rounded_rates_hashes_statuses_and_text():
    rates = [{"fold_label": "0", "positive_rate": 0.25}, {"fold_label": "1", "positive_rate": "< 0.0001"}]
    evidence = {"step": "STEP 3.1", "folds": {"positive_rates": rates, "development_ids_sha256": "a" * 64},
                "token_flags": {"flags": [{"predictor": "X", "reserved_token_present": False}]}}
    assert intake.allow_list_problems(evidence) == []


def test_rates_are_rounded_to_four_decimals():
    assert intake.rounded(0.123456) == 0.1235
    assert intake.rounded(0.00004) == "< 0.0001"
    assert intake.rounded(0) == 0.0 and intake.rounded(1) == 1.0


def test_a_field_outside_the_allow_list_stops_the_run_before_the_evidence_is_written(tmp_path, monkeypatch):
    layout = build(tmp_path, monkeypatch)
    original = intake.token_flags
    monkeypatch.setattr(intake, "token_flags", lambda table, strings: {**original(table, strings), "count": 2})
    assert intake.run(layout, loader_of(), no_violation) == 1
    stop = evidence_of(layout)["stop"]
    assert (stop["gate"], stop["status"]) == ("I8", "FAIL")
    assert not (layout.root / intake.REPORT).exists()


def test_a_category_record_that_fails_its_schema_is_not_written(tmp_path, monkeypatch):
    layout = build(tmp_path, monkeypatch)
    monkeypatch.setattr(intake, "category_frequency", lambda table, strings, folds: [
        {"predictor": "NAME_A", "t": 10, "M": "0", "S": "same", "count": 7}])
    assert intake.run(layout, loader_of(), no_violation) == 2
    assert evidence_of(layout)["stop"] == {"point": "A.10",
                                           "kind": "fields: an entry holds a field outside predictor, t, M and S",
                                           "gate": "I12-a", "status": "BLOCKED"}
    assert not (layout.owner_folder / intake.CATEGORY_RECORD).exists()
    assert not (layout.root / intake.REPORT).exists()


def test_a_constant_record_that_fails_its_schema_stops_the_run(tmp_path, monkeypatch):
    layout = build(tmp_path, monkeypatch)
    monkeypatch.setattr(intake, "constant_column_cases", lambda table, numeric, folds: [
        {"fold_train": "0", "case": "all_0", "count": 2, "predictors": ["FLAG_ZERO"]}])
    assert intake.run(layout, loader_of(), no_violation) == 2
    assert evidence_of(layout)["stop"] == {"point": "A.14: STOPPED",
                                           "kind": "count: does not equal the number of predictors", "gate": "",
                                           "status": "BLOCKED"}
    assert (layout.owner_folder / intake.CATEGORY_RECORD).exists()
    assert not (layout.owner_folder / intake.CONSTANT_RECORD).exists()


def test_a_loader_error_records_only_the_exception_class(tmp_path, monkeypatch, capsys):
    layout = build(tmp_path, monkeypatch)

    def loader(root):
        raise ValueError(SECRET)

    assert intake.run(layout, loader, no_violation) == 3
    data = (layout.root / intake.EVIDENCE).read_bytes()
    assert json.loads(data)["stop"] == {"point": "load_development", "kind": "ValueError", "gate": "",
                                        "status": "ERROR"}
    printed = capsys.readouterr()
    assert SECRET.encode("utf-8") not in data and SECRET not in printed.out + printed.err


def test_a_static_scan_violation_stops_the_run(tmp_path, monkeypatch):
    layout = build(tmp_path, monkeypatch)
    assert intake.run(layout, loader_of(), lambda root: ["scripts/phase3_intake.py: synthetic violation"]) == 1
    assert evidence_of(layout)["stop"] == {"point": "static scan", "kind": "a new file has a static-scan violation",
                                           "gate": "I9", "status": "FAIL"}


@pytest.mark.parametrize("argv", [
    [], ["unknown"], ["run"], ["run", "--help"], ["--help"], ["run", "--owner-folder"], ["validate", "--extra"],
    ["run", "--owner", "x"],
])
def test_invalid_arguments_exit_3_and_write_nothing(tmp_path, monkeypatch, argv):
    layout = build(tmp_path, monkeypatch)
    assert intake.main(argv, base=layout, loader=loader_of(), scanner=no_violation) == 3
    assert not (layout.root / intake.EVIDENCE).exists()


def test_an_invalid_owner_folder_exits_3_and_writes_nothing(tmp_path, monkeypatch):
    layout = build(tmp_path, monkeypatch)
    inside_root, inside_records = layout.root / "inside", layout.records_dir / "inside"
    inside_root.mkdir()
    inside_records.mkdir()
    for folder in (tmp_path / "missing", inside_root, inside_records, layout.root / intake.FEATURE_TABLE):
        assert intake.main(["run", "--owner-folder", str(folder)], base=layout, loader=loader_of(),
                           scanner=no_violation) == 3
        assert not (layout.root / intake.EVIDENCE).exists()


def test_a_run_through_main_exits_0(tmp_path, monkeypatch):
    layout = build(tmp_path, monkeypatch)
    assert intake.main(["run", "--owner-folder", str(layout.owner_folder)], base=layout, loader=loader_of(),
                       scanner=no_violation) == 0


def test_an_interruption_exits_3_and_writes_nothing(tmp_path, monkeypatch):
    layout = build(tmp_path, monkeypatch)

    def loader(root):
        raise KeyboardInterrupt

    assert intake.main(["run", "--owner-folder", str(layout.owner_folder)], base=layout, loader=loader,
                       scanner=no_violation) == 3
    assert not (layout.root / intake.EVIDENCE).exists()


def test_an_unhandled_error_exits_3_with_the_class_only(tmp_path, monkeypatch, capsys):
    layout = build(tmp_path, monkeypatch)

    def scanner(root):
        raise RuntimeError(SECRET)

    assert intake.main(["run", "--owner-folder", str(layout.owner_folder)], base=layout, loader=loader_of(),
                       scanner=scanner) == 3
    data = (layout.root / intake.EVIDENCE).read_bytes()
    assert json.loads(data)["stop"] == {"point": "static scan", "kind": "RuntimeError", "gate": "",
                                        "status": "ERROR"}
    printed = capsys.readouterr()
    assert SECRET.encode("utf-8") not in data and SECRET not in printed.out + printed.err


def test_exit_code_precedence_and_the_parts_rule():
    assert intake.exit_code(["PASS", "BLOCKED", "FAIL"]) == 1
    assert intake.exit_code(["PASS", "BLOCKED"]) == 2
    assert intake.exit_code(["PASS"]) == 0
    assert intake.combine(["PASS", "PENDING"]) == "PENDING"
    assert intake.combine(["PENDING", "BLOCKED"]) == "BLOCKED"
    assert intake.combine(["BLOCKED", "FAIL"]) == "FAIL"
    assert intake.combine(["PASS", "PASS"]) == "PASS"
