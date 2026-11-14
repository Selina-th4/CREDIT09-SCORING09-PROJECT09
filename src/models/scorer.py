"""Scoring command: the approval check of a U scoring run, the comparison of its hashes and its registered metrics.

The approval check reads the decision record and the version register from the committed plan, and the
committed protocol, of the repository whose root it is given; every git command runs as ``git -C <root>``
in an environment built from an allow-list. Any failed or undecidable step blocks, and nothing is scored.
The command prints one status line and never a metric value. The two tuning tokens have an approval check of their
own, and the ROC-AUC of a trial is computed in memory under the study token.
"""

from __future__ import annotations

import argparse
import json
import os
import re
import subprocess
import sys
from pathlib import Path

import numpy as np
import pandas as pd
from sklearn.metrics import brier_score_loss, log_loss, roc_auc_score

from . import artifacts

PLAN_PATH = "plans/260925-roadmap-phase-0-10/execution-plan-phase-3.md"
PROTOCOL_PATH = "plans/260925-roadmap-phase-0-10/protocol-phase-3.md"
DECISION_SECTION = "16"
REGISTER_SECTION = "17"
GIT_PATH = "/usr/bin:/bin"
GIT_TIMEOUT_SECONDS = 120

LAUNCHER = "launcher"
SCORER = "scorer"
CALLERS = (LAUNCHER, SCORER)
NEXT = "NEXT"
APPROVED = "approved"
BLOCKED = "blocked"

APPROVAL_TOKEN = re.compile(
    r"\[U-SCORING APPROVAL: OWNER-APPROVED; RUN: (NEXT|[A-Za-z0-9][A-Za-z0-9._-]*); PROTOCOL-SHA256: ([0-9a-f]{64})\]"
)
APPROVAL_OPENING = "[U-SCORING APPROVAL:"
REVOCATION_TOKEN = re.compile(r"\[U-SCORING APPROVAL REVOKED: ([^\]]*)\]")
S1_TOKEN = "[SLOT FILLED: S1]"
_CELL_BOUNDARY = re.compile(r"(?<!\\)\|")
_VERSION = re.compile(r"[0-9]+")
_SHA256 = re.compile(r"[0-9a-f]{64}")

# Run kind, job kinds and statuses as the fold-job runner writes them.
U_SCORING_RUN = "u-scoring"
U_JOB = artifacts.U_JOB
PILOT_JOB = "pilot"
U_SCORING_JOB = artifacts.U_SCORING_JOB
COMPLETED_STATUS = "completed"
HASHED_STATUS = artifacts.HASHED_STATUS
STAGE_TWO_FOLDS = (1, 2, 3, 4)

# The hash comparison lives with the run records, so that the U scoring launcher records it too.
EQUAL = artifacts.EQUAL
COMPARISON_BLOCKED = artifacts.COMPARISON_BLOCKED
HASH_REASONS = artifacts.HASH_REASONS
OVERRIDABLE_REASONS = artifacts.OVERRIDABLE_REASONS
job_key = artifacts.job_key
compare_u_hashes = artifacts.compare_u_hashes

# A RUN: <run_id> row also names the SHA-256 of the manifest of the run whose comparison it overrides.
MANIFEST_MARKER = re.compile(r"\[MANIFEST-SHA256: ([0-9a-f]{64})\]")
MANIFEST_MARKER_OPENING = "[MANIFEST-SHA256:"

INVESTIGATION_TRIGGER = 0.90
TRIGGERED = "held"
NOT_TRIGGERED = "not-flagged"
SCORES_NAME = artifacts.SCORES_NAME

# The two tuning tokens and the configuration-run token, each approving one run of its own kind, and who checks each.
STUDY_TOKEN = "study"
TUNED_TOKEN = "tuned"
CONFIGURATION_TOKEN = "configuration"
REFIT_TOKEN = "refit"
METRIC = "metric"
TUNING_CALLERS = {STUDY_TOKEN: (LAUNCHER, METRIC), TUNED_TOKEN: (LAUNCHER, SCORER), CONFIGURATION_TOKEN: (LAUNCHER, SCORER)}
TOKEN_RUN_KINDS = {
    STUDY_TOKEN: artifacts.STUDY_RUN,
    TUNED_TOKEN: artifacts.TUNED_MAIN_RUN,
    CONFIGURATION_TOKEN: artifacts.CONFIGURATION_RUN,
    REFIT_TOKEN: artifacts.REFIT_RUN,
}
TOKEN_OPENINGS = {
    STUDY_TOKEN: "[TUNING APPROVAL:",
    TUNED_TOKEN: "[TUNED RUN APPROVAL:",
    CONFIGURATION_TOKEN: "[CONFIGURATION RUN APPROVAL:",
    REFIT_TOKEN: "[REFIT APPROVAL:",
}
_RUN_NAME = r"[A-Za-z0-9][A-Za-z0-9._-]*"
CONFIGURATIONS = ("CW", "OS", "US", "X", "A", "B", "C")
# The configurations a refit may carry and the value of each model in the carried-list record.
REFIT_CONFIGURATIONS = ("T", "CW", "OS", "US")
CARRIED_VALUES = ("T", "T+CW", "T+OS", "T+US", "HELD", "BLOCKED")
_CARRIED_VALUE = "|".join(re.escape(value) for value in CARRIED_VALUES)
CARRIED_LIST_OPENING = "[CARRIED LIST:"
CARRIED_LIST_RECORD = re.compile(
    rf"\[CARRIED LIST: OWNER-RECORDED; PIN-FILE-1-SHA256: ([0-9a-f]{{64}}); "
    + "; ".join(rf"{model}: ({_CARRIED_VALUE})" for model in artifacts.MODELS)
    + r"\]"
)
# Each pattern ends with the protocol SHA-256; the groups before it name what the token approves.
TOKEN_PATTERNS = {
    STUDY_TOKEN: re.compile(r"\[TUNING APPROVAL: OWNER-APPROVED; RUN: (NEXT); PROTOCOL-SHA256: ([0-9a-f]{64})\]"),
    TUNED_TOKEN: re.compile(
        rf"\[TUNED RUN APPROVAL: OWNER-APPROVED; STUDY-RUN: ({_RUN_NAME}); PROTOCOL-SHA256: ([0-9a-f]{{64}})\]"
    ),
    CONFIGURATION_TOKEN: re.compile(
        rf"\[CONFIGURATION RUN APPROVAL: OWNER-APPROVED; CONFIGURATION: ({'|'.join(CONFIGURATIONS)}); "
        rf"RUN: ({_RUN_NAME}); STUDY-RUN: ({_RUN_NAME}); PROTOCOL-SHA256: ([0-9a-f]{{64}})\]"
    ),
    REFIT_TOKEN: re.compile(
        rf"\[REFIT APPROVAL: OWNER-APPROVED; MODEL: ({'|'.join(artifacts.MODELS)}); "
        rf"CONFIGURATION: ({'|'.join(REFIT_CONFIGURATIONS)}); RUN: ({_RUN_NAME}); SOURCE-RUN: ({_RUN_NAME}); "
        rf"PROTOCOL-SHA256: ([0-9a-f]{{64}})\]"
    ),
}
TUNING_REVOCATION_TOKEN = re.compile(r"\[TUNING APPROVAL REVOKED: ([^\]]*)\]")
CONFIGURATION_REVOCATION_TOKEN = re.compile(r"\[CONFIGURATION RUN APPROVAL REVOKED: ([^\]]*)\]")
REFIT_REVOCATION_TOKEN = re.compile(r"\[REFIT APPROVAL REVOKED: ([^\]]*)\]")
REVOCATION_TOKENS = {
    STUDY_TOKEN: TUNING_REVOCATION_TOKEN,
    TUNED_TOKEN: TUNING_REVOCATION_TOKEN,
    CONFIGURATION_TOKEN: CONFIGURATION_REVOCATION_TOKEN,
    REFIT_TOKEN: REFIT_REVOCATION_TOKEN,
}
# The configurations whose run holds a re-run, whose outcome the scorer requires within the tolerance.
RERUN_CONFIGURATIONS = ("OS", "US")
CONFIGURATION_RUN_COMMAND = "configuration-run"
# The first word of the command line of the scoring of a tuned main run, and the outcome it requires of every model.
TUNED_MAIN_COMMAND = "tuned-main-run"
WITHIN_TOLERANCE = "WITHIN-TOLERANCE"


