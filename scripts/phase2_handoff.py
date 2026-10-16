"""Builds, validates and reproduces the PHASE 2 handoff package: evidence 16 and its report."""

import argparse
import hashlib
import json
import os
import re
import secrets
import shutil
import subprocess
import sys
import tempfile
import time
import traceback
from pathlib import Path
from xml.etree import ElementTree

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from src import config  # noqa: E402
from src.paths import PROJECT_ROOT  # noqa: E402
from src.pipeline import evidence as ev  # noqa: E402
from src.pipeline import splits  # noqa: E402

STEP = "STEP 2.9"
TITLE = "PHASE 2 closure and PHASE 3 handoff"
ID = config.ID_COLUMN
EVIDENCE_REL = Path("docs/evidence/16-phase-2-handoff/evidence.json")
REPORT_REL = Path("docs/16-phase-2-handoff.md")
OUTPUTS = (EVIDENCE_REL, REPORT_REL)

EV = {
    "06": Path("docs/evidence/06-leakage-evidence/evidence.json"),
    "07": Path("docs/evidence/07-phase-1-handoff/evidence.json"),
    "08": Path("docs/evidence/08-input-staging/evidence.json"),
    "09": splits.SEAL_EVIDENCE_REL,
    "10": Path("docs/evidence/10-application-block/evidence.json"),
    "11": Path("docs/evidence/11-bureau-aggregation/evidence.json"),
    "11m": Path("docs/evidence/11-bureau-aggregation/phase1-baseline-manifest.json"),
    "12": Path("docs/evidence/12-previous-installments-aggregation/evidence.json"),
    "12i": Path("docs/evidence/12-previous-installments-aggregation/installments/evidence.json"),
    "12p": Path("docs/evidence/12-previous-installments-aggregation/previous/evidence.json"),
    "13": Path("docs/evidence/13-pos-card-aggregation/evidence.json"),
    "14": Path("docs/evidence/14-feature-assembly/evidence.json"),
    "15": Path("docs/evidence/15-quality-leakage-audit/evidence.json"),
    "15q": Path("docs/evidence/15-quality-leakage-audit/quality-leakage/evidence.json"),
    "15t": Path("docs/evidence/15-quality-leakage-audit/threshold/evidence.json"),
    "FC": Path("docs/evidence/15-quality-leakage-audit/feature_contract.json"),
}
DRAFT_CONTRACT_REL = Path("artifacts/feature_contract.json")
FEATURE_TABLE_REL = Path("data/processed/feature_table.parquet")
CHECKSUMS_REL = Path("data/raw/CHECKSUMS.txt")
GOVERNANCE_RELS = (Path("docs/quyet-dinh-da-chot.md"), Path("docs/00-pham-vi-du-an.md"))
JOURNAL_REL = Path("plans/260925-roadmap-phase-0-10/nhat-ky-thuc-thi.md")
EXPECTED_GOVERNANCE = (60, 12, 7)
APPLICATION_ROWS_REQUIREMENT = 307_511

PASS, FAIL, BLOCKED, PENDING = "PASS", "FAIL", "BLOCKED", "PENDING"
EQUAL, DIFFERENT, NOT_RECORDED = "EQUAL", "DIFFERENT", "NOT RECORDED"
SU, HR, DLP, RES, AL = ("SEMANTICALLY UNRESOLVED", "HANDLING RESOLVED", "DEFERRED TO LATER PHASE", "RESOLVED",
                        "ACCEPTED LIMITATION")
VOCABULARY = (RES, HR, AL, DLP, SU)
ODR, UNMAPPED, PENDING_GATE, RECORDED_RESULT = "ODR", "UNMAPPED", "PENDING_GATE", "RECORDED_RESULT"
CLASSIFIED, NOT_DERIVABLE = "CLASSIFIED", "NOT_DERIVABLE"
LEAKAGE_STATUSES = ("NO_SIGNAL_OBSERVED", "SIGNAL_OBSERVED", "SIGNAL_NOT_EXCLUDED", "NOT_ASSESSABLE")
CONTRACT_FIELDS = ("name", "order", "dtype", "categories", "kind", "source_tables", "source_columns",
                   "transform_ref", "grain_path", "ablation_groups", "leakage", "missing_semantics", "is_raw_input",
                   "derived_from")
EDITABLE_KEY = "whatif_editable"
GATES = ("C1", "C2", "C3", "C4", "C5", "C6", "C7", "C8", "C9", "C10", "C11")
GATE_TITLES = {
    "C1": "Feature-count reconciliation: contract = table = sum of blocks; every difference explained per column",
    "C2": "Row and customer invariants: Development + Holdout = 307,511; no fan-out in any join",
    "C3": "Lineage completeness: the fourteen DEC-052 fields for every feature; no whatif_editable",
    "C4": "Leakage-audit completeness: a record for every feature with a SIGNAL_NOT_EXCLUDED source column; "
          "four statuses kept",
    "C5": "Development/Holdout physical separation; hashes match",
    "C6": "Sealing evidence: static scan clean; unlock count 0",
    "C7": "Artifact-first reporting: every number traceable; reports re-render byte-identically",
    "C8": "Reproducible rebuild: two builds byte-identical",
    "C9": "Test suite passes, including the hygiene and sealing tests",
    "C10": "Unresolved-item accounting: every carry-forward and [UNRESOLVED] item has a status; "
           "[CHƯA CHỐT] 1 decided",
    "C11": "PHASE 3 handoff contract (§8)",
}
# Block name -> (evidence key, path to the block record inside that evidence).
BLOCKS = {
    "application": ("10", ("block",)),
    "bureau": ("11", ("blocks", "bureau")),
    "bureau_balance": ("11", ("blocks", "bureau_balance")),
    "previous": ("12p", ("blocks", "previous")),
    "installments": ("12i", ("blocks", "installments")),
    "pos": ("13", ("blocks", "pos")),
    "card": ("13", ("blocks", "card")),
}
# Staged parquet consumed by each block evidence: (consumer key, path to its record, staging table name).
STAGED_INPUTS = (
    ("09", ("source",), "application_train.csv"),
    ("10", ("source",), "application_train.csv"),
    ("11", ("sources", "bureau"), "bureau.csv"),
    ("11", ("sources", "bureau_balance"), "bureau_balance.csv"),
    ("12i", ("sources", "installments"), "installments_payments.csv"),
    ("12p", ("sources", "previous"), "previous_application.csv"),
    ("13", ("sources", "card"), "credit_card_balance.csv"),
    ("13", ("sources", "pos"), "POS_CASH_balance.csv"),
)
MEMBERSHIP_CONSUMERS = ("10", "11", "12i", "12p", "13", "14")
PIN_CONSUMERS = ("09", "10", "11", "12i", "12p", "13", "14", "15q")
RAW_CONSUMERS = ("09", "10", "11", "12i", "12p", "13", "14", "15q")
SCAN_RECORDS = ("09", "10", "11", "12i", "12p", "13", "14", "15q")
# NOT RECORDED edges accepted one by one, identified by (consumer evidence, producer evidence).
ACCEPTED_NOT_RECORDED = {
    (EV["15t"].as_posix(), EV["09"].as_posix()): "D-60 (1), C2-310",
    (EV["15t"].as_posix(), EV["14"].as_posix()): "D-60 (2), C2-311",
    (EV["15"].as_posix(), EV["14"].as_posix()): "D-60 (3), C2-312",
}
COVERAGE = {"cf_id": "CF-H-11.IDENTICAL_ROWS", "component": "structural row comparison", "covered_by": "CF-N2",
            "decision_refs": "D-32, D-37, DEC-049", "evidence": EV["08"].as_posix() + " · n2",
            "scope": "the row comparison on application_train.csv only"}
LIMITATION_PART_4 = ("the PHASE 2 pipeline was not rebuilt end to end from raw data to the final feature table in "
                     "STEP 2.9, and that no such rebuild has been demonstrated")
LIMITATION_E6 = ("no rebuild of the whole pipeline from raw data to the final feature table has been demonstrated, "
                 "and none is possible today without a governance bypass the Owner has prohibited or a LightGBM fit")
C8_RESULT_WORDING = ("satisfied under the Owner-approved interpretation of 2026-10-12; the original wording is not "
                     "demonstrated for the whole pipeline")
OUTSIDE_EVIDENCE = "evaluated outside evidence 16, because the result would change the files it describes"
SUBITEM_LIMITATIONS = ("records the state of a question kept open; it does not answer the question, and no data "
                       "analysis was run for it")
EXTERNAL_LOGS = (
    {"step": "STEP 2.2", "label": "[EXTERNAL LOG]",
     "text": "STEP 2.8 R4 drift check of STEP 2.2: byte-identical; not archived in the repository"},
    {"step": "STEP 2.3", "label": "[EXTERNAL LOG]",
     "text": "STEP 2.8 R4 drift check of STEP 2.3: byte-identical; not archived in the repository"},
)
MACHINE_RECORD_KEY = ("r1", "historical_determinism")
MACHINE_RECORD_STEPS = {"STEP 2.4": "STEP 2.4", "STEP 2.5": "STEP 2.5 INST", "STEP 2.6": "STEP 2.6",
                        "STEP 2.7": "STEP 2.7"}


# The only fields read from the STEP 1.7 leakage evidence; uniform_status is present only when it is uniform.
SUMMARY_FIELDS = ("summary_id", "phase2_question", "status_profile")
SUMMARY_OPTIONAL = ("uniform_status",)
# The one unlock-log path the script reads: the seal-evidence folder with the log key of the splits module.
UNLOCK_LOG_ALLOWED = (splits.SEAL_EVIDENCE_REL.parent / f"{splits.LOG_KEY}.json").as_posix()
# Temporary folders are created here, under the system temporary directory; the random token written at creation
# shows that a folder belongs to the current run, so a folder that only carries the prefix is not trusted.
TEMP_PREFIX = "phase2-handoff-"
TOKEN_NAME = ".phase2-handoff-token"
PROTECTED_WRITE_ROOT = "data"
# A child process runs one build into a temporary folder through the internal API, not through the command line.
CHILD_BUILD = ("import runpy, sys; from pathlib import Path; "
               "raise SystemExit(runpy.run_path(sys.argv[1])['build_into_temp'](Path(sys.argv[2]), sys.argv[3]))")
# The test suites run in a temporary copy that holds the tracked files outside data/ and these fixed files only.
COPY_EXTRA = (DRAFT_CONTRACT_REL, Path("scripts/phase2_handoff.py"), Path("tests/test_phase2_handoff.py"),
              EVIDENCE_REL, REPORT_REL, Path("plans/260925-roadmap-phase-0-10/execution-contract-step-2-9.md"),
              Path("plans/260925-roadmap-phase-0-10/execution-plan-step-2-9.md"),
              Path("plans/reports/owner-decisions-261015-1514-step-2-9-ag-3-decision-packet-report.md"))
# Left out of the copy, which has no Git history, and run on their own in the repository by validate --final, which
# judges each test from the JUnit report of that same run; no stored result is ever read.
REPOSITORY_REASON = "lists a base commit held only by the object database of the repository"
REPOSITORY_TESTS = ("tests/test_regression.py::test_real_manifest_covers_the_full_immutable_set",
                    "tests/test_regression.py::test_a_changed_non_governance_file_breaks_the_real_manifest_check",
                    "tests/test_regression.py::test_ignoring_the_governance_files_keeps_every_other_baseline_check")
REPOSITORY_TEST_FILES = (Path("tests/test_regression.py"), Path("tests/test_bureau.py"))
# pytest reads the first of these names it finds in the folder it starts from or in any parent folder: the root for a
# run without a test path, the tests folder for test paths inside it; conftest.py is read from the test folders below
# the root. All are checked by exact name only, never by walking a folder.
PYTEST_CONFIG_NAMES = ("pytest.toml", ".pytest.toml", "pytest.ini", ".pytest.ini", "pyproject.toml", "tox.ini",
                       "setup.cfg")
CONFTEST_PATHS = ("conftest.py", "tests/conftest.py")
TEST_FOLDER = "tests"
TEST_SUITES = (("full suite", tuple(f"--deselect={node}" for node in REPOSITORY_TESTS)),
               ("hygiene", ("tests/test_code_hygiene.py",)))
# The closing line of pytest -q, such as "1 failed, 12 passed, 3 deselected in 4.21s", or of a collection-only run,
# such as "2/5 tests collected (3 deselected) in 0.05s"; no other output line is kept.
SUMMARY_COUNT = (r"[0-9]{1,9} (?:failed|passed|skipped|deselected|xfailed|xpassed|warnings?|errors?"
                 r"|subtests (?:passed|failed|skipped))")
SUMMARY_COLLECTED = (r"(?:no tests collected(?: \([0-9]{1,9} deselected\))?|[0-9]{1,9} tests? collected"
                     r"|[0-9]{1,9}/[0-9]{1,9} tests collected \([0-9]{1,9} deselected\))(?:, [0-9]{1,9} errors?)?")
SUMMARY_LINE = re.compile(rf"(?:no tests ran|{SUMMARY_COUNT}(?:, {SUMMARY_COUNT}){{0,10}}|{SUMMARY_COLLECTED})"
                          r" in [0-9]{1,9}\.[0-9]{2}s(?: \([0-9]{1,9}:[0-9]{2}:[0-9]{2}\))?", re.ASCII)
NO_SUMMARY = "no pytest summary line"
# Printed by a child process started in the copy: the project root that the copied code resolves and its sys.path.
ROOT_PROBE = "import json, sys; from src.paths import PROJECT_ROOT; print(json.dumps([str(PROJECT_ROOT), sys.path]))"


class InputError(Exception):
    pass


class WriteError(Exception):
    pass


def dig(obj, path):
    for key in path:
        if not isinstance(obj, dict) or key not in obj:
            raise KeyError("/".join(str(k) for k in path))
        obj = obj[key]
    return obj


