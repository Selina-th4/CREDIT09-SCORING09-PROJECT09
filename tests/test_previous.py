import dataclasses
import importlib.util
import math

import numpy as np
import pyarrow as pa
import pyarrow.compute as pc
import pytest

from src import config
from src.features import previous
from src.paths import PROJECT_ROOT
from src.pipeline import evidence as ev
from src.pipeline import regression as rg
from src.pipeline import splits

ID = config.ID_COLUMN
LOAN = previous.LOAN
VOCAB = {col: ["XNA", "Other"] for col in previous.CATEGORY_COLUMNS}
VOCAB["NAME_CONTRACT_STATUS"] = ["Approved", "Refused"]
NAN = float("nan")


def _stat(path):
    # Metadata only: the real sealed files are never opened by the tests.
    if not path.exists():
        return None
    s = path.stat()
    return s.st_size, s.st_mtime_ns, s.st_ino


@pytest.fixture(autouse=True)
def real_seal_untouched():
    rels = (*splits.artifact_paths(), splits.SEAL_EVIDENCE_REL)
    before = ([_stat(PROJECT_ROOT / r) for r in rels], splits.sealed_file_stats(PROJECT_ROOT))
    yield
    assert ([_stat(PROJECT_ROOT / r) for r in rels], splits.sealed_file_stats(PROJECT_ROOT)) == before


def _rows(rows):
    columns = {c: [] for c in previous.COLUMNS}
    defaults = {c: "XNA" for c in previous.CATEGORY_COLUMNS}
    defaults.update({c: NAN for c in (*previous.MONETARY, "CNT_PAYMENT", "RATE_DOWN_PAYMENT")})
    defaults["DAYS_DECISION"] = -10
    for row in rows:
        for c in columns:
            columns[c].append(row.get(c, defaults.get(c)))
    types = {c: pa.int64() for c in (ID, LOAN, "DAYS_DECISION")}
    types.update({c: pa.string() for c in previous.CATEGORY_COLUMNS})
    return pa.table({c: pa.array(v, types.get(c, pa.float64()), from_pandas=True) for c, v in columns.items()})


SMALL = _rows([
    {ID: 1, LOAN: 11, "AMT_CREDIT": 100.0, "AMT_APPLICATION": 0.0, "AMT_DOWN_PAYMENT": -1.0, "DAYS_DECISION": -300,
     "NAME_CONTRACT_STATUS": "Approved"},
    {ID: 1, LOAN: 12, "AMT_CREDIT": 0.0, "AMT_APPLICATION": 50.0, "DAYS_DECISION": -100,
     "NAME_CONTRACT_STATUS": "Canceled", "NAME_TYPE_SUITE": "Other"},
    {ID: 1, LOAN: 13, "DAYS_DECISION": -50, "NAME_CONTRACT_STATUS": None, "NAME_TYPE_SUITE": None},
    {ID: 2, LOAN: 21, "CNT_PAYMENT": 12.0, "RATE_DOWN_PAYMENT": 0.1, "NAME_CONTRACT_STATUS": "Refused"},
    {ID: 99, LOAN: 991, "AMT_CREDIT": 1.0},
])


def _missing(value):
    return value is None or (isinstance(value, float) and math.isnan(value))


def _row(table, customer):
    return {k: v[0] for k, v in table.filter(pc.equal(table.column(ID), customer)).to_pydict().items()}


def _script():
    spec = importlib.util.spec_from_file_location("aggregate_previous", PROJECT_ROOT / "scripts/aggregate_previous.py")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def _canonical_equal(a, b):
    return not splits.canonical_problems(a, b.replace_schema_metadata(None))


def test_families_match_hand_computation():
    out = previous.build_previous(SMALL, [1, 2, 3], VOCAB)
    assert out.column(ID).to_pylist() == [1, 2, 3]
    one = _row(out, 1)
    assert one["PREV_ROW_COUNT"] == 3 and one["PREV_PRESENT"] == 1
    assert one["PREV_AMT_CREDIT_SUM"] == 100.0 and one["PREV_AMT_CREDIT_MEAN"] == 50.0
    assert one["PREV_AMT_CREDIT_MIN"] == 0.0 and one["PREV_AMT_CREDIT_MAX"] == 100.0
    # Zeros and negative values are aggregated as recorded.
    assert one["PREV_AMT_APPLICATION_MIN"] == 0.0 and one["PREV_AMT_APPLICATION_MAX"] == 50.0
    assert one["PREV_AMT_DOWN_PAYMENT_SUM"] == -1.0 and one["PREV_AMT_DOWN_PAYMENT_MIN"] == -1.0
    assert one["PREV_DAYS_DECISION_MIN"] == -300.0 and one["PREV_DAYS_DECISION_MAX"] == -50.0
    assert one["PREV_DAYS_DECISION_MEAN"] == -150.0
    two = _row(out, 2)
    assert two["PREV_CNT_PAYMENT_MIN"] == 12.0 and two["PREV_RATE_DOWN_PAYMENT_MAX"] == 0.1
    assert two["PREV_NAME_CONTRACT_STATUS_REFUSED_COUNT"] == 1
    assert 99 not in out.column(ID).to_pylist()


