import importlib.util
import math

import numpy as np
import pyarrow as pa
import pyarrow.compute as pc
import pytest

from src import config
from src.features import bureau
from src.paths import PROJECT_ROOT
from src.pipeline import evidence as ev
from src.pipeline import splits

ID = config.ID_COLUMN
VOCAB = {"CREDIT_ACTIVE": ["Closed", "Active"], "CREDIT_CURRENCY": ["currency 1", "currency 2"],
         "CREDIT_TYPE": ["Consumer credit"], "STATUS": ["C", "0", "X"]}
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


def _bureau_rows(rows):
    columns = {c: [] for c in bureau.BUREAU_COLUMNS}
    defaults = {c: NAN for c in (*bureau.MONETARY, "DAYS_CREDIT_ENDDATE", "DAYS_ENDDATE_FACT")}
    defaults.update({"CREDIT_DAY_OVERDUE": 0, "CNT_CREDIT_PROLONG": 0, "DAYS_CREDIT": -100, "DAYS_CREDIT_UPDATE": -10,
                     "CREDIT_ACTIVE": "Closed", "CREDIT_CURRENCY": "currency 1", "CREDIT_TYPE": "Consumer credit"})
    for row in rows:
        for c in columns:
            columns[c].append(row.get(c, defaults.get(c)))
    types = {c: pa.int64() for c in (ID, bureau.LOAN, "CREDIT_DAY_OVERDUE", "CNT_CREDIT_PROLONG", "DAYS_CREDIT",
                                     "DAYS_CREDIT_UPDATE")}
    types.update({c: pa.string() for c in bureau.CATEGORY_COLUMNS["bureau"]})
    return pa.table({c: pa.array(v, types.get(c, pa.float64()), from_pandas=True) for c, v in columns.items()})


SMALL_BUREAU = _bureau_rows([
    {ID: 1, bureau.LOAN: 11, "AMT_CREDIT_SUM": 100.0, "AMT_ANNUITY": 5.0, "DAYS_CREDIT": -300,
     "CREDIT_ACTIVE": "Active"},
    {ID: 1, bureau.LOAN: 12, "AMT_CREDIT_SUM": 50.0, "DAYS_CREDIT": -100, "CREDIT_TYPE": "Mortgage"},
    {ID: 1, bureau.LOAN: 13, "AMT_CREDIT_SUM": 1000.0, "CREDIT_CURRENCY": "currency 2", "DAYS_CREDIT": -50},
    {ID: 2, bureau.LOAN: 21, "AMT_CREDIT_SUM": 7.0, "CREDIT_DAY_OVERDUE": 3},
    {ID: 99, bureau.LOAN: 991, "AMT_CREDIT_SUM": 1.0},
])
SMALL_BALANCE = pa.table({
    bureau.LOAN: pa.array([11, 11, 11, 21, 77], pa.int64()),
    bureau.MONTH: pa.array([0, -1, -2, -5, -1], pa.int64()),
    bureau.STATUS: pa.array(["C", "0", "Z", "X", "C"], pa.string()),
})


def _missing(value):
    return value is None or (isinstance(value, float) and math.isnan(value))


def _row(table, customer):
    return {k: v[0] for k, v in table.filter(pc.equal(table.column(ID), customer)).to_pydict().items()}