def sha256_file(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for chunk in iter(lambda: handle.read(1 << 20), b""):
            digest.update(chunk)
    return digest.hexdigest()


def committed_sha256(root: Path, rel: str) -> str | None:
    # A document pin is compared with the file as committed at HEAD; an uncommitted file gives no comparison value.
    done = subprocess.run(["git", "-C", str(root), "show", f"HEAD:{rel}"], capture_output=True, check=False)
    return ev.sha256_bytes(done.stdout) if done.returncode == 0 else None


def governance_counts(root: Path) -> tuple:
    dec = (root / GOVERNANCE_RELS[0]).read_text(encoding="utf-8")
    heads = [int(h) for h in re.findall(r"^## DEC-(\d{3}) ", dec, re.M)]
    scope = (root / GOVERNANCE_RELS[1]).read_text(encoding="utf-8")
    section = scope.split("## 13. ", 1)[1].split("\n## ", 1)[0]
    open_items = sum(1 for line in section.split("\n") if re.match(r"^\| \d+ \|", line))
    return len(heads), sum(1 for h in heads if h >= 49), open_items


def read_checksums(text: str) -> dict:
    found = {}
    for line in text.splitlines():
        if line.strip():
            m = re.fullmatch(r"([0-9a-f]{64})  (\S+)", line)
            if not m or m.group(2) in found:
                raise InputError(f"{CHECKSUMS_REL.as_posix()}: unreadable or repeated line {line!r}")
            found[m.group(2)] = m.group(1)
    return found


def leakage_summaries(raw: bytes, phase1_pins: dict) -> dict:
    rel = EV["06"].as_posix()
    pin = next((v["sha256"] for v in phase1_pins.values() if (v.get("file") or v.get("path")) == rel), None)
    if pin is None:
        raise InputError(f"{rel}: no pin in the PHASE 1 handoff evidence")
    if ev.sha256_bytes(raw) != pin:
        raise InputError(f"{rel}: SHA-256 differs from the PHASE 1 handoff pin")
    try:
        document = json.loads(raw.decode("utf-8"))
    except (UnicodeDecodeError, json.JSONDecodeError) as exc:
        raise InputError(f"{rel}: not readable JSON ({type(exc).__name__})") from None
    summaries = document.get("candidate_summaries") if isinstance(document, dict) else None
    if not isinstance(summaries, list) or not summaries:
        raise InputError(f"{rel}: candidate_summaries missing or empty")
    kept, seen = [], set()
    for summary in summaries:
        if not isinstance(summary, dict) or any(f not in summary for f in SUMMARY_FIELDS):
            raise InputError(f"{rel}: a candidate summary lacks one of {', '.join(SUMMARY_FIELDS)}")
        if not summary_types_ok(summary):
            raise InputError(f"{rel}: a candidate summary has a field of the wrong type")
        if summary["summary_id"] in seen:
            raise InputError(f"{rel}: summary_id {summary['summary_id']} is repeated")
        seen.add(summary["summary_id"])
        kept.append({f: summary[f] for f in (*SUMMARY_FIELDS, *SUMMARY_OPTIONAL) if f in summary})
    return {"candidate_summaries": kept}


def summary_types_ok(summary: dict) -> bool:
    profile = summary["status_profile"]
    return (isinstance(summary["summary_id"], str) and bool(summary["summary_id"])
            and isinstance(summary["phase2_question"], str)
            and isinstance(profile, dict)
            and all(isinstance(k, str) and type(v) is int for k, v in profile.items())
            and isinstance(summary.get("uniform_status", ""), str))


def link_free(root: Path, rel) -> bool:
    # Each component below root is checked with lstat, so no symbolic link is ever followed.
    path = root
    for part in Path(rel).parts:
        path = path / part
        if path.is_symlink():
            return False
    return True


def plain_file(root: Path, rel) -> bool:
    return link_free(root, rel) and (root / rel).is_file()


def unlock_log_rel(root: Path, seal_evidence: dict) -> Path:
    entry = seal_evidence.get(splits.LOG_KEY) if isinstance(seal_evidence, dict) else None
    recorded = entry.get("path") if isinstance(entry, dict) else None
    if recorded != UNLOCK_LOG_ALLOWED:
        raise InputError(f"unlock-log path {recorded!r} is missing or outside the allowlist")
    if not plain_file(root, recorded) or (root / recorded).resolve() != root.resolve() / recorded:
        raise InputError(f"unlock-log path {recorded!r} is not a regular file reached without a symbolic link")
    return Path(recorded)


def load_sources(root: Path) -> dict:
    missing = [rel.as_posix() for rel in (*EV.values(), DRAFT_CONTRACT_REL, splits.SPLITS_REL, FEATURE_TABLE_REL,
                                          CHECKSUMS_REL, *GOVERNANCE_RELS, JOURNAL_REL) if not (root / rel).exists()]
    if missing:
        raise InputError("missing inputs: " + ", ".join(missing))
    docs = {key: ev.read_json(root / rel) for key, rel in EV.items() if key != "06"}
    docs["06"] = leakage_summaries((root / EV["06"]).read_bytes(), docs["07"]["provenance"]["evidence_pins"])
    log_rel = unlock_log_rel(root, docs["09"])
    log = ev.read_json(root / log_rel)
    pinned = [*EV.values(), log_rel, DRAFT_CONTRACT_REL, splits.SPLITS_REL, FEATURE_TABLE_REL, CHECKSUMS_REL,
              *GOVERNANCE_RELS]
    return {
        "docs": docs,
        "unlock": {"path": log_rel.as_posix(), "unlock_count": log.get("unlock_count"), "events": log.get("events")},
        "unlock_rel": log_rel.as_posix(),
        "files": {rel.as_posix(): sha256_file(root / rel) for rel in pinned},
        "committed": {rel.as_posix(): committed_sha256(root, rel.as_posix()) for rel in (*EV.values(), log_rel)},
        "checksums": read_checksums((root / CHECKSUMS_REL).read_text(encoding="utf-8")),
        "splits": ev.read_json(root / splits.SPLITS_REL),
        "journal": (root / JOURNAL_REL).read_text(encoding="utf-8").split("\n"),
        "governance": governance_counts(root),
    }


# ---------------------------------------------------------------- closure matrix


def derive_row_class(components: list) -> str:
    states = [c["state"] for c in components]
    if ODR in states:
        return ODR
    if PENDING_GATE in states:
        return PENDING_GATE
    if UNMAPPED in states:
        return UNMAPPED
    if any(c["state"] == RECORDED_RESULT and not c.get("coverage", {}).get("covered") for c in components):
        return NOT_DERIVABLE
    return CLASSIFIED


def coverage_record(src: dict, matrix: list) -> dict:
    covering = next((m for m in matrix if m["cf_id"] == COVERAGE["covered_by"]), None)
    n2 = src["docs"]["08"].get("n2", {})
    problems = []
    if covering is None or [c["state"] for c in covering["components"]] != [RES]:
        problems.append("covering row is not RESOLVED")
    if n2.get("verdict") != PASS or n2.get("table") != "application_train.csv":
        problems.append("the cited N2 result is not a PASS on application_train.csv")
    return {**COVERAGE, "covered": not problems, "problems": problems}


def subitem_records(src: dict) -> tuple:
    items = {i["cf_id"]: i for i in src["docs"]["07"]["carry_forward"]["items"]}
    order = items["CF-QUESTIONS"]["source_records"]
    harvest = {r["id"]: r for r in src["docs"]["07"]["carry_forward"]["harvest_records"]}
    summaries = {s["summary_id"]: s for s in src["docs"]["06"]["candidate_summaries"]}
    groups = src["docs"]["15q"]["eligibility"]["groups"]
    constants = {s["id"]: s for s in SUBITEMS}
    records, problems = [], []
    if len(order) != len(set(order)) or set(order) != set(constants) or len(order) != len(SUBITEMS):
        problems.append("CF-QUESTIONS subitems differ from evidence 07 source_records")
    for qid in order:
        summary_id = qid.split(".", 1)[1]
        summary = summaries.get(summary_id)
        const = constants.get(qid)
        if summary is None or const is None:
            problems.append(f"{qid}: no evidence 06 summary or no recorded decision")
            continue
        uniform = summary.get("uniform_status")
        profile = {k: v for k, v in summary["status_profile"].items() if v}
        membership = sorted(g["owner_decision"]["reference"] for g in groups if qid in (g.get("open_questions") or []))
        recorded = uniform or "mixed: " + ", ".join(f"{k} {v}" for k, v in profile.items())
        if summary["phase2_question"] != harvest.get(qid, {}).get("text"):
            problems.append(f"{qid}: question text differs between evidence 06 and evidence 07")
        if recorded != const["recorded_status"]:
            problems.append(f"{qid}: source status {recorded!r} differs from the recorded {const['recorded_status']!r}")
        if membership != sorted(const["recorded_membership"]):
            problems.append(f"{qid}: open_questions membership differs from evidence 15")
        records.append({
            "id": qid,
            "question_text": summary["phase2_question"],
            "source_reference": [
                {"file": EV["06"].as_posix(), "key": "candidate_summaries[].phase2_question", "record": summary_id},
                {"file": EV["07"].as_posix(), "key": "carry_forward.harvest_records[]", "record": qid}],
            "source_status": {"provenance": ev.REUSED, "source": f"{EV['06'].as_posix()} · candidate_summaries[]",
                              **({"uniform_status": uniform} if uniform else {"status_profile": profile})},
            "open_questions_membership": membership,
            "owner_decision": {"state": const["state"], "decision_refs": const["decision_refs"]},
            "owner_rationale": const["owner_rationale"],
            "scope": const["scope"],
            "limitations": SUBITEM_LIMITATIONS,
        })
    if json.loads(json.dumps(records, sort_keys=True)) != records:
        problems.append("subitems do not survive a JSON round trip")
    return records, problems


def entry_lists(rows: list, carry_ids: set) -> tuple:
    not_applicable, review_items, problems = [], [], []
    for row in rows:
        target = not_applicable if row["normalized"].startswith("not applicable") else review_items
        target.append({"item": row["item"], "source": row["source"], "original_label": row["quote"],
                       "normalized": row["normalized"], "reason": row["explanation"],
                       "destination_recorded": row["destination"], "tracking_reference": row["decision_refs"]})
    for row in not_applicable:
        if not row["reason"] or not row["source"]:
            problems.append(f"{row['item']}: not applicable entry without its reason or source")
        if row["item"].split(" ")[0] in carry_ids:
            problems.append(f"{row['item']}: not applicable entry for a carry-forward ID of evidence 07")
    return not_applicable, review_items, problems


def row_class_problems(matrix: list) -> list:
    return [f"{m['cf_id']}: row_class {m.get('row_class')} differs from the derived {derive_row_class(m['components'])}"
            for m in matrix if m.get("row_class") != derive_row_class(m["components"])]


def closure_matrix(src: dict) -> dict:
    items = {i["cf_id"]: i for i in src["docs"]["07"]["carry_forward"]["items"]}
    subitems, sub_problems = subitem_records(src)
    matrix = []
    for row in MATRIX:
        item = items.get(row["cf_id"], {})
        components = []
        for comp in row["components"]:
            entry = {"name": comp["name"], "state": comp["state"],
                     "basis": {"source": row["source"], "quote": row["quote"]},
                     "destination_recorded": row["destination"], "decision_refs": row["decision_refs"]}
            if row["cf_id"] == "CF-QUESTIONS":
                entry["subitems"] = subitems
            components.append(entry)
        label = {"title": item.get("title"), "resolution_status": item.get("resolution_status")}
        matrix.append({"cf_id": row["cf_id"], "original_label": label, "components": components})
    coverage = coverage_record(src, matrix)
    for record in matrix:
        for comp in record["components"]:
            if comp["state"] == RECORDED_RESULT and record["cf_id"] == COVERAGE["cf_id"] \
                    and comp["name"] == COVERAGE["component"]:
                comp["coverage"] = coverage
        record["row_class"] = derive_row_class(record["components"])
    problems = list(sub_problems)
    ids = [m["cf_id"] for m in matrix]
    if sorted(ids) != sorted(items) or len(ids) != len(set(ids)):
        problems.append("closure matrix IDs differ from evidence 07 carry_forward.items")
    for record in matrix:
        if not record["original_label"]["title"]:
            problems.append(f"{record['cf_id']}: no original label in evidence 07")
        for comp in record["components"]:
            if comp["state"] not in (*VOCABULARY, ODR, UNMAPPED, PENDING_GATE, RECORDED_RESULT):
                problems.append(f"{record['cf_id']}: state {comp['state']!r} outside the approved vocabulary")
            if not comp["basis"]["source"] or not comp["basis"]["quote"]:
                problems.append(f"{record['cf_id']}: component without a basis")
    not_applicable, review_items, entry_problems = entry_lists(ENTRY_ROWS, set(items))
    problems += entry_problems + row_class_problems(matrix)
    classes, states = {}, {}
    for record in matrix:
        classes[record["row_class"]] = classes.get(record["row_class"], 0) + 1
        for comp in record["components"]:
            states[comp["state"]] = states.get(comp["state"], 0) + 1
    counts = {"provenance": ev.DERIVED, "source": "closure matrix records",
              "ids": len(matrix), "components": sum(len(m["components"]) for m in matrix),
              "subitems": len(subitems), "not_applicable": len(not_applicable),
              "row_class": dict(sorted(classes.items())), "component_state": dict(sorted(states.items()))}
    return {"items": matrix, "counts": counts, "not_applicable": not_applicable,
            "entry_and_review_items": review_items, "problems": problems}


# ---------------------------------------------------------------- hash chain


def hash_chain(src: dict) -> dict:
    docs = src["docs"]
    phase1 = {v.get("file") or v.get("path"): v["sha256"]
              for v in docs["07"]["provenance"]["evidence_pins"].values()}
    edges = []

    def add(group, consumer, artifact, recorded, producer, produced, basis, accepted=None):
        state = edge_state(recorded, produced)
        edges.append({"group": group, "consumer": consumer, "artifact": artifact, "state": state,
                      "consumer_value": recorded, "producer": producer, "producer_value": produced, "basis": basis,
                      **({"acceptance": accepted} if accepted else {})})

    def document_pin(consumer, rel, recorded):
        if rel in src["committed"]:
            add("document pin", consumer, rel, recorded, "committed file at HEAD", src["committed"][rel],
                "pin compared with the SHA-256 of the file committed at HEAD")
        elif rel in phase1:
            add("document pin", consumer, rel, recorded, f"{EV['07'].as_posix()} · provenance.evidence_pins",
                phase1[rel], "pin compared with the PHASE 1 handoff pin")
        else:
            add("document pin", consumer, rel, recorded, "none in the inputs", None, "producer record not read")

    for pin in docs["08"]["provenance"]["phase1_pins"]:
        document_pin(EV["08"].as_posix(), pin["file"], pin["sha256"])
    for key in PIN_CONSUMERS:
        for pin in docs[key]["provenance"]["pins"]:
            document_pin(EV[key].as_posix(), pin["file"], pin["sha256"])
    for record in docs["14"]["inputs"]:
        document_pin(EV["14"].as_posix() + " · inputs", record["evidence"]["path"], record["evidence"]["sha256"])
    for record in docs["12"]["blocks"]:
        document_pin(EV["12"].as_posix(), record["path"], record["sha256"])
    for record in docs["15"]["parts"]:
        document_pin(EV["15"].as_posix(), record["path"], record["sha256"])
    eligibility = docs["15t"]["inputs"]["eligibility"]
    document_pin(EV["15t"].as_posix(), eligibility["path"], eligibility["sha256"])
    log = docs["09"][splits.LOG_KEY]
    document_pin(EV["09"].as_posix(), log["path"], log["sha256"])
    document_pin(EV["15"].as_posix(), docs["15"]["frozen_contract"]["path"], docs["15"]["frozen_contract"]["sha256"])
    for label, header in ((EV["FC"].as_posix() + " · header", docs["FC"]["header"]),
                          (EV["14"].as_posix() + " · contract header", docs["14"]["contract"]["document"]["header"])):
        for block in header["blocks"]:
            document_pin(label, block["evidence"]["path"], block["evidence"]["sha256"])

    raw08 = {r["file"]: r["sha256"] for r in docs["08"]["provenance"]["raw_files"]}
    for key in RAW_CONSUMERS:
        for record in docs[key]["provenance"]["raw_files"]:
            add("raw file", EV[key].as_posix(), record["file"], record["sha256"],
                f"{EV['08'].as_posix()} · provenance.raw_files", raw08.get(record["file"]), "recorded values compared")
    raw_csv = docs["09"]["source"]["raw_csv"]
    add("raw file", EV["09"].as_posix() + " · source.raw_csv", raw_csv["file"], raw_csv["sha256"],
        f"{EV['08'].as_posix()} · tables.application_train.csv.csv.sha256",
        docs["08"]["tables"]["application_train.csv"]["csv"]["sha256"], "recorded values compared")
    for rel, value in raw08.items():
        add("raw file", EV["08"].as_posix() + " · provenance.raw_files", rel, value, CHECKSUMS_REL.as_posix(),
            src["checksums"].get(Path(rel).name),
            "recorded values compared; the raw files themselves were not rehashed")

    tables = docs["08"]["tables"]
    for key, path, table in STAGED_INPUTS:
        add("staged parquet", EV[key].as_posix() + " · " + ".".join(path), tables[table]["parquet"]["path"],
            dig(docs[key], (*path, "sha256")), f"{EV['08'].as_posix()} · tables.{table}.parquet.sha256",
            tables[table]["parquet"]["sha256"], "recorded values compared")
    add("staged parquet", splits.SPLITS_REL.as_posix() + " · source.sha256", src["splits"]["source"]["path"],
        src["splits"]["source"]["sha256"], f"{EV['08'].as_posix()} · tables.application_train.csv.parquet.sha256",
        tables["application_train.csv"]["parquet"]["sha256"], "recorded values compared")

    seal = docs["09"]["membership"]["hashes"]
    for key in MEMBERSHIP_CONSUMERS:
        value = docs[key]["membership"]["hashes"]["value"]
        for name in sorted(k for k in seal if k != "provenance"):
            add("membership", EV[key].as_posix() + " · membership.hashes", name, value.get(name),
                f"{EV['09'].as_posix()} · membership.hashes", seal[name], "recorded values compared")
    holdout_key = splits.HOLDOUT_KEY
    add("membership", EV["09"].as_posix() + f" · artifacts.{holdout_key}.content_sha256", holdout_key,
        docs["09"]["artifacts"][holdout_key]["content_sha256"], f"{EV['09'].as_posix()} · membership.hashes",
        seal[holdout_key], "recorded values compared; the sealed file was not read")

    producers = {block: dig(docs[key], path) for block, (key, path) in BLOCKS.items()}
    consumers = {EV["14"].as_posix() + " · inputs": {r["block"]: r for r in docs["14"]["inputs"]},
                 EV["FC"].as_posix() + " · header": {b["block"]: b for b in docs["FC"]["header"]["blocks"]},
                 EV["14"].as_posix() + " · contract header":
                     {b["block"]: b for b in docs["14"]["contract"]["document"]["header"]["blocks"]}}
    for consumer, records in consumers.items():
        for block, produced in producers.items():
            mine = records.get(block, {})
            for side, fields, group in (("development", ("sha256", "content_sha256"), "Development block"),
                                        ("holdout", ("file_sha256", "content_sha256"), "sealed block")):
                for field in fields:
                    add(group, f"{consumer} [{block}]", f"{produced[side]['path']} {field}",
                        mine.get(side, {}).get(field), f"{EV[BLOCKS[block][0]].as_posix()} · {side}.{field}",
                        produced[side][field], "recorded values compared" + (
                            "; sealed files are never read" if side == "holdout" else ""))

    table_sha = docs["14"]["development"]["sha256"]
    for key in ("15q", "15t"):
        add("feature table", EV[key].as_posix() + " · inputs.feature_table", FEATURE_TABLE_REL.as_posix(),
            docs[key]["inputs"]["feature_table"]["sha256"], f"{EV['14'].as_posix()} · development.sha256", table_sha,
            "recorded values compared")
    draft_sha = docs["14"]["contract"]["sha256"]
    drafts = ((EV["15q"].as_posix() + " · inputs.draft_contract", docs["15q"]["inputs"]["draft_contract"]),
              (EV["15t"].as_posix() + " · inputs.draft_contract", docs["15t"]["inputs"]["draft_contract"]),
              (EV["15"].as_posix() + " · draft_contract", docs["15"]["draft_contract"]),
              (EV["FC"].as_posix() + " · header.draft", docs["FC"]["header"]["draft"]))
    for consumer, value in drafts:
        add("draft contract", consumer, DRAFT_CONTRACT_REL.as_posix(), value["sha256"],
            f"{EV['14'].as_posix()} · contract.sha256", draft_sha, "recorded values compared")
    splits_sha = docs["09"]["artifacts"]["splits"]["sha256"]
    for consumer, value in ((EV["15t"].as_posix() + " · inputs.splits", docs["15t"]["inputs"]["splits"]["sha256"]),
                            (EV["15t"].as_posix() + " · oof.splits_sha256", docs["15t"]["oof"]["splits_sha256"])):
        add("splits", consumer, splits.SPLITS_REL.as_posix(), value, f"{EV['09'].as_posix()} · artifacts.splits.sha256",
            splits_sha, "recorded values compared")

    for (consumer, producer), decision in ACCEPTED_NOT_RECORDED.items():
        pins = {p["file"]: p["sha256"] for p in docs[_key_of(consumer)].get("provenance", {}).get("pins", [])}
        add("document pin without a record", consumer, producer, pins.get(producer), "committed file at HEAD",
            src["committed"].get(producer), "the consumer records no hash of this evidence file", decision)

    counts = {"provenance": ev.DERIVED, "source": "hash-chain edges", "total": len(edges)}
    for state in (EQUAL, DIFFERENT, NOT_RECORDED):
        counts[state] = sum(1 for e in edges if e["state"] == state)
    return {"edges": edges, "counts": counts, "problems": chain_problems(edges)}


def edge_state(recorded, produced) -> str:
    if recorded is None or produced is None:
        return NOT_RECORDED
    return EQUAL if recorded == produced else DIFFERENT


def chain_problems(edges: list) -> list:
    problems = [f"{e['consumer']} -> {e['artifact']}: {DIFFERENT}" for e in edges if e["state"] == DIFFERENT]
    for e in edges:
        if e["state"] == NOT_RECORDED and not accepted_gap(e):
            reason = (f"outside the scope of {e['acceptance']}: the producer has no hash" if "acceptance" in e
                      else "without an individual acceptance")
            problems.append(f"{e['consumer']} -> {e['artifact']}: NOT RECORDED {reason}")
    return problems


def accepted_gap(edge: dict) -> bool:
    # An Owner acceptance covers only its own gap: the consumer records no hash while the producer file has one.
    produced = edge.get("producer_value")
    return ("acceptance" in edge and edge.get("consumer_value") is None and isinstance(produced, str)
            and re.fullmatch(r"[0-9a-f]{64}", produced) is not None)


def _key_of(rel: str) -> str:
    return next(key for key, path in EV.items() if path.as_posix() == rel)


# ---------------------------------------------------------------- C8 record


def determinism_records(src: dict) -> tuple:
    machine = dig(src["docs"]["15t"], MACHINE_RECORD_KEY)
    rows, problems = [], []
    for record in DETERMINISM_RECORDS:
        line = record["line"]
        found = src["journal"][line - 1] if 0 < line <= len(src["journal"]) else None
        entries = [{"type": "journal text record", "provenance": ev.REUSED, "source": JOURNAL_REL.as_posix(),
                    "line": line, "text": record["text"], "present": found == record["text"]}]
        if record["step"] in MACHINE_RECORD_STEPS:
            name = MACHINE_RECORD_STEPS[record["step"]]
            entries.append({"type": "machine-readable record", "provenance": ev.REUSED,
                            "source": f"{EV['15t'].as_posix()} · {'.'.join(MACHINE_RECORD_KEY)}",
                            "text": machine, "present": isinstance(machine, str) and machine.startswith("PASS")
                            and name in machine})
        if not any(e["present"] for e in entries):
            problems.append(f"{record['step']}: no repository record of its determinism result")
        rows.append({"step": record["step"], "gate": record["gate"], "records": entries})
    return rows, problems


def c8_record(src: dict, chain: dict) -> dict:
    rows, problems = determinism_records(src)
    return {
        "interpretation": ("the four parts of contract E.3 chosen on 2026-10-12 (D-2); the two builds cover "
                           "evidence 16 and its report only, compared byte for byte with each other and with the "
                           "canonical outputs written by build (D-61)"),
        "part_1_per_step_records": {"rows": rows, "external_logs": list(EXTERNAL_LOGS),
                                    "note": "an [EXTERNAL LOG] record is shown but is never sufficient alone",
                                    "problems": problems},
        "part_2_hash_chain": {"counts": chain["counts"],
                              "accepted_not_recorded": [{"consumer": c, "producer": p, "decision": d}
                                                        for (c, p), d in ACCEPTED_NOT_RECORDED.items()],
                              "problems": chain["problems"]},
        "part_3_handoff_package_determinism": {"status": PENDING, "note": OUTSIDE_EVIDENCE},
        "part_4_limitation": {"statement": LIMITATION_PART_4, "limit": LIMITATION_E6},
        "result_wording_when_satisfied": C8_RESULT_WORDING,
    }


# ---------------------------------------------------------------- gates


def gate(status: str, problems: list, keys: list, note: str = "") -> dict:
    return {"status": status, "problems": problems, "evidence_keys": keys, **({"note": note} if note else {})}


def from_problems(problems: list, keys: list, note: str = "") -> dict:
    return gate(FAIL if problems else PASS, problems, keys, note)


def gate_c1(docs: dict) -> dict:
    blocks = [dig(docs[key], path)["columns"] for key, path in BLOCKS.values()]
    flat = [c for cols in blocks for c in cols]
    table = docs["14"]["development"]["columns"]
    entries = sorted(docs["FC"]["entries"], key=lambda e: e["order"])
    problems = []
    if [e["name"] for e in entries] != table:
        problems.append("frozen contract entries differ from the feature-table columns")
    if docs["14"]["contract"]["entries"] != len(table):
        problems.append("evidence 14 contract entry count differs from the feature-table columns")
    if list(dict.fromkeys(flat)) != table:
        problems.append("feature-table columns differ from the ordered union of the block columns")
    repeats = {c: flat.count(c) - 1 for c in set(flat) if flat.count(c) > 1}
    if set(repeats) - {ID} or repeats.get(ID, len(blocks) - 1) != len(blocks) - 1:
        problems.append(f"block columns repeated without an explanation: {sorted(repeats)}")
    failed = [f"{part}.{k}" for part in ("contract", "development") for k, v in docs["14"]["checks"][part].items()
              if v != PASS]
    problems += [f"evidence 14 check {k} is not PASS" for k in failed]
    explanation = {ID: {"repeats": repeats.get(ID, 0), "provenance": ev.DERIVED,
                        "reason": "join key present in every block, kept once in the feature table"}}
    out = from_problems(problems, [f"{EV['14'].as_posix()} · contract, development, checks",
                                   f"{EV['FC'].as_posix()} · entries", "block columns of evidence 10 to 13"])
    out["column_counts"] = {"provenance": ev.DERIVED, "source": "evidence 10 to 14 and the frozen contract",
                            "contract": len(entries), "table": len(table), "sum_of_blocks": len(flat)}
    out["explained_differences"] = explanation
    return out


def gate_c2(docs: dict) -> dict:
    m = docs["09"]["membership"]
    problems = []
    rows = m["development"]["rows"] + m["holdout"]["rows"]
    staged = docs["08"]["tables"]["application_train.csv"]["parquet"]["rows"]
    if not rows == staged == APPLICATION_ROWS_REQUIREMENT:
        problems.append("Development + Holdout differs from the staged application rows or from the requirement")
    for k in ("duplicates_development", "duplicates_holdout", "extra", "missing", "overlap"):
        if m["checks"][k] != 0:
            problems.append(f"evidence 09 membership check {k} is not 0")
    if m["checks"]["union_equals_source"] is not True:
        problems.append("evidence 09 membership union differs from the source")
    for block, (key, path) in BLOCKS.items():
        checks = dig(docs[key], path)["checks"]
        problems += [f"{block} block check {k} is not PASS" for k in ("conservation", "membership_equal")
                     if checks.get(k) != PASS]
    if docs["14"]["checks"]["development"].get("keys_equal_membership") != PASS \
            or docs["14"]["checks"]["development"].get("development_rows") != PASS:
        problems.append("evidence 14 key or row check is not PASS")
    problems += [f"evidence 14 boundary check {k} is not PASS" for k, v in docs["14"]["boundary_checks"].items()
                 if v != PASS]
    return from_problems(problems, [f"{EV['09'].as_posix()} · membership",
                                    f"{EV['08'].as_posix()} · tables.application_train.csv.parquet.rows",
                                    "block checks of evidence 10 to 13", f"{EV['14'].as_posix()} · checks"],
                         "recorded values only; no row count is published here and no sealed file is read")


def gate_c3(docs: dict) -> dict:
    fc = docs["FC"]
    problems = []
    if tuple(fc["fields"]) != CONTRACT_FIELDS:
        problems.append("frozen contract fields differ from the fourteen lineage fields")
    bad = [e.get("name") for e in fc["entries"] if set(e) != set(CONTRACT_FIELDS)]
    if bad:
        problems.append(f"entries without exactly the fourteen fields: {bad[:5]}")
    if EDITABLE_KEY in json.dumps(fc):
        problems.append(f"{EDITABLE_KEY} present in the frozen contract")
    return from_problems(problems, [f"{EV['FC'].as_posix()} · fields, entries"])


def gate_c4(docs: dict) -> dict:
    leakage = docs["15q"]["leakage"]
    problems = []
    if tuple(leakage["statuses"]) != LEAKAGE_STATUSES:
        problems.append("the four leakage statuses are not kept as recorded")
    if leakage["audit_problems"] or leakage["status_problems"]:
        problems.append("evidence 15 records audit or status problems")
    missing = sorted(set(leakage["signal_not_excluded_features"]) - set(leakage["audit_record_features"]))
    if missing:
        problems.append(f"features with a SIGNAL_NOT_EXCLUDED source column but no audit record: {missing}")
    outside = sorted({a["status"] for a in leakage["assessments"]} - set(LEAKAGE_STATUSES))
    if outside:
        problems.append(f"assessment statuses outside the four: {outside}")
    return from_problems(problems, [f"{EV['15q'].as_posix()} · leakage"])


def gate_c5(chain: dict, src: dict) -> dict:
    sealed = [e for e in chain["edges"] if e["group"] in ("sealed block", "membership")]
    problems = [f"{e['consumer']} -> {e['artifact']}: {e['state']}" for e in sealed if e["state"] != EQUAL]
    docs = src["docs"]
    development = {dig(docs[k], p)["development"]["path"] for k, p in BLOCKS.values()}
    development.add(docs["14"]["development"]["path"])
    holdout = {dig(docs[k], p)["holdout"]["path"] for k, p in BLOCKS.values()}
    holdout.add(docs["14"]["holdout"]["path"])
    holdout.add(docs["09"]["artifacts"][splits.HOLDOUT_KEY]["path"])
    if development & holdout or {Path(p).parent for p in development} & {Path(p).parent for p in holdout}:
        problems.append("Development and sealed paths are not disjoint in the records")
    if src["files"][splits.SPLITS_REL.as_posix()] != docs["09"]["artifacts"]["splits"]["sha256"]:
        problems.append("splits file differs from evidence 09")
    if any(e["state"] == DIFFERENT for e in sealed) or (problems and all(e["state"] != NOT_RECORDED for e in sealed)):
        status = FAIL
    else:
        status = BLOCKED if problems else PASS
    return gate(status, problems, ["sealed-block and membership edges of the hash chain",
                                   f"{EV['09'].as_posix()} · artifacts", f"{splits.SPLITS_REL.as_posix()}"],
                "recorded hashes only; no sealed file is read or hashed")


def gate_c6(src: dict) -> dict:
    docs = src["docs"]
    problems = []
    if src["unlock"]["unlock_count"] != 0 or src["unlock"]["events"] != []:
        problems.append("unlock log is not at unlock_count 0 with no event")
    for key in SCAN_RECORDS:
        scan, scope = docs[key].get("access_scan"), docs[key].get("scope_scan")
        if not isinstance(scan, dict) or scan.get("violations") != [] or scope != []:
            problems.append(f"{EV[key].as_posix()}: recorded scan holds a finding or is missing")
    if docs["15t"].get("access_scan") != [] or docs["15t"].get("baseline_scan") != []:
        problems.append(f"{EV['15t'].as_posix()}: recorded scan holds a finding or is missing")
    return from_problems(problems, [f"{src['unlock_rel']} · unlock_count, events",
                                    "access_scan and scope_scan of evidence 09 to 15"],
                         "recorded at each historical run; no scan was rerun")


def unsourced_numbers(obj, parent_has_provenance=False, path="") -> list:
    found = []
    if isinstance(obj, dict):
        here = parent_has_provenance or "provenance" in obj
        for k, v in obj.items():
            found += unsourced_numbers(v, here, f"{path}.{k}")
    elif isinstance(obj, list):
        for i, v in enumerate(obj):
            found += unsourced_numbers(v, parent_has_provenance, f"{path}[{i}]")
    elif isinstance(obj, (int, float)) and not isinstance(obj, bool) and not parent_has_provenance:
        found.append(path)
    return found


def gate_c7(record: dict, report_ok: bool | None) -> dict:
    problems = [f"number without a source at {p}" for p in unsourced_numbers(record)[:10]]
    if report_ok is False:
        problems.append(f"{REPORT_REL.as_posix()} does not re-render byte-identically from evidence 16")
    return from_problems(problems, ["every number of evidence 16", REPORT_REL.as_posix()],
                         "the report is rendered from evidence 16 only" if report_ok is None else "")


def gate_c8(c8: dict, determinism_result: dict | None) -> dict:
    # Evidence that contradicts C8 is a FAIL: a DIFFERENT edge, or outputs of the two builds that differ byte for byte.
    # Evidence that is missing is BLOCKED: a STEP without a record, a NOT RECORDED edge outside an Owner acceptance,
    # or a build that failed or left an output missing. A FAIL takes precedence; with nothing open, C8 stays PENDING
    # until the two builds have been run.
    chain = c8["part_2_hash_chain"]["problems"]
    problems = c8["part_1_per_step_records"]["problems"] + chain
    contradictions = [p for p in chain if p.endswith(f": {DIFFERENT}")]
    if determinism_result is not None:
        problems = problems + determinism_result["problems"]
        contradictions = contradictions + determinism_result.get("differences", [])
    if contradictions:
        status = FAIL
    elif problems:
        status = BLOCKED
    else:
        status = PENDING if determinism_result is None else PASS
    if determinism_result is None:
        note = "part 3 " + OUTSIDE_EVIDENCE
    else:
        note = C8_RESULT_WORDING if status == PASS else "part 3 run on the final tree"
    return gate(status, problems, ["C8 record of evidence 16"], note)


def copy_result_findings(test_result) -> tuple:
    # Problems and blocked findings of part 1. A result that lacks one of its three lists, or that does not hold exactly
    # one run of each expected suite in order, is blocked: a missing field is never read as clean.
    record = test_result if isinstance(test_result, dict) else {}
    keys = ("problems", "blocked", "runs")
    problems, blocked, runs = (record.get(key) for key in keys)
    found = list(problems) if isinstance(problems, list) else []
    unproven = [f"copy run: {b}" for b in blocked] if isinstance(blocked, list) else []
    lacking = [key for key in keys if not isinstance(record.get(key), list)]
    if lacking:
        unproven.append(f"copy result: no list of {', '.join(lacking)}")
    expected = [name for name, _ in TEST_SUITES]
    names = [run.get("name") if isinstance(run, dict) else None for run in runs] if isinstance(runs, list) else None
    if names is not None and names != expected:
        unproven.append(f"copy result: runs {names} instead of {expected}")
    return found, unproven


def gate_c9(test_result: dict | None, repository_result: tuple | None = None, tree_problems=()) -> dict:
    keys = ["full test suite and hygiene test on the final tree, in the copy, judged from their JUnit reports",
            "tests left out of the copy, run in the repository by validate --final and judged from its JUnit report"]
    if test_result is None:
        return gate(PENDING, [f"run on its own in the repository: {node} ({REPOSITORY_REASON})"
                              for node in REPOSITORY_TESTS], keys, OUTSIDE_EVIDENCE)
    status, found = repository_result or (PENDING, ["the repository run was not made"])
    copy_problems, copy_blocked = copy_result_findings(test_result)
    problems = (copy_problems + copy_blocked + [f"repository run: {p}" for p in found]
                + [f"tree: {p}" for p in tree_problems])
    if copy_problems or status == FAIL:
        final = FAIL
    else:
        final = PASS if status == PASS and not copy_blocked and not tree_problems else BLOCKED
    return gate(final, problems, keys, "both parts are needed on one unchanged tree; exit code, count and duration "
                                       "are recorded in the journal")


def gate_c10(matrix: dict, c5: dict, c6: dict) -> dict:
    problems, blockers = list(matrix["problems"]), []
    counts = matrix["counts"]
    if counts["ids"] != 64 or counts["components"] != 72:
        problems.append(f"{counts['ids']} IDs and {counts['components']} components instead of 64 and 72")
    for record in matrix["items"]:
        if record["row_class"] != CLASSIFIED:
            blockers.append(f"{record['cf_id']} is {record['row_class']}")
    if c5["status"] != PASS or c6["status"] != PASS:
        blockers.append("C5 and C6 results needed by CF-H-7.r2 are not both PASS")
    status = FAIL if problems else (BLOCKED if blockers else PASS)
    return gate(status, problems + blockers, ["closure matrix of evidence 16"],
                "a classification, not a resolution: SEMANTICALLY UNRESOLVED items stay open")


def gate_c11(record: dict) -> dict:
    problems = [] if record["handoff_contract"]["text"] == HANDOFF_CONTRACT else ["handoff contract text differs"]
    return from_problems(problems, ["handoff_contract of evidence 16"], "AG-3 signed on 2026-10-15 (D-59)")


def evaluate(record: dict, src: dict, chain: dict, determinism_result=None, test_result=None, report_ok=None,
             repository_result=None, tree_problems=()) -> dict:
    docs = src["docs"]
    c5, c6 = gate_c5(chain, src), gate_c6(src)
    return {"C1": gate_c1(docs), "C2": gate_c2(docs), "C3": gate_c3(docs), "C4": gate_c4(docs), "C5": c5, "C6": c6,
            "C7": gate_c7(record, report_ok), "C8": gate_c8(record["c8"], determinism_result),
            "C9": gate_c9(test_result, repository_result, tree_problems),
            "C10": gate_c10(record["closure_matrix"], c5, c6), "C11": gate_c11(record)}


def exit_code(statuses: list) -> int:
    if FAIL in statuses:
        return 1
    return 0 if statuses and all(s == PASS for s in statuses) else 2


# ---------------------------------------------------------------- record and report


def build_record(root: Path) -> tuple:
    src = load_sources(root)
    chain = hash_chain(src)
    matrix = closure_matrix(src)
    baseline = dig(src["docs"]["15t"], ("threshold", "baseline_observation", "mean_5fold_development_roc_auc"))
    dec, dec_new, open_items = src["governance"]
    record = {
        "step": STEP,
        "title": TITLE,
        "inputs": {
            "pins": [{"path": rel, "sha256": sha} for rel, sha in sorted(src["files"].items())],
            "unlock_fields": {**src["unlock"], "provenance": ev.REUSED},
            "governance": {"provenance": ev.NEW, "source": [r.as_posix() for r in GOVERNANCE_RELS],
                           "dec": dec, "dec_from_049": dec_new, "open_items": open_items},
            "journal": {"path": JOURNAL_REL.as_posix(),
                        "use": "quoted records with line numbers; the file is not pinned as a whole"},
        },
        "environment": {"python": ".".join(str(v) for v in sys.version_info[:3])},
        "closure_matrix": matrix,
        "hash_chain": {"edges": chain["edges"], "counts": chain["counts"], "problems": chain["problems"]},
        "c8": c8_record(src, chain),
        "handoff_contract": {"text": HANDOFF_CONTRACT, "ag3": "signed on 2026-10-15 (D-59) for the content only",
                             "baseline_roc_auc": {"value": baseline, "provenance": ev.REUSED,
                                                  "source": f"{EV['15t'].as_posix()} · threshold.baseline_observation."
                                                            "mean_5fold_development_roc_auc",
                                                  "sha256": src["files"][EV["15t"].as_posix()]}},
        "limitations": [LIMITATION_PART_4, LIMITATION_E6,
                        "matching raw checksums do not show that the current raw files were rehashed",
                        "scan and unlock results are the state recorded at each historical run"],
    }
    gates = evaluate(record, src, chain)
    record["gates"] = {g: {"title": GATE_TITLES[g], **gates[g]} for g in GATES}
    return record, src, chain


def cell(text) -> str:
    return str(text).replace("|", "\\|").replace("\n", " ")


def render(record: dict) -> str:
    out = [f"# {record['step']} — {record['title']}", "",
           f"Rendered from `{EVIDENCE_REL.as_posix()}` only. Every value below is read from that file.", "",
           "## Gates", "", "| Gate | Requirement | Status | Problems |", "|---|---|---|---|"]
    for g in GATES:
        entry = record["gates"][g]
        out.append(f"| {g} | {cell(entry['title'])} | {entry['status']} | "
                   f"{cell('; '.join(entry['problems']) or '—')} |")
    c8 = record["c8"]
    out += ["", "## C8 record", "", f"Interpretation: {c8['interpretation']}.", "",
            f"Limitation: {c8['part_4_limitation']['statement']}.", "", f"Limit: {c8['part_4_limitation']['limit']}.",
            "", f"Part 3: {c8['part_3_handoff_package_determinism']['status']}, "
                f"{c8['part_3_handoff_package_determinism']['note']}.", "",
            "| STEP | Gate | Record | Present |", "|---|---|---|---|"]
    for row in c8["part_1_per_step_records"]["rows"]:
        for entry in row["records"]:
            where = entry["source"] + (f" line {entry['line']}" if "line" in entry else "")
            out.append(f"| {row['step']} | {row['gate']} | {cell(entry['type'] + ': ' + where)} | {entry['present']} |")
    counts = record["hash_chain"]["counts"]
    out += ["", "## Hash chain", "",
            f"{counts['total']} edges: {counts[EQUAL]} EQUAL, {counts[DIFFERENT]} DIFFERENT, "
            f"{counts[NOT_RECORDED]} NOT RECORDED.", "", "| Consumer | Artifact | State | Acceptance |",
            "|---|---|---|---|"]
    for e in record["hash_chain"]["edges"]:
        if e["state"] != EQUAL:
            out.append(f"| {cell(e['consumer'])} | {cell(e['artifact'])} | {e['state']} | "
                       f"{cell(e.get('acceptance', '—'))} |")
    m = record["closure_matrix"]
    mc = m["counts"]
    out += ["", "## Closure matrix", "",
            f"{mc['ids']} IDs, {mc['components']} components, {mc['subitems']} CF-QUESTIONS subitems, "
            f"{mc['not_applicable']} `not applicable` rows outside the 64.", "",
            "| ID | Class | Components |", "|---|---|---|"]
    for item in m["items"]:
        comps = "; ".join(f"{c['name']}: {c['state']}" for c in item["components"])
        out.append(f"| {item['cf_id']} | {item['row_class']} | {cell(comps)} |")
    out += ["", "| `not applicable` row | Reason |", "|---|---|"]
    out += [f"| {cell(r['item'])} | {cell(r['reason'])} |" for r in m["not_applicable"]]
    out += ["", "## PHASE 3 handoff contract", "", record["handoff_contract"]["text"], "",
            f"Baseline ROC-AUC (REUSED): {record['handoff_contract']['baseline_roc_auc']['value']} from "
            f"{record['handoff_contract']['baseline_roc_auc']['source']}.", "", "## Limitations", ""]
    out += [f"- {text}" for text in record["limitations"]]
    return "\n".join(out) + "\n"


def new_owned_temp() -> tuple:
    base = Path(tempfile.mkdtemp(prefix=TEMP_PREFIX))
    token = secrets.token_hex(16)
    (base / TOKEN_NAME).write_text(token, encoding="utf-8")
    return base, token


def owned_temp(folder: Path, token: str | None) -> bool:
    resolved = folder.resolve()
    temp = Path(tempfile.gettempdir()).resolve()
    base = next((p for p in (resolved, *resolved.parents) if p.parent == temp and p.name.startswith(TEMP_PREFIX)),
                None)
    if base is None or not token or not plain_file(base, TOKEN_NAME):
        return False
    return (base / TOKEN_NAME).read_text(encoding="utf-8") == token


def checked_targets(out_root: Path, token: str | None = None) -> list:
    targets = [(out_root / rel).resolve() for rel in OUTPUTS]
    protected = (PROJECT_ROOT / PROTECTED_WRITE_ROOT).resolve()
    if any(t == protected or protected in t.parents for t in targets):
        raise WriteError(f"{out_root}: writing under {PROTECTED_WRITE_ROOT}/ is not allowed")
    if targets != [(PROJECT_ROOT / rel).resolve() for rel in OUTPUTS] and not owned_temp(out_root, token):
        raise WriteError(f"{out_root}: neither the canonical location nor a temporary folder of this run")
    return targets


def write_outputs(out_root: Path, record: dict, token: str | None = None) -> None:
    evidence_path, report_path = checked_targets(out_root, token)
    ev.write_json(evidence_path, record)
    ev.write_text(report_path, render(record))


# ---------------------------------------------------------------- modes


def script_error(exc: Exception) -> str:
    frames = [f for f in traceback.extract_tb(exc.__traceback__) if f.filename == __file__]
    where = f" in {frames[-1].name}, line {frames[-1].lineno}" if frames else ""
    return (f"{type(exc).__name__}: {exc}{where}; not classified as an input problem: a key missing from an input "
            "or a defect of the script")


def build(root: Path, out_root: Path, token: str | None = None) -> int:
    try:
        record, _, _ = build_record(root)
        write_outputs(out_root, record, token)
    except InputError as exc:
        print(f"{FAIL:<8}inputs: {exc}")
        return 1
    except WriteError as exc:
        print(f"{FAIL:<8}write target: {exc}")
        return 1
    except Exception as exc:
        print(f"{'ERROR':<8}script: {script_error(exc)}")
        return 1
    print(f"wrote {EVIDENCE_REL.as_posix()} and {REPORT_REL.as_posix()} under {out_root}")
    return 0


def build_into_temp(out: Path, token: str) -> int:
    if not owned_temp(out, token):
        print(f"{FAIL:<8}write target: {out} is not a temporary folder of this run")
        return 1
    return build(PROJECT_ROOT, out, token)


def determinism() -> dict:
    # A build that fails or leaves an output missing gives no comparison: the outputs of a failed build are never
    # compared, and only outputs of two successful builds that all exist can differ.
    problems, differences = [], []
    base, token = new_owned_temp()
    try:
        builds = []
        for seed in ("0", "1"):
            out = base / f"build-{seed}"
            env = {**os.environ, "PYTHONHASHSEED": seed, "PYTHONDONTWRITEBYTECODE": "1"}
            done = subprocess.run([sys.executable, "-c", CHILD_BUILD, __file__, str(out), token], cwd=PROJECT_ROOT,
                                  env=env, capture_output=True, text=True, check=False)
            if done.returncode != 0:
                problems.append(f"build with PYTHONHASHSEED {seed} exited {done.returncode}")
            builds.append(out)
        builds_succeeded = not problems
        for rel in OUTPUTS if builds_succeeded else ():
            paths = [b / rel for b in builds] + [PROJECT_ROOT / rel]
            if not all(p.exists() for p in paths):
                problems.append(f"{rel.as_posix()} is missing from a build or from the canonical outputs")
            elif len({p.read_bytes() for p in paths}) != 1:
                difference = f"{rel.as_posix()} differs between the two builds and the canonical output"
                problems.append(difference)
                differences.append(difference)
    finally:
        shutil.rmtree(base, ignore_errors=True)
    return {"problems": problems, "differences": differences}


def git_env() -> dict:
    # Git variables of the caller, such as GIT_DIR, are dropped so that Git acts only on the folder it is given.
    return {key: value for key, value in os.environ.items() if not key.startswith("GIT_")}


def child_env() -> dict:
    # Variables of the caller that would change how Python or pytest runs are dropped or emptied.
    env = {key: value for key, value in git_env().items() if key not in ("PYTHONPATH", "PYTEST_PLUGINS")}
    return {**env, "PYTHONDONTWRITEBYTECODE": "1", "PYTEST_ADDOPTS": ""}


def pytest_config_found(top: Path) -> list:
    # Exact names in the top folder, in each parent folder of its real path and in its tests folder, the folders pytest
    # searches for the runs made here; the tests folder is checked as given, since pytest does not resolve it either.
    real = top.resolve()
    found = [folder / name for folder in (real, *real.parents, top / TEST_FOLDER) for name in PYTEST_CONFIG_NAMES]
    found += [real / rel for rel in CONFTEST_PATHS]
    return [str(path) for path in found if path.exists() or path.is_symlink()]


def tracked_files(root: Path) -> list:
    # Paths come from the index; the pathspec excludes data/, which is never traversed.
    done = subprocess.run(["git", "-C", str(root), "ls-files", "-z", "--", ".", f":(exclude){PROTECTED_WRITE_ROOT}"],
                          capture_output=True, check=False, env=child_env())
    if done.returncode != 0:
        raise InputError(f"{root}: the tracked files cannot be listed")
    return [rel for rel in done.stdout.decode("utf-8").split("\0") if rel]


def copy_allowlist(root: Path, extra=COPY_EXTRA) -> list:
    rels = set(tracked_files(root)) | {Path(rel).as_posix() for rel in extra}
    return sorted(rel for rel in rels if Path(rel).parts[0] != PROTECTED_WRITE_ROOT)


def file_manifest(root: Path, rels) -> dict:
    return {rel: sha256_file(root / rel) if plain_file(root, rel) else None for rel in rels}


def manifest_sha256(files: dict) -> str:
    return ev.sha256_bytes("".join(f"{sha}  {rel}\n" for rel, sha in sorted(files.items())).encode("utf-8"))


def make_test_copy(root: Path, dest: Path, extra=COPY_EXTRA) -> dict:
    rels = copy_allowlist(root, extra)
    refused = [rel for rel in rels if not plain_file(root, rel)]
    if refused:
        raise InputError(f"{len(refused)} allowlisted files are missing or not regular files reached without a "
                         f"symbolic link: {refused[:5]}")
    dest.mkdir(parents=True)
    expected = file_manifest(root, rels)
    for rel in rels:
        (dest / rel).parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(root / rel, dest / rel, follow_symlinks=False)
    if file_manifest(dest, rels) != expected:
        raise InputError("the test copy differs from the repository")
    return expected


def inside(path: Path, root: Path) -> bool:
    resolved, top = Path(path).resolve(), root.resolve()
    return resolved == top or top in resolved.parents


def copy_env(base: Path, root: Path) -> dict:
    # Git may not look above the copy, which holds no repository; inherited variables that name the repository are
    # dropped, and PATH keeps only its entries outside it.
    names = {str(root), str(root.resolve())}
    env = {}
    for key, value in child_env().items():
        if key == "PATH":
            env[key] = os.pathsep.join(e for e in value.split(os.pathsep) if not any(n in e for n in names))
        elif not any(n in value for n in names):
            env[key] = value
    return {**env, "GIT_CEILING_DIRECTORIES": str(base.resolve())}


def left_out_selected(args) -> list:
    # Arguments are flags written as --name=value and positional paths or node IDs; no positional means every test.
    paths = [a.rstrip("/").removeprefix("./") for a in args if not a.startswith("-")]
    deselected = {a.split("=", 1)[1] for a in args if a.startswith("--deselect=")}

    def covered(node: str) -> bool:
        return not paths or any(p in ("", ".") or node == p or node.startswith((p + "::", p + "/")) for p in paths)

    return [node for node in REPOSITORY_TESTS if covered(node) and node not in deselected]


def summary_line(output: str) -> str:
    # The last line of pytest output when it fully matches the summary form, otherwise an empty string.
    lines = output.strip().splitlines()
    return lines[-1] if lines and SUMMARY_LINE.fullmatch(lines[-1]) else ""


def node_within(node: str, path: str) -> bool:
    # A test file holds the node IDs made of its exact path and a test name; a folder holds those below it.
    prefix = path + "::" if path.endswith(".py") else path.rstrip("/") + "/"
    return node.startswith(prefix) and len(node) > len(prefix)


def judge_copy_run(name: str, args, cases: list | None, exit_status: int, summary: str) -> tuple:
    # Failures, errors and a non-zero exit are problems; anything that leaves the run unproven is blocked.
    summary = summary_line(summary)
    problems = [f"{name} exited {exit_status}: {summary or NO_SUMMARY}"] if exit_status != 0 else []
    if cases is None:
        return problems, [f"{name}: no readable JUnit report"]
    blocked = [] if cases else [f"{name}: no test was executed"]
    failed = [node for node, outcome in cases if outcome in ("failure", "error")]
    if failed:
        problems.append(f"{name}: {len(failed)} failed or errored: {failed[:5]}")
    skipped = [node for node, outcome in cases if outcome == "skipped"]
    if skipped:
        blocked.append(f"{name}: {len(skipped)} skipped: {skipped[:5]}")
    ran_left_out = sorted({node for node, _ in cases} & set(REPOSITORY_TESTS))
    if ran_left_out:
        blocked.append(f"{name}: tests left out of the copy were run: {ran_left_out}")
    paths = [a for a in args if not a.startswith("-")]
    outside = [node for node, _ in cases if paths and not any(node_within(node, p) for p in paths)]
    if outside:
        blocked.append(f"{name}: {len(outside)} reported tests lie outside {paths}: {outside[:5]}")
    left_out = sum(arg.startswith("--deselect=") for arg in args)
    if left_out and not re.search(rf"\b{left_out} deselected\b", summary):
        blocked.append(f"{name}: the {left_out} tests to leave out were not all found and deselected")
    return problems, blocked


def run_tests(root: Path = PROJECT_ROOT, extra=COPY_EXTRA, suites=None) -> dict:
    problems, blocked, runs, copy = [], [], [], None
    if any(inside(Path(p), root) for p in (sys.executable, sys.prefix)):
        return {"problems": ["the Python interpreter lies inside the repository"], "blocked": blocked, "runs": runs,
                "copy": copy}
    base = Path(tempfile.mkdtemp(prefix=TEMP_PREFIX))
    tree = base / "tree"
    env = copy_env(base, root)
    try:
        try:
            files = make_test_copy(root, tree, extra)
        except InputError as exc:
            return {"problems": [f"test copy refused: {exc}"], "blocked": blocked, "runs": runs, "copy": copy}
        copy = {"files": len(files), "manifest_sha256": manifest_sha256(files), "manifest": files}
        configs = pytest_config_found(tree)
        if configs:
            return {"problems": problems, "blocked": [f"a pytest configuration is present: {configs}"], "runs": runs,
                    "copy": copy}
        probe = subprocess.run([sys.executable, "-c", ROOT_PROBE], cwd=tree, env=env, capture_output=True, text=True,
                               check=False)
        try:
            seen_root, seen_path = json.loads(probe.stdout)
        except (ValueError, TypeError):
            seen_root, seen_path = probe.stdout.strip(), []
        if seen_root != str(tree.resolve()):
            return {"problems": [f"the copied code resolves the project root to {seen_root!r}"], "blocked": blocked,
                    "runs": runs, "copy": copy}
        leaks = [p for p in seen_path if p and inside(Path(p), root)]
        if leaks:
            return {"problems": [f"the copied code can import from the repository: {leaks}"], "blocked": blocked,
                    "runs": runs, "copy": copy}
        visible = subprocess.run(["git", "rev-parse", "--absolute-git-dir"], cwd=tree, env=env, capture_output=True,
                                 text=True, check=False)
        if visible.returncode == 0:
            return {"problems": [f"a Git repository is visible from the copy: {visible.stdout.strip()}"],
                    "blocked": blocked, "runs": runs, "copy": copy}
        for index, (name, args) in enumerate(TEST_SUITES if suites is None else suites):
            selected = left_out_selected(args)
            if selected:
                problems.append(f"{name}: not run, it would run tests that are left out: {selected}")
                continue
            # An earlier run may leave a configuration in the copy, so the check is repeated just before each run;
            # no later run starts once one is found, and the copy is still compared below.
            configs = pytest_config_found(tree)
            if configs:
                blocked.append(f"{name}: not run, a pytest configuration is present: {configs}")
                break
            # Each run writes its own JUnit report beside the copied tree, so the copy itself is not changed.
            report = base / f"junit-{index}.xml"
            start = time.monotonic()
            done = subprocess.run([sys.executable, "-m", "pytest", "-q", "-p", "no:cacheprovider",
                                   f"--junitxml={report}", *args], cwd=tree, env=env, capture_output=True, text=True,
                                  check=False)
            seconds = round(time.monotonic() - start, 1)
            tail = summary_line(done.stdout)
            cases = junit_cases(report)
            runs.append({"name": name, "exit": done.returncode, "summary": tail, "seconds": seconds,
                         "tests": len(cases) if cases is not None else None})
            found, unproven = judge_copy_run(name, args, cases, done.returncode, tail)
            problems += found
            blocked += unproven
        if file_manifest(tree, files) != files:
            problems.append("the test runs changed files of the copy")
        if file_manifest(root, files) != files:
            problems.append("the repository changed during the test runs")
    finally:
        shutil.rmtree(base, ignore_errors=True)
    return {"problems": problems, "blocked": blocked, "runs": runs, "copy": copy}


def git_head(root: Path) -> str:
    done = subprocess.run(["git", "-C", str(root), "rev-parse", "HEAD"], capture_output=True, text=True, check=False,
                          env=child_env())
    return done.stdout.strip() if done.returncode == 0 else ""


def tracked_clean(root: Path) -> bool:
    # Untracked files are not looked for, so no folder is scanned.
    done = subprocess.run(["git", "--no-optional-locks", "-C", str(root), "status", "--porcelain",
                           "--untracked-files=no"],
                          capture_output=True, text=True, check=False, env=child_env())
    return done.returncode == 0 and not done.stdout.strip()


def tree_state(root: Path) -> tuple:
    return git_head(root), tracked_clean(root)


def test_file_hashes(root: Path) -> dict:
    return file_manifest(root, [rel.as_posix() for rel in REPOSITORY_TEST_FILES])


def repository_env() -> dict:
    return child_env()


def junit_cases(path: Path) -> list | None:
    # One (node ID, outcome) pair per reported test case; outcome is passed, failure, error or skipped.
    try:
        cases = ElementTree.parse(path).getroot().iter("testcase")
        found = []
        for case in cases:
            node = case.get("classname", "").replace(".", "/") + ".py::" + case.get("name", "")
            found.append((node, next((c.tag for c in case if c.tag in ("failure", "error", "skipped")), "passed")))
    except (OSError, ElementTree.ParseError):
        return None
    return found


def judge_repository_run(cases: list | None, exit_status: int) -> tuple:
    # A failure or an error in the report, a collection error included, is a FAIL before the test set is checked; a
    # missing report, a set other than the three node IDs or a skipped test is BLOCKED; a non-zero exit is then a FAIL.
    failed = [node for node, outcome in cases or [] if outcome in ("failure", "error")]
    if failed:
        return FAIL, [f"failed or errored: {failed}"]
    if cases is None:
        return BLOCKED, ["no readable JUnit report"]
    nodes = sorted(node for node, _ in cases)
    if nodes != sorted(REPOSITORY_TESTS):
        return BLOCKED, [f"the reported tests differ from the three expected: {nodes}"]
    skipped = [node for node, outcome in cases if outcome == "skipped"]
    if skipped:
        return BLOCKED, [f"skipped: {skipped}"]
    if exit_status != 0:
        return FAIL, [f"pytest exited {exit_status}"]
    return PASS, []


def run_repository_tests(root: Path = PROJECT_ROOT) -> dict:
    # Runs exactly the tests left out of the copy, in the repository, and judges each one from this run's JUnit report.
    if any(inside(Path(p), root) for p in (sys.executable, sys.prefix)):
        return {"status": BLOCKED, "problems": ["the Python interpreter lies inside the repository"]}
    top = subprocess.run(["git", "-C", str(root), "rev-parse", "--show-toplevel"], capture_output=True, text=True,
                         check=False, env=child_env())
    if top.returncode != 0 or Path(top.stdout.strip()).resolve() != root.resolve():
        return {"status": BLOCKED, "problems": [f"{root} is not the top folder of a Git repository"]}
    if not tracked_clean(root):
        return {"status": BLOCKED, "problems": ["tracked files differ from HEAD"]}
    configs = pytest_config_found(root)
    if configs:
        return {"status": BLOCKED, "problems": [f"a pytest configuration is present: {configs}"]}
    head, files = git_head(root), test_file_hashes(root)
    base = Path(tempfile.mkdtemp(prefix=TEMP_PREFIX))
    try:
        report = base / "junit.xml"
        start = time.monotonic()
        done = subprocess.run([sys.executable, "-m", "pytest", "-q", "-p", "no:cacheprovider", f"--junitxml={report}",
                               *REPOSITORY_TESTS], cwd=root, env=repository_env(), capture_output=True, text=True,
                              check=False)
        seconds = round(time.monotonic() - start, 1)
        cases = junit_cases(report)
    finally:
        shutil.rmtree(base, ignore_errors=True)
    facts = {"head": head, "exit": done.returncode, "seconds": seconds, "cases": cases,
             "summary": summary_line(done.stdout)}
    if git_head(root) != head or not tracked_clean(root) or test_file_hashes(root) != files:
        changed = "the commit, the tracked files or the test files changed during the run"
        return {"status": BLOCKED, "problems": [changed], **facts}
    status, problems = judge_repository_run(cases, done.returncode)
    return {"status": status, "problems": problems, **facts}


def validate(final: bool) -> int:
    try:
        return run_validation(PROJECT_ROOT, final)
    except InputError as exc:
        print(f"  {FAIL:<8}inputs: {exc}")
        return 1
    except Exception as exc:
        print(f"  {'ERROR':<8}script: {script_error(exc)}")
        return 1


def run_validation(root: Path, final: bool) -> int:
    before = load_sources(root)["files"]
    record, src, chain = build_record(root)
    lines = []
    stored = root / EVIDENCE_REL
    fresh = ev.canonical_json(record)
    if not stored.exists() or stored.read_text(encoding="utf-8") != fresh:
        lines.append((FAIL, "evidence 16", "missing, or differs from a fresh build of the current inputs"))
    report = root / REPORT_REL
    report_ok = report.exists() and report.read_text(encoding="utf-8") == render(record)
    if src["governance"] != EXPECTED_GOVERNANCE:
        lines.append((FAIL, "governance", f"counts {src['governance']} instead of {EXPECTED_GOVERNANCE}"))
    determinism_result = test_result = repository_result = None
    tree_problems = []
    if final:
        determinism_result = determinism()
        start_state = tree_state(root)
        if not start_state[1]:
            tree_problems.append("tracked files differ from HEAD at the start of the two parts")
        test_result = run_tests(root)
        if test_result["copy"]:
            print(f"  {'copy':<8}{test_result['copy']['files']} files, manifest SHA-256 "
                  f"{test_result['copy']['manifest_sha256']}, equal to the repository before the runs")
        for run in test_result["runs"]:
            print(f"  run     {run['name']}: exit {run['exit']}, {run['summary'] or NO_SUMMARY}, {run['seconds']} s, "
                  f"{run['tests']} tests in its JUnit report")
        if tree_state(root) != start_state:
            tree_problems.append("HEAD or the tracked state changed during part 1")
        repository = run_repository_tests(root)
        repository_result = (repository["status"], repository["problems"])
        print(f"  {'repo':<8}part 2 {repository['status']}" + (
            f"; exit {repository['exit']}, {repository['summary'] or NO_SUMMARY}, {repository['seconds']} s, "
            f"HEAD {repository['head'][:12]}" if "exit" in repository else ""))
        for node, outcome in repository.get("cases") or []:
            print(f"  {'':<8}{outcome:<8}{node}")
        if tree_state(root) != start_state:
            tree_problems.append("HEAD or the tracked state changed during part 2")
    gates = evaluate(record, src, chain, determinism_result, test_result, report_ok, repository_result,
                     tree_problems)
    if load_sources(root)["files"] != before:
        lines.append((FAIL, "inputs", "a source file changed during the run"))
    for g in GATES:
        entry = gates[g]
        detail = "; ".join(entry["problems"]) or entry.get("note", "")
        print(f"  {entry['status']:<8}{g} {GATE_TITLES[g]}" + (f"   [{detail}]" if detail else ""))
    for status, name, detail in lines:
        print(f"  {status:<8}{name}   [{detail}]")
    statuses = [gates[g]["status"] for g in GATES] + [s for s, _, _ in lines]
    code = exit_code(statuses)
    tally = {s: statuses.count(s) for s in (PASS, FAIL, BLOCKED, PENDING)}
    print(f"\n{'VERDICT':<8}{' · '.join(f'{k} {v}' for k, v in tally.items())} (exit {code}; "
          f"{'final run' if final else 'C9 and part 3 of C8 are PENDING until validate --final'})")
    return code


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description="PHASE 2 handoff package: evidence 16 and its report")
    ap.add_argument("mode", choices=["build", "validate", "determinism"])
    ap.add_argument("--final", action="store_true", help="validate: also run determinism and the test suites")
    args = ap.parse_args(argv)
    if args.final and args.mode != "validate":
        ap.error("--final applies to validate only")
    if args.mode == "build":
        return build(PROJECT_ROOT, PROJECT_ROOT)
    if args.mode == "validate":
        return validate(args.final)
    result = determinism()
    for problem in result["problems"]:
        print(f"  {FAIL:<8}{problem}")
    print(f"{PASS if not result['problems'] else FAIL} — two builds (PYTHONHASHSEED 0 and 1) and the canonical "
          "outputs agree byte for byte")
    return 1 if result["problems"] else 0


