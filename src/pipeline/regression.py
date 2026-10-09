from __future__ import annotations

import ast
import hashlib
import os
import re
import subprocess
import sys
import tempfile
from dataclasses import dataclass
from pathlib import Path
from typing import Callable

from src.loading import sha256_of, verify_raw_data
from src.paths import PROJECT_ROOT
from src.pipeline import evidence as ev
from src.pipeline import splits

APPLICATION_EVIDENCE_REL = Path("docs/evidence/10-application-block/evidence.json")
HANDOFF_EVIDENCE_REL = Path("docs/evidence/07-phase-1-handoff/evidence.json")
HANDOFF_EVIDENCE_SHA256 = "bbf9a42cea7e13d2f3cf396135d8bc25bd4d51e5bcfbb060ec525a4a49da2b76"
VERDICT_PASS = "PASS"
VERDICT_STOP = "STOP"

# Governance-count gate of each validator, the counts it was written for, and the evidence recording them.
GOVERNANCE_GATES = {
    "STEP 2.7": ("A15.4", (59, 11, 8), Path("docs/evidence/14-feature-assembly/evidence.json")),
    "STEP 2.6": ("G25", (59, 11, 8), Path("docs/evidence/13-pos-card-aggregation/evidence.json")),
    "STEP 2.5 INST": ("G25", (59, 11, 8),
                      Path("docs/evidence/12-previous-installments-aggregation/installments/evidence.json")),
    "STEP 2.5 PREV": ("G25", (59, 11, 8),
                      Path("docs/evidence/12-previous-installments-aggregation/previous/evidence.json")),
    "STEP 2.4": ("G23", (59, 11, 8), Path("docs/evidence/11-bureau-aggregation/evidence.json")),
    "STEP 2.3": ("G21", (57, 9, 8), APPLICATION_EVIDENCE_REL),
    "STEP 2.2": ("G22", (57, 9, 8), splits.SEAL_EVIDENCE_REL),
    "STEP 2.1": ("G18", (54, 6, 8), None),
    "STEP 1.8": ("L3.21", (48, 0, 8), None),
}
SCOPE_GATES = {"STEP 2.7": "A15.3", "STEP 2.6": "G23", "STEP 2.5 INST": "G23", "STEP 2.5 PREV": "G23",
               "STEP 2.4": "G21", "STEP 2.3": "G19", "STEP 2.2": "G20", "STEP 2.1": "G15"}
# Precondition gates that also check the registry counts, besides the governance gate.
PRECONDITION_GATES = {"STEP 2.7": "A0"}
# Titles under which a historical build stops when the registry counts differ from those it was written for.
GOVERNANCE_STOP_TITLES = ("checks before the Holdout write", "preconditions")
# The sealed folder is matched through the seal registry, never by file names.
SEALED_DIR = splits.artifact_paths()[1].parent.as_posix()
SEALED_LISTING_LATER = {"STEP 2.2"}
SEALED_DIR_LATER = {"STEP 2.1"}
# Some validators report extra artifacts without naming them; their folder is then listed here.
ARTIFACTS_DIR = splits.artifact_paths()[0].parent.as_posix()
UNLISTED_ARTIFACTS = f"{ARTIFACTS_DIR} holds unexpected files"
# Handoff-validator failures with a known cause and their printed detail; L1.4 is derived from the manifest.
PREVIOUSLY_ACCEPTED = {"STEP 1.8": {
    "L1.3": "['plans/260925-roadmap-phase-0-10/plan.md', 'docs/quyet-dinh-da-chot.md']",
    "L1.4": None,
    "L1.5": None,
    "L3.20": "stored=READY WITH CARRY-FORWARD recomputed=BLOCKED",
    "L4.19": None,
}}
# Pinned manifest of the handoff immutability rule: every base-commit file with its accepted SHA-256.
MANIFEST_REL = Path("docs/evidence/11-bureau-aggregation/phase1-baseline-manifest.json")
MANIFEST_SHA256 = "f07884b314d80cdc2c4b367072e372931f25f75cfa6367a7c8eb3046ae72e29f"
FROZEN_MODULE = "scripts/khao_sat_chung.py"
HANDOFF_FILES = {"script": "scripts/phase1_handoff.py",
                 "contract": "plans/260925-roadmap-phase-0-10/execution-contract-step-1-8.md",
                 "plan": "plans/260925-roadmap-phase-0-10/execution-plan-step-1-8.md"}
