"""Tokens of the explanation runs and the loader of the locked entry.

The PHASE 4 lock token and the PHASE 5 decision tokens are read from the committed contracts at HEAD of the given
repository. The locked refit, its run manifest and the calibrator are hashed against the lock token before anything is
unpickled or parsed, and only ``load_locked_entry`` builds a ``LockedEntry``.
"""

from __future__ import annotations

import hashlib
import json
import re
from dataclasses import dataclass, field
from pathlib import Path

from src.models import opening, scorer

PHASE4_CONTRACT = opening.CONTRACT_PATH
PHASE4_PROTOCOL = opening.PROTOCOL_PATH
PHASE5_CONTRACT = "plans/260925-roadmap-phase-0-10/execution-contract-phase-5.md"
PHASE5_PROTOCOL = "plans/260925-roadmap-phase-0-10/protocol-phase-5.md"
DECISION_SECTION = "H"
LOCKED_ENTRY = "xgboost-T"
MODEL_KEY = "fitted-model.pickle"
_SHA = r"([0-9a-f]{64})"
_NUMBER = r"([0-9]+(?:\.[0-9]+)?(?:[eE][-+]?[0-9]+)?)"

AG_P5_0 = "AG-P5-0"
REGISTER = "register"
CHOICES = "choices"
LRWOE = "lrwoe"
FAMILIES = "families"
TAU = "tau"
GLOBAL_ROWS = "global_rows"
TOKENS = {
    AG_P5_0: ("[AG-P5-0:", re.compile(
        r"\[AG-P5-0: OWNER-APPROVED; K: ([0-9]+); L-MINUTES: ([0-9]+); N: ([0-9]+); M: ([0-9]+); "
        r"S-MIN: ([0-9]+); TAU: DEFERRED\]")),
    REGISTER: ("[P5 PROTOCOL REGISTER:", re.compile(
        rf"\[P5 PROTOCOL REGISTER: OWNER-APPROVED; VERSION: ([0-9]+); COMMIT: ([0-9a-f]{{40}}); "
        rf"PROTOCOL-SHA256: {_SHA}\]")),
    CHOICES: ("[P5 STEP51 CHOICES:", re.compile(
        r"\[P5 STEP51 CHOICES: OWNER-APPROVED; EXPLAINER: XGBOOST-PRED-CONTRIBS; SHAP-CROSS-CHECK: SYNTHETIC-TEST; "
        r"TREE-RANGE: READ-FROM-REFIT; SCORING-FUNCTION: src\.models\.opening\.calibrated_predictions; "
        r"V: LOGIT-P-PROD; GROUPING: SCHEMA-SOURCE-PREDICTOR; OFFICIAL-TEXT: DICTIONARY-SECTION-7; "
        r"SEAL-SCAN: src\.pipeline\.splits\.access_scan; MAPPING: SOURCE-NAME-EQUAL\]")),
    LRWOE: ("[P5 LRWOE:", re.compile(
        rf"\[P5 LRWOE: OWNER-APPROVED; RUN: (step38-refit-lr_woe-T-01); ROW: (OD378-17); BLOCK-SHA256: {_SHA}\]")),
    FAMILIES: ("[P5 LABEL FAMILIES:", re.compile(
        r"\[P5 LABEL FAMILIES: OWNER-APPROVED; FAMILIES: F1, F2, F3, F4, F5, F6\]")),
    TAU: ("[P5 TAU:", re.compile(rf"\[P5 TAU: OWNER-APPROVED; TAU: {_NUMBER}\]")),
    GLOBAL_ROWS: ("[P5 GLOBAL ROWS:", re.compile(r"\[P5 GLOBAL ROWS: OWNER-APPROVED; CHOICE: (ALL|SAMPLE)\]")),
}
REQUIRED = (AG_P5_0, REGISTER, CHOICES, LRWOE, FAMILIES)
_ORIGIN = object()


class ExplanationRefused(Exception):
    """An explanation step is refused; only reason codes are carried."""

    def __init__(self, reasons):
        super().__init__(", ".join(reasons))
        self.reasons = list(reasons)


@dataclass(frozen=True)
class LockedEntry:
    """The locked refit with its Platt calibrator, as loaded and hash-checked by ``load_locked_entry``."""

    entry: str
    fitted: dict
    calibrator: object
    eps_rf: object
    origin: object = field(repr=False, compare=False)

    @property
    def model(self) -> str:
        return self.entry.rsplit("-", 1)[0]


def is_locked(entry) -> bool:
    """Return whether ``entry`` was built by ``load_locked_entry``."""
    return isinstance(entry, LockedEntry) and entry.origin is _ORIGIN


def sha256_bytes(data) -> str:
    return hashlib.sha256(data).hexdigest()


def committed_files(root, paths) -> dict:
    """Return the bytes of ``paths`` at HEAD; an uncommitted change, a failed git command or a moving HEAD refuses."""
    try:
        for path in paths:
            status = scorer._git(root, "diff", "--quiet", "HEAD", "--", path).returncode
            if status == 1:
                raise ExplanationRefused(["uncommitted-change"])
            if status != 0:
                raise ExplanationRefused(["git-command-failed"])
        head = scorer._git_output(root, "rev-parse", "HEAD").decode("ascii").strip()
        files = {path: scorer._git_output(root, "show", f"HEAD:{path}") for path in paths}
        if scorer._git_output(root, "rev-parse", "HEAD").decode("ascii").strip() != head:
            raise ExplanationRefused(["head-moved"])
    except scorer._Blocked as blocked:
        raise ExplanationRefused([blocked.reason]) from None
    except (OSError, UnicodeDecodeError):
        raise ExplanationRefused(["git-command-failed"]) from None
    return {"commit": head, "files": files}