def test_bureau_families_match_hand_computation():
    out = bureau.build_bureau(SMALL_BUREAU, [1, 2, 3], VOCAB)
    assert out.column(ID).to_pylist() == [1, 2, 3]
    one, two, three = _row(out, 1), _row(out, 2), _row(out, 3)
    assert one["BUR_ROW_COUNT"] == 3 and one["BUR_PRESENT"] == 1
    assert one["BUR_CREDIT_ACTIVE_ACTIVE_COUNT"] == 1 and one["BUR_CREDIT_ACTIVE_CLOSED_COUNT"] == 2
    assert one["BUR_CREDIT_TYPE_UNLISTED_COUNT"] == 1 and one["BUR_CREDIT_CURRENCY_CURRENCY_2_COUNT"] == 1
    assert one["BUR_AMT_CREDIT_SUM_CUR1_SUM"] == 150.0 and one["BUR_AMT_CREDIT_SUM_CUR1_MAX"] == 100.0
    assert one["BUR_AMT_ANNUITY_CUR1_SUM"] == 5.0 and one["BUR_DAYS_CREDIT_MIN"] == -300.0
    assert _missing(two["BUR_AMT_ANNUITY_CUR1_SUM"]) and _missing(two["BUR_AMT_ANNUITY_CUR1_MEAN"])
    assert two["BUR_CREDIT_DAY_OVERDUE_SUM"] == 3.0
    assert three["BUR_ROW_COUNT"] == 0 and three["BUR_PRESENT"] == 0
    assert three["BUR_CREDIT_ACTIVE_CLOSED_COUNT"] == 0 and _missing(three["BUR_DAYS_CREDIT_MEAN"])
    assert 99 not in out.column(ID).to_pylist()


def test_bureau_balance_two_stage_and_month_zero():
    keys = SMALL_BUREAU.select([ID, bureau.LOAN])
    rows = bureau.attach_customer(SMALL_BALANCE, keys)
    assert rows.column(ID).to_pylist() == [1, 1, 1, 2, None]
    out = bureau.build_bureau_balance(rows.filter(pc.is_valid(rows.column(ID))), [1, 2, 3], VOCAB)
    one, two, three = _row(out, 1), _row(out, 2), _row(out, 3)
    assert one["BB_ROW_COUNT"] == 3 and one["BB_LOAN_COUNT"] == 1 and one["BB_PRESENT"] == 1
    assert one["BB_LOAN_MONTH_COUNT_MEAN"] == 3.0 and one["BB_MONTHS_BALANCE_MAX"] == 0.0
    assert one["BB_STATUS_C_COUNT"] == 1 and one["BB_STATUS_0_COUNT"] == 1 and one["BB_STATUS_UNLISTED_COUNT"] == 1
    assert two["BB_STATUS_X_COUNT"] == 1 and two["BB_LOAN_COUNT"] == 1
    assert three["BB_ROW_COUNT"] == 0 and three["BB_LOAN_COUNT"] == 0
    assert _missing(three["BB_LOAN_MONTH_COUNT_MIN"]) and _missing(three["BB_MONTHS_BALANCE_MIN"])


def test_no_fan_out_and_no_double_counting():
    out = bureau.build_bureau(SMALL_BUREAU, [1, 2, 3], VOCAB)
    assert out.num_rows == 3 and len(set(out.column(ID).to_pylist())) == 3
    member_rows = SMALL_BUREAU.filter(pc.is_in(SMALL_BUREAU.column(ID), value_set=pa.array([1, 2, 3])))
    assert sum(out.column("BUR_ROW_COUNT").to_pylist()) == member_rows.num_rows
    for col in bureau.CATEGORY_COLUMNS["bureau"]:
        names = [n for n in out.column_names if n.startswith(f"BUR_{col}_")]
        assert sum(sum(out.column(n).to_pylist()) for n in names) == member_rows.num_rows


def test_chunk_size_and_row_order_invariance():
    full = bureau.build_bureau(SMALL_BUREAU, [1, 2, 3], VOCAB)
    shuffled = SMALL_BUREAU.take(np.random.default_rng(42).permutation(SMALL_BUREAU.num_rows))
    for size in (1, 2, 1000):
        assert splits.canonical_sha256(bureau.build_bureau(shuffled, [3, 1, 2], VOCAB, size)) == \
            splits.canonical_sha256(full)


def test_the_label_is_never_read():
    source = (PROJECT_ROOT / "src/features/bureau.py").read_text(encoding="utf-8")
    assert config.TARGET_COLUMN not in source and "TARGET" not in source


def _membership(root, n=200):
    rng = np.random.default_rng(5)
    ids = np.arange(1000, 1000 + n, dtype=np.int64)
    frame = pa.table({ID: ids, config.TARGET_COLUMN: (rng.random(n) < 0.2).astype(np.int64)}).to_pandas()
    split = splits.make_split(frame)
    splits.write_artifacts(root, split, {"path": "source.parquet", "sha256": "0" * 64})
    ev.write_json(root / splits.SEAL_EVIDENCE_REL,
                  {"membership": {"hashes": splits.membership_hashes(split)}, **splits.seal_record(root)})
    return ids