# The handoff validator prints only this many paths of its immutability findings.
PRINTED_PATHS = 10
# Determinism gate of each validator, its evidence, report and the data artifacts its builds write.
DRIFT_STEPS = {
    "STEP 2.2": ("G19", splits.SEAL_EVIDENCE_REL, Path("docs/09-holdout-seal.md"), splits.artifact_paths()),
    "STEP 2.3": ("G18", APPLICATION_EVIDENCE_REL, Path("docs/10-application-block.md"),
                 (Path("data/processed/blocks/application.parquet"),
                  Path("data/processed/fairness_code_gender.parquet"))),
}
CLASSES = ("implementation regression", "governance baseline drift", "later-STEP scope baseline",
           "previously accepted baseline", "historical checkpoint boundary")
# Reason code of each classified failure; the explanation beside it states the evidence used.
REASONS = {"execution": "EXECUTION_FAILURE", "unproven": "CAUSE_NOT_PROVEN", "unknown": "NO_ACCEPTED_CAUSE",
           "mismatch": "DETERMINISM_MISMATCH", "governance": "GOVERNANCE_SNAPSHOT", "scope": "LATER_STEP_OUTPUTS",
           "accepted": "KNOWN_CAUSE_UNCHANGED", "rendering": "GOVERNANCE_RENDERING_ONLY",
           "checkpoint": "GOVERNANCE_AFTER_CHECKPOINT"}
# The handoff validator is judged against its recorded checkpoint once the governance documents change after it.
CHECKPOINT_STEP = "STEP 1.8"
GOVERNANCE_FILES = ("docs/quyet-dinh-da-chot.md", "docs/00-pham-vi-du-an.md")
# Handoff outputs the validator reads, and the folder it lists, outside the base-commit tree.
HANDOFF_OUTPUTS = ("docs/evidence/07-phase-1-handoff/evidence.json", "docs/07-phase-1-handoff.md")
HANDOFF_LISTED_DIR = "docs/evidence/07-phase-1-handoff"
ANCHOR_GATE = "L3.23"
ANCHOR_EFFECT = "AnchorError: DCL-1 anchor in docs/00-pham-vi-du-an.md found 0 times"
STOPPED_EFFECT = f"recomputation stopped: {ANCHOR_EFFECT}"
TRUNCATED_GATES = ("L1.4",)
CHECKPOINT_KEYS = ("gates", "implementation_regressions", "governance", "state", "base_commit", "provenance_commit")

GATE_LINE = re.compile(r"^  (PASS|FAIL|NOT_APPLICABLE) +(\S+) (.*?)(?:   \[(.*)\])?$")
SUMMARY_LINE = re.compile(r"^PASS (\d+) · FAIL (\d+)(?: · NOT_APPLICABLE (\d+))? \((.*)\)$")
EXECUTIONS = re.compile(r"^(\d+) gate executions; (\d+) gates defined$")
GOVERNANCE_TITLE = re.compile(r"governance counts (?:DEC (\d+) · DEC-049\+ (\d+) · \[CHƯA CHỐT\] (\d+)|"
                              r"(\d+) / (\d+) / (\d+))$")
DETERMINISM_LINE = re.compile(r"^  (PASS|FAIL)  ([MAE]) (.+)$")
DETERMINISM_SUMMARY = re.compile(r"^(G\d+|A\d+(?:\.\d+)?) (PASS|FAIL) — ")
CONTENT_HASH = re.compile(r'"content_sha256": "([0-9a-f]{64})"')
GOVERNANCE_KEYS = ("dec", "dec_049_plus", "chua_chot")
CHANGE_PREFIX = "unexpected change: "


@dataclass(frozen=True)
class Baseline:
    """What one STEP's regression run checks, given the outputs that exist when it runs.

    expected: governance counts the running STEP records.
    validators: historical STEP -> validator script, in run order.
    drift_steps: historical STEPs whose determinism check is rerun.
    later_listings: STEP -> {folder: names} its write-scope gate prints once later outputs exist.
    allowed_changes: working-tree paths the running STEP may change.
    write_scope: the running STEP's full write-scope check.
    checkpoint: loader of the recorded handoff-validator checkpoint, if any.
    """
    expected: tuple
    validators: dict
    drift_steps: tuple
    later_listings: dict
    allowed_changes: tuple
    write_scope: Callable[[], list]
    checkpoint: Callable[[], dict | None] | None = None


