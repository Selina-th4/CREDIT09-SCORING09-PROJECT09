"""Scoring command: the approval check of a U scoring run, the comparison of its hashes and its registered metrics.

The approval check reads the decision record and the version register from the committed plan, and the
committed protocol, of the repository whose root it is given; every git command runs as ``git -C <root>``
in an environment built from an allow-list. Any failed or undecidable step blocks, and nothing is scored.
The command prints one status line and never a metric value.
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
U_JOB = "u"
PILOT_JOB = "pilot"
U_SCORING_JOB = "u_scoring"
COMPLETED_STATUS = "completed"
HASHED_STATUS = "hashed"
STAGE_TWO_FOLDS = (1, 2, 3, 4)

EQUAL = "EQUAL"
COMPARISON_BLOCKED = "BLOCKED"
HASH_REASONS = (
    "missing-timing-hash",
    "missing-scoring-hash",
    "row-identity-mismatch",
    "hash-differs",
    "cross-version-change",
)
OVERRIDABLE_REASONS = ("hash-differs", "cross-version-change")

INVESTIGATION_TRIGGER = 0.90
TRIGGERED = "held"
NOT_TRIGGERED = "not-flagged"
SCORES_NAME = "scores.json"


class _Blocked(Exception):
    """A step that blocks, with its reason code."""

    def __init__(self, reason):
        super().__init__(reason)
        self.reason = reason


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


def job_key(model, fold) -> str:
    """Return the name of the U job of ``model`` on ``fold`` in a hash comparison."""
    return f"{model}/fold-{fold}"


def _has_timing_record(entry) -> bool:
    child = entry.get("child")
    return (
        isinstance(entry.get("total_seconds"), float)
        and isinstance(child, dict)
        and isinstance(child.get("stages"), dict)
        and isinstance(child["stages"].get("preprocessing_fit"), float)
    )


def _is_hash(prediction) -> bool:
    return (
        isinstance(prediction, dict)
        and prediction.get("status") == HASHED_STATUS
        and isinstance(prediction.get("prediction_sha256"), str)
        and _SHA256.fullmatch(prediction["prediction_sha256"]) is not None
        and isinstance(prediction.get("key_sha256"), str)
        and _SHA256.fullmatch(prediction["key_sha256"]) is not None
        and isinstance(prediction.get("row_count"), int)
    )


def _entries_by_job(manifest) -> dict:
    found = {}
    for entry in manifest["fold_jobs"]:
        job = entry["job"]
        found.setdefault((job["job_kind"], job["model"], job["fold"]), []).append(entry)
    return found


def timing_evidence_complete(timing_manifest) -> bool:
    """Return whether the timing run holds every stage-two fold-job and the hash of every U job.

    Each U job and pilot job of folds 1 to 4 must be recorded once, completed, with its timing record; each U
    job of folds 0 to 4 must be recorded once with its prediction hash, row count and key hash.
    """
    try:
        found = _entries_by_job(timing_manifest)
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
                if len(entries) != 1 or not _is_hash(entries[0].get("prediction")):
                    return False
    except (KeyError, TypeError, AttributeError):
        return False
    return True


def _hashes(manifest, job_kind) -> dict:
    try:
        found = _entries_by_job(manifest)
    except (KeyError, TypeError, AttributeError):
        return {}
    hashes = {}
    for (kind, model, fold), entries in found.items():
        if kind == job_kind and len(entries) == 1 and _is_hash(entries[0].get("prediction")):
            hashes[(model, fold)] = entries[0]["prediction"]
    return hashes


def compare_u_hashes(timing_manifest, scoring_manifest, cross_version_change) -> dict:
    """Compare the 25 U job hashes of a U scoring run with those of the timing run, for exact equality only.

    Every job gets an outcome: ``EQUAL`` or every reason that applies to it; a cross-version change is
    recorded beside any other reason. The comparison is ``EQUAL`` only when all 25 pairs exist, are equal
    and no cross-version change applies; otherwise it is ``BLOCKED``.
    """
    timing = _hashes(timing_manifest, U_JOB)
    scoring = _hashes(scoring_manifest, U_SCORING_JOB)
    outcomes = {}
    for model in artifacts.MODELS:
        for fold in artifacts.FOLDS:
            first, second = timing.get((model, fold)), scoring.get((model, fold))
            reasons = []
            if first is None:
                reasons.append("missing-timing-hash")
            if second is None:
                reasons.append("missing-scoring-hash")
            if first is not None and second is not None:
                if (first["row_count"], first["key_sha256"]) != (second["row_count"], second["key_sha256"]):
                    reasons.append("row-identity-mismatch")
                elif first["prediction_sha256"] != second["prediction_sha256"]:
                    reasons.append("hash-differs")
            if cross_version_change:
                reasons.append("cross-version-change")
            outcomes[job_key(model, fold)] = {
                "outcome": reasons or [EQUAL],
                "timing_sha256": None if first is None else first["prediction_sha256"],
                "scoring_sha256": None if second is None else second["prediction_sha256"],
            }
    equal = all(item["outcome"] == [EQUAL] for item in outcomes.values())
    return {"hash_comparison": EQUAL if equal else COMPARISON_BLOCKED, "outcomes": outcomes}


def _run_approval_reasons(run, caller, run_manifest) -> list:
    """Return the reasons an approval naming one run cannot authorise scoring that run."""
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
    # No record read here shows that the approval row was committed after the BLOCKED comparison, so this
    # step cannot pass.
    reasons.append("approval-order-not-established")
    return reasons


def _blocked(reasons) -> dict:
    return {"status": BLOCKED, "reasons": list(dict.fromkeys(reasons))}


def approval_check(repository_root, approval_code, *, caller, timing_manifest, scoring_manifests=(),
                   run_manifest=None) -> dict:
    """Run the approval check of a U scoring run and return its outcome.

    ``caller`` is ``"launcher"`` before the first fold-job or ``"scorer"`` before any metric;
    ``timing_manifest`` is the manifest of the timing run, ``scoring_manifests`` those of every U scoring run
    found, and ``run_manifest`` that of the run under check (None before it starts). The outcome is
    ``{"status": "approved", ...}`` with the approval code, the commit and the SHA-256 of the plan and the
    protocol at that commit, or ``{"status": "blocked", "reasons": [...]}``.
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
        reasons += _run_approval_reasons(run, caller, run_manifest)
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


