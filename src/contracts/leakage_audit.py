from __future__ import annotations

import re
from collections import Counter

from src import config
from src.contracts.feature_contract import LEAKAGE_STATUSES, NO_STATUS, NOT_APPLICABLE

RECORD_FIELDS = (
    "feature", "source_columns", "step17_assessments", "phase2_evidence", "finding", "status_source",
    "owner_decision_ref",
)
STATUS_SOURCE = "STEP 1.7"
FINDING = ("STEP 1.7 statuses carried verbatim; no PHASE 2 verdict. "
           "Eligibility is decided at STEP 2.8 (DEC-054).")
FORBIDDEN_WORDS = re.compile(r"\b(SAFE|UNSAFE|KEEP|DROP)\b", re.I)
# Column sets of set-level constituents, by candidate.
COLUMN_SET_KEYS = {"CS-15": "cs15_column_set"}


def _candidate(constituent_id: str) -> str:
    return constituent_id.rsplit(".", 1)[0]


def application_assessments(evidence06: dict, table: str = config.APPLICATION_TABLE) -> dict:
    constituents = {c["constituent_id"]: c for c in evidence06["constituents"] if c["table"] == table}
    feature, block = {}, {}
    for a in evidence06["assessments"]:
        c = constituents.get(a["constituent_id"])
        if c is None:
            continue
        item = {"assessment_id": a["assessment_id"], "constituent_id": a["constituent_id"],
                "dimension": a["dimension"], "status": a["leakage_assessment_status"]}
        if c["column_set"]:
            if c["candidate_id"] not in COLUMN_SET_KEYS:
                raise ValueError(f"no column set recorded for {c['constituent_id']}")
            record = block.setdefault(c["constituent_id"], {
                "constituent_id": c["constituent_id"],
                "columns": list(evidence06[COLUMN_SET_KEYS[c["candidate_id"]]]["columns"]),
                "assessments": [],
            })
            record["assessments"].append({k: item[k] for k in ("assessment_id", "dimension", "status")})
        else:
            feature.setdefault(c["column"], []).append(item)
    return {"feature": feature, "block": list(block.values())}


def feature_leakage(assessments: dict, column: str, kind: str):
    if kind == "label":
        return NOT_APPLICABLE
    return {
        "direct": [dict(a) for a in assessments["feature"].get(column, [])] or NO_STATUS,
        "block_references": [b["constituent_id"] for b in assessments["block"] if column in b["columns"]],
    }


def coverage(assessments: dict, entries: list, block_records: list) -> dict:
    expected = [a["assessment_id"] for items in assessments["feature"].values() for a in items]
    expected += [a["assessment_id"] for b in assessments["block"] for a in b["assessments"]]
    feature_level = [a["assessment_id"] for e in entries if isinstance(e["leakage"], dict)
                     and isinstance(e["leakage"]["direct"], list) for a in e["leakage"]["direct"]]
    block_level = [a["assessment_id"] for b in block_records for a in b["assessments"]]
    seen = Counter(feature_level + block_level)
    return {
        "expected": len(expected),
        "feature_level": len(feature_level),
        "block_level": len(block_level),
        "missing": sorted(set(expected) - set(seen)),
        "duplicated": sorted(k for k, n in seen.items() if n > 1),
    }


def records_from_step17(assessments: dict, columns: list, decision_refs: dict, phase2_evidence: str) -> list:
    records = []
    for column in columns:
        items = assessments["feature"].get(column, [])
        refs = {decision_refs[_candidate(a["constituent_id"])] for a in items
                if _candidate(a["constituent_id"]) in decision_refs}
        if not refs:
            continue
        records.append({
            "feature": column,
            "source_columns": [column],
            "step17_assessments": [{k: a[k] for k in ("assessment_id", "dimension", "status")} for a in items],
            "phase2_evidence": phase2_evidence,
            "finding": FINDING,
            "status_source": STATUS_SOURCE,
            "owner_decision_ref": "; ".join(sorted(refs)),
        })
    return records


def _strings(value):
    if isinstance(value, str):
        yield value
    elif isinstance(value, dict):
        for v in value.values():
            yield from _strings(v)
    elif isinstance(value, list):
        for v in value:
            yield from _strings(v)


def validate(records: list, assessments: dict) -> list:
    problems = []
    recorded = {r.get("feature") for r in records}
    for r in records:
        name = r.get("feature")
        if tuple(r) != RECORD_FIELDS:
            problems.append(f"{name}: fields are not the audit fields in order")
            continue
        if r["finding"] != FINDING:
            problems.append(f"{name}: finding is not the fixed wording")
        if any(FORBIDDEN_WORDS.search(s) for s in _strings(r)):
            problems.append(f"{name}: a verdict word appears in the record")
        if r["status_source"] != STATUS_SOURCE or not r["owner_decision_ref"]:
            problems.append(f"{name}: status source or decision reference missing")
        expected = [{k: a[k] for k in ("assessment_id", "dimension", "status")}
                    for a in assessments["feature"].get(name, [])]
        if r["step17_assessments"] != expected:
            problems.append(f"{name}: assessments differ from STEP 1.7")
        if any(a["status"] not in LEAKAGE_STATUSES for a in r["step17_assessments"]):
            problems.append(f"{name}: unknown status")
    for column, items in assessments["feature"].items():
        if any(a["status"] == "SIGNAL_NOT_EXCLUDED" for a in items) and column not in recorded:
            problems.append(f"{column}: SIGNAL_NOT_EXCLUDED without an audit record")
    return problems


