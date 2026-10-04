import importlib.util
import math
from pathlib import Path

import numpy as np
import pyarrow as pa
import pyarrow.compute as pc
import pytest

from src import config
from src.features import pos_card
from src.paths import PROJECT_ROOT
from src.pipeline import evidence as ev
from src.pipeline import regression as rg
from src.pipeline import splits

ID = config.ID_COLUMN
LOAN = pos_card.LOAN
MONTH = pos_card.MONTH
STATUS = pos_card.STATUS
POS_VOCAB = ["Active", "Completed", "Signed", "Demand", "Returned to the store", "Approved", "Amortized debt",
             "Canceled", "XNA"]
CARD_VOCAB = ["Active", "Completed", "Signed", "Demand", "Sent proposal", "Refused", "Approved"]
VOCAB = {"pos": POS_VOCAB, "card": CARD_VOCAB}
# Staged column types of the two tables.
INTEGER = {ID, LOAN, MONTH, "SK_DPD", "SK_DPD_DEF", "AMT_CREDIT_LIMIT_ACTUAL", "CNT_DRAWINGS_CURRENT"}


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


def _rows(block, rows):
    # Each row is one monthly observation; months count down per loan unless given.
    columns = {c: [] for c in pos_card.COLUMNS[block]}
    seen = {}
    for row in rows:
        key = row.get(LOAN)
        seen[key] = seen.get(key, 0) + 1
        defaults = {MONTH: -seen[key], STATUS: "Active"}
        for c in columns:
            columns[c].append(row.get(c, defaults.get(c, 0 if c in INTEGER else 1.0)))
    types = {c: pa.int64() if c in INTEGER else pa.string() if c == STATUS else pa.float64() for c in columns}
    return pa.table({c: pa.array(v, types[c], from_pandas=True) for c, v in columns.items()})


def _missing(value):
    return value is None or (isinstance(value, float) and math.isnan(value))


def _row(table, customer):
    return {k: v[0] for k, v in table.filter(pc.equal(table.column(ID), customer)).to_pydict().items()}


def _script():
    spec = importlib.util.spec_from_file_location("aggregate_pos_card", PROJECT_ROOT / "scripts/aggregate_pos_card.py")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def _canonical_equal(a, b):
    return not splits.canonical_problems(a, b.replace_schema_metadata(None))


def _pos(rows, ids, size=pos_card.CHUNK_SIZE):
    return pos_card.build_pos(rows, ids, POS_VOCAB, size)


def _card(rows, ids, size=pos_card.CHUNK_SIZE):
    return pos_card.build_card(rows, ids, CARD_VOCAB, size)


# Customer 1: loan 11 has no CNT_INSTALMENT value, loans 12 and 13 have one each. Customer 2: its only loan has no
# CNT_INSTALMENT value. Customer 4: a one-month loan with SK_DPD 0 and a three-month loan with SK_DPD 4, whose months
# leave a gap. Customer 5: one loan with a partly missing CNT_INSTALMENT. Customer 6: an unlisted and a missing
# status. Customer 99 is outside the membership.
POS = _rows("pos", [
    {ID: 1, LOAN: 11, "CNT_INSTALMENT": None},
    {ID: 1, LOAN: 11, "CNT_INSTALMENT": None, STATUS: "Completed"},
    {ID: 1, LOAN: 12, "CNT_INSTALMENT": 100.0, STATUS: "Signed"},
    {ID: 1, LOAN: 13, "CNT_INSTALMENT": 200.0},
    {ID: 2, LOAN: 21, "CNT_INSTALMENT": None},
    {ID: 4, LOAN: 41, "SK_DPD": 0},
    {ID: 4, LOAN: 42, "SK_DPD": 4, MONTH: -10},
    {ID: 4, LOAN: 42, "SK_DPD": 4, MONTH: -8},
    {ID: 4, LOAN: 42, "SK_DPD": 4, MONTH: -1},
    {ID: 5, LOAN: 51, "CNT_INSTALMENT": 10.0},
    {ID: 5, LOAN: 51, "CNT_INSTALMENT": None},
    {ID: 5, LOAN: 51, "CNT_INSTALMENT": 30.0},
    {ID: 6, LOAN: 61, STATUS: "Weird"},
    {ID: 6, LOAN: 61, STATUS: None},
    {ID: 6, LOAN: 61, STATUS: "XNA"},
    {ID: 99, LOAN: 991},
])
IDS = [1, 2, 3, 4, 5, 6]


