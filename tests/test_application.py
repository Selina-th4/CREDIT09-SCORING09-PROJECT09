import importlib.util
import json

import numpy as np
import pyarrow as pa
import pyarrow.compute as pc
import pytest

from src import config
from src.features import application
from src.paths import PROJECT_ROOT
from src.pipeline import evidence as ev
from src.pipeline import splits

ID, TARGET = config.ID_COLUMN, config.TARGET_COLUMN
RECORD_KEYS = {"block", "path", "file_sha256", "content_sha256", "columns", "checks"}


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


def _expected(source, block="application"):
    if block == "application":
        return [c for c in source.column_names if c not in config.FAIRNESS_ONLY_COLUMNS]
    return [ID, *config.FAIRNESS_ONLY_COLUMNS]


def _route(root, source, build=application.build_block, block="application", recorded=None, compare_only=False):
    return splits.route_block(root, root, source, build, block, _expected(source, block), recorded, compare_only)


def _source(n=300, seed=3):
    rng = np.random.default_rng(seed)
    ids = rng.choice(np.arange(100_000, 200_000), size=n, replace=False).astype(np.int64)
    amount = rng.normal(1000.0, 200.0, n)
    amount[::17] = np.nan
    amount[5] = -0.0
    days = rng.integers(-5000, -1, n).astype(np.int64)
    days[::11] = 365243
    names = np.array(["A", "B", None, "XNA"], dtype=object)[rng.integers(0, 4, n)]
    gender = np.array(["F", "M", "XNA"], dtype=object)[rng.integers(0, 3, n)]
    return pa.table({
        ID: ids,
        TARGET: (rng.random(n) < 0.15).astype(np.int64),
        "NAME_CONTRACT_TYPE": pa.array(names, pa.string()),
        "CODE_GENDER": pa.array(gender, pa.string()),
        "AMT_CREDIT": pa.array(amount, pa.float64(), from_pandas=True),
        "DAYS_EMPLOYED": days,
    })


def _membership(root, source):
    split = splits.make_split(source.select([ID, TARGET]).to_pandas())
    splits.write_artifacts(root, split, {"path": "source.parquet", "sha256": "0" * 64})
    ev.write_json(root / splits.SEAL_EVIDENCE_REL,
                  {"membership": {"hashes": splits.membership_hashes(split)}, **splits.seal_record(root)})
    return split


def _files(root):
    return {p: (p.stat().st_size, p.stat().st_mtime_ns) for p in root.rglob("*") if p.is_file()}


def test_block_drops_the_fairness_column_and_keeps_order():
    block = application.build_block(_source())
    assert block.column_names == [ID, TARGET, "NAME_CONTRACT_TYPE", "AMT_CREDIT", "DAYS_EMPLOYED"]
    assert application.build_fairness(_source()).column_names == [ID, "CODE_GENDER"]


def test_block_preserves_every_value():
    source = _source()
    block = application.build_block(source)
    assert splits.canonical_problems(source.select(block.column_names), block) == []
    assert pc.sum(pc.equal(block.column("DAYS_EMPLOYED"), 365243)).as_py() == 28
    assert pc.sum(pc.is_null(block.column("AMT_CREDIT"), nan_is_null=True)).as_py() == 18


def test_block_is_independent_of_row_order():
    source = _source()
    shuffled = source.take(np.random.default_rng(1).permutation(source.num_rows))
    assert application.build_block(shuffled).equals(application.build_block(source))


def test_predictors_do_not_depend_on_target():
    source = _source()
    flipped = source.set_column(1, TARGET, pa.array(1 - source.column(TARGET).to_numpy()))
    a, b = application.build_block(source), application.build_block(flipped)
    assert a.drop_columns([TARGET]).equals(b.drop_columns([TARGET]))


def _mutate(table, change):
    if change == "float_bit":
        values = table.column("AMT_CREDIT").to_numpy(zero_copy_only=False).copy()
        values[5] = 0.0
        return table.set_column(3, "AMT_CREDIT", pa.array(values, from_pandas=True))
    if change == "string":
        values = table.column("NAME_CONTRACT_TYPE").to_pylist()
        values[0] = "Z"
        return table.set_column(2, "NAME_CONTRACT_TYPE", pa.array(values, pa.string()))
    if change == "missing_moved":
        values = table.column("AMT_CREDIT").to_numpy(zero_copy_only=False).copy()
        values[0], values[1] = 1.0, np.nan
        return table.set_column(3, "AMT_CREDIT", pa.array(values, from_pandas=True))
    if change == "value_365243":
        values = table.column("DAYS_EMPLOYED").to_numpy().copy()
        values[0] = 365243 if values[0] != 365243 else -1
        return table.set_column(4, "DAYS_EMPLOYED", pa.array(values))
    if change == "dtype":
        return table.set_column(4, "DAYS_EMPLOYED", pc.cast(table.column("DAYS_EMPLOYED"), pa.float64()))
    if change == "order":
        return table.select([TARGET, ID, *table.column_names[2:]])
    if change == "row":
        return table.slice(1)
    values = table.column(TARGET).to_numpy().copy()
    values[0] = 1 - values[0]
    return table.set_column(1, TARGET, pa.array(values))