def governance_counts() -> tuple:
    dec = (PROJECT_ROOT / "docs/quyet-dinh-da-chot.md").read_text(encoding="utf-8")
    heads = [int(h) for h in re.findall(r"^## DEC-(\d{3}) ", dec, re.M)]
    scope = (PROJECT_ROOT / "docs/00-pham-vi-du-an.md").read_text(encoding="utf-8")
    section = scope.split("## 13. ", 1)[1].split("\n## ", 1)[0]
    open_items = sum(1 for line in section.split("\n") if re.match(r"^\| \d+ \|", line))
    return len(heads), sum(1 for h in heads if h >= 49), open_items


def _literal(text):
    try:
        return ast.literal_eval(text) if text else None
    except (ValueError, SyntaxError):
        return None


def _execution_problems(stdout: str, stderr: str) -> list:
    problems = ["stderr is not empty"] if stderr.strip() else []
    if "Traceback (most recent call last)" in stdout:
        problems.append("stdout holds a traceback")
    return problems


def validator_run(returncode: int, stdout: str, stderr: str) -> tuple:
    # Executed means: a clean stderr, one well-formed summary as the last line, gate lines that add up to it and
    # an exit status that matches its FAIL count. Anything else is an execution failure, never a gate result.
    problems = _execution_problems(stdout, stderr)
    lines = stdout.rstrip("\n").split("\n")
    gates = [m.groups() for m in map(GATE_LINE.match, lines) if m]
    summary = SUMMARY_LINE.match(lines[-1])
    if summary is None or sum(1 for line in lines if line.startswith("PASS ")) != 1:
        return gates, problems + ["summary line missing, repeated or malformed"]
    stated = tuple(int(summary[i] or 0) for i in (1, 2, 3))
    seen = tuple(sum(1 for g in gates if g[0] == s) for s in ("PASS", "FAIL", "NOT_APPLICABLE"))
    if seen != stated:
        problems.append(f"gate lines {seen} differ from the summary {stated}")
    executions = EXECUTIONS.match(summary[4])
    if executions and not int(executions[1]) == int(executions[2]) == len(gates):
        problems.append("gate executions differ from the gates printed")
    if returncode != (1 if stated[1] else 0):
        problems.append(f"exit status {returncode} does not match FAIL {stated[1]}")
    return gates, problems


def governance_cause(baseline: Baseline, step: str, title: str, detail, current: tuple, recorded) -> list:
    _, snapshot, _ = GOVERNANCE_GATES[step]
    m = GOVERNANCE_TITLE.search(title)
    stated = tuple(int(x) for x in m.groups() if x is not None) if m else None
    value = _literal(detail)
    if isinstance(value, dict):
        value = tuple(value[k] for k in GOVERNANCE_KEYS) if tuple(value) == GOVERNANCE_KEYS else None
    problems = []
    if stated != snapshot:
        problems.append(f"the gate states {stated}, not the snapshot {snapshot}")
    if not value == tuple(current) == baseline.expected:
        problems.append(f"detail {detail} is not the current count {baseline.expected}")
    if recorded is not None and tuple(recorded) != snapshot:
        problems.append(f"the step's evidence records {tuple(recorded)}, not {snapshot}")
    return problems


def scope_cause(baseline: Baseline, step: str, detail, allowed_changes, own_scope_problems: list,
                sealed_files: int) -> list:
    # The printed findings may be truncated, so this step's full write-scope check must also be clean.
    items = _literal(detail)
    if not isinstance(items, list) or not items:
        return ["detail is not a list of findings"]
    problems = [f"write scope of this step: {p}" for p in own_scope_problems]
    for item in items:
        if not isinstance(item, str):
            problems.append(f"unrecognised finding {item!r}")
        elif item.startswith(CHANGE_PREFIX):
            path = item[len(CHANGE_PREFIX) + 3:]
            if path not in allowed_changes:
                problems.append(f"{path} is not a change of this step")
        elif item == f"{SEALED_DIR} exists" and step in SEALED_DIR_LATER:
            continue
        elif item == UNLISTED_ARTIFACTS:
            if artifacts_listing() != baseline.later_listings.get(step, {}).get(ARTIFACTS_DIR):
                problems.append(f"{ARTIFACTS_DIR} holds files beyond the outputs of later steps")
        elif " holds [" in item:
            folder, listing = item.split(" holds ", 1)
            names = _literal(listing)
            if folder == SEALED_DIR and step in SEALED_LISTING_LATER:
                later = isinstance(names, list) and len(set(names)) == len(names) == sealed_files
            else:
                later = names == baseline.later_listings.get(step, {}).get(folder)
            if not later:
                problems.append(f"{folder} holds files beyond the outputs of later steps")
        else:
            problems.append(f"unrecognised finding {item!r}")
    return problems


