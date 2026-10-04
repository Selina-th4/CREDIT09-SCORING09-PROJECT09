import importlib.util
import math

import numpy as np
import pyarrow as pa
import pyarrow.compute as pc
import pytest

from src import config
from src.features import installments
from src.paths import PROJECT_ROOT
from src.pipeline import evidence as ev
from src.pipeline import regression as rg
from src.pipeline import splits

ID = config.ID_COLUMN
LOAN = installments.LOAN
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
    columns = {c: [] for c in installments.COLUMNS}
    defaults = {"NUM_INSTALMENT_VERSION": 1.0, "NUM_INSTALMENT_NUMBER": 1, "DAYS_INSTALMENT": -10.0,
                "DAYS_ENTRY_PAYMENT": -10.0, "AMT_INSTALMENT": 100.0, "AMT_PAYMENT": 100.0}
    for row in rows:
        for c in columns:
            columns[c].append(row.get(c, defaults.get(c)))
    types = {ID: pa.int64(), LOAN: pa.int64(), "NUM_INSTALMENT_NUMBER": pa.int64()}
    return pa.table({c: pa.array(v, types.get(c, pa.float64()), from_pandas=True) for c, v in columns.items()})


def _missing(value):
    return value is None or (isinstance(value, float) and math.isnan(value))


def _row(table, customer):
    return {k: v[0] for k, v in table.filter(pc.equal(table.column(ID), customer)).to_pydict().items()}


def _script():
    spec = importlib.util.spec_from_file_location("aggregate_installments",
                                                  PROJECT_ROOT / "scripts/aggregate_installments.py")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def _canonical_equal(a, b):
    return not splits.canonical_problems(a, b.replace_schema_metadata(None))


# Customer 1: loan 11 has no AMT_PAYMENT value, loans 12 and 13 have one each. Customer 2: its only loan has no
# AMT_PAYMENT value. Customer 4: one short loan and one long loan. Customer 99 is outside the membership.
SMALL = _rows([
    {ID: 1, LOAN: 11, "AMT_PAYMENT": None, "DAYS_ENTRY_PAYMENT": None, "NUM_INSTALMENT_NUMBER": 1},
    {ID: 1, LOAN: 11, "AMT_PAYMENT": None, "DAYS_ENTRY_PAYMENT": None, "NUM_INSTALMENT_NUMBER": 2},
    {ID: 1, LOAN: 12, "AMT_PAYMENT": 100.0, "DAYS_ENTRY_PAYMENT": -30.0, "NUM_INSTALMENT_NUMBER": 5},
    {ID: 1, LOAN: 13, "AMT_PAYMENT": 200.0, "DAYS_ENTRY_PAYMENT": -20.0, "NUM_INSTALMENT_VERSION": 3.0},
    {ID: 2, LOAN: 21, "AMT_PAYMENT": None, "DAYS_ENTRY_PAYMENT": None, "AMT_INSTALMENT": 50.0},
    {ID: 4, LOAN: 41, "AMT_INSTALMENT": 0.0},
    {ID: 4, LOAN: 42, "AMT_INSTALMENT": 4.0, "NUM_INSTALMENT_NUMBER": 1},
    {ID: 4, LOAN: 42, "AMT_INSTALMENT": 4.0, "NUM_INSTALMENT_NUMBER": 2},
    {ID: 4, LOAN: 42, "AMT_INSTALMENT": 4.0, "NUM_INSTALMENT_NUMBER": 3},
    {ID: 99, LOAN: 991},
])
IDS = [1, 2, 3, 4]


def test_two_stage_mean_weighs_every_loan_the_same():
    four = _row(installments.build_installments(SMALL, IDS), 4)
    # Loan means are 0 and 4, so the customer mean of loan means is 2; the record-weighted mean would be 3.
    assert four["INST_AMT_INSTALMENT_LOAN_MEAN_MEAN"] == 2.0
    rows = SMALL.to_pandas()
    assert rows[rows[ID] == 4]["AMT_INSTALMENT"].mean() == 3.0
    assert four["INST_AMT_INSTALMENT_LOAN_MIN_MIN"] == 0.0 and four["INST_AMT_INSTALMENT_LOAN_MAX_MAX"] == 4.0
    assert four["INST_LOAN_COUNT"] == 2 and four["INST_ROW_COUNT"] == 4
    assert four["INST_LOAN_ROW_COUNT_MIN"] == 1.0 and four["INST_LOAN_ROW_COUNT_MAX"] == 3.0
    assert four["INST_LOAN_ROW_COUNT_MEAN"] == 2.0
    assert four["INST_NUM_INSTALMENT_NUMBER_LOAN_MAX_MAX"] == 3.0