def test_known_missing_and_unlisted_codes():
    one = _row(previous.build_previous(SMALL, [1], VOCAB), 1)
    assert one["PREV_NAME_CONTRACT_STATUS_APPROVED_COUNT"] == 1
    assert one["PREV_NAME_CONTRACT_STATUS_REFUSED_COUNT"] == 0
    assert one["PREV_NAME_CONTRACT_STATUS_UNLISTED_COUNT"] == 1
    # The missing code is counted nowhere: three rows, two counted codes.
    status = [n for n in one if n.startswith("PREV_NAME_CONTRACT_STATUS_")]
    assert sum(one[n] for n in status) == 2
    assert one["PREV_NAME_TYPE_SUITE_XNA_COUNT"] == 1 and one["PREV_NAME_TYPE_SUITE_OTHER_COUNT"] == 1
    assert one["PREV_NAME_TYPE_SUITE_UNLISTED_COUNT"] == 0


def test_no_rows_and_all_missing_values():
    out = previous.build_previous(SMALL, [1, 2, 3], VOCAB)
    two, three = _row(out, 2), _row(out, 3)
    # Source rows whose values are all missing give a missing aggregate, like no rows at all; a sum is never 0 then.
    assert _missing(two["PREV_AMT_ANNUITY_SUM"]) and _missing(two["PREV_AMT_ANNUITY_MEAN"])
    assert _missing(two["PREV_AMT_CREDIT_MAX"])
    assert three["PREV_ROW_COUNT"] == 0 and three["PREV_PRESENT"] == 0
    assert three["PREV_NAME_CONTRACT_STATUS_UNLISTED_COUNT"] == 0
    assert _missing(three["PREV_AMT_CREDIT_SUM"]) and _missing(three["PREV_DAYS_DECISION_MEAN"])
    numeric = [s["name"] for s in previous.feature_specs(VOCAB) if s["how"][0] == "value"]
    assert all(_missing(three[n]) for n in numeric)


def test_no_fan_out_and_every_row_counted_once():
    out = previous.build_previous(SMALL, [1, 2, 3], VOCAB)
    assert out.num_rows == 3 and len(set(out.column(ID).to_pylist())) == 3
    members = SMALL.filter(pc.is_in(SMALL.column(ID), value_set=pa.array([1, 2, 3])))
    assert sum(out.column("PREV_ROW_COUNT").to_pylist()) == members.num_rows
    for col in previous.CATEGORY_COLUMNS:
        names = [n for n in out.column_names if n.startswith(f"PREV_{col}_")]
        missing = pc.sum(pc.is_null(members.column(col))).as_py()
        assert sum(sum(out.column(n).to_pylist()) for n in names) == members.num_rows - missing


def test_chunk_size_and_row_order_invariance():
    full = previous.build_previous(SMALL, [1, 2, 3], VOCAB)
    shuffled = SMALL.take(np.random.default_rng(42).permutation(SMALL.num_rows))
    for size in (1, 2, 1000):
        assert splits.canonical_sha256(previous.build_previous(shuffled, [3, 1, 2], VOCAB, size)) == \
            splits.canonical_sha256(full)


@pytest.mark.parametrize("loans", [[11, 11], [11, None]])
def test_loan_key_must_be_unique_and_present(loans):
    rows = _rows([{ID: 1, LOAN: loans[0]}, {ID: 2, LOAN: loans[1]}])
    with pytest.raises(ValueError, match="unique, non-null"):
        previous.build_previous(rows, [1, 2], VOCAB)
    assert not _script().loan_key_unique(rows)