def _synthetic_bureau(ids, seed=9):
    rng = np.random.default_rng(seed)
    rows = []
    loan = 1
    for customer in [*ids[::2], 5, 6]:
        for _ in range(int(rng.integers(1, 4))):
            rows.append({ID: int(customer), bureau.LOAN: loan, "AMT_CREDIT_SUM": float(rng.normal(100, 10)),
                         "DAYS_CREDIT": int(rng.integers(-900, -1)),
                         "CREDIT_CURRENCY": "currency 1" if rng.random() < 0.9 else "currency 2"})
            loan += 1
    return _bureau_rows(rows)


def _expected(block):
    return [ID, *[s["name"] for s in bureau.feature_specs(block, VOCAB)]]


def _build(rows, ids):
    return bureau.build_bureau(rows, ids, VOCAB)


def test_routing_passes_three_layers_and_counts_orphans(tmp_path):
    ids = _membership(tmp_path)
    rows = _synthetic_bureau(ids)
    covered = len(set(rows.column(ID).to_pylist()) & set(ids.tolist()))
    dev, record = splits.route_rows(tmp_path, tmp_path, rows, ID, _build, "bureau", _expected("bureau"), covered)
    assert set(record) == {"block", "path", "file_sha256", "content_sha256", "columns", "checks", "orphans"}
    assert all(v is True for v in record["checks"].values())
    assert record["orphans"] == {"rows_null_key": 0, "rows_outside_membership": int(
        pc.sum(pc.invert(pc.is_in(rows.column(ID), value_set=pa.array(ids)))).as_py()), "keys_outside_membership": 2}
    assert dev.num_rows == len(splits.load_development(tmp_path))


def test_routing_detects_a_cross_customer_build(tmp_path):
    ids = _membership(tmp_path)
    rows = _synthetic_bureau(ids)

    def centred(part, part_ids):
        out = _build(part, part_ids)
        col = out.column("BUR_DAYS_CREDIT_MEAN")
        return out.set_column(out.column_names.index("BUR_DAYS_CREDIT_MEAN"), "BUR_DAYS_CREDIT_MEAN",
                              pc.subtract(col, pc.mean(col)))

    with pytest.raises(splits.HoldoutAccessError, match="canonical_equivalence"):
        splits.route_rows(tmp_path, tmp_path, rows, ID, centred, "bureau", _expected("bureau"))


def test_routing_detects_wrong_schema_and_coverage(tmp_path):
    ids = _membership(tmp_path)
    rows = _synthetic_bureau(ids)
    _, record = splits.route_rows(tmp_path, tmp_path, rows, ID, _build, "bureau", _expected("bureau")[:-1], 1,
                                  compare_only=True)
    assert not record["checks"]["schema"] and not record["checks"]["coverage"]


def test_compare_only_writes_nothing_and_rebuild_is_never_overwritten(tmp_path):
    ids = _membership(tmp_path)
    rows = _synthetic_bureau(ids)
    files = lambda: {p: (p.stat().st_size, p.stat().st_mtime_ns) for p in tmp_path.rglob("*") if p.is_file()}
    before = files()
    _, record = splits.route_rows(tmp_path, tmp_path, rows, ID, _build, "bureau", _expected("bureau"),
                                  compare_only=True)
    assert record["checks"]["sealed_bytes_equal"] is False and files() == before
    _, first = splits.route_rows(tmp_path, tmp_path, rows, ID, _build, "bureau", _expected("bureau"))
    sealed = files()
    splits.route_rows(tmp_path, tmp_path, rows, ID, _build, "bureau", _expected("bureau"), recorded=first)
    assert files() == sealed
    with pytest.raises(splits.HoldoutAccessError, match="recorded seal"):
        splits.route_rows(tmp_path, tmp_path, rows, ID, _build, "bureau", _expected("bureau"),
                          recorded=dict(first, file_sha256="f" * 64))
    assert files() == sealed


