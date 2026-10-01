from __future__ import annotations

import ast
import math
from pathlib import Path

import numpy as np
import pandas as pd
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
HOLDOUT_KEY = "holdout_ids"
LOG_KEY = "unlock_log"

UNLOCK_PHASE = "PHASE 4"
LABELS = (0, 1)

SCAN_DIRS = ("src", "scripts", "tests")
SCAN_OWNERS = ("src/pipeline/splits.py", "tests/test_holdout_seal.py")
# An existence check and its message; neither reads sealed data.
SCAN_ALLOWED_LITERALS = (("scripts/prepare_inputs.py", "data/sealed"),
                         ("scripts/prepare_inputs.py", "data/sealed exists"))
SEALED_MARKERS = ("data/sealed", "holdout_ids", "holdout_feature_table", "unlock_log")
GATED_NAMES = ("open_holdout_ids", "record_unlock", "HOLDOUT_IDS_REL", "UNLOCK_LOG_REL", "_holdout_ids_from_file")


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