class _Blocked(Exception):
    """A step that blocks, with its reason code."""

    def __init__(self, reason):
        super().__init__(reason)
        self.reason = reason


class TuningApprovalBlocked(Exception):
    """The approval check of a tuning run did not approve it; only its reason codes are carried."""

    def __init__(self, reasons):
        super().__init__(", ".join(reasons))
        self.reasons = list(reasons)


def git_environment() -> dict:
    """Return the whole environment of a git command: an allow-list with no user or system configuration."""
    return {
        "PATH": GIT_PATH,
        "GIT_CONFIG_NOSYSTEM": "1",
        "GIT_CONFIG_GLOBAL": os.devnull,
        "GIT_OPTIONAL_LOCKS": "0",
        "LC_ALL": "C",
    }


def _git(root, *arguments) -> subprocess.CompletedProcess:
    """Run one git command on the repository at ``root``; a git failure is returned, never raised."""
    return subprocess.run(
        ["git", "-C", str(root), *arguments],
        env=git_environment(),
        stdin=subprocess.DEVNULL,
        capture_output=True,
        check=False,
        timeout=GIT_TIMEOUT_SECONDS,
    )


def _git_output(root, *arguments) -> bytes:
    result = _git(root, *arguments)
    if result.returncode != 0:
        raise _Blocked("git-command-failed")
    return result.stdout


def committed_state(root) -> dict:
    """Return the commit at HEAD with the plan and the protocol read from it.

    It blocks when either file differs from HEAD, when a git command fails, or when HEAD moves while the
    files are read.
    """
    try:
        for path in (PLAN_PATH, PROTOCOL_PATH):
            status = _git(root, "diff", "--quiet", "HEAD", "--", path).returncode
            if status == 1:
                raise _Blocked("uncommitted-change")
            if status != 0:
                raise _Blocked("git-command-failed")
        head = _git_output(root, "rev-parse", "HEAD").decode("ascii").strip()
        plan = _git_output(root, "show", f"HEAD:{PLAN_PATH}")
        protocol = _git_output(root, "show", f"HEAD:{PROTOCOL_PATH}")
        if _git_output(root, "rev-parse", "HEAD").decode("ascii").strip() != head:
            raise _Blocked("head-moved")
    except (OSError, subprocess.TimeoutExpired, UnicodeDecodeError):
        raise _Blocked("git-command-failed") from None
    return {"commit": head, "plan": plan, "protocol": protocol}


def _section_lines(text, number) -> list:
    lines = text.splitlines()
    starts = [index for index, line in enumerate(lines) if line.startswith(f"## {number}. ")]
    if len(starts) != 1:
        raise _Blocked("malformed-plan")
    start = starts[0] + 1
    end = next((index for index in range(start, len(lines)) if lines[index].startswith("## ")), len(lines))
    return lines[start:end]


def _table_rows(lines) -> list:
    """Return (header cells, row cells, row text) for each data row of each pipe table among ``lines``."""
    rows, header, rule_pending = [], None, False
    for line in lines:
        if not line.lstrip().startswith("|"):
            header, rule_pending = None, False
            continue
        cells = [cell.strip() for cell in _CELL_BOUNDARY.split(line.strip())[1:-1]]
        if header is None:
            header, rule_pending = cells, True
        elif rule_pending:
            rule_pending = False
        else:
            rows.append((header, cells, line))
    return rows


def decision_rows(plan_text) -> list:
    """Return (code, decision cell, row text) for each row of the decision record tables of the plan."""
    rows = []
    for header, cells, line in _table_rows(_section_lines(plan_text, DECISION_SECTION)):
        if header[:2] == ["ID", "Decision"]:
            if len(cells) < 2:
                raise _Blocked("malformed-plan")
            rows.append((cells[0], cells[1], line))
    return rows


def register_rows(plan_text) -> list:
    """Return (version, protocol SHA-256, created-by cell) for each row of the version register of the plan."""
    rows = []
    for header, cells, _ in _table_rows(_section_lines(plan_text, REGISTER_SECTION)):
        if header[:1] == ["Version"]:
            if len(cells) < 4 or not _VERSION.fullmatch(cells[0]) or not _SHA256.fullmatch(cells[2].strip("`")):
                raise _Blocked("malformed-plan")
            rows.append((int(cells[0]), cells[2].strip("`"), cells[3]))
    if not rows:
        raise _Blocked("malformed-plan")
    return rows


def _names(cell, code) -> bool:
    return re.search(rf"(?<![\w-]){re.escape(code)}(?![\w-])", cell) is not None


def _approval_tokens(decision) -> list:
    """Return the approval tokens of a decision cell as (run, protocol SHA-256) pairs.

    The list is empty when the cell holds no token and holds one pair when it holds one well-formed token;
    None marks a cell with a malformed token or more than one.
    """
    openings = decision.count(APPROVAL_OPENING)
    tokens = APPROVAL_TOKEN.findall(decision)
    if openings == 0:
        return []
    if openings != 1 or len(tokens) != 1:
        return None
    return tokens


def _run_id(manifest):
    return manifest.get("run_id") if isinstance(manifest, dict) else None


def _recorded_approval(manifest):
    if not isinstance(manifest, dict) or not isinstance(manifest.get("approval"), dict):
        return None
    return manifest["approval"].get("approval_code")


def _has_timing_record(entry) -> bool:
    child = entry.get("child")
    return (
        isinstance(entry.get("total_seconds"), float)
        and isinstance(child, dict)
        and isinstance(child.get("stages"), dict)
        and isinstance(child["stages"].get("preprocessing_fit"), float)
    )


def timing_evidence_complete(timing_manifest) -> bool:
    """Return whether the timing run holds every stage-two fold-job and the hash of every U job.

    Each U job and pilot job of folds 1 to 4 must be recorded once, completed, with its timing record; each U
    job of folds 0 to 4 must be recorded once with its prediction hash, row count and key hash.
    """
    try:
        found = artifacts.entries_by_job(timing_manifest)
        for model in artifacts.MODELS:
            for fold in STAGE_TWO_FOLDS:
                for kind in (U_JOB, PILOT_JOB):
                    entries = found.get((kind, model, fold), [])
                    if len(entries) != 1 or entries[0]["status"] != COMPLETED_STATUS:
                        return False
                    if not _has_timing_record(entries[0]):
                        return False
            for fold in artifacts.FOLDS:
                entries = found.get((U_JOB, model, fold), [])
                if len(entries) != 1 or not artifacts.is_prediction_hash(entries[0].get("prediction")):
                    return False
    except (KeyError, TypeError, AttributeError):
        return False
    return True