def test_two_stage_mean_weighs_every_loan_the_same():
    four = _row(_pos(POS, IDS), 4)
    # Loan means are 0 and 4, so the customer mean of loan means is 2; the row-weighted mean would be 3.
    assert four["POS_SK_DPD_LOAN_MEAN_MEAN"] == 2.0
    rows = POS.to_pandas()
    assert rows[rows[ID] == 4]["SK_DPD"].mean() == 3.0
    assert four["POS_SK_DPD_LOAN_MIN_MIN"] == 0.0 and four["POS_SK_DPD_LOAN_MAX_MAX"] == 4.0
    assert four["POS_LOAN_COUNT"] == 2 and four["POS_ROW_COUNT"] == 4
    assert four["POS_LOAN_ROW_COUNT_MIN"] == 1.0 and four["POS_LOAN_ROW_COUNT_MAX"] == 3.0
    assert four["POS_LOAN_ROW_COUNT_MEAN"] == 2.0


def test_a_month_gap_counts_observations_not_the_span():
    four = _row(_pos(POS, IDS), 4)
    # Loan 42 spans months -10 to -1 but has three observations.
    assert four["POS_LOAN_ROW_COUNT_MAX"] == 3.0
    assert not any(MONTH in name for name in four)


def test_the_oracle_catches_a_row_weighted_shortcut():
    script = _script()
    out = _pos(POS, IDS)
    reference = pa.Table.from_pandas(script.reference_block(POS.to_pandas(), np.array(IDS), POS_VOCAB, "pos"),
                                     preserve_index=False)
    assert _canonical_equal(out, reference)
    # Replace the two-stage mean by the direct row mean, as a wrong build would.
    direct = POS.to_pandas().groupby(ID)["SK_DPD"].mean().reindex(IDS).to_numpy()
    name = "POS_SK_DPD_LOAN_MEAN_MEAN"
    shortcut = out.set_column(out.schema.get_field_index(name), name, pa.array(direct, pa.float64()))
    assert not _canonical_equal(shortcut, reference)
    checks = script.invariant_checks(POS.to_pandas(), out.to_pandas(), "pos")
    assert checks == {"min_of_min": True, "max_of_max": True, "mean_of_means_range": True}


def test_invariants_fail_on_a_wrong_minimum_maximum_or_mean():
    script = _script()
    rows, out = POS.to_pandas(), _pos(POS, IDS).to_pandas()
    for name, key in (("POS_CNT_INSTALMENT_LOAN_MIN_MIN", "min_of_min"),
                      ("POS_SK_DPD_DEF_LOAN_MAX_MAX", "max_of_max"),
                      ("POS_CNT_INSTALMENT_LOAN_MEAN_MEAN", "mean_of_means_range")):
        broken = out.copy()
        broken.loc[broken[ID] == 1, name] = 1000.0
        assert script.invariant_checks(rows, broken, "pos")[key] is False


