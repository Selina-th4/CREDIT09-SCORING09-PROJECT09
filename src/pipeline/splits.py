from __future__ import annotations

import ast
import hashlib
import math
from pathlib import Path

import numpy as np
import pandas as pd
import pyarrow as pa
import pyarrow.compute as pc
import pyarrow.parquet as pq
from sklearn.model_selection import StratifiedKFold, train_test_split

from src import config
from src.pipeline import evidence as ev
from src.pipeline.staging import PARQUET_OPTIONS

ID = config.ID_COLUMN
TARGET = config.TARGET_COLUMN

# This module is the only place that knows where the sealed Holdout lives.
SPLITS_REL = Path("artifacts/splits.json")
HOLDOUT_IDS_REL = Path("data/sealed/holdout_ids.parquet")
UNLOCK_LOG_REL = Path("docs/evidence/09-holdout-seal/unlock_log.json")
SEAL_EVIDENCE_REL = Path("docs/evidence/09-holdout-seal/evidence.json")
SEALED_BLOCKS = {
    "application": Path("data/sealed/holdout_application.parquet"),
    "fairness_code_gender": Path("data/sealed/holdout_fairness_code_gender.parquet"),
    "bureau": Path("data/sealed/holdout_bureau.parquet"),
    "bureau_balance": Path("data/sealed/holdout_bureau_balance.parquet"),
    "previous": Path("data/sealed/holdout_previous.parquet"),
    "installments": Path("data/sealed/holdout_installments.parquet"),
    "pos": Path("data/sealed/holdout_pos.parquet"),
    "card": Path("data/sealed/holdout_card.parquet"),
    "feature_table": Path("data/sealed/holdout_feature_table.parquet"),
}
# Values whose per-column counts must survive routing unchanged.
WATCHED_VALUES = (365243,)
# Membership helpers the routing code may call; they read the seal and write nothing derived from data.
MEMBERSHIP_HELPERS = ("load_development", "stored_hashes", "seal_record", "initial_unlock_log", "_holdout_ids_from_file",
                      "_ids_text", "_folds_text", "_place")
HOLDOUT_KEY = "holdout_ids"
LOG_KEY = "unlock_log"

UNLOCK_PHASE = "PHASE 4"
LABELS = (0, 1)

SCAN_DIRS = ("src", "scripts", "tests")
SCAN_OWNERS = ("src/pipeline/splits.py", "tests/test_holdout_seal.py")
# An existence check and its message; neither reads sealed data.
SCAN_ALLOWED_LITERALS = (("scripts/prepare_inputs.py", "data/sealed"),
                         ("scripts/prepare_inputs.py", "data/sealed exists"))
SEALED_MARKERS = ("data/sealed", "holdout_ids", "holdout_feature_table", "unlock_log", "holdout_application",
                  "holdout_fairness", "holdout_bureau", "holdout_previous", "holdout_installments",
                  "holdout_pos", "holdout_card")
GATED_NAMES = ("open_holdout_ids", "record_unlock", "HOLDOUT_IDS_REL", "UNLOCK_LOG_REL", "_holdout_ids_from_file",
               "SEALED_BLOCKS", "_verified_membership")


class HoldoutAccessError(RuntimeError):
    pass


def split_params() -> dict:
    return {
        "seed": config.SEED,
        "holdout_ratio": config.HOLDOUT_RATIO,
        "n_folds": config.N_FOLDS,
        "stratify": TARGET,
        "shuffle": True,
        "ordering": f"{ID} ascending",
        "split_function": "sklearn.model_selection.train_test_split",
        "fold_function": "sklearn.model_selection.StratifiedKFold",
        "source": "src/config.py",
    }


def make_split(frame: pd.DataFrame) -> dict:
    order = frame.sort_values(ID, kind="mergesort").reset_index(drop=True)
    ids = order[ID].to_numpy(dtype=np.int64)
    labels = order[TARGET].to_numpy()
    dev_pos, hold_pos = train_test_split(
        np.arange(len(order)), test_size=config.HOLDOUT_RATIO, stratify=labels,
        random_state=config.SEED, shuffle=True)
    dev_pos, hold_pos = np.sort(dev_pos), np.sort(hold_pos)
    folds = np.full(len(dev_pos), -1, dtype=np.int64)
    kfold = StratifiedKFold(n_splits=config.N_FOLDS, shuffle=True, random_state=config.SEED)
    for k, (_, test) in enumerate(kfold.split(np.zeros(len(dev_pos)), labels[dev_pos])):
        folds[test] = k
    return {"development": ids[dev_pos], "folds": folds, "holdout": ids[hold_pos]}


def _ids_text(ids) -> bytes:
    return "".join(f"{int(i)}\n" for i in ids).encode("utf-8")