def manifest_marker(decision, run_manifest_sha256) -> str:
    """Return how the ``[MANIFEST-SHA256: <h>]`` marker of a decision cell stands against a run manifest's SHA-256.

    The answer is ``missing``, ``repeated``, ``malformed``, ``mismatched`` or ``equal``; only ``equal`` means that the
    marker appears exactly once, well formed, and names the SHA-256 given.
    """
    openings = decision.count(MANIFEST_MARKER_OPENING)
    if openings == 0:
        return "missing"
    if openings > 1:
        return "repeated"
    markers = MANIFEST_MARKER.findall(decision)
    if len(markers) != 1:
        return "malformed"
    return "equal" if markers[0] == run_manifest_sha256 else "mismatched"


def _run_approval_reasons(run, caller, run_manifest, decision="", run_manifest_sha256=None) -> list:
    """Return the reasons an approval naming one run cannot authorise scoring that run.

    The marker of the decision cell is the means by which the order of the approval row and the BLOCKED comparison
    is established; even with an equal marker such an approval stays refused, the branch being closed.
    """
    reasons = []
    if caller == LAUNCHER:
        reasons.append("run-approval-for-launcher")
    if _run_id(run_manifest) != run:
        reasons.append("approved-run-is-not-this-run")
    else:
        comparison = run_manifest.get("u_hash_comparison")
        comparison = comparison if isinstance(comparison, dict) else {}
        outcomes = comparison.get("outcomes")
        outcomes = outcomes if isinstance(outcomes, dict) else {}
        if comparison.get("hash_comparison") != COMPARISON_BLOCKED:
            reasons.append("comparison-not-blocked")
        expected = {job_key(model, fold) for model in artifacts.MODELS for fold in artifacts.FOLDS}
        if set(outcomes) != expected:
            reasons.append("job-outcome-missing")
        elif any(
            reason != EQUAL and reason not in OVERRIDABLE_REASONS
            for item in outcomes.values()
            for reason in item.get("outcome", ["missing"])
        ):
            reasons.append("reason-not-overridable")
    marker = manifest_marker(decision, run_manifest_sha256)
    if marker == "equal":
        reasons.append("run-approval-closed")
    else:
        if marker != "missing":
            reasons.append(f"manifest-marker-{marker}")
        reasons.append("approval-order-not-established")
    return reasons


def _blocked(reasons) -> dict:
    return {"status": BLOCKED, "reasons": list(dict.fromkeys(reasons))}


def approval_check(repository_root, approval_code, *, caller, timing_manifest, scoring_manifests=(),
                   run_manifest=None, run_manifest_sha256=None) -> dict:
    """Run the approval check of a U scoring run and return its outcome.

    ``caller`` is ``"launcher"`` before the first fold-job or ``"scorer"`` before any metric;
    ``timing_manifest`` is the manifest of the timing run, ``scoring_manifests`` those of every U scoring run
    found, and ``run_manifest`` that of the run under check (None before it starts), with the SHA-256 of its
    file. The outcome is ``{"status": "approved", ...}`` with the approval code, the commit and the SHA-256 of
    the plan and the protocol at that commit, or ``{"status": "blocked", "reasons": [...]}``.
    """
    if caller not in CALLERS:
        raise ValueError(f"caller must be one of {CALLERS}, got {caller!r}")
    try:
        state = committed_state(repository_root)
        plan_text = state["plan"].decode("utf-8")
        decisions = decision_rows(plan_text)
        register = register_rows(plan_text)
    except UnicodeDecodeError:
        return _blocked(["malformed-plan"])
    except _Blocked as blocked:
        return _blocked([blocked.reason])
    protocol_sha256 = artifacts.sha256_bytes(state["protocol"])
    reasons = []
    matches = [decision for code, decision, _ in decisions if code == approval_code]
    run, token_sha256 = None, None
    if not matches:
        reasons.append("approval-missing")
    elif len(matches) > 1:
        reasons.append("approval-ambiguous")
    else:
        tokens = _approval_tokens(matches[0])
        if tokens is None:
            reasons.append("approval-ambiguous")
        elif not tokens:
            reasons.append("approval-missing")
        else:
            run, token_sha256 = tokens[0]
    revoked = {code.strip() for _, _, line in decisions for code in REVOCATION_TOKEN.findall(line)}
    if approval_code in revoked:
        reasons.append("approval-revoked")
    latest_sha256 = max(register, key=lambda row: row[0])[1]
    if token_sha256 is not None and (token_sha256 != protocol_sha256 or latest_sha256 != protocol_sha256):
        reasons.append("approval-stale")
    s1_codes = [code for code, decision, _ in decisions if S1_TOKEN in decision]
    if not any(_names(created_by, code) for code in s1_codes for _, _, created_by in register):
        reasons.append("s1-open")
    if not timing_evidence_complete(timing_manifest):
        reasons.append("timing-evidence-missing")
    if run == NEXT:
        recorded = {_recorded_approval(manifest) for manifest in scoring_manifests}
        earlier = {
            _recorded_approval(manifest)
            for manifest in scoring_manifests
            if _run_id(manifest) is None or _run_id(manifest) != _run_id(run_manifest)
        }
        if approval_code in earlier:
            reasons.append("approval-consumed")
        for code, decision, _ in decisions:
            tokens = _approval_tokens(decision)
            if code != approval_code and tokens and tokens[0][0] == NEXT and code not in recorded:
                reasons.append("approval-ambiguous")
    elif run is not None:
        reasons += _run_approval_reasons(run, caller, run_manifest, matches[0], run_manifest_sha256)
    if reasons:
        return _blocked(reasons)
    return {
        "status": APPROVED,
        "approval_code": approval_code,
        "run": run,
        "commit": state["commit"],
        "plan_sha256": artifacts.sha256_bytes(state["plan"]),
        "protocol_sha256": protocol_sha256,
    }


def fold_roc_auc(y_true, y_score) -> float:
    """Return the ROC-AUC of the predictions of one outer fold."""
    return float(roc_auc_score(y_true, y_score))


def _metric_arrays(folds, labels, probabilities) -> tuple:
    """Return the fold, label and probability of each row as arrays, refused unless every outer fold holds rows."""
    folds = np.asarray(folds)
    labels = np.asarray(labels)
    probabilities = np.asarray(probabilities, dtype=np.float64)
    if folds.ndim != 1 or folds.shape != labels.shape or folds.shape != probabilities.shape:
        raise ValueError("one fold, label and probability per row is required")
    if set(folds.tolist()) != set(artifacts.FOLDS):
        raise ValueError("each of the five outer folds must hold rows, and no other fold may")
    if not np.isin(labels, (0, 1)).all() or not np.isfinite(probabilities).all():
        raise ValueError("labels must be 0 or 1 and probabilities finite")
    return folds, labels, probabilities


