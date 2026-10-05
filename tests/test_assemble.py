import copy
import importlib.util
import json

import numpy as np
import pyarrow as pa
import pyarrow.compute as pc
import pytest

from src import config
from src.features import assemble
from src.paths import PROJECT_ROOT
from src.pipeline import evidence as ev
from src.pipeline import regression as rg
from src.pipeline import splits

ID = config.ID_COLUMN
LABEL = config.TARGET_COLUMN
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


def _script():
    spec = importlib.util.spec_from_file_location("assemble_features", PROJECT_ROOT / "scripts/assemble_features.py")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


# One small table per block; every value is a function of the key, so each partition can be rebuilt independently.
def _blocks(ids):
    ids = np.asarray(ids, dtype=np.int64)
    x = np.where(ids % 5 == 0, NAN, ids * 0.5 - 600.0)
    text = [None if i % 7 == 0 else f"code{i % 3}" for i in ids]
    return {
        "application": pa.table({ID: ids, LABEL: ids % 2, "APP_X": x, "APP_S": pa.array(text, pa.string())}),
        "bureau": pa.table({ID: ids, "BUR_N": ids % 4}),
        "bureau_balance": pa.table({ID: ids, "BB_N": ids % 3}),
        "previous": pa.table({ID: ids, "PREV_V": -ids * 1.25}),
        "installments": pa.table({ID: ids, "INST_V": np.where(ids % 4 == 0, NAN, ids / 3.0)}),
        "pos": pa.table({ID: ids, "POS_N": ids % 6}),
        "card": pa.table({ID: ids, "CC_V": np.where(ids % 9 == 0, 365243.0, ids * 1.0)}),
    }


COLUMNS = [ID, LABEL, "APP_X", "APP_S", "BUR_N", "BB_N", "PREV_V", "INST_V", "POS_N", "CC_V"]
IDS = np.arange(10, 30, dtype=np.int64)


def _canonical_equal(a, b):
    return not splits.canonical_problems(a, b.replace_schema_metadata(None))


def test_assembly_places_every_block_column_after_the_key_in_order():
    out = assemble.assemble(_blocks(IDS), IDS)
    assert out.column_names == COLUMNS and out.num_rows == IDS.size
    assert out.column(ID).to_pylist() == IDS.tolist()
    for name, table in _blocks(IDS).items():
        names = table.column_names
        assert _canonical_equal(table, out.select(names))


def test_values_and_dtypes_are_kept_exactly():
    out = assemble.assemble(_blocks(IDS), IDS)
    assert [str(f.type) for f in out.schema] == ["int64", "int64", "double", "string", "int64", "int64", "double",
                                                  "double", "int64", "double"]
    assert pc.sum(pc.is_nan(out.column("APP_X"))).as_py() == int((IDS % 5 == 0).sum())
    assert out.column("APP_S").null_count == int((IDS % 7 == 0).sum())
    assert pc.min(out.column("PREV_V")).as_py() < 0
    assert 365243.0 in out.column("CC_V").to_pylist()
    assert all(not pa.types.is_dictionary(f.type) for f in out.schema)


@pytest.mark.parametrize("change", ["missing", "extra", "duplicate", "null"])
def test_a_key_mismatch_stops_the_assembly(change):
    blocks = _blocks(IDS)
    table = blocks["pos"]
    if change == "missing":
        table = table.slice(1)
    elif change == "extra":
        table = pa.concat_tables([table, _blocks([999])["pos"]])
    elif change == "duplicate":
        table = pa.concat_tables([table, table.slice(0, 1)])
    else:
        table = table.set_column(0, ID, pa.array([None, *IDS[1:].tolist()], pa.int64()))
    blocks["pos"] = table
    with pytest.raises(ValueError):
        assemble.assemble(blocks, IDS)


def test_a_repeated_column_name_or_a_missing_block_stops_the_assembly():
    blocks = _blocks(IDS)
    blocks["card"] = blocks["card"].rename_columns([ID, "POS_N"])
    with pytest.raises(ValueError, match="repeated"):
        assemble.assemble(blocks, IDS)
    blocks = _blocks(IDS)
    del blocks["card"]
    with pytest.raises(ValueError, match="seven blocks"):
        assemble.assemble(blocks, IDS)


def test_row_and_block_order_invariance_with_identical_bytes():
    full = assemble.assemble(_blocks(IDS), IDS)
    rng = np.random.default_rng(3)
    blocks = {b: t.take(rng.permutation(t.num_rows)) for b, t in reversed(list(_blocks(IDS).items()))}
    again = assemble.assemble(blocks, IDS[::-1])
    assert splits.canonical_sha256(again) == splits.canonical_sha256(full)
    assert splits.parquet_sha256(again) == splits.parquet_sha256(full)