def test_the_oracle_catches_a_record_weighted_shortcut():
    script = _script()
    out = installments.build_installments(SMALL, IDS)
    reference = pa.Table.from_pandas(script.reference_installments(SMALL.to_pandas(), np.array(IDS)),
                                     preserve_index=False)
    assert _canonical_equal(out, reference)
    # Replace the two-stage mean by the direct transaction mean, as a wrong build would.
    direct = SMALL.to_pandas().groupby(ID)["AMT_INSTALMENT"].mean().reindex(IDS).to_numpy()
    name = "INST_AMT_INSTALMENT_LOAN_MEAN_MEAN"
    shortcut = out.set_column(out.schema.get_field_index(name), name, pa.array(direct, pa.float64()))
    assert not _canonical_equal(shortcut, reference)
    checks = script.invariant_checks(SMALL.to_pandas(), out.to_pandas())
    assert checks == {"min_of_min": True, "max_of_max": True, "mean_of_means_range": True}


def test_invariants_fail_on_a_wrong_minimum_maximum_or_mean():
    script = _script()
    rows, out = SMALL.to_pandas(), installments.build_installments(SMALL, IDS).to_pandas()
    for name, key in (("INST_AMT_INSTALMENT_LOAN_MIN_MIN", "min_of_min"),
                      ("INST_NUM_INSTALMENT_VERSION_LOAN_MAX_MAX", "max_of_max"),
                      ("INST_AMT_PAYMENT_LOAN_MEAN_MEAN", "mean_of_means_range")):
        broken = out.copy()
        broken.loc[broken[ID] == 1, name] = 1000.0
        assert script.invariant_checks(rows, broken)[key] is False


def test_an_all_missing_loan_does_not_contribute_and_all_missing_loans_give_missing():
    out = installments.build_installments(SMALL, IDS)
    one, two = _row(out, 1), _row(out, 2)
    # Loan 11 has no AMT_PAYMENT value: the customer reduces loans 12 and 13 only.
    assert one["INST_AMT_PAYMENT_LOAN_MEAN_MEAN"] == 150.0
    assert one["INST_AMT_PAYMENT_LOAN_MIN_MIN"] == 100.0 and one["INST_AMT_PAYMENT_LOAN_MAX_MAX"] == 200.0
    assert one["INST_DAYS_ENTRY_PAYMENT_LOAN_MEAN_MEAN"] == -25.0
    # Rows without an AMT_PAYMENT value still count as source rows.
    assert one["INST_ROW_COUNT"] == 4 and one["INST_LOAN_COUNT"] == 3 and one["INST_LOAN_ROW_COUNT_MAX"] == 2.0
    for name in ("INST_AMT_PAYMENT_LOAN_MEAN_MEAN", "INST_AMT_PAYMENT_LOAN_MIN_MIN", "INST_AMT_PAYMENT_LOAN_MAX_MAX",
                 "INST_DAYS_ENTRY_PAYMENT_LOAN_MEAN_MEAN"):
        assert _missing(two[name])
    assert two["INST_AMT_INSTALMENT_LOAN_MEAN_MEAN"] == 50.0 and two["INST_ROW_COUNT"] == 1


def test_a_customer_without_rows_has_zero_counts_and_missing_values():
    three = _row(installments.build_installments(SMALL, IDS), 3)
    assert three["INST_ROW_COUNT"] == 0 and three["INST_PRESENT"] == 0 and three["INST_LOAN_COUNT"] == 0
    values = [s["name"] for s in installments.feature_specs() if s["how"][0] in ("loan_rows", "two_stage")]
    assert len(values) == 17 and all(_missing(three[n]) for n in values)