def registered_metrics(folds, labels, probabilities) -> dict:
    """Return the ROC-AUC, the Brier score and the log loss of each outer fold's predictions, and their means.

    Each metric is computed from one fold's rows only; the mean of the five ROC-AUC values is the statistic
    that the investigation trigger reads.
    """
    folds, labels, probabilities = _metric_arrays(folds, labels, probabilities)
    per_fold = []
    for fold in artifacts.FOLDS:
        rows = folds == fold
        y_true, y_score = labels[rows].astype(np.int64), probabilities[rows]
        per_fold.append(
            {
                "fold": fold,
                "roc_auc": fold_roc_auc(y_true, y_score),
                "brier_score": float(brier_score_loss(y_true, y_score)),
                "log_loss": float(log_loss(y_true, y_score, labels=[0, 1])),
            }
        )
    return {
        "per_fold": per_fold,
        "mean_roc_auc": float(np.mean([item["roc_auc"] for item in per_fold])),
        "mean_brier_score": float(np.mean([item["brier_score"] for item in per_fold])),
        "mean_log_loss": float(np.mean([item["log_loss"] for item in per_fold])),
    }


def investigation_status(mean_roc_auc) -> str:
    """Return ``"held"`` when the mean five-fold ROC-AUC reaches the investigation trigger, else ``"not-flagged"``."""
    return TRIGGERED if mean_roc_auc >= INVESTIGATION_TRIGGER else NOT_TRIGGERED


def score_run(run_directory, approval, model=None) -> dict:
    """Score the predictions that a U scoring run persisted, once its approval check has passed.

    It blocks unless the run manifest records an EQUAL hash comparison under a next-run approval and lists
    the predictions file with the SHA-256 that the file has. With ``model``, the file is that model's and the
    scores are written beside it; without it, both lie at the root of the run directory. The scores are written
    once, with the approval.
    """
    directory = Path(run_directory)
    manifest = json.loads((directory / artifacts.MANIFEST_NAME).read_bytes())
    comparison = manifest.get("u_hash_comparison")
    if approval.get("run") != NEXT or not isinstance(comparison, dict) or comparison.get("hash_comparison") != EQUAL:
        raise _Blocked("comparison-not-equal")
    relative = artifacts.oof_predictions_path(model)
    listed = (manifest.get("artifacts") or {}).get(relative)
    path = directory / relative
    if listed is None or not path.is_file() or artifacts.file_sha256(path) != listed:
        raise _Blocked("predictions-missing-or-changed")
    frame = pd.read_parquet(path, columns=list(artifacts.OOF_COLUMNS))
    if frame["row_position"].duplicated().any():
        raise _Blocked("repeated-row-position")
    metrics = registered_metrics(
        frame["fold"].to_numpy(), frame["label"].to_numpy(), frame["probability"].to_numpy()
    )
    scores = {"approval": approval, **metrics, "dec060_status": investigation_status(metrics["mean_roc_auc"])}
    if model is not None:
        scores["model"] = model
    output = path.parent / SCORES_NAME
    if output.exists():
        raise FileExistsError("scores are never replaced")
    output.write_bytes(artifacts.canonical_json(scores))
    return scores


def _read_manifest(run_directory) -> dict:
    manifest = json.loads((Path(run_directory) / artifacts.MANIFEST_NAME).read_bytes())
    if not isinstance(manifest, dict):
        raise ValueError("a run manifest is a JSON object")
    return manifest


def _scoring_manifests(runs_directory) -> list:
    manifests = []
    for directory in sorted(Path(runs_directory).iterdir()):
        if (directory / artifacts.MANIFEST_NAME).is_file():
            manifest = _read_manifest(directory)
            if manifest.get("run_kind") == U_SCORING_RUN:
                manifests.append(manifest)
    return manifests


def run_manifests_under(runs_directory) -> list:
    """Return the manifest of every run one level under ``runs_directory``, which holds none when it is absent.

    A manifest that cannot be read raises ``OSError`` or ``ValueError``, so that its caller blocks.
    """
    root = Path(runs_directory)
    if not root.exists():
        return []
    return [_read_manifest(path) for path in sorted(root.iterdir()) if (path / artifacts.MANIFEST_NAME).is_file()]


def _tuning_tokens(decision, token_kind) -> list:
    """Return the token of ``token_kind`` of a decision cell as a one-element list of its groups, the protocol SHA-256
    last: (run, protocol SHA-256) for a tuning token, (configuration, run, study run, protocol SHA-256) for a
    configuration-run token.

    The list is empty when the cell holds no approval token of that kind; None marks a cell with more than one approval
    token of any kind or with a malformed one.
    """
    openings = {kind: decision.count(opening) for kind, opening in TOKEN_OPENINGS.items()}
    if sum(openings.values()) + decision.count(APPROVAL_OPENING) == 0:
        return []
    if sum(openings.values()) + decision.count(APPROVAL_OPENING) != 1:
        return None
    if openings[token_kind] == 0:
        return []
    tokens = TOKEN_PATTERNS[token_kind].findall(decision)
    return tokens if len(tokens) == 1 else None


def _study_run_reasons(named_run, study_run_id, run_manifests, decisions) -> list:
    """Return why a tuned-run token naming the study ``named_run`` cannot approve a run of the study ``study_run_id``."""
    reasons = [] if study_run_id == named_run else ["study-run-mismatch"]
    found = [
        manifest for manifest in run_manifests
        if isinstance(manifest, dict) and manifest.get("run_kind") == artifacts.STUDY_RUN and _run_id(manifest) == named_run
    ]
    if len(found) != 1:
        return [*reasons, "study-manifest-missing"]
    recorded = _recorded_approval(found[0])
    if not any(code == recorded and _tuning_tokens(decision, STUDY_TOKEN) for code, decision, _ in decisions):
        reasons.append("study-manifest-without-token")
    return reasons