def test_the_oracle_agrees_and_catches_a_dropped_member_or_swapped_columns():
    script = _script()
    blocks = _blocks(IDS)
    out = assemble.assemble(blocks, IDS)
    reference = script.oracle(blocks, IDS, COLUMNS)
    assert _canonical_equal(out, reference)
    assert not _canonical_equal(out.slice(1), reference)
    swapped = out.select([ID, LABEL, "APP_X", "APP_S", "BB_N", "BUR_N", "PREV_V", "INST_V", "POS_N", "CC_V"])
    assert not _canonical_equal(swapped, reference)


def test_the_label_is_never_named_by_the_assembly_code():
    source = (PROJECT_ROOT / "src/features/assemble.py").read_text(encoding="utf-8")
    assert "TARGET" not in source and _script().label_independent()


def test_new_code_holds_no_sealed_literal_or_gated_name():
    for rel in ("src/features/assemble.py", "scripts/assemble_features.py", "tests/test_assemble.py"):
        assert splits.scan_source(rel, (PROJECT_ROOT / rel).read_text(encoding="utf-8")) == []
    assert _script().scope_scan() == []


@pytest.fixture(scope="module")
def real():
    script = _script()
    sources = script.evidence_sources()
    return script, sources, script.contract_document(sources)


def test_the_real_contract_has_508_valid_entries_and_one_key(real):
    script, sources, doc = real
    entries = script._contract_order(doc["entries"])
    assert [e["name"] for e in entries] == script.expected_columns(sources)
    assert len(entries) == 508 and [e["order"] for e in entries] == list(range(508))
    assert all(tuple(e) == script.fc.FIELDS and e["categories"] is None for e in entries)
    assert script.fc.validate(entries) == []
    assert [e["kind"] for e in entries].count("key") == 1 and entries[0] == sources["application"]["entries"][0]
    assert [e["name"] for e in entries if e["kind"] == "label"] == [LABEL]
    assert sum(e["kind"] == "predictor" for e in entries) == 506
    assert not set(config.FAIRNESS_ONLY_COLUMNS) & {e["name"] for e in entries}


def test_the_six_other_key_entries_are_kept_verbatim_in_the_header(real):
    script, sources, doc = real
    kept = [b["key_entry"] for b in doc["header"]["blocks"]]
    assert kept == [sources[b]["entries"][0] for b in assemble.BLOCKS]
    assert script.provenance_checks(doc, sources)["key_assessments_kept"]
    changed = copy.deepcopy(doc)
    changed["header"]["blocks"][1]["key_entry"]["leakage"] = {"direct": [], "block_references": []}
    assert not script.provenance_checks(changed, sources)["key_assessments_kept"]
    dropped = copy.deepcopy(doc)
    dropped["entries"][0]["leakage"]["direct"] = dropped["entries"][0]["leakage"]["direct"][1:]
    assert not script.provenance_checks(dropped, sources)["key_assessments_kept"]


def test_provenance_covers_80_assessments_and_19_audit_records(real):
    script, sources, doc = real
    assert script.provenance_checks(doc, sources) == {"assessments_covered": True, "key_assessments_kept": True,
                                                      "block_provenance_verbatim": True,
                                                      "audit_records_unchanged": True}
    # Block-level assessments, such as the column-set assessment CS-15.C1, live only in the header.
    lost = copy.deepcopy(doc)
    for h in lost["header"]["evidence"]:
        h["leakage_provenance"] = {}
    checks = script.provenance_checks(lost, sources)
    assert not checks["assessments_covered"] and not checks["block_provenance_verbatim"]


def test_ablation_counts_are_derived_from_the_entries(real):
    script, _, doc = real
    counts = {g: v["predictors"] for g, v in doc["header"]["ablation"].items()}
    assert counts == {"A": 393, "B": 410, "C": 489, "D": 506}
    changed = copy.deepcopy(doc["entries"])
    next(e for e in changed if e["kind"] == "predictor")["ablation_groups"] = ["D"]
    assert script.ablation(changed)["A"]["predictors"] == 392


def test_missing_semantics_follow_dtype_for_derived_entries():
    script = _script()
    table = pa.table({ID: [1, 2], "N": pa.array([0, 3], pa.int64()), "V": [1.5, NAN]})
    base = {"is_raw_input": False, "kind": "predictor"}
    good = [{"name": ID, "kind": "key", "dtype": "int64", "missing_semantics": "NOT_APPLICABLE", "is_raw_input": True},
            {**base, "name": "N", "dtype": "int64", "missing_semantics": "NOT_APPLICABLE"},
            {**base, "name": "V", "dtype": "double", "missing_semantics": "NO_SOURCE_ROWS"}]
    assert script.missing_problems(good, table) == []
    wrong_count = copy.deepcopy(good)
    wrong_count[1]["missing_semantics"] = "NO_SOURCE_ROWS"
    wrong_value = copy.deepcopy(good)
    wrong_value[2]["missing_semantics"] = "NOT_APPLICABLE"
    assert script.missing_problems(wrong_count, table) and script.missing_problems(wrong_value, table)
    missing_count = pa.table({ID: [1, 2], "N": pa.array([0, None], pa.int64()), "V": [1.5, NAN]})
    assert script.missing_problems(good, missing_count)