DERIVED_DECISION_REF = "DEC-058"


def table_assessments(evidence06: dict, tables: tuple) -> dict:
    constituents = {c["constituent_id"]: c for c in evidence06["constituents"]
                    if c["table"] in tables and not c["column_set"]}
    found = {}
    for a in evidence06["assessments"]:
        c = constituents.get(a["constituent_id"])
        if c is not None:
            found.setdefault(f"{c['table']}:{c['column']}", []).append({
                "assessment_id": a["assessment_id"], "constituent_id": a["constituent_id"],
                "dimension": a["dimension"], "status": a["leakage_assessment_status"]})
    return found


def inherited_leakage(by_column: dict, source_columns: list) -> dict:
    direct = [dict(a) for column in source_columns for a in by_column.get(column, [])]
    return {"direct": direct or NO_STATUS, "block_references": []}


def structural_provenance(by_column: dict, grain_keys: list) -> list:
    return [{"key": key, "role": role, "assessments": [dict(a) for a in by_column.get(key, [])]}
            for key, role in grain_keys]


def inheritance_coverage(by_column: dict, entries: list, structural: list) -> dict:
    expected = sorted(a["assessment_id"] for items in by_column.values() for a in items)
    feature_level = {a["assessment_id"] for e in entries if isinstance(e["leakage"], dict)
                     and isinstance(e["leakage"]["direct"], list) for a in e["leakage"]["direct"]}
    block_level = {a["assessment_id"] for s in structural for a in s["assessments"]}
    verbatim = {a["assessment_id"]: a for items in by_column.values() for a in items}
    recorded = [a for e in entries if isinstance(e["leakage"], dict) and isinstance(e["leakage"]["direct"], list)
                for a in e["leakage"]["direct"]] + [a for s in structural for a in s["assessments"]]
    return {
        "expected": len(expected),
        "feature_level": len(feature_level),
        "block_level": len(block_level),
        "missing": sorted(set(expected) - feature_level - block_level),
        "altered": sorted({a["assessment_id"] for a in recorded if verbatim.get(a["assessment_id"]) != a}),
    }


def derived_records(entries: list, phase2_evidence: str) -> list:
    records = []
    for e in entries:
        direct = e["leakage"]["direct"] if isinstance(e["leakage"], dict) else []
        if isinstance(direct, list) and any(a["status"] == "SIGNAL_NOT_EXCLUDED" for a in direct):
            records.append({
                "feature": e["name"],
                "source_columns": list(e["source_columns"]),
                "step17_assessments": [{k: a[k] for k in ("assessment_id", "dimension", "status")} for a in direct],
                "phase2_evidence": phase2_evidence,
                "finding": FINDING,
                "status_source": STATUS_SOURCE,
                "owner_decision_ref": DERIVED_DECISION_REF,
            })
    return records


def validate_derived(records: list, entries: list) -> list:
    problems = []
    by_name = {e["name"]: e for e in entries}
    required = {r["feature"] for r in derived_records(entries, "")}
    names = [r.get("feature") for r in records]
    recorded = set(names)
    for name in sorted(required - recorded):
        problems.append(f"{name}: SIGNAL_NOT_EXCLUDED input without an audit record")
    for name in sorted(recorded - required, key=str):
        known = "not a contract feature" if name not in by_name else "has no SIGNAL_NOT_EXCLUDED input"
        problems.append(f"{name}: audit record for a feature that {known}")
    for name in sorted({n for n in names if names.count(n) > 1}, key=str):
        problems.append(f"{name}: more than one audit record")
    for r in records:
        name = r.get("feature")
        if name not in by_name:
            continue
        if tuple(r) != RECORD_FIELDS:
            problems.append(f"{name}: fields are not the audit fields in order")
            continue
        if r["finding"] != FINDING or r["status_source"] != STATUS_SOURCE or not r["owner_decision_ref"]:
            problems.append(f"{name}: fixed wording, status source or decision reference differs")
        if any(FORBIDDEN_WORDS.search(s) for s in _strings(r)):
            problems.append(f"{name}: a verdict word appears in the record")
        entry = by_name.get(name)
        direct = entry["leakage"]["direct"] if entry and isinstance(entry["leakage"], dict) else []
        expected = [{k: a[k] for k in ("assessment_id", "dimension", "status")} for a in direct] \
            if isinstance(direct, list) else []
        if r["step17_assessments"] != expected:
            problems.append(f"{name}: assessments differ from the inherited provenance")
    return problems