def tuning_approval_check(repository_root, approval_code, *, token_kind, caller, run_manifests=(), run_id=None,
                          study_run_id=None, run_manifest=None, marker_present=False, configuration=None,
                          study_manifests=None, study_directory=None, models=None) -> dict:
    """Run the approval check of a tuning run or a configuration run and return its outcome; any failed or undecidable
    step blocks.

    ``token_kind`` is the study token, checked by its launcher and by the metric function, the tuned-run token or the
    configuration-run token, each checked by its launcher and by the scorer. ``run_manifests`` are the manifests of the
    runs found, ``run_id`` is the run under check, which is never an earlier run, and ``study_run_id`` is the study run
    that a tuned main run or a configuration run names. A configuration run also gives its ``configuration``, the
    manifests of the study runs in ``study_manifests``, the ``study_directory`` of its study run, whose T records are
    checked, and the ``models`` of its matrix row, each of which needs a FINAL T. The scorer also gives the
    ``run_manifest`` of the run under check and whether the run directory holds the marker of a scoring command that
    ended blocked. The outcome is ``{"status": "approved", ...}`` or ``{"status": "blocked", "reasons": [...]}``.
    """
    if caller not in TUNING_CALLERS.get(token_kind, ()):
        raise ValueError(f"caller {caller!r} does not check a token of kind {token_kind!r}")
    try:
        state = committed_state(repository_root)
        plan_text = state["plan"].decode("utf-8")
        decisions = decision_rows(plan_text)
        register = register_rows(plan_text)
    except UnicodeDecodeError:
        return _blocked(["malformed-plan"])
    except _Blocked as blocked:
        return _blocked([blocked.reason])
    protocol_sha256 = artifacts.sha256_bytes(state["protocol"])
    reasons, token = [], None
    matches = [decision for code, decision, _ in decisions if code == approval_code]
    if not matches:
        reasons.append("approval-missing")
    elif len(matches) > 1:
        reasons.append("approval-ambiguous")
    else:
        tokens = _tuning_tokens(matches[0], token_kind)
        if tokens is None:
            reasons.append("approval-ambiguous")
        elif not tokens:
            reasons.append("approval-missing")
        else:
            token = tokens[0]
    revocation = REVOCATION_TOKENS[token_kind]
    if approval_code in {code.strip() for _, _, line in decisions for code in revocation.findall(line)}:
        reasons.append("approval-revoked")
    latest_sha256 = max(register, key=lambda row: row[0])[1]
    if token is not None and (token[-1] != protocol_sha256 or latest_sha256 != protocol_sha256):
        reasons.append("approval-stale")
    s1_codes = [code for code, decision, _ in decisions if S1_TOKEN in decision]
    if not any(_names(created_by, code) for code in s1_codes for _, _, created_by in register):
        reasons.append("s1-open")
    same_kind = [
        manifest for manifest in run_manifests
        if isinstance(manifest, dict) and manifest.get("run_kind") == TOKEN_RUN_KINDS[token_kind]
    ]
    consumed = {_recorded_approval(manifest) for manifest in same_kind}
    if approval_code in {_recorded_approval(manifest) for manifest in same_kind if _run_id(manifest) != run_id}:
        reasons.append("approval-consumed")
    for code, decision, _ in decisions:
        other = _tuning_tokens(decision, token_kind)
        if code == approval_code or not other or code in consumed:
            continue
        if token_kind == STUDY_TOKEN or (token is not None and other[0][0] == token[0]):
            reasons.append("approval-ambiguous")
    if token_kind == TUNED_TOKEN and token is not None:
        reasons += _study_run_reasons(token[0], study_run_id, run_manifests, decisions)
    if token_kind == CONFIGURATION_TOKEN and token is not None:
        named_configuration, named_run, named_study = token[0], token[1], token[2]
        if configuration != named_configuration:
            reasons.append("configuration-mismatch")
        if run_id != named_run:
            reasons.append("run-identifier-mismatch")
        reasons += _study_run_reasons(named_study, study_run_id, study_manifests or (), decisions)
        reasons += _t_record_reasons(study_directory, study_run_id, models)
    if caller == SCORER:
        if _recorded_approval(run_manifest) != approval_code:
            reasons.append("run-manifest-code-differs")
        if not artifacts.run_end_is_clean(run_manifest):
            reasons.append("run-end-not-clean")
        if marker_present:
            reasons.append("scorer-marker-present")
        if token_kind == CONFIGURATION_TOKEN and configuration in RERUN_CONFIGURATIONS and (
            not isinstance(run_manifest, dict) or run_manifest.get("rerun_comparison") != WITHIN_TOLERANCE
        ):
            reasons.append("rerun-not-within-tolerance")
    if reasons:
        return _blocked(reasons)
    outcome = {
        "status": APPROVED,
        "approval_code": approval_code,
        "token_kind": token_kind,
        "run": token[0],
        "commit": state["commit"],
        "plan_sha256": artifacts.sha256_bytes(state["plan"]),
        "protocol_sha256": protocol_sha256,
    }
    if token_kind == CONFIGURATION_TOKEN:
        outcome.update(configuration=token[0], run=token[1], study_run=token[2])
    return outcome


def _t_record_reasons(study_directory, study_run_id, models) -> list:
    """Return why the T records of the study run do not allow a configuration run of ``models``.

    The T records are read by the check of the tuned main run, which skips a model whose T is not FINAL; a model of
    the matrix row that it does not return blocks.
    """
    if study_directory is None or not models:
        return ["t-records-unchecked"]
    if Path(study_directory).name != study_run_id:
        return ["study-directory-mismatch"]
    # Imported here: only the check of a configuration run needs the tuning module.
    from . import tuning

    try:
        records = tuning.tuned_main_models(study_directory)
    except tuning.LaunchBlocked as blocked:
        return list(blocked.reasons)
    return [] if set(models) <= set(records) else ["matrix-model-without-final-t"]


def carried_list_from_tb1(tb1) -> dict:
    """Return the value of each model in the carried-list record derived from the ``tb1`` field of the results of the
    imbalance comparisons: T, T plus its TB1 choice, or HELD or BLOCKED; an unknown value raises ``ValueError``."""
    # Imported here: the comparison module imports this one.
    from . import comparisons

    values = {}
    for model in artifacts.MODELS:
        choice = (tb1 or {}).get(model)
        if choice == comparisons.KEEP_T:
            values[model] = "T"
        elif choice in comparisons.TB1_ORDER:
            values[model] = f"T+{choice}"
        elif choice in (comparisons.HELD, comparisons.BLOCKED):
            values[model] = choice
        else:
            raise ValueError("a tb1 value is not one that the imbalance comparisons give")
    return values


def _carried_list_reasons(decisions, model, configuration, pin_file_1_sha256, tb1) -> list:
    """Return why the carried-list record does not carry ``configuration`` of ``model``."""
    cells = [decision for _, decision, _ in decisions if CARRIED_LIST_OPENING in decision]
    if not cells:
        return ["carried-list-missing"]
    if len(cells) > 1:
        return ["carried-list-repeated"]
    records = CARRIED_LIST_RECORD.findall(cells[0])
    if cells[0].count(CARRIED_LIST_OPENING) != 1 or len(records) != 1:
        return ["carried-list-malformed"]
    pin_sha256, *recorded = records[0]
    reasons = [] if pin_sha256 == pin_file_1_sha256 else ["carried-list-pin-file-differs"]
    try:
        derived = carried_list_from_tb1(tb1)
    except ValueError:
        return [*reasons, "tb1-malformed"]
    if dict(zip(artifacts.MODELS, recorded)) != derived:
        reasons.append("carried-list-differs-from-tb1")
    value = derived[model]
    if value in ("HELD", "BLOCKED"):
        reasons.append("tb1-held-or-blocked")
    elif configuration != "T" and value != f"T+{configuration}":
        reasons.append("not-on-carried-list")
    return reasons


def _source_run_reasons(decisions, configuration, model, source_manifest, source_directory) -> tuple:
    """Return why the source run does not allow the refit, with the five fold n_best of ``model`` that it records."""
    reasons, n_best = [], []
    if not isinstance(source_manifest, dict):
        return ["source-manifest-missing"], n_best
    code = _recorded_approval(source_manifest)
    cells = [decision for row_code, decision, _ in decisions if row_code == code]
    if configuration == "T":
        named = source_manifest.get("run_kind") == artifacts.TUNED_MAIN_RUN and len(cells) == 1 and bool(
            _tuning_tokens(cells[0], TUNED_TOKEN))
    else:
        tokens = _tuning_tokens(cells[0], CONFIGURATION_TOKEN) if len(cells) == 1 else None
        named = (source_manifest.get("run_kind") == artifacts.CONFIGURATION_RUN
                 and source_manifest.get("configuration") == configuration and bool(tokens)
                 and tokens[0][0] == configuration)
    if not named:
        reasons.append("source-run-token-differs")
    if not artifacts.run_end_is_clean(source_manifest):
        reasons.append("source-run-end-not-clean")
    listed = source_manifest.get("artifacts") if isinstance(source_manifest.get("artifacts"), dict) else {}
    for fold in artifacts.FOLDS:
        relative = f"fold-{fold}/{model}/{artifacts.FOLD_RECORD_NAME}"
        path = Path(source_directory) / relative
        if relative not in listed or path.is_symlink() or not path.is_file():
            reasons.append("source-fold-record-missing")
            continue
        data = path.read_bytes()
        if artifacts.sha256_bytes(data) != listed[relative]:
            reasons.append("source-fold-record-differs")
            continue
        value = json.loads(data).get("n_best")
        if isinstance(value, int) and not isinstance(value, bool) and value > 0:
            n_best.append(value)
    if model in ("xgboost", "lightgbm") and len(n_best) != len(artifacts.FOLDS):
        reasons.append("fold-n-best-missing")
    return reasons, n_best