def test_an_all_missing_loan_does_not_contribute_and_all_missing_loans_give_missing():
    out = _pos(POS, IDS)
    one, two = _row(out, 1), _row(out, 2)
    # Loan 11 has no CNT_INSTALMENT value: the customer reduces loans 12 and 13 only.
    assert one["POS_CNT_INSTALMENT_LOAN_MEAN_MEAN"] == 150.0
    assert one["POS_CNT_INSTALMENT_LOAN_MIN_MIN"] == 100.0 and one["POS_CNT_INSTALMENT_LOAN_MAX_MAX"] == 200.0
    # Rows without a CNT_INSTALMENT value still count as monthly observations.
    assert one["POS_ROW_COUNT"] == 4 and one["POS_LOAN_COUNT"] == 3 and one["POS_LOAN_ROW_COUNT_MAX"] == 2.0
    for name in ("POS_CNT_INSTALMENT_LOAN_MEAN_MEAN", "POS_CNT_INSTALMENT_LOAN_MIN_MIN",
                 "POS_CNT_INSTALMENT_LOAN_MAX_MAX"):
        assert _missing(two[name])
    assert two["POS_SK_DPD_LOAN_MEAN_MEAN"] == 0.0 and two["POS_ROW_COUNT"] == 1


def test_partial_missing_values_are_skipped_and_rows_still_count():
    five = _row(_pos(POS, IDS), 5)
    assert five["POS_CNT_INSTALMENT_LOAN_MEAN_MEAN"] == 20.0
    assert five["POS_CNT_INSTALMENT_LOAN_MIN_MIN"] == 10.0 and five["POS_CNT_INSTALMENT_LOAN_MAX_MAX"] == 30.0
    assert five["POS_ROW_COUNT"] == 3 and five["POS_LOAN_ROW_COUNT_MEAN"] == 3.0


def test_one_row_gives_its_own_values():
    rows = _rows("card", [{ID: 1, LOAN: 11, "AMT_BALANCE": 7.5, "SK_DPD": 2, STATUS: "Demand"}])
    one = _row(_card(rows, [1]), 1)
    assert one["CC_ROW_COUNT"] == 1 and one["CC_PRESENT"] == 1 and one["CC_ACCOUNT_COUNT"] == 1
    assert one["CC_AMT_BALANCE_ACCOUNT_MEAN_MEAN"] == one["CC_AMT_BALANCE_ACCOUNT_MIN_MIN"] == 7.5
    assert one["CC_AMT_BALANCE_ACCOUNT_MAX_MAX"] == 7.5 and one["CC_SK_DPD_ACCOUNT_MAX_MAX"] == 2.0
    assert one["CC_NAME_CONTRACT_STATUS_DEMAND_COUNT"] == 1 and one["CC_NAME_CONTRACT_STATUS_ACTIVE_COUNT"] == 0


@pytest.mark.parametrize("block", ["pos", "card"])
def test_a_customer_without_rows_has_zero_counts_and_missing_values(block):
    rows = _rows(block, [{ID: 1, LOAN: 11}])
    three = _row(pos_card.build_block(rows, [1, 3], block, VOCAB[block]), 3)
    specs = pos_card.feature_specs(block, VOCAB[block])
    counted = [s["name"] for s in specs if s["how"][0] in ("rows", "presence", "loans", "code_count")]
    values = [s["name"] for s in specs if s["how"][0] in ("loan_rows", "two_stage")]
    assert len(counted) + len(values) == {"pos": 25, "card": 71}[block]
    assert all(three[n] == 0 for n in counted) and all(_missing(three[n]) for n in values)


def test_status_counts_monthly_observations_with_unlisted_and_missing_codes():
    out = _pos(POS, IDS)
    one, six = _row(out, 1), _row(out, 6)
    assert one["POS_NAME_CONTRACT_STATUS_ACTIVE_COUNT"] == 2
    assert one["POS_NAME_CONTRACT_STATUS_COMPLETED_COUNT"] == 1 and one["POS_NAME_CONTRACT_STATUS_SIGNED_COUNT"] == 1
    # A code outside the vocabulary is UNLISTED; a missing code is counted nowhere.
    assert six["POS_NAME_CONTRACT_STATUS_UNLISTED_COUNT"] == 1 and six["POS_NAME_CONTRACT_STATUS_XNA_COUNT"] == 1
    status = [n for n in six if n.startswith("POS_NAME_CONTRACT_STATUS_")]
    assert len(status) == 10 and sum(six[n] for n in status) == 2 and six["POS_ROW_COUNT"] == 3