# Signed closure matrix, CF-QUESTIONS decisions, entry-contract rows, journal records and handoff text.
MATRIX = [
 {
  "cf_id": "CF-M-3",
  "source": "contract 2.7 §M table; journal 2026-10-05",
  "quote": "\"HANDLING RESOLVED + SEMANTIC CAUSE UNRESOLVED (37,422 `SK_ID_PREV`, loans; M-5 = 0)\"",
  "destination": "\"STEP 2.9 closure\"",
  "decision_refs": "D-5, D-6, D-12, D-44, D-57; journal 2026-10-05 (M-A)",
  "components": [
   {
    "name": "handling",
    "state": "HANDLING RESOLVED"},
   {
    "name": "semantic cause",
    "state": "SEMANTICALLY UNRESOLVED"}]},
 {
  "cf_id": "CF-M-4",
  "source": "contract 2.7 §M table; journal 2026-10-05",
  "quote": "\"HANDLING RESOLVED + SEMANTIC CAUSE UNRESOLVED (11,372 `SK_ID_PREV`, accounts; M-6 = 0)\"",
  "destination": "\"STEP 2.9 closure\"",
  "decision_refs": "D-5, D-6, D-12, D-44, D-57; journal 2026-10-05 (M-A)",
  "components": [
   {
    "name": "handling",
    "state": "HANDLING RESOLVED"},
   {
    "name": "semantic cause",
    "state": "SEMANTICALLY UNRESOLVED"}]},
 {
  "cf_id": "CF-365243",
  "source": "contract 2.7 §M table",
  "quote": "\"DEFERRED TO PHASE 3 + SEMANTIC NOT ASSERTED\"",
  "destination": "\"PHASE 3\"",
  "decision_refs": "D-5, D-6; journal 2026-10-05 (S-A)",
  "components": [
   {
    "name": "whole item",
    "state": "DEFERRED TO LATER PHASE"}]},
 {
  "cf_id": "CF-THRESHOLD",
  "source": "contract 2.7 §M table",
  "quote": "\"DECISION LOCATION RESOLVED, VALUE DEFERRED TO STEP 2.8\"",
  "destination": "\"STEP 2.8\"",
  "decision_refs": "D-5, D-6; DEC-054, DEC-060",
  "components": [
   {
    "name": "whole item",
    "state": "RESOLVED"}]},
 {
  "cf_id": "CF-N2",
  "source": "contract 2.7 §M table",
  "quote": "\"RESOLVED (evidence 08, DEC-049)\"",
  "destination": "\"STEP 2.9 closure record\"",
  "decision_refs": "DEC-049, D-6",
  "components": [
   {
    "name": "whole item",
    "state": "RESOLVED"}]},
 {
  "cf_id": "CF-SAME-PERSON",
  "source": "contract 2.7 §M table",
  "quote": "\"ACCEPTED LIMITATION (DEC-050)\"",
  "destination": "\"Later governance and reporting (PHASE 4, 11)\"",
  "decision_refs": "DEC-050, D-6",
  "components": [
   {
    "name": "whole item",
    "state": "ACCEPTED LIMITATION"}]},
 {
  "cf_id": "CF-DCL-2",
  "source": "contract 2.7 §M table",
  "quote": "\"DEFERRED / NOT DEFINED IN STEP 2.7\"",
  "destination": "\"STEP 2.9, and PHASE 5 or 7 if needed\"",
  "decision_refs": "D-5, D-6; OD27-11: \"not defined in STEP 2.7; moved to STEP 2.9; no ranking, importance or selection\"",
  "components": [
   {
    "name": "whole item",
    "state": "DEFERRED TO LATER PHASE"}]},
 {
  "cf_id": "CF-H-7.r2",
  "source": "evidence 07 · `carry_forward.items`, `cf_id` \"CF-H-7.r2\"",
  "quote": "`title` \"Chưa có cơ chế cưỡng chế niêm phong Holdout\"; `resolution_status` \"UNRESOLVED\"",
  "destination": "`phase2_boundary`: \"an input to PHASE 2, not a decision; PHASE 2 records its own decision and evidence\"; accepted-limitation destination: PHASE 4 (D-63)",
  "decision_refs": "D-5, D-6, D-63; contract 2.2 (\"receive their status in the STEP 2.9 closure matrix\")",
  "components": [
   {
    "name": "whole item",
    "state": "ACCEPTED LIMITATION"}]},
 {
  "cf_id": "CF-H-10.U1",
  "source": "`docs/evidence/15-quality-leakage-audit/quality-leakage/evidence.json` · `carry_forward[].status` = \"UNRESOLVED — recorded, not inferred\"",
  "quote": "U1 - DAYS_ sign convention not published; not inferred from MONTHS_BALANCE (P2)",
  "destination": "\"carried beyond STEP 2.8\" (evidence 15); assigned to STEP 2.8 (PHASE 2 plan §5)",
  "decision_refs": "D-6; evidence 15 (STEP 2.8)",
  "components": [
   {
    "name": "whole item",
    "state": "SEMANTICALLY UNRESOLVED"}]},
 {
  "cf_id": "CF-H-10.U2",
  "source": "`docs/evidence/15-quality-leakage-audit/quality-leakage/evidence.json` · `carry_forward[].status` = \"UNRESOLVED — recorded, not inferred\"",
  "quote": "U2 - outcome window: X and Y of the outcome description not published",
  "destination": "\"carried beyond STEP 2.8\" (evidence 15); assigned to STEP 2.8 (PHASE 2 plan §5)",
  "decision_refs": "D-6; evidence 15 (STEP 2.8)",
  "components": [
   {
    "name": "whole item",
    "state": "SEMANTICALLY UNRESOLVED"}]},
 {
  "cf_id": "CF-H-10.U9",
  "source": "`docs/evidence/15-quality-leakage-audit/quality-leakage/evidence.json` · `carry_forward[].status` = \"UNRESOLVED — recorded, not inferred\"",
  "quote": "U9 - STEP 1.6 discrepancies D1–D8, all UNRESOLVED",
  "destination": "\"carried beyond STEP 2.8\" (evidence 15); assigned to STEP 2.8 (PHASE 2 plan §5)",
  "decision_refs": "D-6; evidence 15 (STEP 2.8)",
  "components": [
   {
    "name": "whole item",
    "state": "SEMANTICALLY UNRESOLVED"}]},
 {
  "cf_id": "CF-H-11.KEY_ROLE",
  "source": "`docs/evidence/15-quality-leakage-audit/quality-leakage/evidence.json` · `carry_forward[].status` = \"UNRESOLVED — recorded, not inferred\"",
  "quote": "KEY_ROLE - An identifier or key role is not by itself a signal (A5); no permitted check assesses whether the coding carries outcome or timing information.",
  "destination": "\"carried beyond STEP 2.8\" (evidence 15); assigned to STEP 2.8 (PHASE 2 plan §5)",
  "decision_refs": "D-6; evidence 15 (STEP 2.8)",
  "components": [
   {
    "name": "whole item",
    "state": "SEMANTICALLY UNRESOLVED"}]},
 {
  "cf_id": "CF-H-11.NO_TIMING",
  "source": "`docs/evidence/15-quality-leakage-audit/quality-leakage/evidence.json` · `carry_forward[].status` = \"UNRESOLVED — recorded, not inferred\"",
  "quote": "NO_TIMING - The description carries no timing wording; availability at the application is not established.",
  "destination": "\"carried beyond STEP 2.8\" (evidence 15); assigned to STEP 2.8 (PHASE 2 plan §5)",
  "decision_refs": "D-6; evidence 15 (STEP 2.8)",
  "components": [
   {
    "name": "whole item",
    "state": "SEMANTICALLY UNRESOLVED"}]},
 {
  "cf_id": "CF-H-11.OUTCOME_EVENTS",
  "source": "`docs/evidence/15-quality-leakage-audit/quality-leakage/evidence.json` · `carry_forward[].status` = \"UNRESOLVED — recorded, not inferred\"",
  "quote": "OUTCOME_EVENTS - The published wording ties the column to default or payment-difficulty events and does not place them before the application; the outcome window of the current loan is unpublished (U2).",
  "destination": "\"carried beyond STEP 2.8\" (evidence 15); assigned to STEP 2.8 (PHASE 2 plan §5)",
  "decision_refs": "D-6; evidence 15 (STEP 2.8)",
  "components": [
   {
    "name": "whole item",
    "state": "SEMANTICALLY UNRESOLVED"}]},
 {
  "cf_id": "CF-H-11.OUTCOME_TIMING",
  "source": "`docs/evidence/15-quality-leakage-audit/quality-leakage/evidence.json` · `carry_forward[].status` = \"UNRESOLVED — recorded, not inferred\"",
  "quote": "OUTCOME_TIMING - No permitted source establishes when this information is fixed relative to the outcome of the current loan; the outcome window is unpublished (U2) and the TARGET description is not used to infer timing (Q1).",
  "destination": "\"carried beyond STEP 2.8\" (evidence 15); assigned to STEP 2.8 (PHASE 2 plan §5)",
  "decision_refs": "D-6; evidence 15 (STEP 2.8)",
  "components": [
   {
    "name": "whole item",
    "state": "SEMANTICALLY UNRESOLVED"}]},
 {
  "cf_id": "CF-D6",
  "source": "`docs/evidence/07-phase-1-handoff/evidence.json` · `phase2_boundary` = \"carried as unresolved; no decision is taken in STEP 1.8\"; also contract 2.3 (\"Carry-forward items stay unchanged\") and PHASE 2 plan §5 STEP 2.3 (quoted below the table)",
  "quote": "D6 - one reference point for every application_train DAYS_ column",
  "destination": "assigned to STEP 2.3 (PHASE 2 plan §5); no later destination recorded",
  "decision_refs": "D-6, D-12; evidence 07",
  "components": [
   {
    "name": "whole item",
    "state": "SEMANTICALLY UNRESOLVED"}]},
 {
  "cf_id": "CF-H-10.U5",
  "source": "`docs/evidence/07-phase-1-handoff/evidence.json` · `phase2_boundary` = \"carried as unresolved; PHASE 2 does not infer an answer\"; also contract 2.3 (\"Carry-forward items stay unchanged\") and PHASE 2 plan §5 STEP 2.3 (quoted below the table)",
  "quote": "U5 - availability time and construction of EXT_SOURCE_1/2/3",
  "destination": "assigned to STEP 2.3 (PHASE 2 plan §5); no later destination recorded",
  "decision_refs": "D-6, D-12; evidence 07",
  "components": [
   {
    "name": "whole item",
    "state": "SEMANTICALLY UNRESOLVED"}]},
 {
  "cf_id": "CF-H-8.D7",
  "source": "`docs/evidence/07-phase-1-handoff/evidence.json` · `title` ends \"(UNRESOLVED)\" and `why_unresolved` = \"resolution_status UNRESOLVED in evidence 05\"; also contract 2.3 (\"Carry-forward items stay unchanged\") and PHASE 2 plan §5 STEP 2.3 (quoted below the table)",
  "quote": "D7 - DAYS_BIRTH is published as an age but every value is negative (UNRESOLVED)",
  "destination": "assigned to STEP 2.3 (PHASE 2 plan §5); no later destination recorded",
  "decision_refs": "D-6, D-12; evidence 07",
  "components": [
   {
    "name": "whole item",
    "state": "SEMANTICALLY UNRESOLVED"}]},
 {
  "cf_id": "CF-H-8.D8",
  "source": "`docs/evidence/07-phase-1-handoff/evidence.json` · `title` ends \"(UNRESOLVED)\" and `why_unresolved` = \"resolution_status UNRESOLVED in evidence 05\"; also contract 2.3 (\"Carry-forward items stay unchanged\") and PHASE 2 plan §5 STEP 2.3 (quoted below the table)",
  "quote": "D8 - DAYS_EMPLOYED has a positive subset (UNRESOLVED)",
  "destination": "assigned to STEP 2.3 (PHASE 2 plan §5); no later destination recorded",
  "decision_refs": "D-6, D-12; evidence 07",
  "components": [
   {
    "name": "whole item",
    "state": "SEMANTICALLY UNRESOLVED"}]},
 {
  "cf_id": "CF-H-8.D4",
  "source": "contract 2.5 · \"The `DAYS_` sign convention (U1), the as-of reference, and D4 stay unresolved.\"; contract 2.5 §R OD-11",
  "quote": "D4 - DAYS_ENTRY_PAYMENT reaches further back than DAYS_INSTALMENT (UNRESOLVED)",
  "destination": "assigned to STEP 2.5 (PHASE 2 plan §5); no later destination recorded",
  "decision_refs": "D-6; contract 2.5 (OD-11)",
  "components": [
   {
    "name": "whole item",
    "state": "SEMANTICALLY UNRESOLVED"}]},
 {
  "cf_id": "CF-H-11.PER_TABLE_NO_POINT",
  "source": "contract 2.6 · \"Kept unresolved: … CF-H-11.PER_TABLE_NO_POINT, U1, the as-of reference.\"; evidence 13 `temporal` (\"stay unresolved\")",
  "quote": "PER_TABLE_NO_POINT - The table's own description names only the freshest period, -1, not where the application point lies (A2, Q3).",
  "destination": "assigned to STEP 2.6 (PHASE 2 plan §5); no later destination recorded",
  "decision_refs": "D-6; contract 2.6",
  "components": [
   {
    "name": "whole item",
    "state": "SEMANTICALLY UNRESOLVED"}]},
 {
  "cf_id": "CF-H-4.r3",
  "source": "contract 2.6 · \"Kept unresolved: … zero modes (CF-H-4.r3) …\"",
  "quote": "Ngữ nghĩa mode bằng 0 ở các cột được G1 sàng lọc",
  "destination": "assigned to STEP 2.6 (PHASE 2 plan §5); no later destination recorded",
  "decision_refs": "D-22, D-26; contract 2.6",
  "components": [
   {
    "name": "whole item",
    "state": "SEMANTICALLY UNRESOLVED"}]},
 {
  "cf_id": "CF-H-4.r5",
  "source": "contract 2.6 · \"Kept unresolved: … month gaps (CF-H-4.r5) …\"; evidence 13 `temporal`: \"the cause of month gaps (CF-H-4.r5) stay unresolved\"",
  "quote": "Nguyên nhân các chuỗi tháng có lỗ hổng",
  "destination": "assigned to STEP 2.6 (PHASE 2 plan §5); no later destination recorded",
  "decision_refs": "D-22, D-26; contract 2.6",
  "components": [
   {
    "name": "whole item",
    "state": "SEMANTICALLY UNRESOLVED"}]},
 {
  "cf_id": "CF-H-4.r6",
  "source": "contract 2.6 · \"Kept unresolved: … POS/CARD key overlap (CF-H-4.r6, observed 0) …\"",
  "quote": "Nguyên nhân mức chồng lấn `SK_ID_PREV` giữa hai bảng",
  "destination": "assigned to STEP 2.6 (PHASE 2 plan §5); no later destination recorded",
  "decision_refs": "D-22, D-26; contract 2.6",
  "components": [
   {
    "name": "whole item",
    "state": "SEMANTICALLY UNRESOLVED"}]},
 {
  "cf_id": "CF-DCL-3",
  "source": "contract 2.1 · \"orphan `SK_ID_CURR` counts re-measured only; origin not inferred (PEC-C-10)\"; `docs/evidence/07-phase-1-handoff/evidence.json` · `resolution_status` \"UNRESOLVED\" and `phase2_boundary` \"their origin is not investigated; the excluded test file is not opened (DEC-005)\"",
  "quote": "orphan SK_ID_CURR in auxiliary tables; origin not investigated",
  "destination": "assigned to STEP 2.1 (PHASE 2 plan §5)",
  "decision_refs": "D-23, D-27; contract 2.1; evidence 07",
  "components": [
   {
    "name": "whole item",
    "state": "SEMANTICALLY UNRESOLVED"}]},
 {
  "cf_id": "CF-D1",
  "source": "`docs/evidence/07-phase-1-handoff/evidence.json` · `resolution_status` \"UNRESOLVED\" and `phase2_boundary` = \"carried as unresolved; no decision is taken in STEP 1.8\"; `source_records` H-10.U6, H-8.D1",
  "quote": "D1 - MONTHS_BALANCE value 0 across the three tables",
  "destination": "assigned to STEP 2.4 (PHASE 2 plan §5); no later destination recorded",
  "decision_refs": "D-41; evidence 07",
  "components": [
   {
    "name": "whole item",
    "state": "SEMANTICALLY UNRESOLVED"}]},
 {
  "cf_id": "CF-H-10.U4",
  "source": "`docs/evidence/07-phase-1-handoff/evidence.json` · `resolution_status` \"UNRESOLVED\" and `phase2_boundary` = \"carried as unresolved; PHASE 2 does not infer an answer\"",
  "quote": "U4 - observation time of the 'Current' bureau columns",
  "destination": "assigned to STEP 2.4 (PHASE 2 plan §5); no later destination recorded",
  "decision_refs": "D-42; evidence 07",
  "components": [
   {
    "name": "whole item",
    "state": "SEMANTICALLY UNRESOLVED"}]},
 {
  "cf_id": "CF-H-8.D2",
  "source": "`docs/evidence/07-phase-1-handoff/evidence.json` · `title` ends \"(UNRESOLVED)\" and `why_unresolved` = \"resolution_status UNRESOLVED in evidence 05\"; its `phase2_boundary` (\"no semantic transfer and no inference beyond the published statements (STEP 1.6 rules)\") is not a state",
  "quote": "D2 - DAYS_CREDIT_UPDATE has positive values (UNRESOLVED)",
  "destination": "assigned to STEP 2.4 (PHASE 2 plan §5); no later destination recorded",
  "decision_refs": "D-43; evidence 07",
  "components": [
   {
    "name": "whole item",
    "state": "SEMANTICALLY UNRESOLVED"}]},
 {
  "cf_id": "CF-H-8.D3",
  "source": "`docs/evidence/07-phase-1-handoff/evidence.json` · `title` ends \"(UNRESOLVED)\" and `why_unresolved` = \"resolution_status UNRESOLVED in evidence 05\"; its `phase2_boundary` (\"no semantic transfer and no inference beyond the published statements (STEP 1.6 rules)\") is not a state",
  "quote": "D3 - DAYS_CREDIT_ENDDATE is published as a remaining duration (UNRESOLVED)",
  "destination": "assigned to STEP 2.4 (PHASE 2 plan §5); no later destination recorded",
  "decision_refs": "D-43; evidence 07",
  "components": [
   {
    "name": "whole item",
    "state": "SEMANTICALLY UNRESOLVED"}]},
 {
  "cf_id": "CF-H-8.D5",
  "source": "`docs/evidence/07-phase-1-handoff/evidence.json` · `title` ends \"(UNRESOLVED)\" and `why_unresolved` = \"resolution_status UNRESOLVED in evidence 05\"; its `phase2_boundary` (\"no semantic transfer and no inference beyond the published statements (STEP 1.6 rules)\") is not a state",
  "quote": "D5 - Extreme lower bounds in bureau (UNRESOLVED)",
  "destination": "assigned to STEP 2.4 (PHASE 2 plan §5); no later destination recorded",
  "decision_refs": "D-43; evidence 07",
  "components": [
   {
    "name": "whole item",
    "state": "SEMANTICALLY UNRESOLVED"}]},
 {
  "cf_id": "CF-H-1.r3",
  "source": "evidence 07 `phase2_boundary` \"an input to PHASE 2, not a decision; PHASE 2 records its own decision and evidence\"; contract 2.3 · \"Carry-forward items stay unchanged: … CF-H-1.r3/r4/r5/r7 …\" (a non-decision statement)",
  "quote": "Anomaly inventory kèm bằng chứng",
  "destination": "assigned to STEP 2.3 (PHASE 2 plan §5)",
  "decision_refs": "D-45; D-8",
  "components": [
   {
    "name": "whole item",
    "state": "SEMANTICALLY UNRESOLVED"}]},
 {
  "cf_id": "CF-H-2.r3",
  "source": "evidence 07 `phase2_boundary` \"an input to PHASE 2, not a decision; PHASE 2 records its own decision and evidence\"; no match for the full ID in contracts 2.1–2.8, the journal, docs 08–15 or evidence 08 and 10–15 (text search at review)",
  "quote": "Anomaly inventory kèm bằng chứng",
  "destination": "assigned to STEP 2.4 (PHASE 2 plan §5)",
  "decision_refs": "D-45; D-8",
  "components": [
   {
    "name": "whole item",
    "state": "SEMANTICALLY UNRESOLVED"}]},
 {
  "cf_id": "CF-H-3.r3",
  "source": "evidence 07 `phase2_boundary` \"an input to PHASE 2, not a decision; PHASE 2 records its own decision and evidence\"; no match for the full ID in contracts 2.1–2.8, the journal, docs 08–15 or evidence 08 and 10–15 (text search at review)",
  "quote": "Anomaly inventory kèm bằng chứng",
  "destination": "assigned to STEP 2.5 (PHASE 2 plan §5)",
  "decision_refs": "D-45; D-8",
  "components": [
   {
    "name": "whole item",
    "state": "SEMANTICALLY UNRESOLVED"}]},
 {
  "cf_id": "CF-H-4.r7",
  "source": "evidence 07 `phase2_boundary` \"an input to PHASE 2, not a decision; PHASE 2 records its own decision and evidence\"; no match for the full ID in contracts 2.1–2.8, the journal, docs 08–15 or evidence 08 and 10–15 (text search at review)",
  "quote": "Anomaly inventory kèm bằng chứng",
  "destination": "assigned to STEP 2.6 (PHASE 2 plan §5)",
  "decision_refs": "D-45; D-8",
  "components": [
   {
    "name": "whole item",
    "state": "SEMANTICALLY UNRESOLVED"}]},
 {
  "cf_id": "CF-H-1.r4",
  "source": "evidence 07 `phase2_boundary` \"an input to PHASE 2, not a decision; PHASE 2 records its own decision and evidence\"; contract 2.3 · \"Carry-forward items stay unchanged: … CF-H-1.r3/r4/r5/r7 …\" (a non-decision statement); contract 2.3 §I (\"Missing values are preserved exactly; no column is imputed, flagged or reinterpreted\"), which names this ID only in \"Carry-forward items stay unchanged\"",
  "quote": "Bảng missingness đầy đủ — đầu vào cho quyết định, không phải quyết định",
  "destination": "assigned to STEP 2.3 (PHASE 2 plan §5)",
  "decision_refs": "D-46; D-8",
  "components": [
   {
    "name": "whole item",
    "state": "SEMANTICALLY UNRESOLVED"}]},
 {
  "cf_id": "CF-H-2.r5",
  "source": "evidence 07 `phase2_boundary` \"an input to PHASE 2, not a decision; PHASE 2 records its own decision and evidence\"; no match for the full ID in contracts 2.1–2.8, the journal, docs 08–15 or evidence 08 and 10–15 (text search at review); contract 2.4 §F (B2, `NO_SOURCE_ROWS` for aggregated features)",
  "quote": "Bảng missingness — đầu vào cho quyết định, không phải quyết định",
  "destination": "assigned to STEP 2.4 (PHASE 2 plan §5)",
  "decision_refs": "D-46; D-8",
  "components": [
   {
    "name": "whole item",
    "state": "SEMANTICALLY UNRESOLVED"}]},
 {
  "cf_id": "CF-H-3.r5",
  "source": "evidence 07 `phase2_boundary` \"an input to PHASE 2, not a decision; PHASE 2 records its own decision and evidence\"; no match for the full ID in contracts 2.1–2.8, the journal, docs 08–15 or evidence 08 and 10–15 (text search at review); contract 2.5 §H (M9 and ODR-B1, `NO_SOURCE_ROWS` for aggregated features)",
  "quote": "Bảng missingness — đầu vào cho quyết định, không phải quyết định",
  "destination": "assigned to STEP 2.5 (PHASE 2 plan §5)",
  "decision_refs": "D-46; D-8",
  "components": [
   {
    "name": "whole item",
    "state": "SEMANTICALLY UNRESOLVED"}]},
 {
  "cf_id": "CF-H-4.r8",
  "source": "evidence 07 `phase2_boundary` \"an input to PHASE 2, not a decision; PHASE 2 records its own decision and evidence\"; no match for the full ID in contracts 2.1–2.8, the journal, docs 08–15 or evidence 08 and 10–15 (text search at review); contract 2.6 §G (OD26-10)",
  "quote": "Bảng missingness — đầu vào cho quyết định, không phải quyết định",
  "destination": "assigned to STEP 2.6 (PHASE 2 plan §5)",
  "decision_refs": "D-46; D-8",
  "components": [
   {
    "name": "whole item",
    "state": "SEMANTICALLY UNRESOLVED"}]},
 {
  "cf_id": "CF-H-1.r5",
  "source": "evidence 07 `phase2_boundary` \"an input to PHASE 2, not a decision; PHASE 2 records its own decision and evidence\"; contract 2.3 · \"Carry-forward items stay unchanged: … CF-H-1.r3/r4/r5/r7 …\" (a non-decision statement); contract 2.4 §I (B10, OD-10); contract 2.5 §K; contract 2.8 §G",
  "quote": "Thống kê phân phối",
  "destination": "assigned to STEP 2.3 (PHASE 2 plan §5)",
  "decision_refs": "D-47; D-8",
  "components": [
   {
    "name": "whole item",
    "state": "SEMANTICALLY UNRESOLVED"}]},
 {
  "cf_id": "CF-H-2.r6",
  "source": "evidence 07 `phase2_boundary` \"an input to PHASE 2, not a decision; PHASE 2 records its own decision and evidence\"; no match for the full ID in contracts 2.1–2.8, the journal, docs 08–15 or evidence 08 and 10–15 (text search at review); contract 2.4 §C and §D and PHASE 2 plan §STEP 2.4 (month → loan → customer)",
  "quote": "Quan hệ hai tầng và cardinality K5a/K5b — đầu vào cho thiết kế tổng hợp",
  "destination": "assigned to STEP 2.4 (PHASE 2 plan §5)",
  "decision_refs": "D-48; D-8",
  "components": [
   {
    "name": "whole item",
    "state": "SEMANTICALLY UNRESOLVED"}]},
 {
  "cf_id": "CF-H-3.r6",
  "source": "evidence 07 `phase2_boundary` \"an input to PHASE 2, not a decision; PHASE 2 records its own decision and evidence\"; no match for the full ID in contracts 2.1–2.8, the journal, docs 08–15 or evidence 08 and 10–15 (text search at review); contract 2.5 §B, §F and §G (rows → `SK_ID_PREV` → customer)",
  "quote": "Cardinality K5a/K5b — đầu vào cho thiết kế tổng hợp",
  "destination": "assigned to STEP 2.5 (PHASE 2 plan §5)",
  "decision_refs": "D-48; D-8",
  "components": [
   {
    "name": "whole item",
    "state": "SEMANTICALLY UNRESOLVED"}]},
 {
  "cf_id": "CF-H-2.r4",
  "source": "evidence 07 `phase2_boundary` \"an input to PHASE 2, not a decision; PHASE 2 records its own decision and evidence\"; no match for the full ID in contracts 2.1–2.8, the journal, docs 08–15 or evidence 08 and 10–15 (text search at review)",
  "quote": "Hạn chế phương pháp của G1 trên biến nhị phân và biến bị chặn",
  "destination": "assigned to STEP 2.4 (PHASE 2 plan §5)",
  "decision_refs": "D-49; D-8",
  "components": [
   {
    "name": "whole item",
    "state": "SEMANTICALLY UNRESOLVED"}]},
 {
  "cf_id": "CF-H-3.r4",
  "source": "evidence 07 `phase2_boundary` \"an input to PHASE 2, not a decision; PHASE 2 records its own decision and evidence\"; no match for the full ID in contracts 2.1–2.8, the journal, docs 08–15 or evidence 08 and 10–15 (text search at review)",
  "quote": "Hạn chế phương pháp của G1 trên biến nhị phân và biến bị chặn",
  "destination": "assigned to STEP 2.5 (PHASE 2 plan §5)",
  "decision_refs": "D-49; D-8",
  "components": [
   {
    "name": "whole item",
    "state": "SEMANTICALLY UNRESOLVED"}]},
 {
  "cf_id": "CF-H-2.r8",
  "source": "evidence 07 `phase2_boundary` \"an input to PHASE 2, not a decision; PHASE 2 records its own decision and evidence\"; no match for the full ID in contracts 2.1–2.8, the journal, docs 08–15 or evidence 08 and 10–15 (text search at review)",
  "quote": "Quan hệ cộng/trừ giữa các cột — cần đọc thủ công",
  "destination": "assigned to STEP 2.4 (PHASE 2 plan §5)",
  "decision_refs": "D-49; D-8",
  "components": [
   {
    "name": "whole item",
    "state": "SEMANTICALLY UNRESOLVED"}]},
 {
  "cf_id": "CF-H-3.r8",
  "source": "evidence 07 `phase2_boundary` \"an input to PHASE 2, not a decision; PHASE 2 records its own decision and evidence\"; no match for the full ID in contracts 2.1–2.8, the journal, docs 08–15 or evidence 08 and 10–15 (text search at review)",
  "quote": "Quan hệ cộng/trừ giữa các cột — cần đọc thủ công",
  "destination": "assigned to STEP 2.5 (PHASE 2 plan §5)",
  "decision_refs": "D-49; D-8",
  "components": [
   {
    "name": "whole item",
    "state": "SEMANTICALLY UNRESOLVED"}]},
 {
  "cf_id": "CF-H-1.r7",
  "source": "evidence 07 `phase2_boundary` \"an input to PHASE 2, not a decision; PHASE 2 records its own decision and evidence\"; contract 2.3 · \"Carry-forward items stay unchanged: … CF-H-1.r3/r4/r5/r7 …\" (a non-decision statement)",
  "quote": "Quan hệ cộng/trừ giữa các cột — cần đọc thủ công, từ điển không khai báo máy đọc được",
  "destination": "assigned to STEP 2.3 (PHASE 2 plan §5)",
  "decision_refs": "D-49; D-8",
  "components": [
   {
    "name": "whole item",
    "state": "SEMANTICALLY UNRESOLVED"}]},
 {
  "cf_id": "CF-H-11.AS_OF_UNANCHORED",
  "source": "short name AS_OF_UNANCHORED: evidence 11 `notes.unresolved` (bureau package): \"… AS_OF_UNANCHORED … stay unresolved\". Direct source scope: BUR, the item's only table",
  "quote": "AS_OF_UNANCHORED - The word 'Current' names no reference instant; this is insufficient timing evidence, not a signal (Q2).",
  "destination": "assigned to STEP 2.4 (PHASE 2 plan §5)",
  "decision_refs": "D-50, D-54; D-8, D-17",
  "components": [
   {
    "name": "whole item",
    "state": "SEMANTICALLY UNRESOLVED"}]},
 {
  "cf_id": "CF-H-11.CONTRADICTED_DAYS",
  "source": "short name CONTRADICTED_DAYS: evidence 11 `notes.unresolved`: \"… CONTRADICTED_DAYS … stay unresolved\". Direct source scope: BUR, the item's only table",
  "quote": "CONTRADICTED_DAYS - The published timing statement is contradicted by the raw data; the contradicting values cannot be positioned because the DAYS_ sign convention is UNRESOLVED (U1).",
  "destination": "assigned to STEP 2.4 (PHASE 2 plan §5)",
  "decision_refs": "D-50, D-54; D-8, D-17",
  "components": [
   {
    "name": "whole item",
    "state": "SEMANTICALLY UNRESOLVED"}]},
 {
  "cf_id": "CF-H-11.CONTRADICTED_MONTHS",
  "source": "short name CONTRADICTED_MONTHS: evidence 11 `notes.unresolved`: \"… CONTRADICTED_MONTHS … stay unresolved\". Direct source scope: the bureau package, which holds BB, the item's only table",
  "quote": "CONTRADICTED_MONTHS - Values at 0 lie beyond the period the description calls the freshest (D1); 0 is not read as the application month (C3).",
  "destination": "assigned to STEP 2.4 (PHASE 2 plan §5)",
  "decision_refs": "D-50, D-54; D-8, D-17",
  "components": [
   {
    "name": "whole item",
    "state": "SEMANTICALLY UNRESOLVED"}]},
 {
  "cf_id": "CF-H-11.EVENT_UNRESOLVED",
  "source": "short name EVENT_UNRESOLVED: the item's table is PREV. No evidence note names it for PREV; the only evidence note (evidence 12 installments `notes.temporal`) concerns INST, which is not this item's table, and is not used as a source for PREV. Contract 2.5 §R OD-11 (`[OWNER-DECIDED]` 2026-10-03) names it by short name within STEP 2.5, which covers PREV",
  "quote": "EVENT_UNRESOLVED - The description gives event timing relative to the current application but does not establish whether the event is scheduled or realized (Q5, C2).",
  "destination": "assigned to STEP 2.5 (PHASE 2 plan §5)",
  "decision_refs": "D-50, D-54; D-8, D-17",
  "components": [
   {
    "name": "whole item",
    "state": "SEMANTICALLY UNRESOLVED"}]},
 {
  "cf_id": "CF-H-11.REALIZED_ONE_SIDE",
  "source": "short name REALIZED_ONE_SIDE: evidence 12 installments `notes.temporal`: \"… REALIZED_ONE_SIDE … stay unresolved\"; contract 2.5 §R OD-11. Direct source scope: INST, the item's only table",
  "quote": "REALIZED_ONE_SIDE - The event is published as realized, but every non-missing value lies on one side of zero and the DAYS_ sign convention is UNRESOLVED (U1), so its position relative to the application cannot be established.",
  "destination": "assigned to STEP 2.5 (PHASE 2 plan §5)",
  "decision_refs": "D-50, D-54; D-8, D-17",
  "components": [
   {
    "name": "whole item",
    "state": "SEMANTICALLY UNRESOLVED"}]},
 {
  "cf_id": "CF-H-11.SCHEDULED_NO_AS_OF",
  "source": "short name SCHEDULED_NO_AS_OF: evidence 12 installments `notes.temporal`: \"… SCHEDULED_NO_AS_OF … stay unresolved\". Direct source scope: INST only. For PREV, the item's other table, no evidence note names it; contract 2.5 §R OD-11 names it by short name within STEP 2.5, which covers PREV",
  "quote": "SCHEDULED_NO_AS_OF - Scheduled or expected wording without an as-of-application statement; availability is not inferred from it (A4), and a future position is not a signal (OD-F).",
  "destination": "assigned to STEP 2.5 (PHASE 2 plan §5)",
  "decision_refs": "D-50, D-54; D-8, D-17",
  "components": [
   {
    "name": "whole item",
    "state": "SEMANTICALLY UNRESOLVED"}]},
 {
  "cf_id": "CF-H-11.ZERO_NOT_DEFINED",
  "source": "short name ZERO_NOT_DEFINED: evidence 12 previous `notes.unresolved`: \"… ZERO_NOT_DEFINED … stay unresolved\". Direct source scope: PREV only. For BUR, the item's other table, no direct source is confirmed: evidence 11 does not name it, contract 2.5 §R OD-11 covers STEP 2.5 and not BUR, and the evidence 12 installments note concerns INST and is not used for BUR",
  "quote": "ZERO_NOT_DEFINED - The column's own description does not state what the value 0 denotes, so records at 0 are not read as the reference day (Q4, A1).",
  "destination": "assigned to STEP 2.5 (PHASE 2 plan §5)",
  "decision_refs": "D-50, D-54; D-8, D-17",
  "components": [
   {
    "name": "whole item",
    "state": "SEMANTICALLY UNRESOLVED"}]},
 {
  "cf_id": "CF-DCL-4",
  "source": "contract 2.1 · \"orphan `SK_ID_CURR` counts re-measured only; origin not inferred (PEC-C-10)\"; evidence 08 `orphan_note`; contract 2.6 §D; evidence 11, 12 and 13 `blocks.*.orphans` (bureau, bureau_balance, previous, installments, POS, card)",
  "quote": "per-customer K5 counts include IDs outside application_train",
  "destination": "assigned to STEP 2.1 (PHASE 2 plan §5)",
  "decision_refs": "D-51; D-8, D-23",
  "components": [
   {
    "name": "whole item",
    "state": "HANDLING RESOLVED"}]},
 {
  "cf_id": "CF-H-11.SAME_PERSON",
  "source": "contract 2.2 · \"`[CHƯA CHỐT]` items stay as they are (OR-10), including CF-SAME-PERSON and CF-H-11.SAME_PERSON.\"; contract 2.8 §O · row \"CF-H-11.*\": \"Status recorded; nothing closed without an Owner decision\" (a wildcard, no state)",
  "quote": "SAME_PERSON - Same-person linkage across SK_ID_CURR is NOT_TESTABLE; no identity inference is made (OD-L).",
  "destination": "assigned to STEP 2.2 (PHASE 2 plan §5)",
  "decision_refs": "D-51; D-8, D-23",
  "components": [
   {
    "name": "whole item",
    "state": "SEMANTICALLY UNRESOLVED"}]},
 {
  "cf_id": "CF-H-6.r4",
  "source": "contract 2.3 · \"Carry-forward items stay unchanged: … CF-H-6.r4 …\"; contract 2.7 · OD27-10 clip policy statement: \"No clipping in PHASE 2. Any clipping parameter is fitted in fold-train or set by an Owner-approved domain rule in the phase that uses it\"",
  "quote": "Decision on handling unexpected positive values and extreme lower bounds",
  "destination": "assigned to STEP 2.3 (PHASE 2 plan §5)",
  "decision_refs": "D-51, D-55; D-8, D-10, D-23",
  "components": [
   {
    "name": "whole item",
    "state": "SEMANTICALLY UNRESOLVED"}]},
 {
  "cf_id": "CF-H-3.r1",
  "source": "contract 2.5 · under \"Not decided here, kept as recorded\": \"Repeated key triples (CF-H-3.r1) are not deduplicated (M4).\"; PHASE 2 plan §5 STEP 2.5 · \"[UNRESOLVED] D4; meaning of repeated key triples (CF-H-3.r1)\" (a planning-time label); evidence 12 installments `notes.rows_kept` (\"The meaning of the repeated triples … stays unresolved\")",
  "quote": "Ý nghĩa nghiệp vụ của nhiều dòng cùng bộ ba khóa ứng viên — `[CHƯA XÁC ĐỊNH]`",
  "destination": "assigned to STEP 2.5 (PHASE 2 plan §5)",
  "decision_refs": "D-51; D-8, D-14",
  "components": [
   {
    "name": "whole item",
    "state": "SEMANTICALLY UNRESOLVED"}]},
 {
  "cf_id": "CF-QUESTIONS",
  "source": "`docs/evidence/15-quality-leakage-audit/quality-leakage/evidence.json` · `carry_forward[].status` = \"OPEN — not answerable from Development data; recorded per question\"; contract 2.8 · \"Status recorded, never inferred, for CF-NA, CF-SNE, each question of CF-QUESTIONS, …\"",
  "quote": "Questions handed to PHASE 2 by STEP 1.7",
  "destination": "assigned to STEP 2.8 (PHASE 2 plan §5)",
  "decision_refs": "D-51, D-54, D-55, D-56; D-7, D-12, D-17",
  "components": [
   {
    "name": "whole item",
    "state": "SEMANTICALLY UNRESOLVED"}]},
 {
  "cf_id": "CF-H-4.r1",
  "source": "contract 2.6 · \"Kept unresolved: NaN meaning (CF-H-4.r1)\"; contract 2.6 §G (OD26-10)",
  "quote": "Ngữ nghĩa `NaN` ở mọi khối của cả hai bảng — `[CHƯA XÁC ĐỊNH]`",
  "destination": "assigned to STEP 2.6 (PHASE 2 plan §5)",
  "decision_refs": "D-6, D-7; OD26-10",
  "components": [
   {
    "name": "meaning of NaN",
    "state": "SEMANTICALLY UNRESOLVED"},
   {
    "name": "handling",
    "state": "HANDLING RESOLVED"}]},
 {
  "cf_id": "CF-H-4.r2",
  "source": "contract 2.6 · \"Kept unresolved: … negative money values (CF-H-4.r2)\"; contract 2.6 (OD26-09)",
  "quote": "Ngữ nghĩa giá trị âm ở cột tiền `credit_card_balance` — `[CHƯA XÁC ĐỊNH]`",
  "destination": "assigned to STEP 2.6 (PHASE 2 plan §5)",
  "decision_refs": "D-6, D-7; OD26-09",
  "components": [
   {
    "name": "meaning of negative values",
    "state": "SEMANTICALLY UNRESOLVED"},
   {
    "name": "handling",
    "state": "HANDLING RESOLVED"}]},
 {
  "cf_id": "CF-H-11.IDENTICAL_ROWS",
  "source": "contract 2.1 · \"structural part answered by N2; the outcome comparison stays out of scope\"; evidence 08 `n2`; contract 2.7 §M · CF-N2 \"RESOLVED (evidence 08, DEC-049)\"",
  "quote": "IDENTICAL_ROWS - Different outcomes cannot be compared without TARGET, and the structural row comparison is deferred (see the deferred item); the column set is one structural/key unit (R1).",
  "destination": "assigned to STEP 2.1 (PHASE 2 plan §5)",
  "decision_refs": "D-7, D-23, D-28, D-32",
  "components": [
   {
    "name": "structural row comparison",
    "state": "RECORDED_RESULT"},
   {
    "name": "outcome comparison",
    "state": "SEMANTICALLY UNRESOLVED"}]},
 {
  "cf_id": "CF-H-5.r4",
  "source": "PHASE 2 plan §5 STEP 2.7 (assignment); DEC-029 (\"Pipeline tiền xử lý fit bên trong từng fold-train\"; PHASE/STEP: PHASE 3); OD27-09 (\"null in STEP 2.7; no vocabulary from all of Development or from the Holdout; fitted in PHASE 3 under DEC-029\")",
  "quote": "Làm sạch, impute, encoding, tổng hợp, feature engineering",
  "destination": "assigned to STEP 2.7 (PHASE 2 plan §5)",
  "decision_refs": "D-7, D-23, D-29, D-51",
  "components": [
   {
    "name": "aggregation and feature engineering in STEP 2.3 to 2.7",
    "state": "SEMANTICALLY UNRESOLVED"},
   {
    "name": "imputation and encoding",
    "state": "DEFERRED TO LATER PHASE"}]},
 {
  "cf_id": "CF-NA",
  "source": "`docs/evidence/15-quality-leakage-audit/quality-leakage/evidence.json` · `carry_forward[].status` = \"OPEN — context for the eligibility decisions\"; the same file, `eligibility.groups[]`: 61 of the 65 source records appear in groups with a decision reference `CP2-2026-10-05/<group>`; the other four (`CS-14.C1` and `CS-16.C1`, AVAILABILITY and OUTCOME) are assessments of the key column `SK_ID_CURR` of `application_train.csv` and appear in no eligibility group",
  "quote": "NOT_ASSESSABLE dimension assessments of STEP 1.7",
  "destination": "\"STEP 2.8 CP2\" (evidence 15)",
  "decision_refs": "D-7, D-23, D-51, D-55",
  "components": [
   {
    "name": "open leakage question",
    "state": "SEMANTICALLY UNRESOLVED"},
   {
    "name": "eligibility handling at STEP 2.8 CP2",
    "state": "SEMANTICALLY UNRESOLVED"}]},
 {
  "cf_id": "CF-SNE",
  "source": "`docs/evidence/15-quality-leakage-audit/quality-leakage/evidence.json` · `carry_forward[].status` = \"OPEN — context for the eligibility decisions\"; the same file, `eligibility.groups[]`: all 8 source records appear in groups with a decision reference (CS-02.C1–C4.OUTCOME in E01; CS-04.C1.AVAILABILITY in E05; CS-05.C1.AVAILABILITY in E04; CS-06.C4.OUTCOME in E03; CS-07.C1.AVAILABILITY in E06 and E07)",
  "quote": "SIGNAL_NOT_EXCLUDED dimension assessments of STEP 1.7",
  "destination": "\"STEP 2.8 CP2\" (evidence 15)",
  "decision_refs": "D-7, D-23, D-51",
  "components": [
   {
    "name": "open leakage question",
    "state": "SEMANTICALLY UNRESOLVED"},
   {
    "name": "eligibility handling at STEP 2.8 CP2",
    "state": "HANDLING RESOLVED"}]}]