def test_repeated_triples_and_identical_rows_are_all_kept():
    rows = _rows([{ID: 1, LOAN: 11, "NUM_INSTALMENT_NUMBER": 1, "AMT_PAYMENT": 10.0},
                  {ID: 1, LOAN: 11, "NUM_INSTALMENT_NUMBER": 1, "AMT_PAYMENT": 30.0},
                  {ID: 1, LOAN: 11, "NUM_INSTALMENT_NUMBER": 1, "AMT_PAYMENT": 30.0}])
    one = _row(installments.build_installments(rows, [1]), 1)
    assert one["INST_ROW_COUNT"] == 3 and one["INST_LOAN_ROW_COUNT_MAX"] == 3.0
    assert one["INST_AMT_PAYMENT_LOAN_MEAN_MEAN"] == pytest.approx(70.0 / 3)
    assert _script().repeated_triples(rows) == {"rows_in_repeated_triples": 3, "rows_beyond_first_occurrence": 2,
                                                "provenance": ev.NEW}
    source = (PROJECT_ROOT / "src/features/installments.py").read_text(encoding="utf-8")
    assert "drop_duplicates" not in source and "duplicated" not in source


def test_a_loan_with_two_customers_stops_the_build():
    rows = _rows([{ID: 1, LOAN: 11}, {ID: 2, LOAN: 11}, {ID: 2, LOAN: 21}])
    with pytest.raises(ValueError, match="more than one customer"):
        installments.build_installments(rows, [1, 2])
    assert not _script().loan_customer_unique(rows)
    assert _script().loan_customer_unique(SMALL)


@pytest.mark.parametrize("loans", [[11, None, 12], [None, None, 12]])
def test_a_missing_loan_key_stops_the_build(loans):
    rows = _rows([{ID: 1, LOAN: loans[0]}, {ID: 1, LOAN: loans[1]}, {ID: 2, LOAN: loans[2]}])
    with pytest.raises(ValueError, match="SK_ID_PREV has missing values"):
        installments.build_installments(rows, [1, 2])
    assert not _script().loan_customer_unique(rows)


def test_chunk_size_and_row_order_invariance_with_identical_bytes():
    full = installments.build_installments(SMALL, IDS)
    shuffled = SMALL.take(np.random.default_rng(42).permutation(SMALL.num_rows))
    for size in (1, 2, 1000):
        again = installments.build_installments(shuffled, [4, 3, 1, 2], size)
        assert splits.canonical_sha256(again) == splits.canonical_sha256(full)
        assert splits.parquet_sha256(again) == splits.parquet_sha256(full)


def test_schema_matches_the_reviewed_matrix():
    script = _script()
    names = [ID, *[s["name"] for s in installments.feature_specs()]]
    assert names == script.expected_columns()[script.BLOCK]
    assert len(names) == script.EXPECTED_COLUMN_COUNT == 21
    assert not any(n.endswith("_SUM") for n in names)
    assert sorted(installments.COLUMNS) == sorted(script.SOURCE_COLUMNS)
    assert script.read_problems(script.staging_reference()) == []


def test_contract_entries_follow_the_missing_semantics():
    entries = installments.contract_entries({})
    assert installments.fc.validate(entries) == []
    for e in entries[1:]:
        counted = e["name"] in ("INST_ROW_COUNT", "INST_PRESENT", "INST_LOAN_COUNT")
        assert e["missing_semantics"] == ("NOT_APPLICABLE" if counted else "NO_SOURCE_ROWS")
        assert e["dtype"] == ("int64" if counted else "double")
        assert e["kind"] == "predictor" and e["grain_path"] == [LOAN, ID] and e["is_raw_input"] is False
        assert LOAN not in " ".join(e["source_columns"])


def test_the_label_is_never_read():
    for rel in _script().FEATURE_SOURCES:
        source = (PROJECT_ROOT / rel).read_text(encoding="utf-8")
        assert config.TARGET_COLUMN not in source and "TARGET" not in source