@pytest.mark.parametrize("change", ["float_bit", "string", "missing_moved", "value_365243", "dtype", "order", "row",
                                    "target"])
def test_canonical_comparison_detects_each_change(change):
    source = _source().drop_columns(["CODE_GENDER"])
    assert splits.canonical_problems(source, _mutate(source, change))


def test_canonical_comparison_ignores_row_order():
    source = _source()
    reversed_rows = source.take(np.arange(source.num_rows)[::-1])
    assert splits.canonical_problems(source, reversed_rows) == []
    assert splits.canonical_sha256(source) == splits.canonical_sha256(reversed_rows)


def test_routing_passes_three_layers_and_returns_only_development(tmp_path):
    source = _source()
    split = _membership(tmp_path, source)
    dev, record = _route(tmp_path, source)
    assert set(record) == RECORD_KEYS
    assert all(v is True for v in record["checks"].values())
    assert {"conservation", "disjointness", "canonical_equivalence", "value_preservation", "missing_preserved",
            "value_365243_preserved", "target_preserved", "dtypes_equal"} <= set(record["checks"])
    assert dev.column(ID).to_pylist() == sorted(split["development"].tolist())
    assert isinstance(json.loads(json.dumps(record)), dict)
    assert all(isinstance(c, str) for c in record["columns"])


def test_cross_row_build_fails_value_equivalence(tmp_path):
    source = _source()
    _membership(tmp_path, source)

    def centred(table):
        block = application.build_block(table)
        amount = block.column("AMT_CREDIT")
        return block.set_column(3, "AMT_CREDIT", pc.subtract(amount, pc.mean(amount)))

    with pytest.raises(splits.HoldoutAccessError, match="canonical_equivalence"):
        _route(tmp_path, source, centred)
    stats = splits.sealed_file_stats(tmp_path)
    assert all(stats[k] is None for k in stats if k != "membership")


def test_membership_mismatch_is_refused(tmp_path):
    source = _source()
    _membership(tmp_path, source)
    seal = ev.read_json(tmp_path / splits.SEAL_EVIDENCE_REL)
    seal["membership"]["hashes"]["development_ids"] = "0" * 64
    ev.write_json(tmp_path / splits.SEAL_EVIDENCE_REL, seal)
    with pytest.raises(splits.HoldoutAccessError, match="membership"):
        _route(tmp_path, source)


def test_source_rows_outside_the_membership_fail_conservation(tmp_path):
    source = _source()
    _membership(tmp_path, source)
    extra = pa.concat_tables([source, source.slice(0, 1).set_column(0, ID, pa.array([999_999], pa.int64()))])
    with pytest.raises(splits.HoldoutAccessError, match="conservation"):
        _route(tmp_path, extra)


def test_compare_only_writes_nothing(tmp_path):
    source = _source()
    _membership(tmp_path, source)
    before = _files(tmp_path)
    _, record = _route(tmp_path, source, compare_only=True)
    assert record["checks"]["sealed_bytes_equal"] is False
    assert _files(tmp_path) == before
    _route(tmp_path, source)
    sealed = _files(tmp_path)
    _, record = _route(tmp_path, source, compare_only=True)
    assert record["checks"]["sealed_bytes_equal"] is True
    assert _files(tmp_path) == sealed


def test_sealed_block_is_never_overwritten(tmp_path):
    source = _source()
    _membership(tmp_path, source)
    _, first = _route(tmp_path, source)
    sealed = _files(tmp_path)
    _, again = _route(tmp_path, source, recorded=first)
    assert again["file_sha256"] == first["file_sha256"] and _files(tmp_path) == sealed
    wrong = dict(first, file_sha256="f" * 64)
    with pytest.raises(splits.HoldoutAccessError, match="recorded seal"):
        _route(tmp_path, source, recorded=wrong)
    assert _files(tmp_path) == sealed