def _parameter_reasons(decisions, model, source_manifest, study_manifest, study_directory) -> tuple:
    """Return why the T record of ``model`` in the study run that the source run names cannot give the parameters,
    with those parameters."""
    study_run_id = source_manifest.get("study_run_id") if isinstance(source_manifest, dict) else None
    reasons = _study_run_reasons(study_run_id, study_run_id, [study_manifest] if study_manifest else [], decisions)
    if study_directory is None or Path(study_directory).name != study_run_id:
        return [*reasons, "study-directory-mismatch"], None
    from . import tuning

    try:
        records = tuning.tuned_main_models(study_directory)
    except tuning.LaunchBlocked as blocked:
        return [*reasons, *blocked.reasons], None
    if model not in records:
        return [*reasons, "t-record-not-final"], None
    return reasons, dict(records[model].get("params") or {})


def refit_approval_check(repository_root, approval_code, *, run_manifests=(), run_id=None, model=None,
                         configuration=None, source_run_id=None, source_manifest=None, source_directory=None,
                         study_manifest=None, study_directory=None, pin_file_1_sha256=None, tb1=None) -> dict:
    """Run the approval check of the refit token for its launcher and return its outcome; any failed or undecidable
    step blocks.

    ``run_manifests`` are the manifests of the refit runs found and ``run_id`` the run under check, never an earlier
    run. The launcher gives the ``source_manifest`` and the ``study_manifest`` after checking each against pin file 1,
    the directories of both runs, the SHA-256 of pin file 1 and the ``tb1`` field of the results of the imbalance
    comparisons, checked against pin file 1. The outcome is ``{"status": "approved", ...}``, with the parameters of
    the T record and the fold n_best of the source run, or ``{"status": "blocked", "reasons": [...]}``.
    """
    try:
        state = committed_state(repository_root)
        plan_text = state["plan"].decode("utf-8")
        decisions = decision_rows(plan_text)
        register = register_rows(plan_text)
    except UnicodeDecodeError:
        return _blocked(["malformed-plan"])
    except _Blocked as blocked:
        return _blocked([blocked.reason])
    protocol_sha256 = artifacts.sha256_bytes(state["protocol"])
    reasons, token = [], None
    matches = [decision for code, decision, _ in decisions if code == approval_code]
    if not matches:
        reasons.append("approval-missing")
    elif len(matches) > 1:
        reasons.append("approval-ambiguous")
    else:
        tokens = _tuning_tokens(matches[0], REFIT_TOKEN)
        if tokens is None:
            reasons.append("approval-ambiguous")
        elif not tokens:
            reasons.append("approval-missing")
        else:
            token = tokens[0]
    if approval_code in {code.strip() for _, _, line in decisions for code in REFIT_REVOCATION_TOKEN.findall(line)}:
        reasons.append("approval-revoked")
    latest_sha256 = max(register, key=lambda row: row[0])[1]
    if token is not None and (token[-1] != protocol_sha256 or latest_sha256 != protocol_sha256):
        reasons.append("approval-stale")
    s1_codes = [code for code, decision, _ in decisions if S1_TOKEN in decision]
    if not any(_names(created_by, code) for code in s1_codes for _, _, created_by in register):
        reasons.append("s1-open")
    refits = [manifest for manifest in run_manifests
              if isinstance(manifest, dict) and manifest.get("run_kind") == artifacts.REFIT_RUN]
    consumed = {_recorded_approval(manifest) for manifest in refits}
    if approval_code in {_recorded_approval(manifest) for manifest in refits if _run_id(manifest) != run_id}:
        reasons.append("approval-consumed")
    for code, decision, _ in decisions:
        other = _tuning_tokens(decision, REFIT_TOKEN)
        if code == approval_code or not other or code in consumed:
            continue
        if token is not None and other[0][:2] == token[:2]:
            reasons.append("approval-ambiguous")
    params, n_best = None, []
    if token is not None:
        named_model, named_configuration, named_run, named_source = token[:4]
        if (model, configuration, run_id, source_run_id) != (named_model, named_configuration, named_run, named_source):
            reasons.append("token-mismatch")
        source_reasons, n_best = _source_run_reasons(decisions, configuration, model, source_manifest, source_directory)
        reasons += source_reasons
        parameter_reasons, params = _parameter_reasons(decisions, model, source_manifest, study_manifest,
                                                       study_directory)
        reasons += parameter_reasons
        reasons += _carried_list_reasons(decisions, model, configuration, pin_file_1_sha256, tb1)
    if reasons:
        return _blocked(reasons)
    return {
        "status": APPROVED,
        "approval_code": approval_code,
        "token_kind": REFIT_TOKEN,
        "model": model,
        "configuration": configuration,
        "run": run_id,
        "source_run": source_run_id,
        "commit": state["commit"],
        "plan_sha256": artifacts.sha256_bytes(state["plan"]),
        "protocol_sha256": protocol_sha256,
        "params": params,
        "fold_n_best": n_best,
    }


def refit_approval_check_main() -> int:
    """Run the approval check for the refit launcher, which calls it in a child process, and write its outcome.

    Standard input holds one JSON object with the inputs of ``refit_approval_check`` and the directory of the refit
    runs; the outcome goes to standard output as canonical JSON. An unreadable input or an unreadable earlier
    manifest blocks.
    """
    try:
        request = json.loads(sys.stdin.buffer.read().decode("utf-8"))
        outcome = refit_approval_check(
            request["repository_root"], request["approval_code"],
            run_manifests=run_manifests_under(request["runs_directory"]), run_id=request["run_id"],
            model=request["model"], configuration=request["configuration"], source_run_id=request["source_run_id"],
            source_manifest=request["source_manifest"], source_directory=request["source_directory"],
            study_manifest=request["study_manifest"], study_directory=request["study_directory"],
            pin_file_1_sha256=request["pin_file_1_sha256"], tb1=request["tb1"],
        )
    except (OSError, ValueError, KeyError, TypeError):
        outcome = _blocked(["unreadable-input"])
    sys.stdout.buffer.write(artifacts.canonical_json(outcome))
    sys.stdout.buffer.flush()
    return 0