def registered_metrics(folds, labels, probabilities) -> dict:
    """Return the ROC-AUC, the Brier score and the log loss of each outer fold's predictions, and their means.

    Each metric is computed from one fold's rows only; the mean of the five ROC-AUC values is the statistic
    that the investigation trigger reads.
    """
    folds = np.asarray(folds)
    labels = np.asarray(labels)
    probabilities = np.asarray(probabilities, dtype=np.float64)
    if folds.ndim != 1 or folds.shape != labels.shape or folds.shape != probabilities.shape:
        raise ValueError("one fold, label and probability per row is required")
    if set(folds.tolist()) != set(artifacts.FOLDS):
        raise ValueError("each of the five outer folds must hold rows, and no other fold may")
    if not np.isin(labels, (0, 1)).all() or not np.isfinite(probabilities).all():
        raise ValueError("labels must be 0 or 1 and probabilities finite")
    per_fold = []
    for fold in artifacts.FOLDS:
        rows = folds == fold
        y_true, y_score = labels[rows].astype(np.int64), probabilities[rows]
        per_fold.append(
            {
                "fold": fold,
                "roc_auc": float(roc_auc_score(y_true, y_score)),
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


def score_run(run_directory, approval) -> dict:
    """Score the predictions that a U scoring run persisted, once its approval check has passed.

    It blocks unless the run manifest records an EQUAL hash comparison under a next-run approval and lists
    the predictions file with the SHA-256 that the file has. The scores are written once, with the approval.
    """
    directory = Path(run_directory)
    manifest = json.loads((directory / artifacts.MANIFEST_NAME).read_bytes())
    comparison = manifest.get("u_hash_comparison")
    if approval.get("run") != NEXT or not isinstance(comparison, dict) or comparison.get("hash_comparison") != EQUAL:
        raise _Blocked("comparison-not-equal")
    listed = (manifest.get("artifacts") or {}).get(artifacts.OOF_PREDICTIONS_NAME)
    path = directory / artifacts.OOF_PREDICTIONS_NAME
    if listed is None or not path.is_file() or artifacts.file_sha256(path) != listed:
        raise _Blocked("predictions-missing-or-changed")
    frame = pd.read_parquet(path, columns=list(artifacts.OOF_COLUMNS))
    if frame["row_position"].duplicated().any():
        raise _Blocked("repeated-row-position")
    metrics = registered_metrics(
        frame["fold"].to_numpy(), frame["label"].to_numpy(), frame["probability"].to_numpy()
    )
    scores = {"approval": approval, **metrics, "dec060_status": investigation_status(metrics["mean_roc_auc"])}
    output = directory / SCORES_NAME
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


def _report_blocked(reasons) -> int:
    print("BLOCKED: " + ", ".join(dict.fromkeys(reasons)))
    return 2


def main(argv=None) -> int:
    """Run the scoring command; print one status line and return 0 when scored or 2 when blocked."""
    parser = argparse.ArgumentParser(prog="scorer", description="Score a U scoring run after its approval check.")
    parser.add_argument("--repository-root", required=True, type=Path)
    parser.add_argument("--approval-code", required=True)
    parser.add_argument("--run-directory", required=True, type=Path)
    parser.add_argument("--timing-run-directory", required=True, type=Path)
    parser.add_argument("--scoring-runs-directory", required=True, type=Path)
    arguments = parser.parse_args(argv)
    try:
        timing_manifest = _read_manifest(arguments.timing_run_directory)
        run_manifest = _read_manifest(arguments.run_directory)
        scoring_manifests = _scoring_manifests(arguments.scoring_runs_directory)
    except (OSError, ValueError):
        return _report_blocked(["unreadable-input"])
    approval = approval_check(
        arguments.repository_root, arguments.approval_code, caller=SCORER, timing_manifest=timing_manifest,
        scoring_manifests=scoring_manifests, run_manifest=run_manifest,
    )
    if approval["status"] != APPROVED:
        return _report_blocked(approval["reasons"])
    try:
        score_run(arguments.run_directory, approval)
    except _Blocked as blocked:
        return _report_blocked([blocked.reason])
    except (OSError, ValueError, KeyError):
        return _report_blocked(["unscorable-predictions"])
    print("SCORED")
    return 0


if __name__ == "__main__":
    sys.exit(main())