SUBITEMS = [
 {
  "id": "H-12.CS-01.AVAILABILITY",
  "scope": "APP",
  "recorded_status": "NOT_ASSESSABLE",
  "recorded_membership": ["CP2-2026-10-05/E02"],
  "state": "SEMANTICALLY UNRESOLVED",
  "owner_rationale": "No PHASE 2 source records an answer. The Owner keeps the question open (D-51); this is a decision, not a source confirmation that the question is unresolved. Limitation: the status \"not answerable from Development data\" means that answering it is outside PHASE 2",
  "decision_refs": "D-51, D-54"},
 {
  "id": "H-12.CS-01.OUTCOME",
  "scope": "APP",
  "recorded_status": "NOT_ASSESSABLE",
  "recorded_membership": ["CP2-2026-10-05/E02"],
  "state": "SEMANTICALLY UNRESOLVED",
  "owner_rationale": "No PHASE 2 source records an answer. The Owner keeps the question open (D-51); this is a decision, not a source confirmation that the question is unresolved. Limitation: the status \"not answerable from Development data\" means that answering it is outside PHASE 2",
  "decision_refs": "D-51, D-54"},
 {
  "id": "H-12.CS-02.AVAILABILITY",
  "scope": "APP",
  "recorded_status": "NOT_ASSESSABLE",
  "recorded_membership": ["CP2-2026-10-05/E01"],
  "state": "SEMANTICALLY UNRESOLVED",
  "owner_rationale": "No PHASE 2 source records an answer. The Owner keeps the question open (D-51); this is a decision, not a source confirmation that the question is unresolved. Limitation: the status \"not answerable from Development data\" means that answering it is outside PHASE 2",
  "decision_refs": "D-51, D-54"},
 {
  "id": "H-12.CS-02.OUTCOME",
  "scope": "APP",
  "recorded_status": "SIGNAL_NOT_EXCLUDED",
  "recorded_membership": ["CP2-2026-10-05/E01"],
  "state": "SEMANTICALLY UNRESOLVED",
  "owner_rationale": "No PHASE 2 source records an answer. The Owner keeps the question open (D-51); this is a decision, not a source confirmation that the question is unresolved. Limitation: the status \"not answerable from Development data\" means that answering it is outside PHASE 2",
  "decision_refs": "D-51, D-54"},
 {
  "id": "H-12.CS-03.AVAILABILITY",
  "scope": "APP",
  "recorded_status": "NO_SIGNAL_OBSERVED",
  "recorded_membership": ["CP2-2026-10-05/R01"],
  "state": "SEMANTICALLY UNRESOLVED",
  "owner_rationale": "STEP 1.7 recorded NO_SIGNAL_OBSERVED for all six constituents (CS-03.C1 to CS-03.C6); this historical status is kept as recorded. The question text states the same status and its limit (no signal observed within the scope of STEP 1.7 only), so text and status are consistent; the reason first recorded under D-54, which called them inconsistent, is corrected by D-56. The Owner keeps the question open because the status covers the scope of STEP 1.7 only: NO_SIGNAL_OBSERVED is not read as evidence that no leakage exists, and RESOLVED or `RECORDED_RESULT` is not assigned without a separate decision. Before the result is used for a feature-eligibility decision or a risk conclusion, PHASE 3 documents the scope that the status covers, what it can and cannot show, and the limits of its use; the Owner decides the interpretation (D-55, D-56, §J I). The CP2 decision of group R01 is not reopened by this (D-56)",
  "decision_refs": "D-51, D-54, D-55, D-56"},
 {
  "id": "H-12.CS-03.OUTCOME",
  "scope": "APP",
  "recorded_status": "NOT_ASSESSABLE",
  "recorded_membership": ["CP2-2026-10-05/R01"],
  "state": "SEMANTICALLY UNRESOLVED",
  "owner_rationale": "No PHASE 2 source records an answer. The Owner keeps the question open (D-51); this is a decision, not a source confirmation that the question is unresolved. Limitation: the status \"not answerable from Development data\" means that answering it is outside PHASE 2",
  "decision_refs": "D-51, D-54"},
 {
  "id": "H-12.CS-04.AVAILABILITY",
  "scope": "BUR",
  "recorded_status": "SIGNAL_NOT_EXCLUDED",
  "recorded_membership": ["CP2-2026-10-05/E05"],
  "state": "SEMANTICALLY UNRESOLVED",
  "owner_rationale": "No PHASE 2 source records an answer. The Owner keeps the question open (D-51); this is a decision, not a source confirmation that the question is unresolved. Limitation: the status \"not answerable from Development data\" means that answering it is outside PHASE 2",
  "decision_refs": "D-51, D-54"},
 {
  "id": "H-12.CS-04.OUTCOME",
  "scope": "BUR",
  "recorded_status": "NOT_ASSESSABLE",
  "recorded_membership": ["CP2-2026-10-05/E05"],
  "state": "SEMANTICALLY UNRESOLVED",
  "owner_rationale": "No PHASE 2 source records an answer. The Owner keeps the question open (D-51); this is a decision, not a source confirmation that the question is unresolved. Limitation: the status \"not answerable from Development data\" means that answering it is outside PHASE 2",
  "decision_refs": "D-51, D-54"},
 {
  "id": "H-12.CS-05.AVAILABILITY",
  "scope": "BUR",
  "recorded_status": "SIGNAL_NOT_EXCLUDED",
  "recorded_membership": ["CP2-2026-10-05/E04"],
  "state": "SEMANTICALLY UNRESOLVED",
  "owner_rationale": "No PHASE 2 source records an answer. The Owner keeps the question open (D-51); this is a decision, not a source confirmation that the question is unresolved. Limitation: the status \"not answerable from Development data\" means that answering it is outside PHASE 2",
  "decision_refs": "D-51, D-54"},
 {
  "id": "H-12.CS-05.OUTCOME",
  "scope": "BUR",
  "recorded_status": "NOT_ASSESSABLE",
  "recorded_membership": ["CP2-2026-10-05/E04"],
  "state": "SEMANTICALLY UNRESOLVED",
  "owner_rationale": "No PHASE 2 source records an answer. The Owner keeps the question open (D-51); this is a decision, not a source confirmation that the question is unresolved. Limitation: the status \"not answerable from Development data\" means that answering it is outside PHASE 2",
  "decision_refs": "D-51, D-54"},
 {
  "id": "H-12.CS-06.AVAILABILITY",
  "scope": "BUR",
  "recorded_status": "NOT_ASSESSABLE",
  "recorded_membership": ["CP2-2026-10-05/E03", "CP2-2026-10-05/R03"],
  "state": "SEMANTICALLY UNRESOLVED",
  "owner_rationale": "No PHASE 2 source records an answer. The Owner keeps the question open (D-51); this is a decision, not a source confirmation that the question is unresolved. Limitation: the status \"not answerable from Development data\" means that answering it is outside PHASE 2",
  "decision_refs": "D-51, D-54"},
 {
  "id": "H-12.CS-06.OUTCOME",
  "scope": "BUR",
  "recorded_status": "mixed: NOT_ASSESSABLE 4, SIGNAL_NOT_EXCLUDED 1",
  "recorded_membership": ["CP2-2026-10-05/E03", "CP2-2026-10-05/R03"],
  "state": "SEMANTICALLY UNRESOLVED",
  "owner_rationale": "STEP 1.7 recorded mixed constituent statuses: NOT_ASSESSABLE for CS-06.C1, CS-06.C2, CS-06.C3 and CS-06.C5, and SIGNAL_NOT_EXCLUDED for CS-06.C4. They are kept as recorded, and none is chosen to represent the others. The question text states that the statuses differ; the difference is the subject of the question, not a conflict with its wording, and the reason first recorded under D-54 is corrected by D-56. The Owner keeps the question open. Before the result is used for a feature-eligibility decision or a risk conclusion, PHASE 3 documents the scope, interpretation and limits of each constituent status; the Owner decides the interpretation (D-55, D-56, §J I). The CP2 decisions of groups E03 and R03 are not reopened by this (D-56)",
  "decision_refs": "D-51, D-54, D-55, D-56"},
 {
  "id": "H-12.CS-07.AVAILABILITY",
  "scope": "BB",
  "recorded_status": "SIGNAL_NOT_EXCLUDED",
  "recorded_membership": ["CP2-2026-10-05/E06"],
  "state": "SEMANTICALLY UNRESOLVED",
  "owner_rationale": "No PHASE 2 source records an answer. The Owner keeps the question open (D-51); this is a decision, not a source confirmation that the question is unresolved. Limitation: the status \"not answerable from Development data\" means that answering it is outside PHASE 2",
  "decision_refs": "D-51, D-54"},
 {
  "id": "H-12.CS-07.OUTCOME",
  "scope": "BB",
  "recorded_status": "NOT_ASSESSABLE",
  "recorded_membership": ["CP2-2026-10-05/E06"],
  "state": "SEMANTICALLY UNRESOLVED",
  "owner_rationale": "No PHASE 2 source records an answer. The Owner keeps the question open (D-51); this is a decision, not a source confirmation that the question is unresolved. Limitation: the status \"not answerable from Development data\" means that answering it is outside PHASE 2",
  "decision_refs": "D-51, D-54"},
 {
  "id": "H-12.CS-08.AVAILABILITY",
  "scope": "BUR",
  "recorded_status": "NOT_ASSESSABLE",
  "recorded_membership": ["CP2-2026-10-05/R03"],
  "state": "SEMANTICALLY UNRESOLVED",
  "owner_rationale": "No PHASE 2 source records an answer. The Owner keeps the question open (D-51); this is a decision, not a source confirmation that the question is unresolved. Limitation: the status \"not answerable from Development data\" means that answering it is outside PHASE 2",
  "decision_refs": "D-51, D-54"},
 {
  "id": "H-12.CS-08.OUTCOME",
  "scope": "BUR",
  "recorded_status": "NOT_ASSESSABLE",
  "recorded_membership": ["CP2-2026-10-05/R03"],
  "state": "SEMANTICALLY UNRESOLVED",
  "owner_rationale": "No PHASE 2 source records an answer. The Owner keeps the question open (D-51); this is a decision, not a source confirmation that the question is unresolved. Limitation: the status \"not answerable from Development data\" means that answering it is outside PHASE 2",
  "decision_refs": "D-51, D-54"},
 {
  "id": "H-12.CS-09.AVAILABILITY",
  "scope": "PREV",
  "recorded_status": "NOT_ASSESSABLE",
  "recorded_membership": ["CP2-2026-10-05/E08"],
  "state": "SEMANTICALLY UNRESOLVED",
  "owner_rationale": "No PHASE 2 source records an answer. The Owner keeps the question open (D-51); this is a decision, not a source confirmation that the question is unresolved. Limitation: the status \"not answerable from Development data\" means that answering it is outside PHASE 2",
  "decision_refs": "D-51, D-54"},
 {
  "id": "H-12.CS-09.OUTCOME",
  "scope": "PREV",
  "recorded_status": "NOT_ASSESSABLE",
  "recorded_membership": ["CP2-2026-10-05/E08"],
  "state": "SEMANTICALLY UNRESOLVED",
  "owner_rationale": "No PHASE 2 source records an answer. The Owner keeps the question open (D-51); this is a decision, not a source confirmation that the question is unresolved. Limitation: the status \"not answerable from Development data\" means that answering it is outside PHASE 2",
  "decision_refs": "D-51, D-54"},
 {
  "id": "H-12.CS-10.AVAILABILITY",
  "scope": "PREV",
  "recorded_status": "NOT_ASSESSABLE",
  "recorded_membership": [],
  "state": "SEMANTICALLY UNRESOLVED",
  "owner_rationale": "No PHASE 2 source records an answer. The Owner keeps the question open (D-51); this is a decision, not a source confirmation that the question is unresolved. It is listed in no CP2 eligibility group, so its open status rests on the aggregate OPEN status of evidence 15 and on this decision. Limitation: the status \"not answerable from Development data\" means that answering it is outside PHASE 2",
  "decision_refs": "D-51, D-54"},
 {
  "id": "H-12.CS-10.OUTCOME",
  "scope": "PREV",
  "recorded_status": "NOT_ASSESSABLE",
  "recorded_membership": [],
  "state": "SEMANTICALLY UNRESOLVED",
  "owner_rationale": "No PHASE 2 source records an answer. The Owner keeps the question open (D-51); this is a decision, not a source confirmation that the question is unresolved. It is listed in no CP2 eligibility group, so its open status rests on the aggregate OPEN status of evidence 15 and on this decision. Limitation: the status \"not answerable from Development data\" means that answering it is outside PHASE 2",
  "decision_refs": "D-51, D-54"},
 {
  "id": "H-12.CS-11.AVAILABILITY",
  "scope": "PREV",
  "recorded_status": "NOT_ASSESSABLE",
  "recorded_membership": ["CP2-2026-10-05/E08"],
  "state": "SEMANTICALLY UNRESOLVED",
  "owner_rationale": "No PHASE 2 source records an answer. The Owner keeps the question open (D-51); this is a decision, not a source confirmation that the question is unresolved. Limitation: the status \"not answerable from Development data\" means that answering it is outside PHASE 2",
  "decision_refs": "D-51, D-54"},
 {
  "id": "H-12.CS-11.OUTCOME",
  "scope": "PREV",
  "recorded_status": "NOT_ASSESSABLE",
  "recorded_membership": ["CP2-2026-10-05/E08"],
  "state": "SEMANTICALLY UNRESOLVED",
  "owner_rationale": "No PHASE 2 source records an answer. The Owner keeps the question open (D-51); this is a decision, not a source confirmation that the question is unresolved. Limitation: the status \"not answerable from Development data\" means that answering it is outside PHASE 2",
  "decision_refs": "D-51, D-54"},
 {
  "id": "H-12.CS-12.AVAILABILITY",
  "scope": "INST",
  "recorded_status": "NOT_ASSESSABLE",
  "recorded_membership": ["CP2-2026-10-05/R07"],
  "state": "SEMANTICALLY UNRESOLVED",
  "owner_rationale": "No PHASE 2 source records an answer. The Owner keeps the question open (D-51); this is a decision, not a source confirmation that the question is unresolved. Limitation: the status \"not answerable from Development data\" means that answering it is outside PHASE 2",
  "decision_refs": "D-51, D-54"},
 {
  "id": "H-12.CS-12.OUTCOME",
  "scope": "INST",
  "recorded_status": "NOT_ASSESSABLE",
  "recorded_membership": ["CP2-2026-10-05/R07"],
  "state": "SEMANTICALLY UNRESOLVED",
  "owner_rationale": "No PHASE 2 source records an answer. The Owner keeps the question open (D-51); this is a decision, not a source confirmation that the question is unresolved. Limitation: the status \"not answerable from Development data\" means that answering it is outside PHASE 2",
  "decision_refs": "D-51, D-54"},
 {
  "id": "H-12.CS-13.AVAILABILITY",
  "scope": "POS, CARD",
  "recorded_status": "mixed: NOT_ASSESSABLE 1, NO_SIGNAL_OBSERVED 1",
  "recorded_membership": [],
  "state": "SEMANTICALLY UNRESOLVED",
  "owner_rationale": "STEP 1.7 recorded mixed constituent statuses: NOT_ASSESSABLE for CS-13.C2 and NO_SIGNAL_OBSERVED for CS-13.C1. They are kept as recorded, and none is chosen to represent the other. The question text states that the statuses differ; the difference is the subject of the question, not a conflict with its wording, and the reason first recorded under D-54 is corrected by D-56. The Owner keeps the question open; NO_SIGNAL_OBSERVED of CS-13.C1 is not read as evidence that no leakage exists. Before the result is used for a feature-eligibility decision or a risk conclusion, PHASE 3 documents the scope, interpretation and limits of each constituent status; the Owner decides the interpretation (D-55, D-56, §J I). The question is in no CP2 eligibility group",
  "decision_refs": "D-51, D-54, D-55, D-56"},
 {
  "id": "H-12.CS-13.OUTCOME",
  "scope": "POS, CARD",
  "recorded_status": "NOT_ASSESSABLE",
  "recorded_membership": [],
  "state": "SEMANTICALLY UNRESOLVED",
  "owner_rationale": "No PHASE 2 source records an answer. The Owner keeps the question open (D-51); this is a decision, not a source confirmation that the question is unresolved. It is listed in no CP2 eligibility group, so its open status rests on the aggregate OPEN status of evidence 15 and on this decision. Limitation: the status \"not answerable from Development data\" means that answering it is outside PHASE 2",
  "decision_refs": "D-51, D-54"},
 {
  "id": "H-12.CS-14.AVAILABILITY",
  "scope": "APP",
  "recorded_status": "NOT_ASSESSABLE",
  "recorded_membership": [],
  "state": "SEMANTICALLY UNRESOLVED",
  "owner_rationale": "No PHASE 2 source records an answer. The Owner keeps the question open (D-51); this is a decision, not a source confirmation that the question is unresolved. It is listed in no CP2 eligibility group, so its open status rests on the aggregate OPEN status of evidence 15 and on this decision. Limitation: the status \"not answerable from Development data\" means that answering it is outside PHASE 2",
  "decision_refs": "D-51, D-54"},
 {
  "id": "H-12.CS-14.OUTCOME",
  "scope": "APP",
  "recorded_status": "NOT_ASSESSABLE",
  "recorded_membership": [],
  "state": "SEMANTICALLY UNRESOLVED",
  "owner_rationale": "No PHASE 2 source records an answer. The Owner keeps the question open (D-51); this is a decision, not a source confirmation that the question is unresolved. It is listed in no CP2 eligibility group, so its open status rests on the aggregate OPEN status of evidence 15 and on this decision. Limitation: the status \"not answerable from Development data\" means that answering it is outside PHASE 2",
  "decision_refs": "D-51, D-54"},
 {
  "id": "H-12.CS-15.AVAILABILITY",
  "scope": "APP",
  "recorded_status": "NOT_ASSESSABLE",
  "recorded_membership": [],
  "state": "SEMANTICALLY UNRESOLVED",
  "owner_rationale": "No PHASE 2 source records an answer. The Owner keeps the question open (D-51); this is a decision, not a source confirmation that the question is unresolved. It is listed in no CP2 eligibility group, so its open status rests on the aggregate OPEN status of evidence 15 and on this decision. Limitation: the status \"not answerable from Development data\" means that answering it is outside PHASE 2",
  "decision_refs": "D-51, D-54"},
 {
  "id": "H-12.CS-15.OUTCOME",
  "scope": "APP",
  "recorded_status": "NOT_ASSESSABLE",
  "recorded_membership": [],
  "state": "SEMANTICALLY UNRESOLVED",
  "owner_rationale": "No PHASE 2 source records an answer. The Owner keeps the question open (D-51); this is a decision, not a source confirmation that the question is unresolved. It is listed in no CP2 eligibility group, so its open status rests on the aggregate OPEN status of evidence 15 and on this decision. Limitation: the status \"not answerable from Development data\" means that answering it is outside PHASE 2",
  "decision_refs": "D-51, D-54"},
 {
  "id": "H-12.CS-16.AVAILABILITY",
  "scope": "APP, BUR, PREV",
  "recorded_status": "NOT_ASSESSABLE",
  "recorded_membership": [],
  "state": "SEMANTICALLY UNRESOLVED",
  "owner_rationale": "No PHASE 2 source records an answer. The Owner keeps the question open (D-51); this is a decision, not a source confirmation that the question is unresolved. It is listed in no CP2 eligibility group, so its open status rests on the aggregate OPEN status of evidence 15 and on this decision. Limitation: the status \"not answerable from Development data\" means that answering it is outside PHASE 2",
  "decision_refs": "D-51, D-54"},
 {
  "id": "H-12.CS-16.OUTCOME",
  "scope": "APP, BUR, PREV",
  "recorded_status": "NOT_ASSESSABLE",
  "recorded_membership": [],
  "state": "SEMANTICALLY UNRESOLVED",
  "owner_rationale": "No PHASE 2 source records an answer. The Owner keeps the question open (D-51); this is a decision, not a source confirmation that the question is unresolved. It is listed in no CP2 eligibility group, so its open status rests on the aggregate OPEN status of evidence 15 and on this decision. Limitation: the status \"not answerable from Development data\" means that answering it is outside PHASE 2",
  "decision_refs": "D-51, D-54"},
 {
  "id": "H-12.CS-17.AVAILABILITY",
  "scope": "PREV",
  "recorded_status": "NOT_ASSESSABLE",
  "recorded_membership": ["CP2-2026-10-05/R05"],
  "state": "SEMANTICALLY UNRESOLVED",
  "owner_rationale": "No PHASE 2 source records an answer. The Owner keeps the question open (D-51); this is a decision, not a source confirmation that the question is unresolved. Limitation: the status \"not answerable from Development data\" means that answering it is outside PHASE 2",
  "decision_refs": "D-51, D-54"},
 {
  "id": "H-12.CS-17.OUTCOME",
  "scope": "PREV",
  "recorded_status": "NOT_ASSESSABLE",
  "recorded_membership": ["CP2-2026-10-05/R05"],
  "state": "SEMANTICALLY UNRESOLVED",
  "owner_rationale": "No PHASE 2 source records an answer. The Owner keeps the question open (D-51); this is a decision, not a source confirmation that the question is unresolved. Limitation: the status \"not answerable from Development data\" means that answering it is outside PHASE 2",
  "decision_refs": "D-51, D-54"}]