def decision_rows(contract_bytes) -> list:
    """Return (ID, cell) for each row of the decision-row tables of section H of a contract."""
    try:
        text = contract_bytes.decode("utf-8")
        lines = scorer._section_lines(text, DECISION_SECTION)
    except UnicodeDecodeError:
        raise ExplanationRefused(["malformed-contract"]) from None
    except scorer._Blocked:
        raise ExplanationRefused(["malformed-contract"]) from None
    return [(cells[0], " ".join(cells[1:])) for header, cells, _ in scorer._table_rows(lines) if header[:1] == ["ID"]]


def phase5_tokens(repository_root) -> dict:
    """Return the values of the PHASE 5 tokens at HEAD; a required token absent, repeated or malformed refuses.

    The PHASE 5 protocol at HEAD must have the SHA-256 of the version register token. ``tau`` and ``global_rows`` are
    None until their rows are committed.
    """
    state = committed_files(repository_root, (PHASE5_CONTRACT, PHASE5_PROTOCOL))
    rows = decision_rows(state["files"][PHASE5_CONTRACT])
    found = {name: opening.unique_token(rows, token) for name, token in TOKENS.items()}
    missing = [name for name in REQUIRED if found[name] is None]
    if missing:
        raise ExplanationRefused([f"{name}-token-missing-or-malformed" for name in missing])
    for name in (TAU, GLOBAL_ROWS):
        opening_text = TOKENS[name][0]
        if found[name] is None and any(opening_text in cell for _, cell in rows):
            raise ExplanationRefused([f"{name}-token-malformed-or-repeated"])
    version, commit, protocol_sha256 = found[REGISTER]
    if sha256_bytes(state["files"][PHASE5_PROTOCOL]) != protocol_sha256:
        raise ExplanationRefused(["phase5-protocol-differs-from-the-register"])
    k, l_minutes, n, m, s_min = (int(value) for value in found[AG_P5_0])
    return {
        "commit": state["commit"], "protocol_version": int(version), "protocol_commit": commit,
        "k": k, "l_minutes": l_minutes, "n": n, "m": m, "s_min": s_min,
        "tau": None if found[TAU] is None else float(found[TAU][0]),
        "global_rows": None if found[GLOBAL_ROWS] is None else found[GLOBAL_ROWS][0],
        "lrwoe_block_sha256": found[LRWOE][2],
    }


def lock_token(repository_root) -> tuple:
    """Return the groups of the lock token of the PHASE 4 contract, checked against the PHASE 4 protocol at HEAD."""
    state = committed_files(repository_root, (PHASE4_CONTRACT, PHASE4_PROTOCOL))
    rows = decision_rows(state["files"][PHASE4_CONTRACT])
    lock = opening.row_token(rows, opening.LOCK_ROW, opening.TOKENS[opening.LOCK_ROW])
    if lock is None:
        raise ExplanationRefused(["lock-row-missing-or-not-approved"])
    entry, _, protocol_sha256, _, _, _ = lock
    if entry != LOCKED_ENTRY:
        raise ExplanationRefused(["locked-entry-differs"])
    if sha256_bytes(state["files"][PHASE4_PROTOCOL]) != protocol_sha256:
        raise ExplanationRefused(["phase4-protocol-differs-from-the-lock-row"])
    return lock


def _model_path(manifest_path, expected_sha256) -> Path:
    path = Path(manifest_path)
    if path.is_symlink() or not path.is_file():
        raise ExplanationRefused(["refit-manifest-missing"])
    data = path.read_bytes()
    if sha256_bytes(data) != expected_sha256:
        raise ExplanationRefused(["refit-manifest-differs"])
    try:
        listed = json.loads(data.decode("utf-8")).get("artifacts")
    except (ValueError, AttributeError):
        raise ExplanationRefused(["refit-manifest-malformed"]) from None
    if not isinstance(listed, dict) or list(listed) != [MODEL_KEY]:
        raise ExplanationRefused(["refit-manifest-does-not-list-the-model-alone"])
    return path.parent / MODEL_KEY


def load_locked_entry(repository_root, refit_manifest_path, calibrator_path) -> LockedEntry:
    """Return the locked entry after every hash of the lock token is equal; nothing is unpickled before that."""
    entry, _, _, refit_sha256, manifest_sha256, calibrator_sha256 = lock_token(repository_root)
    model_path = _model_path(refit_manifest_path, manifest_sha256)
    for path, missing in ((model_path, "refit-missing"), (Path(calibrator_path), "calibrator-missing")):
        if path.is_symlink() or not path.is_file():
            raise ExplanationRefused([missing])
    try:
        fitted = opening.load_locked_model(model_path, refit_sha256)
        calibrator, eps_rf = opening.load_calibrator(calibrator_path, calibrator_sha256)
    except opening.OpeningRefused as refused:
        raise ExplanationRefused(refused.reasons) from None
    return LockedEntry(entry=entry, fitted=fitted, calibrator=calibrator, eps_rf=eps_rf, origin=_ORIGIN)