def artifacts_listing() -> list:
    folder = PROJECT_ROOT / ARTIFACTS_DIR
    return sorted(p.name for p in folder.iterdir() if p.name != ".gitkeep") if folder.exists() else []


def finding(item: str, reason: str, explanation: str) -> dict:
    return {"item": item, "reason": REASONS[reason], "explanation": explanation}


def blob_sha1(data: bytes) -> str:
    return hashlib.sha1(b"blob %d\0" % len(data) + data).hexdigest()


def base_listing(manifest: dict) -> dict:
    out = subprocess.run(["git", "ls-tree", "-r", manifest["base_commit"], "--", *manifest["roots"]],
                         cwd=PROJECT_ROOT, capture_output=True, text=True, check=True).stdout
    listing = {}
    for line in out.splitlines():
        meta, path = line.split("\t", 1)
        _, kind, sha = meta.split()
        if kind == "blob" and path not in manifest["append_only"]:
            listing[path] = sha
    return listing


def read_project_file(rel: str):
    path = PROJECT_ROOT / rel
    return path.read_bytes() if path.is_file() else None


def manifest_problems(manifest: dict, listing: dict, read) -> list:
    # Every base-commit file is checked, none is skipped or truncated: omitted, missing and changed files all count.
    files = {f["path"]: f for f in manifest["files"]}
    problems = [f"{p}: tracked at the base commit but absent from the manifest" for p in listing if p not in files]
    problems += [f"{p}: in the manifest but not tracked at the base commit" for p in files if p not in listing]
    for path, f in files.items():
        if path in listing and f["base_blob_sha1"] != listing[path]:
            problems.append(f"{path}: manifest base blob differs from the base commit")
        data = read(path)
        if data is None:
            problems.append(f"{path}: missing")
            continue
        if hashlib.sha256(data).hexdigest() != f["sha256"]:
            problems.append(f"{path}: SHA-256 differs from the pinned value")
        if (f["classification"] == "unchanged") != (blob_sha1(data) == f["base_blob_sha1"]):
            problems.append(f"{path}: classification {f['classification']} does not match the base blob")
    if [p for p, f in files.items() if f["classification"] == "frozen"] != [FROZEN_MODULE]:
        problems.append(f"frozen module entry for {FROZEN_MODULE} missing or not unique")
    for f in manifest["handoff_provenance"]:
        data = read(f["path"])
        if data is None or hashlib.sha256(data).hexdigest() != f["sha256"]:
            problems.append(f"{f['path']}: differs from the pinned handoff provenance")
    return problems


def handoff_cause(manifest: dict, handoff_evidence: dict) -> list:
    # The provenance gate may fail only because the script hash recorded at the handoff predates a later change.
    pins = {f["path"]: f["sha256"] for f in manifest["handoff_provenance"]}
    p = handoff_evidence.get("provenance", {})
    problems = [f"recorded {role} hash differs from the pinned file" for role in ("contract", "plan")
                if p.get(role, {}).get("sha256") != pins.get(HANDOFF_FILES[role])]
    if p.get("base_commit") != manifest["base_commit"]:
        problems.append("recorded base commit differs from the manifest")
    if p.get("script", {}).get("sha256") == pins.get(HANDOFF_FILES["script"]):
        problems.append("recorded script hash equals the current script; the failure has another cause")
    return problems


def earlier_baseline(manifest: dict, listing: dict, read, handoff_evidence: dict, manifest_sha: str,
                     handoff_sha: str, ignore: tuple = ()) -> dict:
    # Expected printed detail and outstanding cause problems of each accepted handoff-validator failure; manifest
    # problems of the ignored paths are left out once a checkpoint has proved their cause.
    problems = [] if manifest_sha == MANIFEST_SHA256 else ["manifest differs from its pinned SHA-256"]
    ignored = tuple(f"{path}:" for path in ignore)
    problems += [p for p in manifest_problems(manifest, listing, read) if not p.startswith(ignored)]
    files = {f["path"]: f for f in manifest["files"]}
    differing = [p for p in listing if files.get(p, {}).get("classification") != "unchanged"]
    frozen = files.get(FROZEN_MODULE, {})
    out = {}
    for code, detail in PREVIOUSLY_ACCEPTED["STEP 1.8"].items():
        own = []
        if code == "L1.4":
            detail = str(differing[:PRINTED_PATHS])
        elif code == "L1.5" and frozen.get("sha256") == frozen.get("frozen_sha256"):
            own.append("frozen module matches its handoff pin; the failure has another cause")
        elif code == "L4.19":
            own = handoff_cause(manifest, handoff_evidence)
            if handoff_sha != HANDOFF_EVIDENCE_SHA256:
                own.append("handoff evidence differs from its pinned SHA-256")
        out[code] = (detail, problems + own)
    return out