def _folds_text(ids, folds) -> bytes:
    return "".join(f"{int(i)},{int(f)}\n" for i, f in zip(ids, folds)).encode("utf-8")


def membership_hashes(split: dict) -> dict:
    return {
        "development_ids": ev.sha256_bytes(_ids_text(split["development"])),
        HOLDOUT_KEY: ev.sha256_bytes(_ids_text(split["holdout"])),
        "fold_assignment": ev.sha256_bytes(_folds_text(split["development"], split["folds"])),
    }


def class_counts(labels) -> dict:
    counts = pd.Series(labels).value_counts()
    return {str(c): int(counts.get(c, 0)) for c in LABELS}


def source_checks(frame: pd.DataFrame) -> dict:
    ids, labels = frame[ID], frame[TARGET]
    present = labels.dropna()
    return {
        "rows": int(len(frame)),
        "distinct_ids": int(ids.nunique()),
        "null_ids": int(ids.isna().sum()),
        "null_targets": int(labels.isna().sum()),
        "target_values": sorted(present.unique().tolist()),
        "class_counts": class_counts(present),
    }


def membership_checks(source_ids, split: dict) -> dict:
    source = pd.Index(source_ids).unique()
    dev, hold = pd.Index(split["development"]), pd.Index(split["holdout"])
    union = dev.append(hold).unique()
    return {
        "overlap": int(len(dev.unique().intersection(hold.unique()))),
        "union_equals_source": bool(union.sort_values().equals(source.sort_values())),
        "missing": int(len(source.difference(union))),
        "extra": int(len(union.difference(source))),
        "duplicates_development": int(dev.duplicated().sum()),
        "duplicates_holdout": int(hold.duplicated().sum()),
    }


def partition_counts(frame: pd.DataFrame, split: dict) -> dict:
    label = pd.Series(frame[TARGET].to_numpy(), index=frame[ID].to_numpy())
    dev = split["development"]
    source = class_counts(label)
    development = class_counts(label.loc[dev])
    folds = split["folds"]
    in_range = (folds >= 0) & (folds < config.N_FOLDS)
    return {
        "development": {"rows": int(len(dev)), "class_counts": development},
        "holdout": {"rows": int(len(split["holdout"])),
                    "class_counts": {c: source[c] - development[c] for c in source}},
        "folds": {
            "sizes": [int((folds == k).sum()) for k in range(config.N_FOLDS)],
            "class_counts": [class_counts(label.loc[dev[folds == k]]) for k in range(config.N_FOLDS)],
            "unassigned": int((~in_range).sum()),
            "multiple": int(pd.Index(dev).duplicated().sum()),
        },
    }