def test_only_the_listed_columns_are_read():
    extra = SMALL.append_column("DAYS_FIRST_DUE", pa.array([365243.0] * SMALL.num_rows))
    extra = extra.append_column("SELLERPLACE_AREA", pa.array([-1] * SMALL.num_rows, pa.int64()))
    assert splits.canonical_sha256(previous.build_previous(extra, [1, 2, 3], VOCAB)) == \
        splits.canonical_sha256(previous.build_previous(SMALL, [1, 2, 3], VOCAB))
    script = _script()
    assert not set(previous.COLUMNS) & set(script.EXCLUDED_COLUMNS + script.NOT_BUILT_COLUMNS)
    assert script.read_problems(script.staging_reference()) == []


def test_reference_oracle_agrees_and_catches_a_dropped_unlisted_code():
    script = _script()
    out = previous.build_previous(SMALL, [1, 2, 3], VOCAB)
    reference = pa.Table.from_pandas(script.reference_previous(SMALL.to_pandas(), np.array([1, 2, 3]), VOCAB),
                                     preserve_index=False)
    assert _canonical_equal(out, reference)
    name = "PREV_NAME_CONTRACT_STATUS_UNLISTED_COUNT"
    dropped = out.set_column(out.schema.get_field_index(name), name, pa.array([0, 0, 0], pa.int64()))
    assert not _canonical_equal(dropped, reference)


def test_schema_matches_the_independent_column_list():
    script = _script()
    vocab = previous.vocabularies(ev.read_json(PROJECT_ROOT / script.VOCABULARY_EVIDENCE_REL))
    names = [ID, *[s["name"] for s in previous.feature_specs(vocab)]]
    assert names == script.expected_columns(vocab)[script.BLOCK]
    assert len(names) == script.EXPECTED_COLUMN_COUNT
    assert names[:3] == [ID, "PREV_ROW_COUNT", "PREV_PRESENT"]


def test_the_label_is_never_read():
    for rel in _script().FEATURE_SOURCES:
        source = (PROJECT_ROOT / rel).read_text(encoding="utf-8")
        assert config.TARGET_COLUMN not in source and "TARGET" not in source


def test_provenance_covers_every_assessment_once_with_no_audit_record():
    script = _script()
    vocab = previous.vocabularies(ev.read_json(PROJECT_ROOT / script.VOCABULARY_EVIDENCE_REL))
    contract, provenance, audit = script.leakage_section(vocab)
    assert script.leakage_ok(contract, provenance, audit)
    cov = provenance["coverage"]
    assert (cov["expected"], cov["feature_level"], cov["block_level"]) == (20, 8, 12)
    assert audit["records"] == []
    roles = {s["key"].split(":")[1]: s["role"] for s in provenance["structural"][script.BLOCK]}
    assert roles == {LOAN: "entity identification",
                     **{c: script.EXCLUDED_ROLE for c in script.EXCLUDED_COLUMNS if c != "SELLERPLACE_AREA"}}
    entries = {e["name"]: e for e in contract["entries"][script.BLOCK]}
    assert [a["assessment_id"] for a in entries["PREV_DAYS_DECISION_MEAN"]["leakage"]["direct"]] == [
        "CS-09.C1.OUTCOME", "CS-09.C1.AVAILABILITY", "CS-11.C1.OUTCOME", "CS-11.C1.AVAILABILITY"]
    assert entries["PREV_AMT_CREDIT_SUM"]["leakage"]["direct"] == previous.fc.NO_STATUS


def test_an_excluded_column_without_its_block_record_fails_coverage():
    script = _script()
    vocab = previous.vocabularies(ev.read_json(PROJECT_ROOT / script.VOCABULARY_EVIDENCE_REL))
    contract, provenance, audit = script.leakage_section(vocab)
    structural = [s for s in provenance["structural"][script.BLOCK] if not s["key"].endswith("DAYS_TERMINATION")]
    by_column = previous.la.table_assessments(ev.read_json(PROJECT_ROOT / script.LEAKAGE_EVIDENCE_REL),
                                              (previous.PREVIOUS,))
    entries = contract["entries"][script.BLOCK]
    assert script.excluded_problems(by_column, entries, structural)
    broken = dict(provenance, coverage=dict(previous.la.inheritance_coverage(by_column, entries, structural)))
    assert broken["coverage"]["missing"] == ["CS-11.C5.AVAILABILITY", "CS-11.C5.OUTCOME"]
    assert not script.leakage_ok(contract, broken, audit)