ENTRY_ROWS = [
 {
  "item": "PEC-B-05",
  "source": "`docs/07-phase-1-handoff.md` §9 B (\"PHASE 2 MUST PRESERVE\")",
  "quote": "\"The eight [CHƯA CHỐT] groups stay open until decided at their PHASE (DEC-043).\"",
  "normalized": "not applicable (D-4)",
  "explanation": "reason: a governance obligation of the PHASE 2 Entry Contract, not a carry-forward item with a resolution state. Verification reference: the `[CHƯA CHỐT]` counts in the `governance` key of the evidence files that record counts (evidence 08 holds none), and gate C10",
  "destination": "counts before and after each PHASE 2 STEP (the document's validation column)",
  "decision_refs": "D-4, D-5, D-11, D-19, D-30, D-52; DEC-043; contract 2.2"},
 {
  "item": "PEC-B-07",
  "source": "same, §9 B",
  "quote": "\"DEC-028: the Holdout is separated first in PHASE 2 and sealed before any target-conditioned operation; it is opened exactly once in PHASE 4.\"",
  "normalized": "not applicable (D-4)",
  "explanation": "reason: a governance obligation, as PEC-B-05. Verification reference: gates C5 and C6",
  "destination": "\"STEP 2.9 closure matrix\" (contract 2.2)",
  "decision_refs": "D-4, D-5, D-11, D-19, D-30, D-52; DEC-028"},
 {
  "item": "PEC-B-10",
  "source": "same, §9 B",
  "quote": "\"DEC-041 and DEC-045: 20/80 split, 5-fold stratified CV on Development, seed 42.\"",
  "normalized": "not applicable (D-4)",
  "explanation": "reason: a governance obligation, as PEC-B-05. Verification reference: gates C2 and C5 and the split parameters recorded in evidence 09 (the key that holds them is not verified here)",
  "destination": "\"STEP 2.9 closure matrix\" (contract 2.2)",
  "decision_refs": "D-4, D-5, D-11, D-19, D-30, D-52; DEC-041, DEC-045"},
 {
  "item": "PEC-D-06",
  "source": "same, §9 D (\"PHASE 2 MUST REVALIDATE\")",
  "quote": "\"Split integrity after the split is created.\"",
  "normalized": "not applicable (D-4)",
  "explanation": "reason: an obligation to revalidate, not a carry-forward state. Verification reference: gates C2 and C5",
  "destination": "\"check the proportions, the folds and the seed\"",
  "decision_refs": "D-4, D-5, D-11, D-19, D-30, D-52; DEC-041"},
 {
  "item": "L4 (STEP 2.5)",
  "source": "contract 2.5 §R, row \"Pha B review findings\"",
  "quote": "\"L4 DEFERRED: one clause of the INST G24 (column names equal the requested list) is always true; not changed in STEP 2.5.\"",
  "normalized": "DEFERRED TO LATER PHASE (explanatory mapping, D-9); original label kept",
  "explanation": "the original label already reads \"DEFERRED\"; the destination is the impact evaluation in PHASE 3. The recorded line \"L4 to STEP 2.9\" is a request that STEP 2.9 record a status; it does not state that L4 is resolved. STEP 2.5 code and artifacts are unchanged",
  "destination": "contract 2.7 §M: \"L4 to STEP 2.9\"; D-5, D-9: impact evaluation in PHASE 3",
  "decision_refs": "D-5, D-9; R12-5"},
 {
  "item": "F-01 (STEP 2.6)",
  "source": "journal, entry \"2026-10-04 — STEP 2.6 — CLOSED (Owner-approved 2026-10-04)\"; contract 2.7 §M",
  "quote": "\"F-01, Low, DEFERRED: the whole-table M8 check `loan_customer_unique` does not reject a loan whose rows include a missing `SK_ID_CURR`. No effect on the data (`rows_null_key` 0 in both blocks). Not fixed in STEP 2.6; INST, POS, CARD and the shared validator are unchanged. It is left for a separate, Owner-approved clean-up.\"",
  "normalized": "DEFERRED TO LATER PHASE (explanatory mapping, D-9); original label kept",
  "explanation": "the destination stays as the Owner wrote it in D-9 and no final destination is chosen: PHASE 3 or a maintenance checkpoint is decided after the impact assessment. On 2026-10-15 a new Owner decision (D-55), which neither modifies nor replaces D-9, assigns the initial impact assessment to PHASE 3 (§J I). The source records \"No effect on the data (`rows_null_key` 0 in both blocks)\"; that statement does not close F-01",
  "destination": "\"impact assessment before deciding PHASE 3 vs maintenance checkpoint\" (D-9; this destination and the DEFERRED TO LATER PHASE mapping of D-9 are kept); the initial impact assessment is assigned to PHASE 3 by D-55, with its cases in §J I; source: \"a separate, Owner-approved clean-up\"; contract 2.7: \"deferred to a separate Owner-approved clean-up, not absorbed\"",
  "decision_refs": "D-5, D-9, D-55; R12-5"},
 {
  "item": "STEP 2.5 note",
  "source": "contract 2.7 §M, text after the table",
  "quote": "\"the STEP 2.5 §K note (Holdout counts derivable by subtraction) stays a note for PHASE 3\"",
  "normalized": "DEFERRED TO LATER PHASE (D-9); original label kept",
  "explanation": "contract 2.7 §M carries the note to PHASE 3; it holds an obligation for PHASE 3, a rule for publishing Development counts, so it is not `not applicable`. The constraint is kept in §J B. Source of the constraint, contract 2.5 §K: \"A Development row count of either table would expose the Holdout count by subtraction.\"",
  "destination": "\"PHASE 3\"",
  "decision_refs": "D-5, D-9; contract 2.7 §M"},
 {
  "item": "L1 (STEP 2.8)",
  "source": "`docs/15-quality-leakage-audit.md` line 5; journal 2026-10-10",
  "quote": "\"This package is PARTIAL. It holds the STEP 2.8 Pha A part only; the threshold part and the frozen feature contract do not exist yet. The STEP 2.7 contract `artifacts/feature_contract.json` stays the historical draft and is not modified.\"",
  "normalized": "not applicable (D-4, D-9, D-10)",
  "explanation": "reason: a historical note kept unchanged by Owner direction. It is not among the 64 of evidence 07, it is in no carry-forward table (among the review findings L1 to L7, contract 2.8 §O lists only L2 and L3), and no action or decision is pending. Basis: journal 2026-10-10; STEP 2.8 review report, finding L1 (\"Kept as the historical note\"). Tracked by: contract 2.8 §S, row \"Closure decisions\" (\"L1 kept as the historical Pha A note\"). This entry is not used to skip an item that is open",
  "destination": "unchanged",
  "decision_refs": "D-4, D-9, D-10, D-19, D-30, D-52; journal 2026-10-10"},
 {
  "item": "L2 (STEP 2.8)",
  "source": "contract 2.8 §O",
  "quote": "\"`validate` prints `PENDINGG26` for a pending gate (status column narrower than \"PENDING\") in `scripts/audit_features.py`\"",
  "normalized": "DEFERRED TO LATER PHASE (explanatory mapping, D-9); original label kept",
  "explanation": "the destination is a maintenance checkpoint, not a phase, and stays as recorded; no STEP is assigned. Changing the line changes the fingerprint checked by G26 (X5)",
  "destination": "\"Later maintenance checkpoint; exact STEP to be assigned by the Owner\"",
  "decision_refs": "D-5, D-9; contract 2.8 §O"},
 {
  "item": "L3 (STEP 2.8)",
  "source": "contract 2.8 §O",
  "quote": "\"The governance assertion of `test_freeze_and_refresh_write_evidence_without_fitting` no longer separates before and after, because it refreshes from the repository snapshot, now equal to the target\"",
  "normalized": "as L2",
  "explanation": "the destination stays as recorded; no STEP is assigned",
  "destination": "\"Later maintenance checkpoint; exact STEP to be assigned by the Owner\"",
  "decision_refs": "D-5, D-9; contract 2.8 §O"}]