def test_null_keys_are_orphans(tmp_path):
    ids = _membership(tmp_path)
    keys = pa.table({ID: pa.array(ids[:3]), bureau.LOAN: pa.array([1, 2, 3], pa.int64())})
    balance = pa.table({bureau.LOAN: pa.array([1, 1, 4, 4], pa.int64()),
                        bureau.MONTH: pa.array([0, -1, 0, -1], pa.int64()),
                        bureau.STATUS: pa.array(["C", "0", "C", "C"])})
    rows = bureau.attach_customer(balance, keys)

    def build(part, part_ids):
        return bureau.build_bureau_balance(part, part_ids, VOCAB)

    _, record = splits.route_rows(tmp_path, tmp_path, rows, ID, build, "bureau_balance", _expected("bureau_balance"),
                                  compare_only=True)
    assert record["orphans"]["rows_null_key"] == 2
    assert _script().null_key_accounting(rows) == {"loans_null_key": 1}


def _script():
    spec = importlib.util.spec_from_file_location("aggregate_bureau", PROJECT_ROOT / "scripts/aggregate_bureau.py")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def _canonical_equal(a, b):
    return not splits.canonical_problems(a, b.replace_schema_metadata(None))


def test_missing_codes_are_neither_a_category_nor_unlisted():
    rows = _bureau_rows([{ID: 1, bureau.LOAN: 1, "CREDIT_ACTIVE": "Active"},
                         {ID: 1, bureau.LOAN: 2, "CREDIT_ACTIVE": "Sold"},
                         {ID: 1, bureau.LOAN: 3, "CREDIT_ACTIVE": None}])
    out = bureau.build_bureau(rows, [1], VOCAB)
    one = _row(out, 1)
    assert one["BUR_ROW_COUNT"] == 3 and one["BUR_CREDIT_ACTIVE_ACTIVE_COUNT"] == 1
    assert one["BUR_CREDIT_ACTIVE_CLOSED_COUNT"] == 0 and one["BUR_CREDIT_ACTIVE_UNLISTED_COUNT"] == 1
    reference = pa.Table.from_pandas(_script().reference_bureau(rows.to_pandas(), np.array([1]), VOCAB),
                                     preserve_index=False)
    assert _canonical_equal(out, reference)
    # The oracle compares UNLISTED counts: a build that drops the unknown code is caught.
    name = "BUR_CREDIT_ACTIVE_UNLISTED_COUNT"
    dropped = out.set_column(out.schema.get_field_index(name), name, pa.array([0], pa.int64()))
    assert not _canonical_equal(dropped, reference)

    keys = pa.table({ID: pa.array([1], pa.int64()), bureau.LOAN: pa.array([11], pa.int64())})
    balance = bureau.attach_customer(pa.table({
        bureau.LOAN: pa.array([11, 11, 11], pa.int64()), bureau.MONTH: pa.array([0, -1, -2], pa.int64()),
        bureau.STATUS: pa.array(["C", "Z", None], pa.string())}), keys)
    out = bureau.build_bureau_balance(balance, [1], VOCAB)
    one = _row(out, 1)
    assert one["BB_ROW_COUNT"] == 3 and one["BB_STATUS_C_COUNT"] == 1 and one["BB_STATUS_UNLISTED_COUNT"] == 1
    reference = _script().reference_bureau_balance(balance.to_pandas(), np.array([1]), VOCAB)
    assert _canonical_equal(out, pa.Table.from_pandas(reference, preserve_index=False))


@pytest.mark.parametrize("loans", [[11, 11], [11, None]])
def test_bureau_loan_keys_must_be_unique_and_present(loans):
    keys = pa.table({ID: pa.array([1, 2], pa.int64()), bureau.LOAN: pa.array(loans, pa.int64())})
    with pytest.raises(ValueError, match="unique, non-null"):
        bureau.attach_customer(SMALL_BALANCE, keys)


def test_monetary_currency_must_be_in_the_recorded_vocabulary():
    with pytest.raises(ValueError, match="currency 1"):
        bureau.feature_specs("bureau", dict(VOCAB, CREDIT_CURRENCY=["currency 2", "currency 3"]))