def test_negative_money_values_are_kept_raw():
    rows = _rows("card", [{ID: 7, LOAN: 71, "AMT_BALANCE": -50.0, "AMT_RECIVABLE": -1.0},
                          {ID: 7, LOAN: 71, "AMT_BALANCE": 100.0, "AMT_RECIVABLE": -3.0}])
    seven = _row(_card(rows, [7]), 7)
    assert seven["CC_AMT_BALANCE_ACCOUNT_MIN_MIN"] == -50.0 and seven["CC_AMT_BALANCE_ACCOUNT_MAX_MAX"] == 100.0
    assert seven["CC_AMT_BALANCE_ACCOUNT_MEAN_MEAN"] == 25.0
    assert seven["CC_AMT_RECIVABLE_ACCOUNT_MAX_MAX"] == -1.0 and seven["CC_AMT_RECIVABLE_ACCOUNT_MEAN_MEAN"] == -2.0


def test_several_accounts_per_customer():
    rows = _rows("card", [{ID: 1, LOAN: 11, "AMT_PAYMENT_CURRENT": 10.0},
                          {ID: 1, LOAN: 11, "AMT_PAYMENT_CURRENT": 20.0},
                          {ID: 1, LOAN: 12, "AMT_PAYMENT_CURRENT": None},
                          {ID: 1, LOAN: 13, "AMT_PAYMENT_CURRENT": 60.0}])
    one = _row(_card(rows, [1]), 1)
    assert one["CC_ACCOUNT_COUNT"] == 3 and one["CC_ROW_COUNT"] == 4
    assert one["CC_ACCOUNT_ROW_COUNT_MIN"] == 1.0 and one["CC_ACCOUNT_ROW_COUNT_MAX"] == 2.0
    assert one["CC_ACCOUNT_ROW_COUNT_MEAN"] == pytest.approx(4 / 3)
    assert one["CC_AMT_PAYMENT_CURRENT_ACCOUNT_MEAN_MEAN"] == 37.5


def test_a_loan_with_two_customers_stops_the_build():
    rows = _rows("pos", [{ID: 1, LOAN: 11}, {ID: 2, LOAN: 11}, {ID: 2, LOAN: 21}])
    with pytest.raises(ValueError, match="more than one customer"):
        _pos(rows, [1, 2])
    assert not _script().loan_customer_unique(rows)
    assert _script().loan_customer_unique(POS)


@pytest.mark.parametrize("loans", [[11, None, 12], [None, None, 12]])
def test_a_missing_loan_key_stops_the_build(loans):
    rows = _rows("card", [{ID: 1, LOAN: loans[0]}, {ID: 1, LOAN: loans[1]}, {ID: 2, LOAN: loans[2]}])
    with pytest.raises(ValueError, match="has missing values"):
        _card(rows, [1, 2])
    assert not _script().loan_customer_unique(rows)


def test_a_repeated_or_missing_month_stops_the_build():
    script = _script()
    repeated = _rows("pos", [{ID: 1, LOAN: 11, MONTH: -1}, {ID: 1, LOAN: 11, MONTH: -1}])
    with pytest.raises(ValueError, match="is repeated"):
        _pos(repeated, [1])
    assert not script.row_key_unique(repeated) and script.row_key_unique(POS)
    missing = _rows("pos", [{ID: 1, LOAN: 11, MONTH: None}])
    with pytest.raises(ValueError, match="has missing values"):
        _pos(missing, [1])
    assert not script.row_key_unique(missing)


def test_the_link_to_previous_application_is_checked_per_loan():
    script = _script()
    previous = pa.table({LOAN: pa.array([11, 12, 77], pa.int64()), ID: pa.array([1, 1, 7], pa.int64())})
    # Loan 13 is absent from previous_application and allowed; loan 12 under another customer is not.
    assert script.previous_link_consistent(_rows("pos", [{ID: 1, LOAN: 11}, {ID: 1, LOAN: 13}]), previous)
    assert not script.previous_link_consistent(_rows("pos", [{ID: 1, LOAN: 11}, {ID: 2, LOAN: 12}]), previous)