DETERMINISM_RECORDS = [
 {
  "step": "STEP 2.1",
  "gate": "G14",
  "line": 853,
  "text": "| Gates | G1–G13, G15, G16, G18 PASS; G14 two builds (`PYTHONHASHSEED` 0 and 1) byte-identical with the canonical outputs; G17 `pytest` 50/50 |"},
 {
  "step": "STEP 2.2",
  "gate": "G19",
  "line": 940,
  "text": "| Gates | G1–G18, G20, G22, G23 PASS; G19 layers M, A and E PASS (`PYTHONHASHSEED` 0 and 1, canonical outputs); G21 `pytest` 89/89 |"},
 {
  "step": "STEP 2.3",
  "gate": "G18",
  "line": 1102,
  "text": "| Gates | G1–G17, G19, G21 PASS; G18 determinism (M, A, E) PASS; G20 `pytest` 155/155 |"},
 {
  "step": "STEP 2.4",
  "gate": "G20",
  "line": 1189,
  "text": "| Gates | G1–G19, G21, G23 PASS; G20 determinism (M, A, E) PASS; G22 `pytest` 251/251 |"},
 {
  "step": "STEP 2.5",
  "gate": "G20",
  "line": 1321,
  "text": "| Determinism | G20 PASS for INST (6 layers), PREV (5 layers) and STEP 2.4 (6 layers) |"},
 {
  "step": "STEP 2.6",
  "gate": "G20",
  "line": 1424,
  "text": "| Determinism | G20 PASS: M, A and E for POS and CARD, `PYTHONHASHSEED` 0 and 1 |"},
 {
  "step": "STEP 2.7",
  "gate": "A15.1",
  "line": 1534,
  "text": "| Determinism | A15.1 PASS: M, A and E for both tables, the contract, evidence and report; 88 s, peak 10.7 GB |"}]