def classify(baseline: Baseline, step: str, gates: list, current: tuple, recorded, allowed_changes,
             own_scope_problems: list, sealed_files: int, earlier: dict | None = None) -> dict:
    out = {k: [] for k in CLASSES}
    if earlier is None:
        # Without the evidence that proves their cause, accepted failures are never accepted.
        earlier = {code: (detail, ["earlier baseline not supplied"])
                   for code, detail in PREVIOUSLY_ACCEPTED.get(step, {}).items()}
    for status, code, title, detail in gates:
        if status != "FAIL":
            continue
        item = f"{step} {code}"
        if code == GOVERNANCE_GATES[step][0]:
            problems = governance_cause(baseline, step, title, detail, current, recorded)
            found = (CLASSES[1], finding(item, "governance", (
                f"gate written for {GOVERNANCE_GATES[step][1]}; printed detail and registry {tuple(current)}; "
                f"step evidence {'records ' + str(tuple(recorded)) if recorded else 'holds no counts'}")))
        elif code == SCOPE_GATES.get(step):
            problems = scope_cause(baseline, step, detail, allowed_changes, own_scope_problems, sealed_files)
            found = (CLASSES[2], finding(item, "scope", (
                f"{len(_literal(detail) or [])} printed findings, each an output or change of a later step; "
                "the full write-scope check of this step is clean")))
        elif code == PRECONDITION_GATES.get(step):
            problems = precondition_cause(step, detail, current)
            found = (CLASSES[1], finding(item, "governance", (
                f"precondition failed only on the registry counts {tuple(current)}; written for "
                f"{GOVERNANCE_GATES[step][1]}")))
        elif code in earlier:
            expected, problems = earlier[code]
            problems = problems + ([] if detail == expected else [f"detail changed: {detail}"])
            found = (CLASSES[3], finding(item, "accepted", (
                "printed detail as expected; every manifest file and the handoff provenance match their pins")))
        else:
            out[CLASSES[0]].append(finding(item, "unknown", f"{title}; detail {detail}"))
            continue
        if problems:
            out[CLASSES[0]].append(finding(item, "unproven", "; ".join(problems)))
        else:
            out[found[0]].append(found[1])
    return out


def _governance_message(current: tuple) -> str:
    return f"governance counts {tuple(current)}"


def precondition_cause(step: str, detail, current: tuple) -> list:
    # Accepted only when the counts are the only failed precondition and differ from those the step was written for.
    if tuple(current) == GOVERNANCE_GATES[step][1]:
        return [f"the counts {tuple(current)} equal the snapshot of the step"]
    if detail != str([_governance_message(current)]):
        return [f"detail {detail} is not only the governance counts {tuple(current)}"]
    return []


def governance_only_stop(step: str, returncode: int, stderr: str, current: tuple) -> bool:
    """Whether a historical determinism run failed only because the registry counts moved on.

    Governance changes are not retroactively applied to historical determinism results. Each historical STEP
    retains its last valid determinism checkpoint under the governance snapshot in force at that checkpoint. A
    run qualifies only when both of its builds stopped with exactly the governance message of the step's own
    script and nothing else; every other failure stays an implementation regression.
    """
    if returncode == 0 or tuple(current) == GOVERNANCE_GATES[step][1]:
        return False
    return any(stderr == f"STOP - {title}:\n  {_governance_message(current)}\n" * 2 for title in GOVERNANCE_STOP_TITLES)


def determinism_run(returncode: int, stdout: str, stderr: str, gate: str) -> tuple:
    problems = _execution_problems(stdout, stderr)
    lines = stdout.rstrip("\n").split("\n")
    checks = [m.groups() for m in map(DETERMINISM_LINE.match, lines) if m]
    verdicts = re.findall(r"^verdict: (\S+)$", stdout, re.M)
    summary = DETERMINISM_SUMMARY.match(lines[-1])
    if summary is None or summary[1] != gate:
        return checks, verdicts, problems + ["summary line missing or malformed"]
    if returncode != (1 if summary[2] == "FAIL" else 0):
        problems.append(f"exit status {returncode} does not match {summary[2]}")
    if summary[2] == "PASS" and any(c[0] == "FAIL" for c in checks):
        problems.append("a failed layer under a passing summary")
    if len(verdicts) != 2:
        problems.append(f"{len(verdicts)} of 2 builds reported a verdict")
    return checks, verdicts, problems