def test_counts_are_never_missing_and_value_aggregates_have_no_source_rows():
    script = _script()
    vocab = previous.vocabularies(ev.read_json(PROJECT_ROOT / script.VOCABULARY_EVIDENCE_REL))
    entries = previous.contract_entries(vocab, {})
    assert previous.fc.validate(entries) == []
    for e in entries[1:]:
        assert e["kind"] == "predictor" and e["is_raw_input"] is False
        assert e["grain_path"] == [LOAN, ID] and e["ablation_groups"] == ["A", "B", "C", "D"]
        counted = e["name"].endswith("_COUNT") or e["name"] == "PREV_PRESENT"
        assert e["missing_semantics"] == ("NOT_APPLICABLE" if counted else "NO_SOURCE_ROWS")
        assert e["dtype"] == ("int64" if counted else "double")


def _membership(root, n=200):
    rng = np.random.default_rng(5)
    ids = np.arange(1000, 1000 + n, dtype=np.int64)
    frame = pa.table({ID: ids, config.TARGET_COLUMN: (rng.random(n) < 0.2).astype(np.int64)}).to_pandas()
    split = splits.make_split(frame)
    splits.write_artifacts(root, split, {"path": "source.parquet", "sha256": "0" * 64})
    ev.write_json(root / splits.SEAL_EVIDENCE_REL,
                  {"membership": {"hashes": splits.membership_hashes(split)}, **splits.seal_record(root)})
    return ids


def _synthetic(ids, seed=9):
    rng = np.random.default_rng(seed)
    rows = []
    loan = 1
    for customer in [*ids[::2], 5, 6]:
        for _ in range(int(rng.integers(1, 4))):
            rows.append({ID: int(customer), LOAN: loan, "AMT_CREDIT": float(rng.normal(100, 10)),
                         "DAYS_DECISION": int(rng.integers(-900, -1)),
                         "NAME_CONTRACT_STATUS": "Approved" if rng.random() < 0.8 else "Unused offer"})
            loan += 1
    return _rows(rows)


def _expected():
    return [ID, *[s["name"] for s in previous.feature_specs(VOCAB)]]


def _build(rows, ids):
    return previous.build_previous(rows, ids, VOCAB)


def test_routing_passes_three_layers_and_counts_orphan_customers(tmp_path):
    ids = _membership(tmp_path)
    rows = _synthetic(ids)
    covered = len(set(rows.column(ID).to_pylist()) & set(ids.tolist()))
    dev, record = splits.route_rows(tmp_path, tmp_path, rows, ID, _build, "previous", _expected(), covered)
    assert set(record) == {"block", "path", "file_sha256", "content_sha256", "columns", "checks", "orphans"}
    assert all(v is True for v in record["checks"].values())
    outside = int(pc.sum(pc.invert(pc.is_in(rows.column(ID), value_set=pa.array(ids)))).as_py())
    assert record["orphans"] == {"rows_null_key": 0, "rows_outside_membership": outside, "keys_outside_membership": 2}
    assert dev.num_rows == len(splits.load_development(tmp_path))
    assert set(dev.column(ID).to_pylist()) == set(splits.load_development(tmp_path)[ID].tolist())


def test_routing_detects_a_cross_customer_build(tmp_path):
    ids = _membership(tmp_path)
    rows = _synthetic(ids)

    def centred(part, part_ids):
        out = _build(part, part_ids)
        name = "PREV_DAYS_DECISION_MEAN"
        col = out.column(name)
        return out.set_column(out.column_names.index(name), name, pc.subtract(col, pc.mean(col)))

    with pytest.raises(splits.HoldoutAccessError, match="canonical_equivalence"):
        splits.route_rows(tmp_path, tmp_path, rows, ID, centred, "previous", _expected())


def test_compare_only_writes_nothing_and_a_seal_is_never_replaced(tmp_path):
    ids = _membership(tmp_path)
    rows = _synthetic(ids)
    files = lambda: {p: (p.stat().st_size, p.stat().st_mtime_ns) for p in tmp_path.rglob("*") if p.is_file()}
    before = files()
    _, record = splits.route_rows(tmp_path, tmp_path, rows, ID, _build, "previous", _expected(), compare_only=True)
    assert record["checks"]["sealed_bytes_equal"] is False and files() == before
    _, first = splits.route_rows(tmp_path, tmp_path, rows, ID, _build, "previous", _expected())
    sealed = files()
    splits.route_rows(tmp_path, tmp_path, rows, ID, _build, "previous", _expected(), recorded=first)
    assert files() == sealed
    with pytest.raises(splits.HoldoutAccessError, match="recorded seal"):
        splits.route_rows(tmp_path, tmp_path, rows, ID, _build, "previous", _expected(),
                          recorded=dict(first, file_sha256="f" * 64))
    assert files() == sealed