def test_chunk_size_and_row_order_invariance_with_identical_bytes():
    full = _pos(POS, IDS)
    shuffled = POS.take(np.random.default_rng(42).permutation(POS.num_rows))
    for size in (1, 2, 1000):
        again = _pos(shuffled, [6, 4, 3, 1, 5, 2], size)
        assert splits.canonical_sha256(again) == splits.canonical_sha256(full)
        assert splits.parquet_sha256(again) == splits.parquet_sha256(full)


def test_schema_matches_the_reviewed_matrix_without_forbidden_features():
    script = _script()
    expected = script.expected_columns(VOCAB)
    for block in ("pos", "card"):
        names = [ID, *[s["name"] for s in pos_card.feature_specs(block, VOCAB[block])]]
        assert names == expected[block] and len(names) == script.EXPECTED_COLUMN_COUNT[block]
        assert not any(MONTH in n or "INSTALMENT_FUTURE" in n or "_SUM" in n for n in names)
        assert sorted(pos_card.COLUMNS[block]) == sorted(script.SOURCE_COLUMNS[block])
    assert script.EXPECTED_COLUMN_COUNT == {"pos": 26, "card": 72}
    assert "CNT_INSTALMENT_FUTURE" not in (PROJECT_ROOT / "src/features/pos_card.py").read_text(encoding="utf-8")
    assert script.read_problems(script.staging_reference()) == []
    planted = {"pos": [{"name": "POS_MONTHS_BALANCE_LOAN_MAX_MAX"}], "card": [{"name": "CC_AMT_BALANCE_SUM"}]}
    assert len(script.forbidden_features(planted)) == 2


def test_the_future_instalment_column_is_ignored_by_the_build():
    extra = POS.append_column("CNT_INSTALMENT_FUTURE", pa.array([1e9] * POS.num_rows, pa.float64()))
    assert splits.parquet_sha256(_pos(extra, IDS)) == splits.parquet_sha256(_pos(POS, IDS))


@pytest.mark.parametrize("block", ["pos", "card"])
def test_contract_entries_follow_the_missing_semantics(block):
    entries = pos_card.contract_entries(block, VOCAB[block], {})
    assert pos_card.fc.validate(entries) == []
    counted = ("rows", "presence", "loans", "code_count")
    for e, spec in zip(entries[1:], pos_card.feature_specs(block, VOCAB[block])):
        assert e["missing_semantics"] == ("NOT_APPLICABLE" if spec["how"][0] in counted else "NO_SOURCE_ROWS")
        assert e["dtype"] == ("int64" if spec["how"][0] in counted else "double")
        assert e["kind"] == "predictor" and e["grain_path"] == [LOAN, MONTH, ID] and e["is_raw_input"] is False
        assert e["ablation_groups"] == ["C", "D"]
        assert LOAN not in " ".join(e["source_columns"]) and MONTH not in " ".join(e["source_columns"])


def test_the_label_is_never_read():
    for rel in _script().FEATURE_SOURCES:
        source = (PROJECT_ROOT / rel).read_text(encoding="utf-8")
        assert config.TARGET_COLUMN not in source and "TARGET" not in source


def test_provenance_covers_two_assessments_per_block_at_block_level():
    script = _script()
    contract, provenance, audit = script.leakage_section(VOCAB)
    assert script.leakage_ok(contract, provenance, audit)
    for block, constituent in (("pos", "CS-13.C1"), ("card", "CS-13.C2")):
        cov = provenance["coverage"][block]
        assert (cov["expected"], cov["feature_level"], cov["block_level"]) == (2, 0, 2)
        table = pos_card.TABLES[block]
        structural = provenance["structural"][block]
        assert [(s["key"], s["role"]) for s in structural] == [
            (f"{table}:{LOAN}", "grouping"), (f"{table}:{MONTH}", "month row identification")]
        assert structural[0]["assessments"] == []
        assert [a["assessment_id"] for a in structural[1]["assessments"]] == [
            f"{constituent}.OUTCOME", f"{constituent}.AVAILABILITY"]
        assert all(e["leakage"]["direct"] == pos_card.fc.NO_STATUS for e in contract["entries"][block][1:])
    assert audit["records"] == []