def expected_sizes(rows: int) -> dict:
    holdout = math.ceil(config.HOLDOUT_RATIO * rows)
    development = rows - holdout
    return {"holdout_rows": holdout, "development_rows": development,
            "fold_sizes": sorted({development // config.N_FOLDS, -(-development // config.N_FOLDS)})}


def stratification_problems(source_counts: dict, holdout_counts: dict, holdout_rows: int) -> list:
    ratio = config.HOLDOUT_RATIO
    rows = sum(source_counts.values())
    problems = []
    if not abs(holdout_rows - ratio * rows) < 1:
        problems.append(f"holdout rows {holdout_rows} vs {ratio * rows}")
    for c, n in source_counts.items():
        if abs(holdout_counts[c] - ratio * n) > 1:
            problems.append(f"holdout class {c}: {holdout_counts[c]} vs {ratio * n}")
    return problems


def fold_partition_problems(dev_rows: int, folds: dict) -> list:
    k = config.N_FOLDS
    problems = []
    if folds["unassigned"] or folds["multiple"] or sum(folds["sizes"]) != dev_rows:
        problems.append("folds do not partition the development set")
    for i, size in enumerate(folds["sizes"]):
        if size not in (dev_rows // k, -(-dev_rows // k)):
            problems.append(f"fold {i} size {size}")
    return problems


def fold_stratification_problems(dev_counts: dict, folds: dict) -> list:
    k = config.N_FOLDS
    problems = []
    for i in range(k):
        for c, n in dev_counts.items():
            if abs(folds["class_counts"][i][c] - n / k) > 1:
                problems.append(f"fold {i} class {c}: {folds['class_counts'][i][c]} vs {n / k}")
    return problems


def _holdout_ids_from_file(path: Path) -> np.ndarray:
    return pq.read_table(path, columns=[ID]).column(ID).to_numpy()


def stored_hashes(root: Path) -> dict:
    found = {}
    splits_path, holdout_path = root / SPLITS_REL, root / HOLDOUT_IDS_REL
    if splits_path.exists():
        dev = ev.read_json(splits_path)["development"]
        found["development_ids"] = ev.sha256_bytes(_ids_text(dev["ids"]))
        found["fold_assignment"] = ev.sha256_bytes(_folds_text(dev["ids"], dev["folds"]))
    if holdout_path.exists():
        found[HOLDOUT_KEY] = ev.sha256_bytes(_ids_text(_holdout_ids_from_file(holdout_path)))
    return found


def authority_problems(root: Path, hashes: dict, committed: dict | None) -> list:
    problems = [f"stored {k} membership differs" for k, v in stored_hashes(root).items() if hashes[k] != v]
    splits_path = root / SPLITS_REL
    if splits_path.exists():
        stored = ev.read_json(splits_path)
        if stored["membership_sha256"] != hashes or stored["holdout"]["ids_sha256"] != hashes[HOLDOUT_KEY]:
            problems.append("hashes recorded in the split artifact differ")
    if committed is not None and committed != hashes:
        problems.append("membership differs from the recorded evidence")
    return problems


def initial_unlock_log() -> dict:
    return {"unlock_count": 0, "events": []}


def _place(path: Path, write, expected_sha: str | None) -> None:
    # Written beside the target first, so a file that would not match the recorded seal never lands.
    tmp = path.with_name(path.name + ".tmp")
    tmp.parent.mkdir(parents=True, exist_ok=True)
    write(tmp)
    if expected_sha is not None and ev.sha256_bytes(tmp.read_bytes()) != expected_sha:
        tmp.unlink()
        raise HoldoutAccessError(f"rebuilt {path.name} differs from the recorded seal")
    tmp.replace(path)


def write_artifacts(root: Path, split: dict, source: dict, recorded: dict | None = None) -> None:
    splits_path, holdout_path, log_path = root / SPLITS_REL, root / HOLDOUT_IDS_REL, root / UNLOCK_LOG_REL
    if log_path.exists() and ev.read_json(log_path) != initial_unlock_log():
        raise HoldoutAccessError(f"{UNLOCK_LOG_REL} is not in its initial state")
    if not log_path.exists() and any((root / r).exists() for r in (SPLITS_REL, HOLDOUT_IDS_REL, SEAL_EVIDENCE_REL)):
        raise HoldoutAccessError(f"{UNLOCK_LOG_REL} is missing while sealed artifacts exist")
    if not splits_path.exists():
        content = {
            "params": split_params(),
            "source": source,
            "development": {"ids": [int(i) for i in split["development"]],
                            "folds": [int(f) for f in split["folds"]]},
            "holdout": {"rows": int(len(split["holdout"])),
                        "ids_sha256": ev.sha256_bytes(_ids_text(split["holdout"]))},
            "membership_sha256": membership_hashes(split),
        }
        _place(splits_path, lambda p: ev.write_json(p, content),
               recorded and recorded["artifacts"]["splits"]["sha256"])
    if not holdout_path.exists():
        frame = pd.DataFrame({ID: split["holdout"].astype(np.int64)})
        _place(holdout_path, lambda p: frame.to_parquet(p, **PARQUET_OPTIONS),
               recorded and recorded["artifacts"][HOLDOUT_KEY]["file_sha256"])
    if not log_path.exists():
        ev.write_json(log_path, initial_unlock_log())


def seal_split(root: Path, split: dict, source: dict, recorded: dict | None) -> dict:
    hashes = membership_hashes(split)
    committed = None
    if recorded is not None:
        committed = {k: v for k, v in recorded["membership"]["hashes"].items() if k != "provenance"}
    problems = authority_problems(root, hashes, committed)
    if problems:
        raise HoldoutAccessError("stored membership is authoritative: " + "; ".join(problems))
    write_artifacts(root, split, source, recorded)
    record = seal_record(root)
    problems = seal_problems(record, hashes)
    if recorded is not None and record["artifacts"] != recorded["artifacts"]:
        problems.append("sealed artifacts differ from the recorded seal")
    if problems:
        raise HoldoutAccessError("; ".join(problems))
    return record


def load_development(root: Path) -> pd.DataFrame:
    dev = ev.read_json(root / SPLITS_REL)["development"]
    return pd.DataFrame({ID: np.asarray(dev["ids"], dtype=np.int64), "fold": np.asarray(dev["folds"], dtype=np.int64)})


def seal_record(root: Path) -> dict:
    splits_path, holdout_path, log_path = root / SPLITS_REL, root / HOLDOUT_IDS_REL, root / UNLOCK_LOG_REL
    holdout = pq.read_table(holdout_path)
    return {
        "artifacts": {
            "splits": {"path": SPLITS_REL.as_posix(), "sha256": ev.sha256_bytes(splits_path.read_bytes())},
            HOLDOUT_KEY: {
                "path": HOLDOUT_IDS_REL.as_posix(),
                "file_sha256": ev.sha256_bytes(holdout_path.read_bytes()),
                "content_sha256": ev.sha256_bytes(_ids_text(holdout.column(ID).to_numpy())),
                "rows": int(holdout.num_rows),
                "columns": holdout.column_names,
            },
        },
        LOG_KEY: {"path": UNLOCK_LOG_REL.as_posix(), "sha256": ev.sha256_bytes(log_path.read_bytes()),
                  "state": ev.read_json(log_path)},
    }


def seal_problems(record: dict, hashes: dict) -> list:
    holdout = record["artifacts"][HOLDOUT_KEY]
    problems = []
    if holdout["content_sha256"] != hashes[HOLDOUT_KEY]:
        problems.append("holdout file content differs from the membership")
    if holdout["columns"] != [ID]:
        problems.append(f"holdout file columns {holdout['columns']}")
    if record[LOG_KEY]["state"] != initial_unlock_log():
        problems.append("unlock log is not in its initial state")
    return problems


def local_artifact_problems(root: Path) -> list:
    problems = []
    for rel in (SPLITS_REL, HOLDOUT_IDS_REL):
        folder = root / rel.parent
        names = sorted(p.name for p in folder.iterdir() if p.name != ".gitkeep") if folder.exists() else []
        if names != [rel.name]:
            problems.append(f"{rel.parent.as_posix()} holds {names}")
    return problems


def artifact_paths() -> tuple:
    return SPLITS_REL, HOLDOUT_IDS_REL, UNLOCK_LOG_REL


def seal_evidence_files() -> tuple:
    return SEAL_EVIDENCE_REL.as_posix(), UNLOCK_LOG_REL.as_posix()


def _valid_event(event) -> bool:
    return (isinstance(event, dict) and event.get("phase") == UNLOCK_PHASE
            and isinstance(event.get("authorization"), str) and bool(event["authorization"].strip()))


def record_unlock(log_path: Path, event: dict) -> None:
    if ev.read_json(log_path) != initial_unlock_log():
        raise HoldoutAccessError("unlock refused: the Holdout has already been unlocked or the log is altered")
    if not _valid_event(event):
        raise HoldoutAccessError(f"unlock refused: the event needs phase {UNLOCK_PHASE!r} and an authorization")
    ev.write_json(log_path, {"unlock_count": 1, "events": [event]})


def open_holdout_ids(root: Path, log_path: Path, evidence_path: Path) -> np.ndarray:
    # The log is checked before the sealed file is touched.
    if not log_path.exists():
        raise HoldoutAccessError("Holdout is sealed: unlock log missing")
    log = ev.read_json(log_path)
    events = log.get("events") if isinstance(log, dict) else None
    count = log.get("unlock_count") if isinstance(log, dict) else None
    if count == 0 and events == []:
        raise HoldoutAccessError("Holdout is sealed: no unlock event")
    if type(count) is not int or count != 1 or not isinstance(events, list) or len(events) != 1 or not _valid_event(events[0]):
        raise HoldoutAccessError("Holdout is sealed: unlock log is not valid")
    recorded = ev.read_json(evidence_path)["artifacts"][HOLDOUT_KEY]
    path = root / HOLDOUT_IDS_REL
    if not path.exists() or ev.sha256_bytes(path.read_bytes()) != recorded["file_sha256"]:
        raise HoldoutAccessError("Holdout seal broken: file hash differs from the evidence")
    ids = _holdout_ids_from_file(path)
    if ev.sha256_bytes(_ids_text(ids)) != recorded["content_sha256"]:
        raise HoldoutAccessError("Holdout seal broken: content hash differs from the evidence")
    return ids


def sealed_access_refused(root: Path) -> bool:
    try:
        open_holdout_ids(root, root / UNLOCK_LOG_REL, root / SEAL_EVIDENCE_REL)
    except HoldoutAccessError as exc:
        return str(exc).startswith("Holdout is sealed")
    return False


def _is_numeric(dtype) -> bool:
    return pa.types.is_floating(dtype) or pa.types.is_integer(dtype)


def _missing(column):
    return pc.is_null(column, nan_is_null=True)


def canonical(table: pa.Table) -> pa.Table:
    return table.sort_by([(ID, "ascending")])


def _column_equal(a, b) -> bool:
    if a.type != b.type or len(a) != len(b):
        return False
    if len(a) == 0:
        return True
    a_missing, b_missing = _missing(a), _missing(b)
    if not pc.all(pc.equal(a_missing, b_missing)).as_py():
        return False
    a_values, b_values = pc.filter(a, pc.invert(a_missing)), pc.filter(b, pc.invert(b_missing))
    if pa.types.is_floating(a.type):
        # Bit-level comparison: no tolerance, and the sign of zero counts.
        x, y = a_values.to_numpy(), b_values.to_numpy()
        return bool(np.array_equal(x.view(f"i{x.dtype.itemsize}"), y.view(f"i{y.dtype.itemsize}")))
    return a_values.equals(b_values)


def canonical_problems(expected: pa.Table, actual: pa.Table) -> list:
    if expected.column_names != actual.column_names:
        return ["column names or order differ"]
    if [f.type for f in expected.schema] != [f.type for f in actual.schema]:
        return ["column types differ"]
    if expected.num_rows != actual.num_rows:
        return ["row counts differ"]
    e, a = canonical(expected), canonical(actual)
    return [f"{name}: values differ" for name in e.column_names if not _column_equal(e.column(name), a.column(name))]


def canonical_sha256(table: pa.Table) -> str:
    t = canonical(table)
    digest = hashlib.sha256()
    for name in t.column_names:
        column = t.column(name)
        missing = _missing(column)
        digest.update(f"{name}\t{column.type}\n".encode("utf-8"))
        digest.update(np.packbits(missing.to_numpy(zero_copy_only=False)).tobytes())
        present = pc.filter(column, pc.invert(missing))
        if _is_numeric(column.type):
            digest.update(present.to_numpy().tobytes())
        else:
            for value in present.to_pylist():
                data = value.encode("utf-8")
                digest.update(len(data).to_bytes(8, "little") + data)
    return digest.hexdigest()


def _value_count(column, value) -> int:
    if not _is_numeric(column.type):
        return 0
    return int(pc.sum(pc.equal(column, value)).as_py() or 0)


def _counts(table: pa.Table) -> dict:
    return {name: (int(pc.sum(_missing(table.column(name))).as_py() or 0),
                   tuple(_value_count(table.column(name), v) for v in WATCHED_VALUES))
            for name in table.column_names}


def _parquet_bytes(table: pa.Table) -> bytes:
    sink = pa.BufferOutputStream()
    # The pandas-only keys are dropped; every other staging option goes to the Arrow writer unchanged.
    options = {k: v for k, v in PARQUET_OPTIONS.items() if k not in ("engine", "index")}
    pq.write_table(table, sink, **options)
    return sink.getvalue().to_pybytes()


class ArtifactMismatch(RuntimeError):
    pass


def parquet_sha256(table: pa.Table) -> str:
    return ev.sha256_bytes(_parquet_bytes(table))


def settle_parquet(path: Path, table: pa.Table, expected_sha: str | None = None) -> str:
    data = _parquet_bytes(table)
    sha = ev.sha256_bytes(data)
    if expected_sha is not None and sha != expected_sha:
        raise ArtifactMismatch(f"rebuilt {path.name} differs from the recorded artifact")
    if path.exists():
        if ev.sha256_bytes(path.read_bytes()) != sha:
            raise ArtifactMismatch(f"{path.name} on disk differs from the rebuild")
        return sha
    _place(path, lambda target: target.write_bytes(data), sha)
    return sha


def sealed_file_stats(root: Path) -> dict:
    files = {"membership": HOLDOUT_IDS_REL, **SEALED_BLOCKS}
    stats = {}
    for name, rel in files.items():
        path = root / rel
        stats[name] = (path.stat().st_size, path.stat().st_mtime_ns, path.stat().st_ino) if path.exists() else None
    return stats


def sealed_dir_problems(root: Path) -> list:
    folder = root / HOLDOUT_IDS_REL.parent
    expected = {HOLDOUT_IDS_REL.name, *(rel.name for rel in SEALED_BLOCKS.values())}
    names = {f.name for f in folder.iterdir() if f.name != ".gitkeep"} if folder.exists() else set()
    return [] if names == expected else ["sealed directory holds unexpected or missing files"]


def _verified_membership(root: Path) -> tuple:
    seal = ev.read_json(root / SEAL_EVIDENCE_REL)
    hashes = {k: v for k, v in seal["membership"]["hashes"].items() if k != "provenance"}
    if stored_hashes(root) != hashes:
        raise HoldoutAccessError("membership differs from the sealed evidence")
    if seal_record(root)["artifacts"] != seal["artifacts"]:
        raise HoldoutAccessError("sealed membership artifacts differ from the evidence")
    if ev.read_json(root / UNLOCK_LOG_REL) != initial_unlock_log():
        raise HoldoutAccessError("unlock log is not in its initial state")
    return load_development(root)[ID].to_numpy(), _holdout_ids_from_file(root / HOLDOUT_IDS_REL)


def route_block(membership_root: Path, out_root: Path, source: pa.Table, build, block: str, expected_columns: list,
                recorded: dict | None = None, compare_only: bool = False) -> tuple:
    rel = SEALED_BLOCKS[block]
    dev_ids, hold_ids = _verified_membership(membership_root)
    ids = source.column(ID)
    in_dev = pc.is_in(ids, value_set=pa.array(dev_ids))
    in_hold = pc.is_in(ids, value_set=pa.array(hold_ids))
    all_ids = ids.to_numpy()
    n_dev, n_hold = int(pc.sum(in_dev).as_py() or 0), int(pc.sum(in_hold).as_py() or 0)

    development = build(source.filter(in_dev))
    holdout = build(source.filter(in_hold))
    built = build(source)
    union = pa.concat_tables([development, holdout])
    # The oracle's expectation comes from the caller, never from the build under test.
    expected = source.select(list(expected_columns))
    names = list(expected_columns)
    checks = {
        "conservation": n_dev + n_hold == source.num_rows == len(dev_ids) + len(hold_ids),
        "disjointness": (np.intersect1d(dev_ids, hold_ids).size == 0
                         and not pc.any(pc.and_(in_dev, in_hold)).as_py()
                         and np.unique(all_ids).size == all_ids.size
                         and np.array_equal(np.union1d(dev_ids, hold_ids), np.unique(all_ids))),
        "membership_equal": (np.array_equal(np.sort(development.column(ID).to_numpy()), np.sort(dev_ids))
                             and np.array_equal(np.sort(holdout.column(ID).to_numpy()), np.sort(hold_ids))),
        "canonical_equivalence": not canonical_problems(built, union),
        "value_preservation": not canonical_problems(expected, union),
        "dtypes_equal": names == union.column_names and [f.type for f in expected.schema] == [f.type for f in union.schema],
        "missing_preserved": {k: v[0] for k, v in _counts(expected).items()} == {k: v[0] for k, v in _counts(union).items()},
        "value_365243_preserved": {k: v[1] for k, v in _counts(expected).items()} == {k: v[1] for k, v in _counts(union).items()},
    }
    if TARGET in names:
        checks["target_preserved"] = (TARGET in union.column_names and expected.num_rows == union.num_rows
                                      and _column_equal(canonical(expected).column(TARGET),
                                                        canonical(union).column(TARGET)))
    data = _parquet_bytes(holdout)
    sha = ev.sha256_bytes(data)
    record = {"block": block, "path": rel.as_posix(), "file_sha256": sha,
              "content_sha256": canonical_sha256(holdout), "columns": holdout.column_names, "checks": checks}
    path = out_root / rel
    recorded_sha = recorded["file_sha256"] if recorded else None
    if compare_only:
        checks["sealed_bytes_equal"] = (path.exists() and ev.sha256_bytes(path.read_bytes()) == sha
                                        and recorded_sha in (None, sha))
        return development, record
    failed = [k for k, ok in checks.items() if not ok]
    if failed:
        raise HoldoutAccessError("routing checks failed: " + ", ".join(failed))
    if recorded_sha is not None and recorded_sha != sha:
        raise HoldoutAccessError(f"rebuilt {block} block differs from the recorded seal")
    if path.exists():
        if ev.sha256_bytes(path.read_bytes()) != sha:
            raise HoldoutAccessError(f"sealed {block} block on disk differs from the rebuild")
    else:
        _place(path, lambda target: target.write_bytes(data), sha)
    checks["sealed_bytes_equal"] = True
    return development, record


def _settle_sealed(path: Path, block: str, data: bytes, recorded_sha: str | None) -> None:
    sha = ev.sha256_bytes(data)
    if recorded_sha is not None and recorded_sha != sha:
        raise HoldoutAccessError(f"rebuilt {block} block differs from the recorded seal")
    if path.exists():
        if ev.sha256_bytes(path.read_bytes()) != sha:
            raise HoldoutAccessError(f"sealed {block} block on disk differs from the rebuild")
    else:
        _place(path, lambda target: target.write_bytes(data), sha)


def route_rows(membership_root: Path, out_root: Path, source: pa.Table, key: str, build, block: str,
               expected_columns: list, expected_covered: int | None = None, recorded: dict | None = None,
               compare_only: bool = False) -> tuple:
    # Routing only: the caller's build turns a partition's rows into one row per customer id.
    rel = SEALED_BLOCKS[block]
    dev_ids, hold_ids = _verified_membership(membership_root)
    member_ids = np.sort(np.concatenate([dev_ids, hold_ids]))
    keys = source.column(key)
    in_dev = pc.is_in(keys, value_set=pa.array(dev_ids))
    in_hold = pc.is_in(keys, value_set=pa.array(hold_ids))
    outside = pc.invert(pc.or_(in_dev, in_hold))
    null_key = pc.is_null(keys)
    n_dev, n_hold = int(pc.sum(in_dev).as_py() or 0), int(pc.sum(in_hold).as_py() or 0)
    n_outside = int(pc.sum(outside).as_py() or 0)
    outside_keys = pc.filter(keys, pc.and_(outside, pc.invert(null_key)))

    development = build(source.filter(in_dev), dev_ids)
    holdout = build(source.filter(in_hold), hold_ids)
    built = build(source.filter(pc.or_(in_dev, in_hold)), member_ids)
    union = pa.concat_tables([development, holdout])
    covered = np.unique(pc.filter(keys, pc.or_(in_dev, in_hold)).to_numpy()).size
    checks = {
        "conservation": (n_dev + n_hold + n_outside == source.num_rows and development.num_rows == len(dev_ids)
                         and holdout.num_rows == len(hold_ids)),
        "disjointness": (np.intersect1d(dev_ids, hold_ids).size == 0
                         and not pc.any(pc.and_(in_dev, in_hold)).as_py()),
        "membership_equal": (np.array_equal(np.sort(development.column(ID).to_numpy()), np.sort(dev_ids))
                             and np.array_equal(np.sort(holdout.column(ID).to_numpy()), np.sort(hold_ids))
                             and np.array_equal(np.sort(union.column(ID).to_numpy()), member_ids)),
        "canonical_equivalence": not canonical_problems(built, union),
        "schema": (development.column_names == list(expected_columns) == holdout.column_names
                   and [f.type for f in development.schema] == [f.type for f in holdout.schema]),
    }
    if expected_covered is not None:
        checks["coverage"] = covered == expected_covered
    orphans = {
        "rows_null_key": int(pc.sum(null_key).as_py() or 0),
        "rows_outside_membership": n_outside - int(pc.sum(null_key).as_py() or 0),
        "keys_outside_membership": int(np.unique(outside_keys.to_numpy()).size),
    }
    data = _parquet_bytes(holdout)
    sha = ev.sha256_bytes(data)
    record = {"block": block, "path": rel.as_posix(), "file_sha256": sha, "content_sha256": canonical_sha256(holdout),
              "columns": holdout.column_names, "checks": checks, "orphans": orphans}
    path = out_root / rel
    recorded_sha = recorded["file_sha256"] if recorded else None
    if compare_only:
        on_disk = ev.sha256_bytes(path.read_bytes()) if path.exists() else None
        checks["sealed_bytes_equal"] = on_disk == sha and recorded_sha in (None, sha)
        # An existing sealed file is never replaced; a candidate may only confirm it.
        checks["sealed_conflict_free"] = on_disk in (None, sha) and recorded_sha in (None, sha)
        return development, record
    failed = [k for k, ok in checks.items() if not ok]
    if failed:
        raise HoldoutAccessError("routing checks failed: " + ", ".join(failed))
    _settle_sealed(path, block, data, recorded_sha)
    checks["sealed_bytes_equal"] = True
    return development, record


def assemble_sealed(membership_root: Path, out_root: Path, development: dict, recorded_blocks: dict, assemble,
                    expected_columns: list, expected_members: int | None = None, recorded: dict | None = None,
                    compare_only: bool = False) -> tuple:
    # The only reader of sealed blocks: each is hashed against its recorded seal before its values are used, and
    # only booleans, hashes, the path and the column names leave this function.
    block = "feature_table"
    rel = SEALED_BLOCKS[block]
    dev_ids, hold_ids = _verified_membership(membership_root)
    member_ids = np.sort(np.concatenate([dev_ids, hold_ids]))
    if set(development) != set(recorded_blocks):
        raise HoldoutAccessError("Development blocks and recorded sealed blocks differ")
    holdout_blocks = {}
    for name, sha in recorded_blocks.items():
        data = (membership_root / SEALED_BLOCKS[name]).read_bytes()
        if ev.sha256_bytes(data) != sha:
            raise HoldoutAccessError(f"sealed {name} block differs from its recorded seal")
        holdout_blocks[name] = pq.read_table(pa.BufferReader(data))

    development_table = assemble(development, dev_ids)
    holdout = assemble(holdout_blocks, hold_ids)
    built = assemble({name: pa.concat_tables([development[name], holdout_blocks[name]]) for name in development},
                     member_ids)
    union = pa.concat_tables([development_table, holdout])
    checks = {
        "inputs_verified": True,
        "conservation": (development_table.num_rows == len(dev_ids) and holdout.num_rows == len(hold_ids)
                         and (expected_members is None or len(member_ids) == expected_members)),
        "disjointness": np.intersect1d(dev_ids, hold_ids).size == 0,
        "membership_equal": (np.array_equal(np.sort(development_table.column(ID).to_numpy()), np.sort(dev_ids))
                             and np.array_equal(np.sort(holdout.column(ID).to_numpy()), np.sort(hold_ids))
                             and np.array_equal(np.sort(union.column(ID).to_numpy()), member_ids)),
        "canonical_equivalence": not canonical_problems(built, union),
        "schema": (development_table.column_names == list(expected_columns) == holdout.column_names
                   and [f.type for f in development_table.schema] == [f.type for f in holdout.schema]),
    }
    data = _parquet_bytes(holdout)
    sha = ev.sha256_bytes(data)
    record = {"block": block, "path": rel.as_posix(), "file_sha256": sha, "content_sha256": canonical_sha256(holdout),
              "columns": holdout.column_names, "checks": checks}
    path = out_root / rel
    recorded_sha = recorded["file_sha256"] if recorded else None
    if compare_only:
        on_disk = ev.sha256_bytes(path.read_bytes()) if path.exists() else None
        checks["sealed_bytes_equal"] = on_disk == sha and recorded_sha in (None, sha)
        # An existing sealed file is never replaced; a candidate may only confirm it.
        checks["sealed_conflict_free"] = on_disk in (None, sha) and recorded_sha in (None, sha)
        return development_table, record
    failed = [k for k, ok in checks.items() if not ok]
    if failed:
        raise HoldoutAccessError("assembly checks failed: " + ", ".join(failed))
    _settle_sealed(path, block, data, recorded_sha)
    checks["sealed_bytes_equal"] = True
    return development_table, record


def scan_source(rel: str, source: str) -> list:
    if rel in SCAN_OWNERS:
        return []
    allowed = {text for path, text in SCAN_ALLOWED_LITERALS if path == rel}
    found = []
    for node in ast.walk(ast.parse(source)):
        if isinstance(node, ast.Constant) and isinstance(node.value, (str, bytes)) and node.value not in allowed:
            text = node.value.decode("utf-8", "replace") if isinstance(node.value, bytes) else node.value
            if any(m in text.lower() for m in SEALED_MARKERS):
                found.append(f"{rel}:{node.lineno} sealed path literal")
        elif isinstance(node, (ast.Name, ast.Attribute, ast.alias)):
            name = node.id if isinstance(node, ast.Name) else node.attr if isinstance(node, ast.Attribute) else node.name
            if name in GATED_NAMES:
                found.append(f"{rel}:{getattr(node, 'lineno', 0)} reference {name}")
    return found


def access_scan(root: Path) -> dict:
    violations = []
    for directory in SCAN_DIRS:
        for path in sorted((root / directory).rglob("*.py")):
            if "__pycache__" not in path.parts:
                rel = path.relative_to(root).as_posix()
                violations += scan_source(rel, path.read_text(encoding="utf-8"))
    return {
        "scope": list(SCAN_DIRS),
        "owners": list(SCAN_OWNERS),
        "allowed_literals": [{"file": p, "literal": t} for p, t in SCAN_ALLOWED_LITERALS],
        "violations": violations,
    }


def open_sealed_feature_table(root: Path, event: dict, expected_sha256: str) -> pa.Table:
    # The only reader of the sealed feature table. It reads only from an initial log, which it unlocks with ``event``
    # first; any other log state is refused, so no second read and no automatic re-run is possible.
    # The membership is checked before the table is touched, and the table bytes are hashed before they are parsed.
    log_path, evidence_path = root / UNLOCK_LOG_REL, root / SEAL_EVIDENCE_REL
    if not _valid_event(event):
        raise HoldoutAccessError(f"unlock refused: the event needs phase {UNLOCK_PHASE!r} and an authorization")
    if not log_path.exists():
        raise HoldoutAccessError("Holdout is sealed: unlock log missing")
    if ev.read_json(log_path) != initial_unlock_log():
        raise HoldoutAccessError("unlock refused: the log is not in its initial state")
    record_unlock(log_path, event)
    ids = open_holdout_ids(root, log_path, evidence_path)
    path = root / SEALED_BLOCKS["feature_table"]
    if path.is_symlink() or not path.is_file():
        raise HoldoutAccessError("Holdout seal broken: feature table missing")
    data = path.read_bytes()
    if ev.sha256_bytes(data) != expected_sha256:
        raise HoldoutAccessError("Holdout seal broken: feature table hash differs from the expected value")
    table = pq.read_table(pa.BufferReader(data))
    if ID not in table.column_names or not np.array_equal(np.sort(table.column(ID).to_numpy()), np.sort(ids)):
        raise HoldoutAccessError("Holdout seal broken: feature table rows differ from the sealed membership")
    return table