def test_routing_records_expose_no_holdout_statistic(tmp_path):
    ids = _membership(tmp_path)
    rows = _synthetic(ids)
    _, record = splits.route_rows(tmp_path, tmp_path, rows, ID, _build, "previous", _expected(), compare_only=True)
    assert all(isinstance(v, bool) for v in record["checks"].values())
    evidence = {"blocks": {"previous": {"holdout": {k: record[k] for k in ("path", "file_sha256", "content_sha256",
                                                                           "columns")}}}}
    assert _script().exposure_problems(evidence, [record]) == []
    leaked = {"blocks": {"previous": {"holdout": dict(evidence["blocks"]["previous"]["holdout"], rows=1)}}}
    assert _script().exposure_problems(leaked, [record])


def test_regression_baseline_reruns_the_bureau_validator_first():
    script = _script()
    assert list(script.BASELINE.validators) == ["STEP 2.4", "STEP 2.3", "STEP 2.2", "STEP 2.1", "STEP 1.8"]
    assert script.BASELINE.later_listings["STEP 2.4"]["data/processed"] == script.LATER_PROCESSED
    assert "blocks/previous.parquet" in script.LATER_PROCESSED
    assert {"src/features/previous.py", "scripts/aggregate_previous.py", script.EVIDENCE_REL.as_posix(),
            script.REPORT_REL.as_posix()} <= set(script.ALLOWED_STATUS)
    assert script.DETERMINISM_GATES == {"STEP 2.4": ("scripts/aggregate_bureau.py", "G20")}


def test_bureau_validator_failures_are_classified_not_raised():
    script = _script()
    assert rg.GOVERNANCE_GATES["STEP 2.4"] == ("G23", (59, 11, 8), script.BUREAU_EVIDENCE_REL)
    assert rg.SCOPE_GATES["STEP 2.4"] == "G21"
    detail = str([f"data/processed holds {script.LATER_PROCESSED}", "unexpected change: ?? src/features/previous.py"])
    gates = [("PASS", "G1-G2", "raw integrity", None), ("FAIL", "G21", "writes only in the allowed paths", detail),
             ("FAIL", "G9", "coverage", "x")]
    out = rg.classify(script.BASELINE, "STEP 2.4", gates, (59, 11, 8), (59, 11, 8), script.ALLOWED_STATUS, [], 6)
    assert [(f["item"], f["reason"]) for f in out[rg.CLASSES[2]]] == [("STEP 2.4 G21", "LATER_STEP_OUTPUTS")]
    assert [(f["item"], f["reason"]) for f in out[rg.CLASSES[0]]] == [("STEP 2.4 G9", "NO_ACCEPTED_CAUSE")]
    assert not out[rg.CLASSES[1]] and not out[rg.CLASSES[3]]
    # A scope finding that no later step explains stays an implementation regression.
    stray = str(["unexpected change: ?? notes.txt"])
    out = rg.classify(script.BASELINE, "STEP 2.4", [("FAIL", "G21", "writes", stray)], (59, 11, 8), (59, 11, 8),
                      script.ALLOWED_STATUS, [], 6)
    assert [f["reason"] for f in out[rg.CLASSES[0]]] == ["CAUSE_NOT_PROVEN"]


def test_bureau_governance_gate_is_drift_only_when_the_counts_moved():
    script = _script()
    title = "governance counts DEC 59 · DEC-049+ 11 · [CHƯA CHỐT] 8"
    moved = dataclasses.replace(script.BASELINE, expected=(60, 11, 8))
    out = rg.classify(moved, "STEP 2.4", [("FAIL", "G23", title, "(60, 11, 8)")], (60, 11, 8), (59, 11, 8),
                      script.ALLOWED_STATUS, [], 6)
    assert [(f["item"], f["reason"]) for f in out[rg.CLASSES[1]]] == [("STEP 2.4 G23", "GOVERNANCE_SNAPSHOT")]
    # Counts recorded in the bureau evidence that differ from the snapshot are never accepted as drift.
    out = rg.classify(moved, "STEP 2.4", [("FAIL", "G23", title, "(60, 11, 8)")], (60, 11, 8), (58, 11, 8),
                      script.ALLOWED_STATUS, [], 6)
    assert [f["reason"] for f in out[rg.CLASSES[0]]] == ["CAUSE_NOT_PROVEN"] and not out[rg.CLASSES[1]]