HANDOFF_CONTRACT = "## J. PHASE 3 handoff contract (AG-3)\n\nBase: PHASE 2 plan §8, quoted. Text added to §8 is marked *Addition*. On 2026-10-15 the Owner approved A–F within the limits of G (D-52); A–F carry the label `[APPROVED, D-52; AG-3 SIGNED, D-59]`; G is an Owner decision of that date; I is the register decided in D-54 and D-55, with the wording of D-56. The final AG-3 sign-off was given on 2026-10-15 (D-59); it approves the content of §J, not its implementation.\n\n- **A. May use `[APPROVED, D-52; AG-3 SIGNED, D-59]`:** the Development loader, the frozen contract, the folds, the ablation tags.\n- **B. Must preserve `[APPROVED, D-52; AG-3 SIGNED, D-59]`:** sealing (DEC-051), DEC-029, the same-person limitation (DEC-050), the four\n  leakage statuses, the leakage threshold as an investigation gate only (DEC-054). *Addition (R12-4) `[APPROVED, D-52; AG-3 SIGNED, D-59]`:*\n  DEC-060 is an Owner-defined internal investigation trigger; it is not proof of leakage and not an industry or\n  regulatory threshold. *Addition (D-9) `[APPROVED, D-52; AG-3 SIGNED, D-59]`:* publishing a row count of a Development table can expose the Holdout count by subtraction (contract 2.5 §K: \"A Development row count of either table would expose the Holdout count by subtraction.\"); PHASE 3 needs a publication rule for such counts. *Addition (R12-4) `[APPROVED, D-52; AG-3 SIGNED, D-59]`:* the STEP 2.8 baseline ROC-AUC (approximately 0.777) is\n  historical evidence, not the official PHASE 3 model-comparison benchmark.\n- **C. Must not infer `[APPROVED, D-52; AG-3 SIGNED, D-59]`:** an audit record is not a licence to use a feature.\n- **D. Must revalidate `[APPROVED, D-52; AG-3 SIGNED, D-59]`:** SHA-256 of the feature table, the contract and `splits.json`. *Addition\n  `[APPROVED, D-52; AG-3 SIGNED, D-59]`:* \"the contract\" means the frozen contract of P7, not `artifacts/feature_contract.json`.\n- **E. Requires Owner decision `[APPROVED, D-52; AG-3 SIGNED, D-59]`:** items still open at closure (§G), and the open obligations of I.\n- **F. Constraints carried from the Owner directive of 2026-10-12 `[APPROVED, D-52; AG-3 SIGNED, D-59]` (addition, not in plan §8):** Python\n  3.12; seed 42 and five-fold Development CV (DEC-045, DEC-041); the B4 configuration belongs to the STEP 2.8\n  diagnostic baseline only; no Holdout use, model selection or tuning before PHASE 4 (DEC-028); `src/scoring/` pure,\n  with no I/O; FastAPI backend and Next.js frontend, no Streamlit.\n\n- **G. Limits approved by the Owner on 2026-10-15 (D-52):** the Development boundary is kept; no Holdout figure is published; PHASE 3 does not open the Holdout and does not use it to select, tune or evaluate a model, and its single opening stays in PHASE 4 (DEC-028); no model is described as meeting an industry or regulatory standard without evidence; no statement is made that the whole pipeline was reproduced from raw data (§E.3 part 4); items deferred to PHASE 3 or later keep their condition and scope: CF-365243 (PHASE 3, \"SEMANTIC NOT ASSERTED\" kept), CF-H-5.r4 component 2 (PHASE 3, fitting inside each fold-train under DEC-029 and OD27-09), CF-DCL-2 (a definition only if PHASE 5 or 7 needs one), L4 (impact evaluation in PHASE 3), F-01 (\"impact assessment before deciding PHASE 3 vs maintenance checkpoint\"), the STEP 2.5 note (PHASE 3, a publication rule for Development counts), L2 and L3 (\"Later maintenance checkpoint; exact STEP to be assigned by the Owner\").\n- **H. Items kept open at handoff:** the SEMANTICALLY UNRESOLVED items of §G.1.1 and §G.1.2 are open questions, not answered ones; PHASE 3 must not read their classification as a resolution.\n\n- **I. PHASE 3 open-obligations register (D-54, D-55, D-56).** This register lists work that still has to be done, with its condition and its completion criterion. It is kept apart from the status matrix of §G, and a row changes no state. No row assigns a phase that the sources or an Owner decision do not record, and no row states that a policy is decided when the source does not show it.\n\n  | ID or component | Kind | Action | Receiving phase | Condition or dependency | Completion criterion | Current status | Source and evidence limit |\n  |---|---|---|---|---|---|---|---|\n  | CF-H-6.r4 (one component) | work obligation | Before fitting, check whether a PHASE 3 model uses a feature built from the affected columns (unexpected positive values, extreme lower bounds). If one is used, settle its handling before the feature is used, under OD27-10 (a clip parameter fitted in fold-train, or an Owner-approved domain rule) and the limits of B and G. If none is used, record the check and its scope (models, feature sets and columns checked) | PHASE 3 (D-55) | before fitting; the related meanings (CF-H-8.D2, CF-H-8.D5, CF-H-8.D8) stay SEMANTICALLY UNRESOLVED and are not answered by this task | for each used affected feature, a handling decision recorded before its use; otherwise a recorded check, with its scope, showing that no affected feature is used | SEMANTICALLY UNRESOLVED (D-51); obligation open | contract 2.7 OD27-10 (\"No clipping in PHASE 2. Any clipping parameter is fitted in fold-train or set by an Owner-approved domain rule in the phase that uses it\"); evidence 07 H-6.r4. OD27-10 names no ID; no clip policy is stated as decided for this ID |\n  | CF-NA component 2 | work obligation | Ensure that `SK_ID_CURR` is not used as a predictor in any PHASE 3 feature set unless an Owner eligibility decision for its four NOT_ASSESSABLE assessments (CS-14.C1 and CS-16.C1, AVAILABILITY and OUTCOME) has been recorded first | PHASE 3 (D-55) | every PHASE 3 feature set and model; contract 2.3 classes `SK_ID_CURR` as `kind = key` | for every PHASE 3 feature set, a recorded check that `SK_ID_CURR` is not a predictor, or an Owner eligibility decision recorded before such use | SEMANTICALLY UNRESOLVED (D-51); obligation open | contract 2.3; frozen contract entry `SK_ID_CURR`; evidence 15 `eligibility`. The missing eligibility assessments are not stated as done |\n  | CF-QUESTIONS subitems H-12.CS-03.AVAILABILITY, H-12.CS-06.OUTCOME, H-12.CS-13.AVAILABILITY | work obligation | For each subitem, document the scope that its historical STEP 1.7 status covers, what that status can and cannot show, and the limits on using it: H-12.CS-03.AVAILABILITY (NO_SIGNAL_OBSERVED for all six constituents, within the scope of STEP 1.7 only); H-12.CS-06.OUTCOME (NOT_ASSESSABLE 4, SIGNAL_NOT_EXCLUDED 1); H-12.CS-13.AVAILABILITY (NOT_ASSESSABLE 1, NO_SIGNAL_OBSERVED 1). The question texts are consistent with these statuses, and differing constituent statuses are not a conflict in themselves; the work is a review of permitted documentary sources, not the resolution of a conflict (D-56). It is done before the result of any of them is used for a feature-eligibility decision or a risk conclusion. The PHASE 3 implementing work performs the review and records statuses, scope and limits; the Owner decides the final interpretation and any eligibility or feature-use decision | PHASE 3 (D-55; wording D-56) | permitted documentary sources only (committed evidence, contracts and the decision log). Evidence 15 records these questions as not answerable from Development data, so no data analysis is done to answer them; any further data analysis needs a separate Owner decision that states its scope, the permitted data and its purpose. No Holdout access; no rerun of a forbidden process; the historical statuses are kept, none is chosen to represent the others, and NO_SIGNAL_OBSERVED is not read as evidence that no leakage exists. The CP2 eligibility decisions of 2026-10-05 (R01 for H-12.CS-03.AVAILABILITY; E03 and R03 for H-12.CS-06.OUTCOME) are not reopened, invalidated or re-evaluated by this work, and clarifying a historical status does not by itself change them; a CP2 decision is reopened only by a separate Owner decision with its own ID, scope and reason | for each subitem, a recorded note that states at least: the sources used; the status of each constituent; the scope that status covers; its limits; the consequence for using the result (feature eligibility, risk conclusion); and the Owner decision still needed. The Owner then decides the interpretation before such use. If the evidence is not enough, the note states what cannot be concluded, why, and which Owner decision is needed, and the subitem stays SEMANTICALLY UNRESOLVED | SEMANTICALLY UNRESOLVED (D-51, D-54); obligation open | evidence 06 `candidate_summaries` (`constituents_by_status`, `phase2_question`); evidence 15 `carry_forward` (\"OPEN — not answerable from Development data; recorded per question\"); §G.1.7 |\n  | F-01 (STEP 2.6) | work obligation on a deferred item | Carry out an initial impact assessment of the gap in the whole-table M8 check `loan_customer_unique` (a loan whose rows include a missing `SK_ID_CURR` is not rejected), on the data and on model decisions. The PHASE 3 implementing work performs the assessment (D-55); the Owner decides any remedy and whether the remaining tracking moves to a maintenance checkpoint | PHASE 3 (D-55, a new Owner decision that neither modifies nor replaces D-9) | D-9 keeps the destination \"impact assessment before deciding PHASE 3 vs maintenance checkpoint\"; the source statement of no effect on the data does not close F-01 | three cases are kept apart: (1) not yet assessed: the obligation stays open; (2) the recorded assessment finds no effect on the data or on model decisions: the report is recorded, and the Owner is asked to decide whether the remaining tracking moves to a maintenance checkpoint; (3) the recorded assessment finds an effect: its scope and impact are recorded, and the Owner decides the remedy before any affected decision or result is used. F-01 is not closed because the source states no effect on the data | DEFERRED TO LATER PHASE, explanatory mapping (D-9); obligation open; cases clarified on 2026-10-15 with D-56 (§S) | journal 2026-10-04 (\"No effect on the data (`rows_null_key` 0 in both blocks)\"); contract 2.7 §M |\n  | CF-H-5.r4 component 2 | deferred item (DLP) with work | Fit imputers and encoders, including the category vocabulary, inside each fold-train | PHASE 3 | DEC-029; OD27-09 | the PHASE 3 pipeline records that every imputer and encoder is fitted inside the fold-train | DEFERRED TO LATER PHASE (D-29); obligation open | DEC-029; contract 2.7 OD27-09. DEFERRED TO LATER PHASE records the destination, not completed work |\n  | CF-365243 (one component) | deferred item (DLP) with work | Decide how the value 365243 is handled in PHASE 3 preprocessing, without asserting its meaning | PHASE 3 | \"SEMANTIC NOT ASSERTED\" is kept | a recorded PHASE 3 handling decision | DEFERRED TO LATER PHASE (D-5); obligation open | contract 2.7 §M (\"DEFERRED TO PHASE 3 + SEMANTIC NOT ASSERTED\"); journal 2026-10-05 (S-A) |\n  | STEP 2.5 note | deferred item (DLP) with work | Set a rule for publishing Development row counts, so that no Holdout count can be derived by subtraction | PHASE 3 | before any Development row count of a table is published | a recorded publication rule | DEFERRED TO LATER PHASE (D-9); obligation open | contract 2.5 §K; contract 2.7 §M; B |\n  | L4 (STEP 2.5) | deferred item (DLP) with work | Evaluate the impact of the always-true clause of INST G24 (column names equal the requested list) | PHASE 3 | STEP 2.5 code and artifacts are unchanged | a recorded impact evaluation | DEFERRED TO LATER PHASE, explanatory mapping (D-9); obligation open | contract 2.5 §R; contract 2.7 §M (\"L4 to STEP 2.9\"); D-9 |\n\n  Kinds of items at handoff, kept apart:\n\n  1. **Open questions without a work item:** the SEMANTICALLY UNRESOLVED components of §G.1.1, §G.1.2 and §G.1.7 that are not rows of this register. They stay open; PHASE 3 must not read them as answered (H), and their constraints are in B and C.\n  2. **Work obligations:** the rows of kind \"work obligation\" above.\n  3. **Completed decisions without a PHASE 3 work item:** RESOLVED (CF-N2, CF-THRESHOLD); the HANDLING RESOLVED components (CF-DCL-4; component 2 of CF-H-4.r1, CF-H-4.r2 and CF-SNE; component 1 of CF-M-3 and CF-M-4); the covered component 1 of CF-H-11.IDENTICAL_ROWS. None of them states that a semantic question of its ID is answered. CF-SAME-PERSON is an ACCEPTED LIMITATION whose recorded destination is later governance and reporting (PHASE 4, 11), not PHASE 3.\n  4. **Deferred items with a condition:** the rows of kind \"deferred item (DLP) with work\" above; CF-DCL-2 (a definition only if PHASE 5 or 7 needs one); L2 and L3 (\"Later maintenance checkpoint; exact STEP to be assigned by the Owner\").\n\n  CF-H-7.r2 is not a PHASE 3 item: it is an ACCEPTED LIMITATION with destination PHASE 4 (D-63).\n\n**Source of the baseline figure.** The approximate figure in B is explanatory text and is not a source of truth. Evidence\n16 takes the official value from `docs/evidence/15-quality-leakage-audit/threshold/evidence.json`, key\n`threshold.baseline_observation.mean_5fold_development_roc_auc` (the same value is under `metrics.mean`), recorded as\nREUSED with the SHA-256 of that file. No figure is typed into the script or into evidence 16."

if __name__ == "__main__":
    raise SystemExit(main())