def _without(e: dict) -> dict:
    return {k: v for k, v in e.items() if k not in ("governance", "verdict")}


def _counts(e: dict) -> tuple:
    return tuple(e.get("governance", {}).get(k) for k in GOVERNANCE_KEYS)


def _report_drift_only(old: str, new: str) -> bool:
    a, b = old.splitlines(), new.splitlines()
    changed = [(x, y) for x, y in zip(a, b) if x != y]
    return (len(a) == len(b) and bool(changed)
            and all(("Verdict:" in x and "Verdict:" in y) or ("Governance counts" in x and "Governance counts" in y)
                    for x, y in changed))


def drift_problems(baseline: Baseline, step: str, checks: list, verdicts: list, canonical: dict, builds: list,
                   canonical_report: str, reports: list, artifacts_equal: bool, current: tuple) -> list:
    # Determinism drift needs all of: a failing gate whose only failed layer is the evidence and report, two seed
    # builds identical to each other, artifacts and content hashes equal to the canonical ones, evidence equal
    # without governance and verdict, report lines differing only there, and a verdict traced to the counts.
    gate, evidence_rel, report_rel, _ = DRIFT_STEPS[step]
    snapshot = GOVERNANCE_GATES[step][1]
    problems = []
    failed = {(layer, name) for status, layer, name in checks if status == "FAIL"}
    if failed != {("E", evidence_rel.as_posix()), ("E", report_rel.as_posix())}:
        problems.append(f"{gate} failed layers {sorted(failed)}, not only the evidence and report")
    if verdicts != [VERDICT_STOP, VERDICT_STOP]:
        problems.append(f"historical builds reported {verdicts}")
    if len(builds) != 2 or ev.canonical_json(builds[0]) != ev.canonical_json(builds[1]) or reports[0] != reports[1]:
        problems.append("the PYTHONHASHSEED 0 and 1 builds differ")
    if not artifacts_equal:
        problems.append("rebuilt artifacts differ from the canonical bytes")
    hashes = CONTENT_HASH.findall(ev.canonical_json(canonical))
    if not hashes or any(CONTENT_HASH.findall(ev.canonical_json(b)) != hashes for b in builds):
        problems.append("content hashes missing or different")
    if any(_without(b) != _without(canonical) for b in builds):
        problems.append("evidence differs outside governance and verdict")
    if not all(_report_drift_only(canonical_report, r) for r in reports):
        problems.append("report differs outside the verdict and governance lines")
    if canonical.get("verdict") != VERDICT_PASS or _counts(canonical) != snapshot:
        problems.append("canonical evidence is not a PASS at the snapshot counts")
    if (tuple(current) != baseline.expected or tuple(current) == snapshot
            or any(b.get("verdict") != VERDICT_STOP or _counts(b) != tuple(current) for b in builds)):
        problems.append("the verdict change does not trace to the governance counts")
    return problems


def _run(args: list, seed: str | None = None) -> subprocess.CompletedProcess:
    env = {**os.environ, "PYTHONDONTWRITEBYTECODE": "1"}
    if seed is not None:
        env["PYTHONHASHSEED"] = seed
    return subprocess.run([sys.executable, *args], cwd=PROJECT_ROOT, env=env, capture_output=True, text=True,
                          check=False)


def drift_check(baseline: Baseline, step: str, tmp: Path, current: tuple) -> list:
    gate, evidence_rel, report_rel, artifacts = DRIFT_STEPS[step]
    script = str(PROJECT_ROOT / baseline.validators[step])
    done = _run([script, "determinism"])
    checks, verdicts, problems = determinism_run(done.returncode, done.stdout, done.stderr, gate)
    roots = [tmp / f"{step.replace(' ', '_')}-{seed}" for seed in ("0", "1")]
    for seed, root in zip(("0", "1"), roots):
        built = _run([script, "build", "--out-root", str(root)], seed)
        stopped = built.returncode == 2 and built.stdout.strip().endswith(f"verdict: {VERDICT_STOP}")
        problems += [f"seed {seed} build: {p}" for p in _execution_problems(built.stdout, built.stderr)]
        if not stopped or not (root / evidence_rel).exists() or not (root / report_rel).exists():
            return problems + [f"seed {seed} build did not finish with a recorded STOP verdict"]
    artifacts_equal = all((r / rel).exists() and ev.same_bytes(r / rel, PROJECT_ROOT / rel)
                          for r in roots for rel in artifacts)
    builds = [ev.read_json(r / evidence_rel) for r in roots]
    reports = [(r / report_rel).read_text(encoding="utf-8") for r in roots]
    return problems + drift_problems(baseline, step, checks, verdicts, ev.read_json(PROJECT_ROOT / evidence_rel),
                                     builds, (PROJECT_ROOT / report_rel).read_text(encoding="utf-8"), reports,
                                     artifacts_equal, current)