def _membership(root, n=200):
    rng = np.random.default_rng(5)
    ids = np.arange(1000, 1000 + n, dtype=np.int64)
    frame = pa.table({ID: ids, config.TARGET_COLUMN: (rng.random(n) < 0.2).astype(np.int64)}).to_pandas()
    split = splits.make_split(frame)
    splits.write_artifacts(root, split, {"path": "source.parquet", "sha256": "0" * 64})
    ev.write_json(root / splits.SEAL_EVIDENCE_REL,
                  {"membership": {"hashes": splits.membership_hashes(split)}, **splits.seal_record(root)})
    return ids


def _synthetic(ids, block="pos", seed=9):
    rng = np.random.default_rng(seed)
    rows = []
    loan = 1
    codes = [*VOCAB[block], "Other", None]
    for customer in [*ids[::2], 5, 6]:
        for _ in range(int(rng.integers(1, 4))):
            for month in range(-int(rng.integers(1, 6)), 0):
                value = None if rng.random() < 0.1 else float(rng.normal(100, 10))
                rows.append({ID: int(customer), LOAN: loan, MONTH: month, STATUS: codes[int(rng.integers(len(codes)))],
                             "CNT_INSTALMENT": value, "AMT_BALANCE": value, "SK_DPD": int(rng.integers(0, 30))})
            loan += 1
    return _rows(block, rows)


def _expected(block="pos"):
    return [ID, *[s["name"] for s in pos_card.feature_specs(block, VOCAB[block])]]


def _builder(block="pos"):
    return lambda rows, ids: pos_card.build_block(rows, ids, block, VOCAB[block])


@pytest.mark.parametrize("block", ["pos", "card"])
def test_the_oracle_and_invariants_agree_on_random_data(block):
    script = _script()
    ids = np.arange(1000, 1200, dtype=np.int64)
    rows = _synthetic(ids, block)
    member = rows.filter(pc.is_in(rows.column(ID), value_set=pa.array(ids)))
    out = pos_card.build_block(member, ids, block, VOCAB[block])
    reference = pa.Table.from_pandas(script.reference_block(member.to_pandas(), ids, VOCAB[block], block),
                                     preserve_index=False)
    assert _canonical_equal(out, reference)
    assert all(script.invariant_checks(member.to_pandas(), out.to_pandas(), block).values())


@pytest.mark.parametrize("block", ["pos", "card"])
def test_routing_passes_three_layers_and_counts_orphan_customers(tmp_path, block):
    ids = _membership(tmp_path)
    rows = _synthetic(ids, block)
    covered = len(set(rows.column(ID).to_pylist()) & set(ids.tolist()))
    dev, record = splits.route_rows(tmp_path, tmp_path, rows, ID, _builder(block), block, _expected(block), covered)
    assert set(record) == {"block", "path", "file_sha256", "content_sha256", "columns", "checks", "orphans"}
    assert all(v is True for v in record["checks"].values())
    outside = int(pc.sum(pc.invert(pc.is_in(rows.column(ID), value_set=pa.array(ids)))).as_py())
    assert record["orphans"] == {"rows_null_key": 0, "rows_outside_membership": outside, "keys_outside_membership": 2}
    assert set(dev.column(ID).to_pylist()) == set(splits.load_development(tmp_path)[ID].tolist())


def test_routing_detects_a_build_that_mixes_customers(tmp_path):
    ids = _membership(tmp_path)
    rows = _synthetic(ids)

    def centred(part, part_ids):
        out = _pos(part, part_ids)
        name = "POS_SK_DPD_LOAN_MEAN_MEAN"
        col = out.column(name)
        return out.set_column(out.column_names.index(name), name, pc.subtract(col, pc.mean(col)))

    with pytest.raises(splits.HoldoutAccessError, match="canonical_equivalence"):
        splits.route_rows(tmp_path, tmp_path, rows, ID, centred, "pos", _expected())


