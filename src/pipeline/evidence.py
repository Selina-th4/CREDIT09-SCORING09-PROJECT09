from __future__ import annotations

import hashlib
import json
from pathlib import Path

NEW = "NEW"
REUSED = "REUSED"
DERIVED = "DERIVED"


def sha256_bytes(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def canonical_json(obj) -> str:
    return json.dumps(obj, ensure_ascii=False, indent=1, sort_keys=True) + "\n"


def write_text(path: Path, text: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_bytes(text.encode("utf-8"))


def write_json(path: Path, obj) -> None:
    write_text(path, canonical_json(obj))


def read_json(path: Path):
    return json.loads(path.read_text(encoding="utf-8"))


def same_bytes(a: Path, b: Path) -> bool:
    return a.read_bytes() == b.read_bytes()