def test_provenance_covers_four_assessments_and_the_package_twenty_four():
    script = _script()
    contract, provenance, audit = script.leakage_section()
    assert script.leakage_ok(contract, provenance, audit)
    cov, pkg = provenance["coverage"], provenance["package_coverage"]
    assert (cov["expected"], cov["feature_level"], cov["block_level"]) == (4, 4, 0)
    assert (pkg["previous"], pkg["installments"], pkg["expected"]) == (20, 4, 24)
    assert audit["records"] == []
    assert [(s["key"], s["role"], s["assessments"]) for s in provenance["structural"][script.BLOCK]] == [
        (f"installments_payments.csv:{LOAN}", "grouping", [])]
    entries = {e["name"]: e for e in contract["entries"][script.BLOCK]}
    assert [a["assessment_id"] for a in entries["INST_DAYS_ENTRY_PAYMENT_LOAN_MAX_MAX"]["leakage"]["direct"]] == [
        "CS-12.C2.OUTCOME", "CS-12.C2.AVAILABILITY"]
    assert entries["INST_AMT_PAYMENT_LOAN_MEAN_MEAN"]["leakage"]["direct"] == installments.fc.NO_STATUS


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
            for number in range(1, int(rng.integers(2, 6))):
                paid = None if rng.random() < 0.1 else float(rng.normal(100, 10))
                rows.append({ID: int(customer), LOAN: loan, "NUM_INSTALMENT_NUMBER": number,
                             "AMT_INSTALMENT": float(rng.normal(100, 10)), "AMT_PAYMENT": paid,
                             "DAYS_ENTRY_PAYMENT": None if paid is None else float(rng.integers(-900, -1))})
            loan += 1
    return _rows(rows)


def _expected():
    return [ID, *[s["name"] for s in installments.feature_specs()]]


def test_the_oracle_and_invariants_agree_on_random_data():
    script = _script()
    ids = np.arange(1000, 1200, dtype=np.int64)
    rows = _synthetic(ids)
    member = rows.filter(pc.is_in(rows.column(ID), value_set=pa.array(ids)))
    out = installments.build_installments(member, ids)
    reference = pa.Table.from_pandas(script.reference_installments(member.to_pandas(), ids), preserve_index=False)
    assert _canonical_equal(out, reference)
    assert all(script.invariant_checks(member.to_pandas(), out.to_pandas()).values())


def test_routing_passes_three_layers_and_counts_orphan_customers(tmp_path):
    ids = _membership(tmp_path)
    rows = _synthetic(ids)
    covered = len(set(rows.column(ID).to_pylist()) & set(ids.tolist()))
    dev, record = splits.route_rows(tmp_path, tmp_path, rows, ID, installments.build_installments, "installments",
                                    _expected(), covered)
    assert set(record) == {"block", "path", "file_sha256", "content_sha256", "columns", "checks", "orphans"}
    assert all(v is True for v in record["checks"].values())
    outside = int(pc.sum(pc.invert(pc.is_in(rows.column(ID), value_set=pa.array(ids)))).as_py())
    assert record["orphans"] == {"rows_null_key": 0, "rows_outside_membership": outside, "keys_outside_membership": 2}
    assert set(dev.column(ID).to_pylist()) == set(splits.load_development(tmp_path)[ID].tolist())


def test_routing_detects_a_build_that_mixes_customers(tmp_path):
    ids = _membership(tmp_path)
    rows = _synthetic(ids)

    def centred(part, part_ids):
        out = installments.build_installments(part, part_ids)
        name = "INST_AMT_INSTALMENT_LOAN_MEAN_MEAN"
        col = out.column(name)
        return out.set_column(out.column_names.index(name), name, pc.subtract(col, pc.mean(col)))

    with pytest.raises(splits.HoldoutAccessError, match="canonical_equivalence"):
        splits.route_rows(tmp_path, tmp_path, rows, ID, centred, "installments", _expected())