def _membership(root, n=60):
    rng = np.random.default_rng(5)
    ids = np.arange(1000, 1000 + n, dtype=np.int64)
    frame = pa.table({ID: ids, LABEL: (rng.random(n) < 0.3).astype(np.int64)}).to_pandas()
    split = splits.make_split(frame)
    splits.write_artifacts(root, split, {"path": "source.parquet", "sha256": "0" * 64})
    ev.write_json(root / splits.SEAL_EVIDENCE_REL,
                  {"membership": {"hashes": splits.membership_hashes(split)}, **splits.seal_record(root)})
    return ids


def _sealed_blocks(root):
    # Seals one table per block through the reviewed routing function; returns the Development blocks and hashes.
    ids = _membership(root)
    development, recorded = {}, {}
    for block, table in _blocks(ids).items():
        dev, record = splits.route_rows(root, root, table, ID, lambda rows, part: rows.sort_by(ID), block,
                                        table.column_names)
        development[block], recorded[block] = dev, record["file_sha256"]
    return ids, development, recorded


def _files(root):
    return {p: (p.stat().st_size, p.stat().st_mtime_ns) for p in root.rglob("*") if p.is_file()}


def test_the_boundary_assembles_both_partitions_and_returns_only_metadata(tmp_path):
    ids, development, recorded = _sealed_blocks(tmp_path)
    before = _files(tmp_path)
    dev, record = splits.assemble_sealed(tmp_path, tmp_path, development, recorded, assemble.assemble, COLUMNS,
                                         ids.size, compare_only=True)
    assert _files(tmp_path) == before
    assert set(record) == _script().RECORD_KEYS and all(isinstance(v, bool) for v in record["checks"].values())
    assert all(v for k, v in record["checks"].items() if k != "sealed_bytes_equal")
    assert dev.column_names == COLUMNS
    assert np.array_equal(np.sort(dev.column(ID).to_numpy()), np.sort(splits.load_development(tmp_path)[ID]))
    _, wrong_total = splits.assemble_sealed(tmp_path, tmp_path, development, recorded, assemble.assemble, COLUMNS,
                                            ids.size + 1, compare_only=True)
    assert wrong_total["checks"]["conservation"] is False


def test_the_boundary_seals_once_and_never_replaces(tmp_path):
    ids, development, recorded = _sealed_blocks(tmp_path)
    before = _files(tmp_path)
    _, first = splits.assemble_sealed(tmp_path, tmp_path, development, recorded, assemble.assemble, COLUMNS, ids.size)
    sealed = _files(tmp_path)
    assert len(sealed) == len(before) + 1
    splits.assemble_sealed(tmp_path, tmp_path, development, recorded, assemble.assemble, COLUMNS, ids.size,
                           recorded=first)
    assert _files(tmp_path) == sealed
    with pytest.raises(splits.HoldoutAccessError, match="recorded seal"):
        splits.assemble_sealed(tmp_path, tmp_path, development, recorded, assemble.assemble, COLUMNS, ids.size,
                               recorded=dict(first, file_sha256="f" * 64))
    assert _files(tmp_path) == sealed


def test_a_sealed_block_with_another_hash_is_refused_before_use(tmp_path):
    ids, development, recorded = _sealed_blocks(tmp_path)
    with pytest.raises(splits.HoldoutAccessError, match="pos block differs"):
        splits.assemble_sealed(tmp_path, tmp_path, development, dict(recorded, pos="0" * 64), assemble.assemble,
                               COLUMNS, ids.size, compare_only=True)
    del development["card"]
    with pytest.raises(splits.HoldoutAccessError):
        splits.assemble_sealed(tmp_path, tmp_path, development, recorded, assemble.assemble, COLUMNS, ids.size,
                               compare_only=True)


def test_the_boundary_detects_an_assembly_that_mixes_customers(tmp_path):
    ids, development, recorded = _sealed_blocks(tmp_path)

    def centred(blocks, part):
        out = assemble.assemble(blocks, part)
        col = out.column("PREV_V")
        return out.set_column(out.column_names.index("PREV_V"), "PREV_V", pc.subtract(col, pc.mean(col)))

    _, record = splits.assemble_sealed(tmp_path, tmp_path, development, recorded, centred, COLUMNS, ids.size,
                                       compare_only=True)
    assert record["checks"]["canonical_equivalence"] is False
    with pytest.raises(splits.HoldoutAccessError, match="canonical_equivalence"):
        splits.assemble_sealed(tmp_path, tmp_path, development, recorded, centred, COLUMNS, ids.size)