def dependency_paths(manifest: dict) -> list:
    # Files the handoff validator reads, pins or lists: the base-commit tree of the manifest and its own files.
    return sorted({f["path"] for f in manifest["files"]} | set(HANDOFF_FILES.values()) | set(HANDOFF_OUTPUTS))


def dependency_state(manifest: dict) -> dict:
    # Content identity of the dependency files, the raw pins and the listed folder; nothing else is included.
    paths = dependency_paths(manifest)
    folder = PROJECT_ROOT / HANDOFF_LISTED_DIR
    return {
        "files": {p: sha256_of(PROJECT_ROOT / p) if (PROJECT_ROOT / p).is_file() else None for p in paths},
        "raw_problems": verify_raw_data(),
        "listing": sorted(f.name for f in folder.iterdir()) if folder.exists() else [],
        "manifest_sha256": sha256_of(PROJECT_ROOT / MANIFEST_REL),
    }


def checkpoint_record(gates: list, implementation_regressions: int, current: tuple, state: dict, manifest: dict,
                      commit: str) -> dict:
    # The commit is kept for traceability only; no rule reads it.
    return {"gates": [list(g) for g in gates], "implementation_regressions": implementation_regressions,
            "governance": list(current), "state": state, "base_commit": manifest["base_commit"],
            "provenance_commit": commit}


def _expected_shape(code: str, before: list, after: list, changed: set, listing: list, accepted: list) -> bool:
    status, _, title, detail = after
    if "docs/00-pham-vi-du-an.md" in changed and status == "FAIL" and (
            detail == STOPPED_EFFECT or (code == ANCHOR_GATE and detail == ANCHOR_EFFECT)):
        return True
    old, new = _literal(before[3]), _literal(detail)
    if status != before[0] or title != before[2] or not isinstance(old, list) or not isinstance(new, list):
        return False
    if code in TRUNCATED_GATES:
        # The validator prints only the first paths, so a new governance path can push an accepted one out of view.
        return (old == [p for p in listing if p in accepted][:PRINTED_PATHS]
                and new == [p for p in listing if p in accepted or p in changed][:PRINTED_PATHS])
    added = [p for p in new if p not in old]
    return bool(added) and set(added) <= changed and [p for p in new if p not in changed] == [p for p in old
                                                                                              if p not in changed]


def checkpoint_cause(record, state: dict, gates: list, current: tuple, expected: tuple, listing: list,
                     accepted: list) -> tuple:
    """Problems, gate codes of the governance delta and the changed files, judged against the recorded checkpoint.

    The classification uses the recorded checkpoint content and the current content only: no commit identifier,
    diff or ancestry. An empty problem list with a non-empty delta is a historical checkpoint boundary.
    """
    if not isinstance(record, dict) or any(k not in record for k in CHECKPOINT_KEYS):
        return ["no complete STEP 1.8 checkpoint"], set(), set()
    before = record["state"]
    changed = {p for p in set(before["files"]) | set(state["files"]) if before["files"].get(p) != state["files"].get(p)}
    problems = []
    if record["implementation_regressions"] != 0:
        problems.append("the checkpoint holds implementation regressions")
    if not changed <= set(GOVERNANCE_FILES):
        problems.append(f"historical dependencies changed beyond the governance documents: "
                        f"{sorted(changed - set(GOVERNANCE_FILES))}")
    if not state["manifest_sha256"] == before["manifest_sha256"] == MANIFEST_SHA256:
        problems.append("the manifest differs from its pin or from the checkpoint")
    if state["raw_problems"] or before["raw_problems"]:
        problems.append("raw files differ from their pins")
    if state["listing"] != before["listing"]:
        problems.append(f"{HANDOFF_LISTED_DIR} listing differs from the checkpoint")
    if changed and (tuple(current) == tuple(record["governance"]) or tuple(current) != tuple(expected)):
        problems.append(f"governance counts {tuple(current)} are not a reconciled change from "
                        f"{tuple(record['governance'])}")
    old = {g[1]: list(g) for g in record["gates"]}
    new = {g[1]: list(g) for g in gates}
    if set(old) != set(new):
        problems.append("the gate list differs from the checkpoint")
    delta = set()
    governance_gate = GOVERNANCE_GATES[CHECKPOINT_STEP][0]
    for code in sorted(set(old) & set(new)):
        if old[code] == new[code] or (code == governance_gate and new[code][3] != STOPPED_EFFECT):
            continue
        if changed and _expected_shape(code, old[code], new[code], changed, listing, accepted):
            delta.add(code)
        else:
            problems.append(f"{code} differs from the checkpoint beyond the governance delta")
    return problems, delta, changed