def test_the_seal_is_placed_once_and_never_replaced(tmp_path):
    ids = _membership(tmp_path)
    rows = _synthetic(ids)
    build = installments.build_installments
    files = lambda: {p: (p.stat().st_size, p.stat().st_mtime_ns) for p in tmp_path.rglob("*") if p.is_file()}
    before = files()
    _, record = splits.route_rows(tmp_path, tmp_path, rows, ID, build, "installments", _expected(), compare_only=True)
    assert record["checks"]["sealed_bytes_equal"] is False and files() == before
    _, first = splits.route_rows(tmp_path, tmp_path, rows, ID, build, "installments", _expected())
    sealed = files()
    assert len(sealed) == len(before) + 1
    splits.route_rows(tmp_path, tmp_path, rows, ID, build, "installments", _expected(), recorded=first)
    assert files() == sealed
    with pytest.raises(splits.HoldoutAccessError, match="recorded seal"):
        splits.route_rows(tmp_path, tmp_path, rows, ID, build, "installments", _expected(),
                          recorded=dict(first, file_sha256="f" * 64))
    assert files() == sealed


def test_routing_records_expose_no_holdout_statistic(tmp_path):
    ids = _membership(tmp_path)
    rows = _synthetic(ids)
    _, record = splits.route_rows(tmp_path, tmp_path, rows, ID, installments.build_installments, "installments",
                                  _expected(), compare_only=True)
    assert all(isinstance(v, bool) for v in record["checks"].values())
    holdout = {k: record[k] for k in ("path", "file_sha256", "content_sha256", "columns")}
    assert _script().exposure_problems({"blocks": {"installments": {"holdout": holdout}}}, [record]) == []
    leaked = {"blocks": {"installments": {"holdout": dict(holdout, loans=1)}}, "holdout_loans": 1}
    assert len(_script().exposure_problems(leaked, [record])) == 2


def test_previous_validator_failures_are_classified_not_raised():
    script = _script()
    assert rg.GOVERNANCE_GATES["STEP 2.5 PREV"] == ("G25", (59, 11, 8), script.PREVIOUS_EVIDENCE_REL)
    assert rg.SCOPE_GATES["STEP 2.5 PREV"] == "G23"
    assert list(script.BASELINE.validators)[0] == "STEP 2.5 PREV"
    detail = str([f"data/processed holds {script.LATER_PROCESSED}",
                  "unexpected change: ?? src/features/installments.py"])
    gates = [("FAIL", "G23", "writes only in the allowed paths", detail), ("FAIL", "G8", "oracle", "x")]
    out = rg.classify(script.BASELINE, "STEP 2.5 PREV", gates, (59, 11, 8), (59, 11, 8), script.ALLOWED_STATUS, [], 7)
    assert [(f["item"], f["reason"]) for f in out[rg.CLASSES[2]]] == [("STEP 2.5 PREV G23", "LATER_STEP_OUTPUTS")]
    assert [(f["item"], f["reason"]) for f in out[rg.CLASSES[0]]] == [("STEP 2.5 PREV G8", "NO_ACCEPTED_CAUSE")]
    stray = str(["unexpected change: ?? notes.txt"])
    out = rg.classify(script.BASELINE, "STEP 2.5 PREV", [("FAIL", "G23", "writes", stray)], (59, 11, 8), (59, 11, 8),
                      script.ALLOWED_STATUS, [], 7)
    assert [f["reason"] for f in out[rg.CLASSES[0]]] == ["CAUSE_NOT_PROVEN"]
    assert set(script.DETERMINISM_GATES) == {"STEP 2.5 PREV", "STEP 2.4"}


def test_the_package_lists_both_block_evidences(tmp_path):
    script = _script()
    inst = tmp_path / script.EVIDENCE_REL
    ev.write_json(inst, {"verdict": "PASS", "leakage_provenance": {"package_coverage": {"expected": 24}}})
    package = script.package_evidence(tmp_path)
    assert [b["block"] for b in package["blocks"]] == ["previous", "installments"]
    assert package["blocks"][0]["sha256"] == script.PINS[script.PREVIOUS_EVIDENCE_REL.as_posix()]
    assert package["blocks"][1]["sha256"] == ev.sha256_bytes(inst.read_bytes())
    assert package["verdict"] == "PASS"
    ev.write_json(inst, {"verdict": "STOP", "leakage_provenance": {"package_coverage": {}}})
    assert script.package_evidence(tmp_path)["verdict"] == "STOP"