class TrialMetric:
    """The ROC-AUC of each outer fold of a trial, computed in memory under the study token.

    The approval check runs once, before the first ROC-AUC of the launch; a check that does not approve raises
    ``TuningApprovalBlocked`` and nothing is scored. The object writes nothing.
    """

    def __init__(self, repository_root, approval_code, *, run_id, runs_directory):
        self._repository_root = repository_root
        self._approval_code = approval_code
        self._run_id = run_id
        self._runs_directory = runs_directory
        self._approved = False

    def per_fold_roc_auc(self, folds, labels, probabilities) -> list:
        """Return the ROC-AUC of the outer folds, in the order of the folds, from one prediction per row."""
        self._require_approval()
        folds, labels, probabilities = _metric_arrays(folds, labels, probabilities)
        return [
            fold_roc_auc(labels[folds == fold].astype(np.int64), probabilities[folds == fold]) for fold in artifacts.FOLDS
        ]

    def _require_approval(self) -> None:
        if self._approved:
            return
        try:
            manifests = run_manifests_under(self._runs_directory)
        except (OSError, ValueError):
            raise TuningApprovalBlocked(["unreadable-input"]) from None
        outcome = tuning_approval_check(
            self._repository_root, self._approval_code, token_kind=STUDY_TOKEN, caller=METRIC, run_manifests=manifests,
            run_id=self._run_id,
        )
        if outcome["status"] != APPROVED:
            raise TuningApprovalBlocked(outcome["reasons"])
        self._approved = True


def _report_blocked(reasons) -> int:
    print("BLOCKED: " + ", ".join(dict.fromkeys(reasons)))
    return 2


def approval_check_main() -> int:
    """Run the approval check for the U scoring launcher, which calls it in a child process, and write its outcome.

    Standard input holds one JSON object with the repository root, the approval code, the timing-record directory
    and the directory of the U scoring runs; the outcome goes to standard output as canonical JSON. An unreadable
    input blocks.
    """
    try:
        request = json.loads(sys.stdin.buffer.read().decode("utf-8"))
        timing_manifest = _read_manifest(request["timing_record_directory"])
        scoring_manifests = _scoring_manifests(request["scoring_runs_directory"])
        outcome = approval_check(
            request["repository_root"], request["approval_code"], caller=LAUNCHER, timing_manifest=timing_manifest,
            scoring_manifests=scoring_manifests,
        )
    except (OSError, ValueError, KeyError, TypeError):
        outcome = _blocked(["unreadable-input"])
    sys.stdout.buffer.write(artifacts.canonical_json(outcome))
    sys.stdout.buffer.flush()
    return 0


def configuration_approval_check_main() -> int:
    """Run the approval check for the configuration-run launcher, which calls it in a child process, and write its
    outcome.

    Standard input holds one JSON object with the repository root, the approval code, the directory of the runs of the
    step, the run identifier, the configuration, the study run identifier, the directory of that study run and the
    models of the matrix row; the outcome goes to standard output as canonical JSON. An unreadable input or an
    unreadable earlier manifest blocks.
    """
    try:
        request = json.loads(sys.stdin.buffer.read().decode("utf-8"))
        study_directory = Path(request["study_directory"])
        outcome = tuning_approval_check(
            request["repository_root"], request["approval_code"], token_kind=CONFIGURATION_TOKEN, caller=LAUNCHER,
            run_manifests=run_manifests_under(request["runs_directory"]), run_id=request["run_id"],
            study_run_id=request["study_run_id"], configuration=request["configuration"],
            study_manifests=run_manifests_under(study_directory.parent), study_directory=study_directory,
            models=list(request["models"]),
        )
    except (OSError, ValueError, KeyError, TypeError):
        outcome = _blocked(["unreadable-input"])
    sys.stdout.buffer.write(artifacts.canonical_json(outcome))
    sys.stdout.buffer.flush()
    return 0


def tuning_approval_check_main() -> int:
    """Run the approval check for a tuning launcher, which calls it in a child process, and write its outcome.

    Standard input holds one JSON object with the repository root, the approval code, the kind of token, the directory
    of the runs of the step, the identifier of the run and, for a tuned main run, of its study run; the outcome goes to
    standard output as canonical JSON. An unreadable input or an unreadable earlier manifest blocks.
    """
    try:
        request = json.loads(sys.stdin.buffer.read().decode("utf-8"))
        outcome = tuning_approval_check(
            request["repository_root"], request["approval_code"], token_kind=request["token_kind"], caller=LAUNCHER,
            run_manifests=run_manifests_under(request["runs_directory"]), run_id=request["run_id"],
            study_run_id=request.get("study_run_id"),
        )
    except (OSError, ValueError, KeyError, TypeError):
        outcome = _blocked(["unreadable-input"])
    sys.stdout.buffer.write(artifacts.canonical_json(outcome))
    sys.stdout.buffer.flush()
    return 0


def main(argv=None) -> int:
    """Run the scoring command; print one status line and return 0 when scored or 2 when blocked."""
    parser = argparse.ArgumentParser(prog="scorer", description="Score a U scoring run after its approval check.")
    parser.add_argument("--repository-root", required=True, type=Path)
    parser.add_argument("--approval-code", required=True)
    parser.add_argument("--run-directory", required=True, type=Path)
    parser.add_argument("--timing-run-directory", required=True, type=Path)
    parser.add_argument("--scoring-runs-directory", required=True, type=Path)
    parser.add_argument("--model", choices=artifacts.MODELS, default=None)
    arguments = parser.parse_args(argv)
    try:
        timing_manifest = _read_manifest(arguments.timing_run_directory)
        run_manifest = _read_manifest(arguments.run_directory)
        run_manifest_sha256 = artifacts.file_sha256(arguments.run_directory / artifacts.MANIFEST_NAME)
        scoring_manifests = _scoring_manifests(arguments.scoring_runs_directory)
    except (OSError, ValueError):
        return _report_blocked(["unreadable-input"])
    approval = approval_check(
        arguments.repository_root, arguments.approval_code, caller=SCORER, timing_manifest=timing_manifest,
        scoring_manifests=scoring_manifests, run_manifest=run_manifest, run_manifest_sha256=run_manifest_sha256,
    )
    if approval["status"] != APPROVED:
        return _report_blocked(approval["reasons"])
    try:
        score_run(arguments.run_directory, approval, arguments.model)
    except _Blocked as blocked:
        return _report_blocked([blocked.reason])
    except (OSError, ValueError, KeyError):
        return _report_blocked(["unscorable-predictions"])
    print("SCORED")
    return 0


def write_scorer_blocked_marker(run_directory) -> None:
    """Write the marker of a scoring command that ended blocked, when the run directory exists; an earlier marker stays."""
    directory = Path(run_directory)
    if directory.is_dir():
        try:
            with open(directory / artifacts.SCORER_BLOCKED_NAME, "xb"):
                pass
        except FileExistsError:
            pass


def _comparison_reasons(manifest) -> list:
    """Return why the comparisons of a tuned main run do not allow its scoring; every model of the run must be within."""
    models = manifest.get("models")
    comparisons = manifest.get("t_comparison")
    if not isinstance(models, list) or not models or not isinstance(comparisons, dict) or set(comparisons) != set(models):
        return ["comparison-missing"]
    return [] if all(comparisons[model] == WITHIN_TOLERANCE for model in models) else ["comparison-not-within-tolerance"]