def apply_checkpoint(classified: dict, step: str, delta: set) -> dict:
    out = {k: [] for k in CLASSES}
    items = {f"{step} {code}" for code in delta}
    for label, findings in classified.items():
        for f in findings:
            if f["item"] in items:
                out[CLASSES[4]].append(finding(f["item"], "checkpoint", (
                    "differs from the recorded checkpoint only by the approved governance documents or the expected "
                    "DCL-1 anchor effect; every other historical dependency matches the checkpoint")))
            else:
                out[label].append(f)
    return out


def handoff_classes(baseline: Baseline, gates: list, current: tuple, own_scope: list, sealed_files: int,
                    manifest: dict, handoff: dict) -> dict:
    listing = base_listing(manifest)
    record = baseline.checkpoint() if baseline.checkpoint else None
    problems, delta, changed = [], set(), set()
    if record is not None:
        files = {f["path"]: f for f in manifest["files"]}
        accepted = [p for p in listing if files.get(p, {}).get("classification") != "unchanged"]
        problems, delta, changed = checkpoint_cause(record, dependency_state(manifest), gates, current,
                                                    baseline.expected, list(listing), accepted)
    use = not problems and bool(delta)
    earlier = earlier_baseline(manifest, listing, read_project_file, handoff, sha256_of(PROJECT_ROOT / MANIFEST_REL),
                               sha256_of(PROJECT_ROOT / HANDOFF_EVIDENCE_REL), GOVERNANCE_FILES if use else ())
    out = classify(baseline, CHECKPOINT_STEP, gates, current, None, baseline.allowed_changes, own_scope, sealed_files,
                   earlier)
    if use:
        return apply_checkpoint(out, CHECKPOINT_STEP, delta)
    if problems and changed:
        out[CLASSES[0]].append(finding(f"{CHECKPOINT_STEP} checkpoint", "unproven", "; ".join(problems)))
    return out


def run_tables(baseline: Baseline) -> tuple:
    tables = {k: [] for k in CLASSES}
    captured = {}
    current = governance_counts()
    own_scope = baseline.write_scope()
    sealed_files = sum(1 for v in splits.sealed_file_stats(PROJECT_ROOT).values() if v is not None)
    manifest = ev.read_json(PROJECT_ROOT / MANIFEST_REL)
    handoff = ev.read_json(PROJECT_ROOT / HANDOFF_EVIDENCE_REL)
    for step, script in baseline.validators.items():
        done = _run([str(PROJECT_ROOT / script), "validate"])
        gates, problems = validator_run(done.returncode, done.stdout, done.stderr)
        if problems:
            tables[CLASSES[0]].append(finding(f"{step} validator", "execution", "; ".join(problems)))
            continue
        captured[step] = gates
        if step == CHECKPOINT_STEP:
            classified = handoff_classes(baseline, gates, current, own_scope, sealed_files, manifest, handoff)
        else:
            evidence_rel = GOVERNANCE_GATES[step][2]
            recorded = _counts(ev.read_json(PROJECT_ROOT / evidence_rel)) if evidence_rel else None
            classified = classify(baseline, step, gates, current, recorded, baseline.allowed_changes, own_scope,
                                  sealed_files)
        for label, items in classified.items():
            tables[label] += items
    with tempfile.TemporaryDirectory() as tmp:
        for step in baseline.drift_steps:
            gate = DRIFT_STEPS[step][0]
            problems = drift_check(baseline, step, Path(tmp), current)
            item = f"{step} {gate} determinism"
            if problems:
                tables[CLASSES[0]].append(finding(item, "mismatch", "; ".join(problems)))
            else:
                tables[CLASSES[1]].append(finding(item, "rendering", (
                    "seed 0 and 1 builds identical; artifacts byte-identical; content hashes equal; evidence equal "
                    "without governance and verdict; report differs only in the verdict and governance lines")))
    return tables, captured


def print_tables(tables: dict) -> None:
    for title, items in tables.items():
        print(f"\n{title}: {len(items)}")
        for f in items:
            print(f"  {f['item']}  [{f['reason']}]  {f['explanation']}")


def run(baseline: Baseline) -> int:
    tables, _ = run_tables(baseline)
    print_tables(tables)
    return 1 if tables[CLASSES[0]] else 0