def test_the_seal_is_placed_once_and_never_replaced(tmp_path):
    ids = _membership(tmp_path)
    rows = _synthetic(ids, "card")
    build, expected = _builder("card"), _expected("card")
    files = lambda: {p: (p.stat().st_size, p.stat().st_mtime_ns) for p in tmp_path.rglob("*") if p.is_file()}
    before = files()
    _, record = splits.route_rows(tmp_path, tmp_path, rows, ID, build, "card", expected, compare_only=True)
    assert record["checks"]["sealed_bytes_equal"] is False and files() == before
    _, first = splits.route_rows(tmp_path, tmp_path, rows, ID, build, "card", expected)
    sealed = files()
    assert len(sealed) == len(before) + 1
    splits.route_rows(tmp_path, tmp_path, rows, ID, build, "card", expected, recorded=first)
    assert files() == sealed
    with pytest.raises(splits.HoldoutAccessError, match="recorded seal"):
        splits.route_rows(tmp_path, tmp_path, rows, ID, build, "card", expected,
                          recorded=dict(first, file_sha256="f" * 64))
    assert files() == sealed


def test_routing_records_expose_no_holdout_statistic(tmp_path):
    ids = _membership(tmp_path)
    rows = _synthetic(ids)
    _, record = splits.route_rows(tmp_path, tmp_path, rows, ID, _builder(), "pos", _expected(), compare_only=True)
    assert all(isinstance(v, bool) for v in record["checks"].values())
    holdout = {k: record[k] for k in ("path", "file_sha256", "content_sha256", "columns")}
    clean = {"blocks": {b: {"holdout": holdout} for b in ("pos", "card")}}
    assert _script().exposure_problems(clean, [record]) == []
    leaked = {"blocks": {"pos": {"holdout": dict(holdout, loans=1)}, "card": {"holdout": holdout}},
              "holdout_loans": 1}
    assert len(_script().exposure_problems(leaked, [record])) == 2


def test_installments_validator_failures_are_classified_not_raised():
    script = _script()
    inst = Path("docs/evidence/12-previous-installments-aggregation/installments/evidence.json")
    assert rg.GOVERNANCE_GATES["STEP 2.5 INST"] == ("G25", (59, 11, 8), inst)
    assert rg.SCOPE_GATES["STEP 2.5 INST"] == "G23"
    assert list(script.BASELINE.validators)[0] == "STEP 2.5 INST"
    assert "blocks/pos.parquet" in script.LATER_PROCESSED and "blocks/card.parquet" in script.LATER_PROCESSED
    detail = str([f"data/processed holds {script.LATER_PROCESSED}", "unexpected change: ?? src/features/pos_card.py"])
    gates = [("FAIL", "G23", "writes only in the allowed paths", detail), ("FAIL", "G8", "oracle", "x")]
    out = rg.classify(script.BASELINE, "STEP 2.5 INST", gates, (59, 11, 8), (59, 11, 8), script.ALLOWED_STATUS, [], 7)
    assert [(f["item"], f["reason"]) for f in out[rg.CLASSES[2]]] == [("STEP 2.5 INST G23", "LATER_STEP_OUTPUTS")]
    assert [(f["item"], f["reason"]) for f in out[rg.CLASSES[0]]] == [("STEP 2.5 INST G8", "NO_ACCEPTED_CAUSE")]
    stray = str(["unexpected change: ?? notes.txt"])
    out = rg.classify(script.BASELINE, "STEP 2.5 INST", [("FAIL", "G23", "writes", stray)], (59, 11, 8), (59, 11, 8),
                      script.ALLOWED_STATUS, [], 7)
    assert [f["reason"] for f in out[rg.CLASSES[0]]] == ["CAUSE_NOT_PROVEN"]
    assert set(script.DETERMINISM_GATES) == {"STEP 2.5 INST", "STEP 2.5 PREV", "STEP 2.4"}