def _tuned_model_metrics(directory, manifest, model) -> dict:
    """Return the registered metrics of one model of a tuned main run, from the file that its manifest lists."""
    relative = artifacts.oof_predictions_path(model)
    listed = (manifest.get("artifacts") or {}).get(relative)
    path = directory / relative
    if listed is None or not path.is_file() or artifacts.file_sha256(path) != listed:
        raise _Blocked("predictions-missing-or-changed")
    frame = pd.read_parquet(path, columns=list(artifacts.OOF_COLUMNS))
    if frame["row_position"].duplicated().any():
        raise _Blocked("repeated-row-position")
    return registered_metrics(frame["fold"].to_numpy(), frame["label"].to_numpy(), frame["probability"].to_numpy())


def score_tuned_run(repository_root, approval_code, run_directory) -> None:
    """Score every model of a tuned main run, or none, once the approval check and the comparisons allow it.

    The scores of each model are written once beside its out-of-fold file, with the approval and the investigation
    status that follows them. A refusal raises ``TuningApprovalBlocked`` with its reason codes.
    """
    directory = Path(run_directory)
    try:
        marker_present = os.path.lexists(directory / artifacts.SCORER_BLOCKED_NAME)
        manifest = _read_manifest(directory)
        manifests = run_manifests_under(directory.parent)
    except (OSError, ValueError):
        raise TuningApprovalBlocked(["unreadable-input"]) from None
    approval = tuning_approval_check(
        repository_root, approval_code, token_kind=TUNED_TOKEN, caller=SCORER, run_manifests=manifests,
        run_id=_run_id(manifest), study_run_id=manifest.get("study_run_id"), run_manifest=manifest,
        marker_present=marker_present,
    )
    if approval["status"] != APPROVED:
        raise TuningApprovalBlocked(approval["reasons"])
    reasons = _comparison_reasons(manifest)
    if manifest.get("halted") is not False:
        reasons.append("run-halted")
    if reasons:
        raise TuningApprovalBlocked(reasons)
    models = manifest["models"]
    if any((directory / model / SCORES_NAME).exists() for model in models):
        raise TuningApprovalBlocked(["already-scored"])
    try:
        scored = {model: _tuned_model_metrics(directory, manifest, model) for model in models}
    except _Blocked as blocked:
        raise TuningApprovalBlocked([blocked.reason]) from None
    for model, metrics in scored.items():
        scores = {
            "approval": approval, "model": model, **metrics, "dec060_status": investigation_status(metrics["mean_roc_auc"]),
        }
        with open(directory / model / SCORES_NAME, "xb") as handle:
            handle.write(artifacts.canonical_json(scores))


def score_tuned_main_run(argv=None) -> int:
    """Run the scoring command of a tuned main run; print one status line, never a metric, and return 0 or 2.

    A command that ends blocked writes the marker that every later command on that run refuses.
    """
    parser = argparse.ArgumentParser(prog=f"scorer {TUNED_MAIN_COMMAND}", description="Score a tuned main run.")
    parser.add_argument("--repository-root", required=True, type=Path)
    parser.add_argument("--approval-code", required=True)
    parser.add_argument("--run-directory", required=True, type=Path)
    arguments = parser.parse_args(argv)
    try:
        score_tuned_run(arguments.repository_root, arguments.approval_code, arguments.run_directory)
    except TuningApprovalBlocked as blocked:
        reasons = blocked.reasons
    except (OSError, ValueError, KeyError):
        reasons = ["unscorable-predictions"]
    else:
        print("SCORED")
        return 0
    write_scorer_blocked_marker(arguments.run_directory)
    return _report_blocked(reasons)


def score_configuration_run(repository_root, approval_code, run_directory, study_directory) -> None:
    """Score every model of a configuration run, or none, once the approval check allows it.

    The check needs the run-end record and, for OS and US, the re-run within the tolerance. The scores of each model
    are written once beside its out-of-fold file, with the approval and the investigation status that follows them.
    A refusal raises ``TuningApprovalBlocked`` with its reason codes.
    """
    directory = Path(run_directory)
    try:
        marker_present = os.path.lexists(directory / artifacts.SCORER_BLOCKED_NAME)
        manifest = _read_manifest(directory)
        manifests = run_manifests_under(directory.parent)
        study_manifests = run_manifests_under(Path(study_directory).parent)
    except (OSError, ValueError):
        raise TuningApprovalBlocked(["unreadable-input"]) from None
    if manifest.get("run_kind") != artifacts.CONFIGURATION_RUN:
        raise TuningApprovalBlocked(["not-a-configuration-run"])
    models = manifest.get("models")
    if not isinstance(models, list) or not models or not set(models) <= set(artifacts.MODELS):
        raise TuningApprovalBlocked(["models-missing"])
    approval = tuning_approval_check(
        repository_root, approval_code, token_kind=CONFIGURATION_TOKEN, caller=SCORER, run_manifests=manifests,
        run_id=_run_id(manifest), study_run_id=manifest.get("study_run_id"), run_manifest=manifest,
        marker_present=marker_present, configuration=manifest.get("configuration"), study_manifests=study_manifests,
        study_directory=study_directory, models=models,
    )
    if approval["status"] != APPROVED:
        raise TuningApprovalBlocked(approval["reasons"])
    if manifest.get("halted") is not False:
        raise TuningApprovalBlocked(["run-halted"])
    if any((directory / model / SCORES_NAME).exists() for model in models):
        raise TuningApprovalBlocked(["already-scored"])
    try:
        scored = {model: _tuned_model_metrics(directory, manifest, model) for model in models}
    except _Blocked as blocked:
        raise TuningApprovalBlocked([blocked.reason]) from None
    for model, metrics in scored.items():
        scores = {
            "approval": approval, "model": model, **metrics, "dec060_status": investigation_status(metrics["mean_roc_auc"]),
        }
        with open(directory / model / SCORES_NAME, "xb") as handle:
            handle.write(artifacts.canonical_json(scores))


def score_configuration_run_command(argv=None) -> int:
    """Run the scoring command of a configuration run; print one status line, never a metric, and return 0 or 2.

    A command that ends blocked writes the marker that every later command on that run refuses.
    """
    parser = argparse.ArgumentParser(
        prog=f"scorer {CONFIGURATION_RUN_COMMAND}", description="Score a configuration run."
    )
    parser.add_argument("--repository-root", required=True, type=Path)
    parser.add_argument("--approval-code", required=True)
    parser.add_argument("--run-directory", required=True, type=Path)
    parser.add_argument("--study-run-directory", required=True, type=Path)
    arguments = parser.parse_args(argv)
    try:
        score_configuration_run(
            arguments.repository_root, arguments.approval_code, arguments.run_directory, arguments.study_run_directory
        )
    except TuningApprovalBlocked as blocked:
        reasons = blocked.reasons
    except (OSError, ValueError, KeyError):
        reasons = ["unscorable-predictions"]
    else:
        print("SCORED")
        return 0
    write_scorer_blocked_marker(arguments.run_directory)
    return _report_blocked(reasons)


def dispatch(argv=None) -> int:
    """Route the command line: the scoring of a tuned main run or of a configuration run when it names it, the U scoring
    command otherwise."""
    arguments = sys.argv[1:] if argv is None else list(argv)
    if arguments[:1] == [TUNED_MAIN_COMMAND]:
        return score_tuned_main_run(arguments[1:])
    if arguments[:1] == [CONFIGURATION_RUN_COMMAND]:
        return score_configuration_run_command(arguments[1:])
    return main(arguments)


if __name__ == "__main__":
    sys.exit(dispatch())
