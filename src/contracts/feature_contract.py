from __future__ import annotations

import re

from src import config

FIELDS = (
    "name", "order", "dtype", "categories", "kind", "source_tables", "source_columns", "transform_ref",
    "grain_path", "ablation_groups", "leakage", "missing_semantics", "is_raw_input", "derived_from",
)
KINDS = ("key", "label", "predictor")
DTYPES = ("int64", "double", "string")
MISSING_SEMANTICS = ("UNRESOLVED", "NOT_APPLICABLE")
ABLATION_GROUPS = ("A", "B", "C", "D")
# Transform name -> source of its parameters.
TRANSFORMS = {"identity": "NONE"}
LEAKAGE_STATUSES = ("NO_SIGNAL_OBSERVED", "SIGNAL_OBSERVED", "SIGNAL_NOT_EXCLUDED", "NOT_ASSESSABLE")
NO_STATUS = "NO LEAKAGE STATUS FROM STEP 1.7"
NOT_APPLICABLE = "NOT_APPLICABLE"
ASSESSMENT_KEYS = ("assessment_id", "constituent_id", "dimension", "status")
CONSTITUENT_ID = re.compile(r"^CS-\d{2}\.C\d+$")
EXCLUDED_SOURCE_COLUMNS = {c: "fairness audit only; never a predictor" for c in config.FAIRNESS_ONLY_COLUMNS}


def _leakage_problems(name: str, kind: str, leakage) -> list:
    if kind == "label":
        return [] if leakage == NOT_APPLICABLE else [f"{name}: label leakage must be {NOT_APPLICABLE}"]
    if not isinstance(leakage, dict) or set(leakage) != {"direct", "block_references"}:
        return [f"{name}: leakage must hold direct and block_references"]
    problems = []
    direct, refs = leakage["direct"], leakage["block_references"]
    if direct != NO_STATUS:
        if not isinstance(direct, list) or not direct:
            problems.append(f"{name}: direct must be a non-empty list or {NO_STATUS!r}")
        else:
            for a in direct:
                if not isinstance(a, dict) or tuple(a) != ASSESSMENT_KEYS:
                    problems.append(f"{name}: malformed assessment {a}")
                elif a["status"] not in LEAKAGE_STATUSES:
                    problems.append(f"{name}: unknown status {a['status']!r}")
            ids = [a.get("assessment_id") for a in direct if isinstance(a, dict)]
            if len(ids) != len(set(ids)):
                problems.append(f"{name}: duplicated assessment")
    if not isinstance(refs, list) or not all(isinstance(r, str) and CONSTITUENT_ID.match(r) for r in refs):
        problems.append(f"{name}: block_references must be a list of assessment IDs")
    return problems


def validate(entries: list) -> list:
    problems = []
    names = [e.get("name") for e in entries]
    if len(names) != len(set(names)):
        problems.append("duplicated feature name")
    if [e.get("order") for e in entries] != list(range(len(entries))):
        problems.append("order is not contiguous from 0")
    kinds = [e.get("kind") for e in entries]
    if kinds.count("key") != 1 or kinds.count("label") != 1:
        problems.append("a block needs exactly one key and one label")
    for e in entries:
        name = e.get("name")
        if tuple(e) != FIELDS:
            problems.append(f"{name}: fields are not the 14 contract fields in order")
            continue
        if name in EXCLUDED_SOURCE_COLUMNS:
            problems.append(f"{name}: excluded source column")
        if e["dtype"] not in DTYPES:
            problems.append(f"{name}: dtype {e['dtype']!r}")
        if e["categories"] is not None:
            problems.append(f"{name}: categories must be null")
        if e["kind"] not in KINDS:
            problems.append(f"{name}: kind {e['kind']!r}")
        if not e["source_tables"] or not e["source_columns"]:
            problems.append(f"{name}: source tables and columns required")
        if e["transform_ref"] not in TRANSFORMS:
            problems.append(f"{name}: transform {e['transform_ref']!r}")
        if not e["grain_path"]:
            problems.append(f"{name}: grain path required")
        if not e["ablation_groups"] or not set(e["ablation_groups"]) <= set(ABLATION_GROUPS):
            problems.append(f"{name}: ablation groups {e['ablation_groups']}")
        expected_missing = "UNRESOLVED" if e["kind"] == "predictor" else NOT_APPLICABLE
        if e["missing_semantics"] != expected_missing:
            problems.append(f"{name}: missing semantics {e['missing_semantics']!r}")
        if e["is_raw_input"] is True:
            if e["derived_from"] != [] or e["transform_ref"] != "identity":
                problems.append(f"{name}: a raw input needs the identity transform and no derivation")
        elif e["is_raw_input"] is False:
            if not e["derived_from"]:
                problems.append(f"{name}: a derived feature needs derived_from")
        else:
            problems.append(f"{name}: is_raw_input must be a boolean")
        problems += _leakage_problems(name, e["kind"], e["leakage"])
    return problems