def test_the_exposure_check_rejects_extra_fields(tmp_path):
    script = _script()
    ids, development, recorded = _sealed_blocks(tmp_path)
    _, record = splits.assemble_sealed(tmp_path, tmp_path, development, recorded, assemble.assemble, COLUMNS,
                                       ids.size, compare_only=True)
    holdout = {k: record[k] for k in script.HOLDOUT_KEYS}
    assert script.exposure_problems({"holdout": holdout}, record) == []
    leaked = {"holdout": dict(holdout, rows=1), "holdout_rows": 1}
    assert len(script.exposure_problems(leaked, dict(record, ids=[1]))) == 3


def _scope_gate(detail):
    return [("FAIL", "G23", "writes only in the allowed paths", str(detail))]


def test_the_unlisted_artifacts_finding_needs_the_exact_later_listing(monkeypatch):
    script = _script()
    detail = [f"data/processed holds {script.LATER_PROCESSED}", "artifacts holds unexpected files"]
    monkeypatch.setattr(rg, "artifacts_listing", lambda: list(script.LATER_ARTIFACTS))
    out = rg.classify(script.BASELINE, "STEP 2.6", _scope_gate(detail), (59, 11, 8), (59, 11, 8),
                      script.ALLOWED_STATUS, [], 9)
    assert [(f["item"], f["reason"]) for f in out[rg.CLASSES[2]]] == [("STEP 2.6 G23", "LATER_STEP_OUTPUTS")]
    monkeypatch.setattr(rg, "artifacts_listing", lambda: [*script.LATER_ARTIFACTS, "notes.json"])
    out = rg.classify(script.BASELINE, "STEP 2.6", _scope_gate(detail), (59, 11, 8), (59, 11, 8),
                      script.ALLOWED_STATUS, [], 9)
    assert [f["reason"] for f in out[rg.CLASSES[0]]] == ["CAUSE_NOT_PROVEN"] and not out[rg.CLASSES[2]]
    unlisted = rg.Baseline(**{**script.BASELINE.__dict__, "later_listings": {}})
    monkeypatch.setattr(rg, "artifacts_listing", lambda: list(script.LATER_ARTIFACTS))
    out = rg.classify(unlisted, "STEP 2.6", _scope_gate(["artifacts holds unexpected files"]), (59, 11, 8),
                      (59, 11, 8), script.ALLOWED_STATUS, [], 9)
    assert [f["reason"] for f in out[rg.CLASSES[0]]] == ["CAUSE_NOT_PROVEN"]


def test_listed_artifacts_and_the_step_rows_classify_without_error():
    script = _script()
    detail = [f"artifacts holds {script.LATER_ARTIFACTS}"]
    out = rg.classify(script.BASELINE, "STEP 2.2", [("FAIL", "G20", "writes", str(detail))], (59, 11, 8),
                      (57, 9, 8), script.ALLOWED_STATUS, [], 9)
    assert [f["reason"] for f in out[rg.CLASSES[2]]] == ["LATER_STEP_OUTPUTS"]
    assert rg.GOVERNANCE_GATES["STEP 2.6"][:2] == ("G25", (59, 11, 8)) and rg.SCOPE_GATES["STEP 2.6"] == "G23"
    assert list(script.BASELINE.validators) == ["STEP 2.6", "STEP 2.5 INST", "STEP 2.5 PREV", "STEP 2.4", "STEP 2.3",
                                                "STEP 2.2", "STEP 2.1", "STEP 1.8"]
    assert set(script.DETERMINISM_GATES) == {"STEP 2.6", "STEP 2.5 INST", "STEP 2.5 PREV", "STEP 2.4"}
    stray = ["unexpected change: ?? notes.txt"]
    out = rg.classify(script.BASELINE, "STEP 2.6", _scope_gate(stray), (59, 11, 8), (59, 11, 8),
                      script.ALLOWED_STATUS, [], 9)
    assert [f["reason"] for f in out[rg.CLASSES[0]]] == ["CAUSE_NOT_PROVEN"]


def test_the_report_is_unchanged_by_a_json_round_trip_of_its_evidence():
    script = _script()
    # The build renders from an in-memory object whose dicts keep insertion order; the stored evidence is canonical
    # JSON with sorted keys. Both renderings must be identical.
    built = ev.read_json(PROJECT_ROOT / script.EVIDENCE_REL)
    built["contract"]["document"]["header"]["policies"] = dict(script.POLICIES)
    assert list(script.POLICIES) != sorted(script.POLICIES)
    stored = json.loads(ev.canonical_json(built))
    assert script.render(built) == script.render(stored)