def test_routing_is_deterministic_and_leaves_the_source_unchanged(tmp_path):
    source = _source()
    copy_before = source.take(np.arange(source.num_rows))
    records = []
    for name in ("a", "b"):
        root = tmp_path / name
        _membership(root, source)
        dev, record = _route(root, source)
        records.append((splits.canonical_sha256(dev), record["file_sha256"], record["content_sha256"]))
    assert records[0] == records[1]
    assert source.equals(copy_before)


def test_fairness_routing(tmp_path):
    source = _source()
    _membership(tmp_path, source)
    dev, record = _route(tmp_path, source, application.build_fairness, "fairness_code_gender")
    assert dev.column_names == [ID, "CODE_GENDER"] and record["columns"] == [ID, "CODE_GENDER"]
    assert all(v is True for v in record["checks"].values())


def _script():
    spec = importlib.util.spec_from_file_location("clean_application", PROJECT_ROOT / "scripts/clean_application.py")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


@pytest.mark.parametrize("source", ["df.fillna(0)\n", "x.clip(0, 1)\n", "np.quantile(x, 0.9)\n", "x.mean()\n",
                                    "from sklearn.impute import SimpleImputer\n", "x.astype('category')\n",
                                    "s.replace(365243, None)\n", "enc.fit(x)\n"])
def test_no_fit_scan_detects_learned_or_value_changing_calls(source):
    assert _script().no_fit_problems("src/features/example.py", source)


def test_repository_passes_the_no_fit_scan():
    assert _script().no_fit_scan() == []


def _rowwise_change(table):
    block = application.build_block(table)
    days = block.column("DAYS_EMPLOYED")
    changed = pc.if_else(pc.equal(days, 365243), pa.scalar(None, pa.int64()), days)
    return block.set_column(block.column_names.index("DAYS_EMPLOYED"), "DAYS_EMPLOYED", changed)


def test_oracle_catches_a_row_wise_value_change_that_layer_three_accepts(tmp_path):
    source = _source()
    _membership(tmp_path, source)
    _, record = _route(tmp_path, source, _rowwise_change, compare_only=True)
    checks = record["checks"]
    assert checks["canonical_equivalence"] is True
    assert not checks["value_preservation"] and not checks["missing_preserved"]
    assert not checks["value_365243_preserved"]
    with pytest.raises(splits.HoldoutAccessError, match="value_preservation"):
        _route(tmp_path, source, _rowwise_change)


def test_oracle_catches_a_dropped_column(tmp_path):
    source = _source()
    _membership(tmp_path, source)
    _, record = _route(tmp_path, source, lambda t: application.build_block(t).drop_columns(["DAYS_EMPLOYED"]),
                       compare_only=True)
    assert record["checks"]["canonical_equivalence"] is True
    assert not record["checks"]["value_preservation"] and not record["checks"]["dtypes_equal"]


def test_duplicated_source_id_fails_conservation(tmp_path):
    source = _source()
    _membership(tmp_path, source)
    doubled = pa.concat_tables([source, source.slice(0, 1)])
    _, record = _route(tmp_path, doubled, compare_only=True)
    assert not record["checks"]["conservation"] and not record["checks"]["disjointness"]


def test_a_different_sealed_file_on_disk_is_refused(tmp_path):
    source = _source()
    _membership(tmp_path, source)
    before = _files(tmp_path)
    _route(tmp_path, source)
    placed = [p for p in _files(tmp_path) if p not in before]
    assert len(placed) == 1
    placed[0].write_bytes(b"not the sealed block")
    with pytest.raises(splits.HoldoutAccessError, match="on disk"):
        _route(tmp_path, source)
    assert placed[0].read_bytes() == b"not the sealed block"


def test_fairness_record_has_no_vacuous_target_check(tmp_path):
    source = _source()
    _membership(tmp_path, source)
    _, record = _route(tmp_path, source, application.build_fairness, "fairness_code_gender")
    assert "target_preserved" not in record["checks"]


@pytest.mark.parametrize("sample", [
    "x = '" + "holdout" + "_application.parquet'\n",
    "x = '" + "holdout" + "_fairness_code_gender.parquet'\n",
    "from src.pipeline.splits import SEALED_BLOCKS as s\n",
    "splits._verified_membership(root)\n",
])
def test_access_scan_covers_the_new_sealed_names(sample):
    assert splits.scan_source("src/features/example.py", sample)


def test_no_fit_scan_fails_when_routing_calls_an_unscanned_helper():
    module = _script()
    source = "\n".join(f"def {name}():\n    pass\n" for name in module.ROUTING_FUNCTIONS if name != "route_block")
    source += "\ndef helper():\n    pass\n\ndef route_block():\n    helper()\n"
    assert any("helper" in p for p in module.routing_coverage_problems(source))
    assert module.routing_coverage_problems("def route_block():\n    pass\n")
