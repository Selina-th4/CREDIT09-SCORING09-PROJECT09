import argparse
import ast
import os
import platform
import subprocess
import sys
import tempfile
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402
import pyarrow as pa  # noqa: E402
import pyarrow.compute as pc  # noqa: E402
import pyarrow.parquet as pq  # noqa: E402

from src import config  # noqa: E402
from src.contracts import feature_contract as fc  # noqa: E402
from src.features import assemble  # noqa: E402
from src.loading import RAW_FILE_SPECS, sha256_of, verify_raw_data  # noqa: E402
from src.paths import DATA_RAW, PROJECT_ROOT  # noqa: E402
from src.pipeline import evidence as ev  # noqa: E402
from src.pipeline import regression as rg  # noqa: E402
from src.pipeline import splits  # noqa: E402
from src.pipeline.regression import (  # noqa: E402
    APPLICATION_EVIDENCE_REL, HANDOFF_EVIDENCE_REL, VERDICT_PASS, VERDICT_STOP, governance_counts)
from src.pipeline.staging import PARQUET_OPTIONS  # noqa: E402

STEP = "STEP 2.7"
ID = config.ID_COLUMN
BLOCKS = assemble.BLOCKS
LEAKAGE_EVIDENCE_REL = Path("docs/evidence/06-leakage-evidence/evidence.json")
STAGING_EVIDENCE_REL = Path("docs/evidence/08-input-staging/evidence.json")
BUREAU_EVIDENCE_REL = Path("docs/evidence/11-bureau-aggregation/evidence.json")
PACKAGE_12 = Path("docs/evidence/12-previous-installments-aggregation")
PREVIOUS_EVIDENCE_REL = PACKAGE_12 / "previous/evidence.json"
INSTALLMENTS_EVIDENCE_REL = PACKAGE_12 / "installments/evidence.json"
POS_CARD_EVIDENCE_REL = Path("docs/evidence/13-pos-card-aggregation/evidence.json")
EVIDENCE_REL = Path("docs/evidence/14-feature-assembly/evidence.json")
REPORT_REL = Path("docs/14-feature-assembly.md")
DEV_REL = Path("data/processed/feature_table.parquet")
CONTRACT_REL = splits.artifact_paths()[0].parent / "feature_contract.json"
APPLICATION_TABLE = "application_train.csv"
# Where each block's record and contract entries sit in its evidence; None means the evidence holds one block.
SOURCES = {
    "application": (APPLICATION_EVIDENCE_REL, None),
    "bureau": (BUREAU_EVIDENCE_REL, "bureau"),
    "bureau_balance": (BUREAU_EVIDENCE_REL, "bureau_balance"),
    "previous": (PREVIOUS_EVIDENCE_REL, "previous"),
    "installments": (INSTALLMENTS_EVIDENCE_REL, "installments"),
    "pos": (POS_CARD_EVIDENCE_REL, "pos"),
    "card": (POS_CARD_EVIDENCE_REL, "card"),
}
SOURCE_TABLES = ("application_train.csv", "bureau.csv", "bureau_balance.csv", "previous_application.csv",
                 "installments_payments.csv", "POS_CASH_balance.csv", "credit_card_balance.csv")
SECOND_SEED = 7

PINS = {
    "docs/evidence/02-khao-sat-bureau/evidence.json":
        "b8d8ecb17b44b364880c3270ec5297f65d47e0d72ebc0c2a9d70321e8dfa7db8",
    "docs/evidence/03-khao-sat-previous/evidence.json":
        "b9348465daa2b73761406681f5f09b80f8a7c6d147a65c13afcca6f0ef847cb2",
    "docs/evidence/04-khao-sat-pos-card/evidence.json":
        "1146b795792ca5f59ccd15dad12ca754332d78446703cb1f23d2f4e48a2576ce",
    "docs/evidence/05-temporal-semantics/evidence.json":
        "6f5e4b271ef441ea3d1b6965fffcee1668bb8b2feca577757ed18d036f2d9983",
    LEAKAGE_EVIDENCE_REL.as_posix(): "ecde38cc8b1578d894dc8b83a8c8e0e9fa5b2e9ba3ec50ca7ba58df18988be0d",
    HANDOFF_EVIDENCE_REL.as_posix(): rg.HANDOFF_EVIDENCE_SHA256,
    STAGING_EVIDENCE_REL.as_posix(): "d8ce45e401931142080d2cbdfc9eb1e816a2ebce5e946c1a2a96a9fdf8d8668a",
    splits.SEAL_EVIDENCE_REL.as_posix(): "a08e2708d85a6d4fd1f81d7ab402eb8ee647c6eefa49441f1f79acd4d3973508",
    APPLICATION_EVIDENCE_REL.as_posix(): "fc949385e0d41797e7c7b8c7a8888cdbde3a1b305f005d5185d63e9232be2b83",
    BUREAU_EVIDENCE_REL.as_posix(): "c4b62e2cee4a0bce398a075dfb32f04ff083db877d1350f8f0b6cfcab2888bdb",
    rg.MANIFEST_REL.as_posix(): rg.MANIFEST_SHA256,
    PREVIOUS_EVIDENCE_REL.as_posix(): "156c4ec32650f6b833990587cd20a4866c47ce9932f472c38dbe45a0db1e8061",
    INSTALLMENTS_EVIDENCE_REL.as_posix(): "a98da3d4a33a51d27744ce2ceb82d825dbd220104c9eec917f2e72e0a6a700e4",
    (PACKAGE_12 / "evidence.json").as_posix(): "627d7200dd9a29f8830cbe1d112fd317649c1f16593354c9d82e6b73a9d75cc9",
    POS_CARD_EVIDENCE_REL.as_posix(): "e14bdc1e05abc7e816fc3904f2f893493cd594bacc0ea28075c142c1df4b610f",
}
EXPECTED_GOVERNANCE = (59, 11, 8)
EXPECTED_DEVELOPMENT_ROWS = 246_008
EXPECTED_COLUMNS = 508
EXPECTED_PREDICTORS = 506
EXPECTED_ASSESSMENTS = 80
EXPECTED_AUDIT_RECORDS = 19
EXPECTED_ABLATION = {"A": 393, "B": 410, "C": 489, "D": 506}
# Ablation groups of each block, from the four configurations of the seven-table ablation.
EXPECTED_GROUPS = {"application": ["A", "B", "C", "D"], "bureau": ["A", "B", "C", "D"],
                   "bureau_balance": ["B", "D"], "previous": ["A", "B", "C", "D"],
                   "installments": ["A", "B", "C", "D"], "pos": ["C", "D"], "card": ["C", "D"]}
SAME_PERSON = ("Different `SK_ID_CURR` values cannot be assumed to represent different real-world persons beyond what "
               "the available dataset evidence can establish; same-person leakage across `SK_ID_CURR` is not claimed "
               "to be solved.")
POLICIES = {
    "categories": ("Null for every column. No category vocabulary is fitted on Development or taken from the Holdout; "
                   "vocabularies are produced inside the PHASE 3 preprocessing pipeline, fitted in fold-train."),
    "clip": ("No clipping in PHASE 2. Any clipping parameter is fitted in fold-train or set by an Owner-approved "
             "domain rule in the phase that uses it."),
    "missing_semantics": ("Vocabulary UNRESOLVED, NOT_APPLICABLE, NO_SOURCE_ROWS. Raw application predictors are "
                          "UNRESOLVED; derived int64 columns are NOT_APPLICABLE and never missing; derived double "
                          "columns are NO_SOURCE_ROWS. Nothing is filled."),
    "value_365243": ("Kept unchanged in PHASE 2 with no meaning asserted. Any treatment is decided in PHASE 3 with "
                     "Owner approval, inside the preprocessing pipeline, fitted in fold-train where it depends on "
                     "data and never on the Holdout."),
    "excluded": "CODE_GENDER stays in the separate fairness artifact and is never a predictor.",
    "fitted_parameters": ("This contract does not close the data-derived decisions: the leakage threshold value "
                          "belongs to STEP 2.8; fitted preprocessing parameters, any fitted category vocabulary and "
                          "any approved 365243 treatment belong to PHASE 3."),
}
CARRY_FORWARD = [
    {"item": "CF-M-3", "status": "HANDLING RESOLVED + SEMANTIC CAUSE UNRESOLVED",
     "note": "37,422 SK_ID_PREV (loans) absent from previous_application stay in the POS block; M-5 = 0",
     "destination": "STEP 2.9 closure"},
    {"item": "CF-M-4", "status": "HANDLING RESOLVED + SEMANTIC CAUSE UNRESOLVED",
     "note": "11,372 SK_ID_PREV (accounts) absent from previous_application stay in the CARD block; M-6 = 0",
     "destination": "STEP 2.9 closure"},
    {"item": "CF-365243", "status": "DEFERRED TO PHASE 3 + SEMANTIC NOT ASSERTED",
     "note": "value kept unchanged in every block", "destination": "PHASE 3"},
    {"item": "CF-THRESHOLD", "status": "DECISION LOCATION RESOLVED, VALUE DEFERRED TO STEP 2.8",
     "note": "decided from Development evidence only", "destination": "STEP 2.8"},
    {"item": "CF-N2", "status": "RESOLVED", "note": "STEP 2.1 evidence under DEC-049",
     "destination": "STEP 2.9 closure record"},
    {"item": "CF-SAME-PERSON", "status": "ACCEPTED LIMITATION (DEC-050)", "note": "limitation carried verbatim",
     "destination": "later governance and reporting"},
    {"item": "CF-DCL-2", "status": "DEFERRED / NOT DEFINED IN STEP 2.7", "note": "no ranking or importance",
     "destination": "STEP 2.9, and PHASE 5 or 7 if needed"},
]

NOTES = {
    "candidate": ("Every predictor of the assembled table is a CANDIDATE built by an earlier block. Assembly changes "
                  "no value and adds no feature. A candidate is not an eligible feature (STEP 2.8 audit and threshold) "
                  "and not a model predictor (chosen in PHASE 3); no final feature count is fixed."),
    "assembly": ("The seven blocks are sorted by `SK_ID_CURR` and their key arrays must equal the members of the "
                 "partition exactly; their columns are then placed side by side: the key, the label and the "
                 "application predictors, followed by the predictors of bureau, bureau_balance, previous, "
                 "installments, pos and card in their recorded contract order. There is no join, no cast, no fill "
                 "and no computation on any value."),
    "oracle": ("An independent pandas implementation left-merges every block onto a spine of member keys with a "
               "one-to-one validation; its result must equal the assembled table bit for bit."),
    "contract": ("The feature contract holds the fourteen fields of every column, copied from the block evidence "
                 "with only `order` renumbered, and a file-level header. The application key entry is the single "
                 "key entry; the key entries of the other blocks are kept verbatim in the header. The contract "
                 "states policies; it holds no fitted value."),
    "provenance": ("Feature-level leakage fields are copied verbatim. The block-level and structural provenance, the "
                   "coverage records and the audit-record features of every block evidence are kept verbatim in the "
                   "header. Evidence 11 records the two `bureau_balance.csv:MONTHS_BALANCE` assessments at both "
                   "levels; that closed record is reproduced as recorded. No leakage conclusion is drawn; "
                   "eligibility is decided in STEP 2.8."),
    "holdout_boundary": ("The Holdout table is assembled inside the access-controlled function of the split module, "
                         "from sealed blocks whose bytes equal their recorded hashes, with the same assembly function "
                         "as Development. Only booleans, hashes, the path and the column names leave it. No Holdout "
                         "identifier, value, label or statistic is recorded, and no Holdout row count."),
    "seal_order": ("Both partitions are assembled compare-only first. Every Development, contract, provenance, scan "
                   "and governance check runs on that candidate; only then is the sealed table written, or an "
                   "existing seal confirmed byte for byte and never replaced. The Development table, the contract "
                   "file, the evidence and this report follow."),
    "same_person": SAME_PERSON,
    "scan_limit": ("The no-fit and access scans are defense in depth: they detect named calls, imports and literals, "
                   "not behaviour built at runtime by other means."),
}

NO_FIT_CALLS = {"fit", "fit_transform", "transform", "fillna", "interpolate", "replace", "clip", "quantile", "median",
                "std", "get_dummies", "drop_duplicates", "cast", "astype"}
AGGREGATION_CALLS = {"groupby", "group_by", "agg", "aggregate", "pivot", "pivot_table", "crosstab", "merge"}
BOUNDARY_FUNCTIONS = ("assemble_sealed", "_settle_sealed")
BOUNDARY_CALLEES = ("_verified_membership", "canonical_problems", "canonical_sha256", "_parquet_bytes", "_place",
                    "_settle_sealed")
FEATURE_SOURCES = ("src/features/assemble.py",)
RECORD_KEYS = {"block", "path", "file_sha256", "content_sha256", "columns", "checks"}
HOLDOUT_KEYS = {"path", "file_sha256", "content_sha256", "columns"}

ALLOWED_STATUS = (
    "src/features/assemble.py", "src/pipeline/splits.py", "src/pipeline/regression.py",
    "scripts/assemble_features.py", "tests/test_assemble.py",
    REPORT_REL.as_posix(), EVIDENCE_REL.as_posix(),
    "plans/260925-roadmap-phase-0-10/execution-contract-step-2-7.md",
    "plans/260925-roadmap-phase-0-10/execution-plan-step-2-7.md",
    "plans/260925-roadmap-phase-0-10/nhat-ky-thuc-thi.md",
    "plans/reports/code-review-261002-2236-step-2-4-review-2-report.md",
    "plans/reports/code-review-261003-1546-step-2-4-review-3-report.md",
    "docs/khao-sat-chi-so-credit-scoring.md", "docs/tieu-chi-danh-gia-du-an.md",
)
# Outputs of earlier steps that this step must leave untouched.
EARLIER_OUTPUTS = (*(f"data/processed/blocks/{b}.parquet" for b in BLOCKS),
                   "data/processed/fairness_code_gender.parquet",
                   "docs/10-application-block.md", "docs/11-bureau-aggregation.md", "docs/12-previous-aggregation.md",
                   "docs/12-installments-aggregation.md", "docs/13-pos-card-aggregation.md")


def stop(title: str, problems: list) -> None:
    raise SystemExit(f"STOP - {title}:\n" + "\n".join(f"  {p}" for p in problems))


def pass_fail(ok) -> str:
    return "PASS" if ok else "FAIL"


def pin_problems() -> list:
    return [p for p, sha in PINS.items() if sha256_of(PROJECT_ROOT / p) != sha]


def expected_members() -> int:
    # The application population: every member of the split is one staged application row.
    staged = ev.read_json(PROJECT_ROOT / STAGING_EVIDENCE_REL)
    return staged["tables"][APPLICATION_TABLE]["parquet"]["rows"]


def preread_problems() -> list:
    problems = []
    if ev.read_json(PROJECT_ROOT / STAGING_EVIDENCE_REL)["verdict"] != "PASS":
        problems.append("staging evidence is not PASS")
    seal = ev.read_json(PROJECT_ROOT / splits.SEAL_EVIDENCE_REL)
    hashes = {k: v for k, v in seal["membership"]["hashes"].items() if k != "provenance"}
    now = splits.seal_record(PROJECT_ROOT)
    if seal["verdict"] != "PASS" or splits.stored_hashes(PROJECT_ROOT) != hashes:
        problems.append("sealed membership differs from the seal evidence")
    if now["artifacts"] != seal["artifacts"] or now[splits.LOG_KEY]["state"] != splits.initial_unlock_log():
        problems.append("sealed artifacts or unlock log differ from the seal evidence")
    for rel in sorted({rel for rel, _ in SOURCES.values()}):
        if ev.read_json(PROJECT_ROOT / rel)["verdict"] != "PASS":
            problems.append(f"{rel} is not PASS")
    if governance_counts() != EXPECTED_GOVERNANCE:
        problems.append(f"governance counts {governance_counts()}")
    return problems


def protected_snapshot() -> dict:
    out = {rel.as_posix(): (sha256_of(PROJECT_ROOT / rel), (PROJECT_ROOT / rel).stat().st_mtime_ns)
           for rel in splits.artifact_paths()}
    # The sealed table written by this step is excluded: only earlier seals must stay untouched.
    out["sealed"] = {k: v for k, v in splits.sealed_file_stats(PROJECT_ROOT).items() if k != "feature_table"}
    for rel in EARLIER_OUTPUTS:
        path = PROJECT_ROOT / rel
        out[rel] = (sha256_of(path), path.stat().st_mtime_ns) if path.exists() else None
    return out


def _contract_order(entries: list) -> list:
    # Canonical JSON sorts keys; the contract field order is restored.
    return [{k: e[k] for k in fc.FIELDS} if set(e) == set(fc.FIELDS) else e for e in entries]


def evidence_sources() -> dict:
    out = {}
    for block, (rel, key) in SOURCES.items():
        e = ev.read_json(PROJECT_ROOT / rel)
        record = e["block"] if key is None else e["blocks"][key]
        entries = e["contract"]["entries"] if key is None else e["contract"]["entries"][key]
        out[block] = {"rel": rel, "sha256": sha256_of(PROJECT_ROOT / rel), "record": record,
                      "entries": _contract_order(sorted(entries, key=lambda x: x["order"]))}
    return out


def input_problems(sources: dict, blocks: dict) -> list:
    problems = []
    for block, table in blocks.items():
        development = sources[block]["record"]["development"]
        if sha256_of(PROJECT_ROOT / development["path"]) != development["sha256"]:
            problems.append(f"{block}: Development file differs from its evidence")
        elif splits.canonical_sha256(table) != development["content_sha256"]:
            problems.append(f"{block}: Development content differs from its evidence")
    return problems


def read_blocks(sources: dict) -> dict:
    blocks = {block: pq.read_table(PROJECT_ROOT / s["record"]["development"]["path"]) for block, s in sources.items()}
    problems = input_problems(sources, blocks)
    if problems:
        stop("input integrity", problems)
    return blocks


def recorded_holdout(sources: dict) -> dict:
    return {block: s["record"]["holdout"]["file_sha256"] for block, s in sources.items()}


def expected_columns(sources: dict) -> list:
    # Built from the block evidence, independently of the assembly function.
    cols = []
    for block in BLOCKS:
        names = [e["name"] for e in sources[block]["entries"]]
        cols += names if block == BLOCKS[0] else names[1:]
    return cols


def oracle(blocks: dict, ids, columns: list) -> pa.Table:
    # An independent implementation: each block is left-merged one-to-one onto a spine of member keys, and the
    # merged blocks are placed side by side in the spine's row order.
    spine = pd.DataFrame({ID: np.sort(np.asarray(ids, dtype=np.int64))})
    parts = [spine]
    for block in BLOCKS:
        merged = spine.merge(blocks[block].to_pandas(), on=ID, how="left", validate="one_to_one")
        parts.append(merged.drop(columns=[ID]))
    frame = pd.concat(parts, axis=1)
    del parts
    table = pa.Table.from_pandas(frame[columns], preserve_index=False)
    return table.replace_schema_metadata(None)


def development_checks(blocks: dict, ids, table: pa.Table, columns: list) -> dict:
    members = np.sort(np.asarray(ids, dtype=np.int64))
    keys_equal = all(np.array_equal(np.sort(t.column(ID).to_numpy()), members) and t.column(ID).null_count == 0
                     and pc.count_distinct(t.column(ID)).as_py() == t.num_rows for t in blocks.values())
    values_equal = all(not splits.canonical_problems(
        blocks[block].select([ID, *names]), table.select([ID, *names]))
        for block, names in ((b, blocks[b].column_names[1:]) for b in BLOCKS))
    rng = np.random.default_rng(config.SEED)
    shuffled = {block: blocks[block].take(rng.permutation(blocks[block].num_rows)) for block in reversed(BLOCKS)}
    again = assemble.assemble(shuffled, members[::-1])
    del shuffled
    target = splits.canonical_sha256(table)
    invariant = (splits.canonical_sha256(again) == target
                 and splits.parquet_sha256(again) == splits.parquet_sha256(table))
    del again
    return {
        "keys_equal_membership": keys_equal,
        "development_rows": table.num_rows == len(members) == EXPECTED_DEVELOPMENT_ROWS,
        "columns": table.column_names == columns and len(columns) == EXPECTED_COLUMNS,
        "values_equal_blocks": values_equal,
        "independent_oracle": not splits.canonical_problems(table, oracle(blocks, ids, columns)),
        "row_and_block_order_invariance": invariant,
    }


def contract_document(sources: dict) -> dict:
    entries, header_blocks = [], []
    for block in BLOCKS:
        s = sources[block]
        block_entries = s["entries"]
        entries += [dict(e) for e in (block_entries if block == BLOCKS[0] else block_entries[1:])]
        record = s["record"]
        header_blocks.append({
            "block": block,
            "evidence": {"path": s["rel"].as_posix(), "sha256": s["sha256"]},
            "development": {k: record["development"][k] for k in ("path", "sha256", "content_sha256")},
            "holdout": {k: record["holdout"][k] for k in ("path", "file_sha256", "content_sha256")},
            "columns": [e["name"] for e in block_entries],
            "key_entry": dict(block_entries[0]),
        })
    for order, e in enumerate(entries):
        e["order"] = order
    header_evidence = []
    for rel in dict.fromkeys(rel for rel, _ in SOURCES.values()):
        e = ev.read_json(PROJECT_ROOT / rel)
        header_evidence.append({
            "path": rel.as_posix(), "sha256": sha256_of(PROJECT_ROOT / rel),
            "blocks": [b for b, (r, _) in SOURCES.items() if r == rel],
            "leakage_provenance": e["leakage_provenance"],
            "audit_record_features": [r["feature"] for r in e["leakage_audit"]["records"]],
        })
    return {
        "step": STEP,
        "status": "draft; frozen by STEP 2.8",
        "fields": list(fc.FIELDS),
        "entries": entries,
        "header": {
            "blocks": header_blocks,
            "evidence": header_evidence,
            "ablation": ablation(entries),
            "policies": dict(POLICIES),
            "same_person": SAME_PERSON,
        },
    }


def ablation(entries: list) -> dict:
    predictors = [e for e in entries if e["kind"] == "predictor"]
    return {group: {"predictors": sum(1 for e in predictors if group in e["ablation_groups"]),
                    "provenance": ev.DERIVED} for group in fc.ABLATION_GROUPS}


def _dtype(field_type) -> str:
    return {pa.int64(): "int64", pa.float64(): "double", pa.string(): "string"}.get(field_type, str(field_type))


def contract_problems(doc: dict, table: pa.Table, sources: dict) -> dict:
    entries = _contract_order(doc["entries"])
    names = [e["name"] for e in entries]
    schema = {f.name: _dtype(f.type) for f in table.schema}
    predictors = [e for e in entries if e["kind"] == "predictor"]
    block_predictors = sum(len(s["entries"]) - 1 - (1 if b == BLOCKS[0] else 0) for b, s in sources.items())
    copied = all(_contract_order([{**e, "order": src["order"]}])[0] == src
                 for e, src in zip(entries, (x for b in BLOCKS for x in (sources[b]["entries"] if b == BLOCKS[0]
                                                                       else sources[b]["entries"][1:]))))
    return {
        "columns": (names == table.column_names and len(names) == EXPECTED_COLUMNS
                    and len(predictors) == EXPECTED_PREDICTORS == block_predictors),
        "contract_valid": (not fc.validate(entries) and all(tuple(e) == fc.FIELDS for e in entries)
                           and [e["order"] for e in entries] == list(range(len(entries)))
                           and all(schema.get(e["name"]) == e["dtype"] for e in entries)
                           and all(e["categories"] is None for e in entries) and copied),
        "missing_semantics": not missing_problems(entries, table),
        "exclusions": (not set(config.FAIRNESS_ONLY_COLUMNS) & set(names)
                       and [e["name"] for e in entries if e["kind"] == "label"] == [config.TARGET_COLUMN]
                       and [e["kind"] for e in entries].count("key") == 1),
        "ablation": (doc["header"]["ablation"] == ablation(entries)
                     and {g: v["predictors"] for g, v in ablation(entries).items()} == EXPECTED_ABLATION
                     and all(sorted({g for e in sources[b]["entries"][1:] for g in e["ablation_groups"]})
                             == EXPECTED_GROUPS[b] for b in BLOCKS)),
    }


def missing_problems(entries: list, table: pa.Table) -> list:
    problems = []
    for e in entries:
        name, semantics = e["name"], e["missing_semantics"]
        if e["kind"] in ("key", "label"):
            ok = semantics == fc.NOT_APPLICABLE
        elif e["is_raw_input"]:
            ok = semantics == "UNRESOLVED"
        else:
            ok = (e["dtype"], semantics) in (("int64", fc.NOT_APPLICABLE), ("double", fc.NO_SOURCE_ROWS))
        if ok and semantics == fc.NOT_APPLICABLE:
            ok = pc.sum(pc.is_null(table.column(name), nan_is_null=True)).as_py() == 0
        if not ok:
            problems.append(f"{name}: {e['dtype']} {semantics}")
    return problems


def _assessments(obj, found: list) -> list:
    if isinstance(obj, dict):
        if "assessment_id" in obj:
            found.append(obj)
        for v in obj.values():
            _assessments(v, found)
    elif isinstance(obj, list):
        for v in obj:
            _assessments(v, found)
    return found


def expected_assessments() -> set:
    e6 = ev.read_json(PROJECT_ROOT / LEAKAGE_EVIDENCE_REL)
    constituents = {c["constituent_id"] for c in e6["constituents"] if c["table"] in SOURCE_TABLES}
    return {a["assessment_id"] for a in e6["assessments"] if a["constituent_id"] in constituents}


def provenance_checks(doc: dict, sources: dict) -> dict:
    recorded = _assessments([doc["entries"], doc["header"]], [])
    ids = {a["assessment_id"] for a in recorded}
    expected = expected_assessments()
    source_keys = [s["entries"][0] for s in sources.values()]
    key_ids = {a["assessment_id"] for k in source_keys for a in _assessments(k["leakage"], [])}
    kept_keys = [doc["entries"][0], *(b["key_entry"] for b in doc["header"]["blocks"][1:])]
    kept_key_ids = {a["assessment_id"] for k in kept_keys for a in _assessments(k["leakage"], [])}
    header_provenance = all(h["leakage_provenance"] == ev.read_json(PROJECT_ROOT / h["path"])["leakage_provenance"]
                            for h in doc["header"]["evidence"])
    audit = sum(len(h["audit_record_features"]) for h in doc["header"]["evidence"])
    names = {e["name"] for e in doc["entries"]}
    return {
        "assessments_covered": ids == expected and len(expected) == EXPECTED_ASSESSMENTS,
        "key_assessments_kept": (key_ids <= kept_key_ids
                                 and _contract_order(kept_keys[1:]) == _contract_order(source_keys[1:])),
        "block_provenance_verbatim": header_provenance,
        "audit_records_unchanged": (audit == EXPECTED_AUDIT_RECORDS
                                    and all(f in names for h in doc["header"]["evidence"]
                                            for f in h["audit_record_features"])),
    }


def label_independent() -> bool:
    sources = [(PROJECT_ROOT / rel).read_text(encoding="utf-8") for rel in FEATURE_SOURCES]
    return all("TARGET" not in source and "TARGET_COLUMN" not in source for source in sources)


def no_fit_problems(rel: str, source: str, functions=None) -> list:
    problems = []
    tree = ast.parse(source)
    roots = [tree] if functions is None else [n for n in tree.body if isinstance(n, ast.FunctionDef)
                                              and n.name in functions]
    forbidden = NO_FIT_CALLS | (AGGREGATION_CALLS if functions is not None else set())
    for root in roots:
        for node in ast.walk(root):
            if isinstance(node, ast.Call):
                f = node.func
                name = f.attr if isinstance(f, ast.Attribute) else getattr(f, "id", "")
                if name in forbidden:
                    problems.append(f"{rel}:{node.lineno} call {name}")
            elif isinstance(node, ast.Constant) and node.value == "category":
                problems.append(f"{rel}:{node.lineno} category cast")
            elif functions is None and isinstance(node, (ast.Import, ast.ImportFrom)):
                modules = [a.name for a in node.names] if isinstance(node, ast.Import) else [node.module or ""]
                if any(m.split(".")[0] in ("sklearn", "pandas") for m in modules):
                    problems.append(f"{rel}:{node.lineno} import {modules}")
    return problems


def boundary_coverage_problems(source: str) -> list:
    tree = ast.parse(source)
    functions = {n.name: n for n in tree.body if isinstance(n, ast.FunctionDef)}
    problems = [f"boundary function {name} not found" for name in BOUNDARY_FUNCTIONS if name not in functions]
    for name in BOUNDARY_FUNCTIONS:
        for node in ast.walk(functions.get(name, ast.Module(body=[], type_ignores=[]))):
            if isinstance(node, ast.Call) and isinstance(node.func, ast.Name) and node.func.id in functions:
                if node.func.id not in BOUNDARY_CALLEES:
                    problems.append(f"{name} calls {node.func.id}, which is not a reviewed boundary helper")
    return problems


def scope_scan() -> list:
    problems = [p for rel in FEATURE_SOURCES
                for p in no_fit_problems(rel, (PROJECT_ROOT / rel).read_text(encoding="utf-8"))]
    rel = "src/pipeline/splits.py"
    source = (PROJECT_ROOT / rel).read_text(encoding="utf-8")
    return problems + no_fit_problems(rel, source, BOUNDARY_FUNCTIONS) + boundary_coverage_problems(source)


def provenance_block() -> dict:
    return {
        "python": platform.python_version(), "pandas": pd.__version__, "pyarrow": pa.__version__,
        "numpy": np.__version__, "parquet_writer_options": PARQUET_OPTIONS,
        "raw_files": [{"file": f"data/raw/{n}", "sha256": sha256_of(DATA_RAW / n)} for n in sorted(RAW_FILE_SPECS)],
        "pins": [{"file": p, "sha256": s} for p, s in PINS.items()],
    }


def committed_records() -> dict:
    path = PROJECT_ROOT / EVIDENCE_REL
    if not path.exists():
        return {}
    e = ev.read_json(path)
    if e["verdict"] != VERDICT_PASS:
        return {}
    return {"holdout": e["holdout"], "development": e["development"]["sha256"], "contract": e["contract"]["sha256"]}


class SealRefused(RuntimeError):
    pass


def boundary(out_root: Path, blocks: dict, sources: dict, columns: list, recorded, compare_only: bool) -> tuple:
    return splits.assemble_sealed(PROJECT_ROOT, out_root, blocks, recorded_holdout(sources), assemble.assemble,
                                  columns, expected_members(), recorded, compare_only)


def seal_after_checks(out_root: Path, blocks: dict, sources: dict, columns: list, recorded, checks) -> tuple:
    # Both partitions are assembled compare-only first. The sealed table is written only when every check passes,
    # and the write then only places, or confirms, the bytes of the checked candidate.
    development, record = boundary(out_root, blocks, sources, columns, recorded, compare_only=True)
    problems = [f"boundary: {name}" for name, ok in record["checks"].items() if not ok and name != "sealed_bytes_equal"]
    problems += checks(development)
    if problems:
        raise SealRefused(problems)
    sealed, final = boundary(out_root, blocks, sources, columns, record, compare_only=False)
    if splits.canonical_sha256(sealed) != splits.canonical_sha256(development):
        raise SealRefused(["Development table differs from the checked candidate"])
    return sealed, final


def contract_bytes(doc: dict) -> bytes:
    return ev.canonical_json(doc).encode("utf-8")


def development_conflicts(out_root: Path, development: pa.Table, doc: dict, committed: dict) -> list:
    # Runs before any Holdout write: an output that could not be settled stops the run first.
    problems = []
    sha = splits.parquet_sha256(development)
    contract_sha = ev.sha256_bytes(contract_bytes(doc))
    for label, path, new, old in (("Development table", out_root / DEV_REL, sha, committed.get("development")),
                                  ("contract file", out_root / CONTRACT_REL, contract_sha, committed.get("contract"))):
        if old is not None and old != new:
            problems.append(f"{label} differs from the recorded one")
        if path.exists() and sha256_of(path) != new:
            problems.append(f"{label} on disk differs from the rebuild")
    return problems


def settle_contract(path: Path, doc: dict) -> str:
    data = contract_bytes(doc)
    sha = ev.sha256_bytes(data)
    if path.exists():
        if ev.sha256_bytes(path.read_bytes()) != sha:
            stop("contract file", ["the contract file on disk differs from the rebuild"])
        return sha
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_bytes(data)
    return sha


def build(out_root: Path) -> int:
    before = verify_raw_data()
    if before:
        stop("raw integrity before the build", before)
    problems = pin_problems() + preread_problems()
    if problems:
        stop("preconditions", problems)
    snapshot = protected_snapshot()
    raw_before = {n: sha256_of(DATA_RAW / n) for n in RAW_FILE_SPECS}

    sources = evidence_sources()
    blocks = read_blocks(sources)
    columns = expected_columns(sources)
    dev_ids = splits.load_development(PROJECT_ROOT)[ID].to_numpy()
    doc = contract_document(sources)
    committed = committed_records()
    scope = scope_scan()
    access = splits.access_scan(PROJECT_ROOT)
    independent = label_independent()
    found = {}

    def checks(development: pa.Table) -> list:
        found["development"] = development_checks(blocks, dev_ids, development, columns)
        found["contract"] = contract_problems(doc, development, sources)
        found["provenance"] = provenance_checks(doc, sources)
        problems = [f"{group}: {k}" for group, values in found.items() for k, ok in values.items() if not ok]
        problems += development_conflicts(out_root, development, doc, committed)
        problems += [f"scope scan: {p}" for p in scope] + [f"access scan: {p}" for p in access["violations"]]
        if not independent:
            problems.append("label independence")
        return problems

    try:
        development, record = seal_after_checks(out_root, blocks, sources, columns, committed.get("holdout"), checks)
    except SealRefused as exc:
        stop("checks before the Holdout write", exc.args[0])
    except splits.HoldoutAccessError as exc:
        stop("Holdout boundary", [str(exc)])
    try:
        dev_sha = splits.settle_parquet(out_root / DEV_REL, development, committed.get("development"))
    except splits.ArtifactMismatch as exc:
        stop("Development table", [str(exc)])
    contract_sha = settle_contract(out_root / CONTRACT_REL, doc)

    after = verify_raw_data()
    raw_unchanged = raw_before == {n: sha256_of(DATA_RAW / n) for n in RAW_FILE_SPECS}
    protected = snapshot == protected_snapshot() and not preread_problems()
    dec, dec_new, open_items = governance_counts()
    ok = (all(v for values in found.values() for v in values.values()) and all(record["checks"].values())
          and not scope and not access["violations"] and independent and not after and raw_unchanged
          and protected and (dec, dec_new, open_items) == EXPECTED_GOVERNANCE)
    seal = ev.read_json(PROJECT_ROOT / splits.SEAL_EVIDENCE_REL)
    evidence = {
        "step": STEP,
        "title": "feature-table assembly and final feature contract",
        "provenance": provenance_block(),
        "raw_integrity": {"before": before, "after": after, "sha256_unchanged": raw_unchanged},
        "inputs": [{"block": b["block"], **{k: b[k] for k in ("evidence", "development", "holdout")},
                    "provenance": ev.REUSED} for b in doc["header"]["blocks"]],
        "membership": {"hashes": {"value": {k: v for k, v in seal["membership"]["hashes"].items() if k != "provenance"},
                                  "provenance": ev.REUSED, "source": splits.SEAL_EVIDENCE_REL.as_posix()},
                       "development_rows": {"value": len(dev_ids), "provenance": ev.NEW},
                       "verified": pass_fail(protected), "verified_provenance": ev.NEW},
        "development": {"path": DEV_REL.as_posix(), "sha256": dev_sha,
                        "content_sha256": splits.canonical_sha256(development), "rows": development.num_rows,
                        "columns": development.column_names, "provenance": ev.NEW},
        "holdout": {k: record[k] for k in HOLDOUT_KEYS},
        "boundary_checks": {k: pass_fail(v) for k, v in record["checks"].items()},
        "checks": {group: {k: pass_fail(v) for k, v in values.items()} for group, values in found.items()},
        "contract": {"path": CONTRACT_REL.as_posix(), "sha256": contract_sha, "entries": len(doc["entries"]),
                     "document": doc, "provenance": ev.NEW},
        "label_independence": pass_fail(independent),
        "scope_scan": scope,
        "access_scan": access,
        "carry_forward": CARRY_FORWARD,
        "governance": {"dec": dec, "dec_049_plus": dec_new, "chua_chot": open_items, "provenance": ev.NEW},
        "notes": dict(NOTES),
        "verdict": VERDICT_PASS if ok else VERDICT_STOP,
    }
    ev.write_json(out_root / EVIDENCE_REL, evidence)
    ev.write_text(out_root / REPORT_REL, render(evidence))
    print(f"verdict: {evidence['verdict']}")
    return 0 if ok else 2


def fmt(n) -> str:
    return f"{n:,}"


def render(e: dict) -> str:
    lines = []
    w = lines.append
    doc = e["contract"]["document"]
    w("# Feature-table assembly and final feature contract")
    w("")
    w(f"**Verdict: {e['verdict']}**")
    w("")
    w(e["notes"]["candidate"])
    w("")
    w(e["notes"]["assembly"])
    w("")
    w("## 1. Inputs and integrity")
    w("")
    w("| Block | Evidence | Development file SHA-256 | Columns |")
    w("|---|---|---|---:|")
    for b in doc["header"]["blocks"]:
        w(f"| {b['block']} | `{b['evidence']['path']}` | `{b['development']['sha256']}` | {len(b['columns'])} |")
    ri = e["raw_integrity"]
    w("")
    w(f"Raw integrity problems before / after: {len(ri['before'])} / {len(ri['after'])}. Raw SHA-256 unchanged: "
      f"{'yes' if ri['sha256_unchanged'] else 'no'}. Sealed membership and protected outputs verified: "
      f"{e['membership']['verified']}. Every input file equals the hash recorded in its evidence.")
    w("")
    w("## 2. Assembled tables")
    w("")
    d = e["development"]
    w("| Table | Path | Rows | Columns | File SHA-256 |")
    w("|---|---|---:|---:|---|")
    w(f"| Development | `{d['path']}` | {fmt(d['rows'])} | {len(d['columns'])} | `{d['sha256']}` |")
    h = e["holdout"]
    w(f"| Holdout (sealed) | `{h['path']}` | — | {len(h['columns'])} | `{h['file_sha256']}` |")
    w("")
    w(f"Development rows equal the Development membership ({fmt(e['membership']['development_rows']['value'])}). "
      "The Holdout row count is not recorded.")
    w("")
    w("## 3. Checks")
    w("")
    w("| Group | Check | Result |")
    w("|---|---|---|")
    for k in sorted(e["boundary_checks"]):
        w(f"| boundary | `{k}` | {e['boundary_checks'][k]} |")
    for group in sorted(e["checks"]):
        for k in sorted(e["checks"][group]):
            w(f"| {group} | `{k}` | {e['checks'][group][k]} |")
    w(f"| scans | `label_independence` | {e['label_independence']} |")
    w("")
    w(e["notes"]["oracle"])
    w("")
    w(e["notes"]["holdout_boundary"])
    w("")
    w(e["notes"]["seal_order"])
    w("")
    w("## 4. Feature contract")
    w("")
    w(e["notes"]["contract"])
    w("")
    w(f"Contract file `{e['contract']['path']}`: {e['contract']['entries']} entries, SHA-256 "
      f"`{e['contract']['sha256']}`.")
    w("")
    kinds = {}
    for x in doc["entries"]:
        key = (x["kind"], x["dtype"], x["missing_semantics"])
        kinds[key] = kinds.get(key, 0) + 1
    w("| Kind | dtype | Missing semantics | Entries |")
    w("|---|---|---|---:|")
    for (kind, dtype, semantics), n in sorted(kinds.items()):
        w(f"| {kind} | {dtype} | {semantics} | {n} |")
    w("")
    w("| Ablation configuration | Predictors (DERIVED) |")
    w("|---|---:|")
    for group, v in doc["header"]["ablation"].items():
        w(f"| {group} | {v['predictors']} |")
    w("")
    w("**Policies.**")
    w("")
    for k, v in sorted(doc["header"]["policies"].items()):
        w(f"- `{k}`: {v}")
    w("")
    w("## 5. Provenance")
    w("")
    w(e["notes"]["provenance"])
    w("")
    w("| Evidence | Blocks | Audit-record features |")
    w("|---|---|---:|")
    for x in doc["header"]["evidence"]:
        w(f"| `{x['path']}` | {', '.join(x['blocks'])} | {len(x['audit_record_features'])} |")
    w("")
    w("## 6. Carry-forward tracking")
    w("")
    w("| Item | Status | Note | Destination |")
    w("|---|---|---|---|")
    for c in e["carry_forward"]:
        w(f"| {c['item']} | {c['status']} | {c['note']} | {c['destination']} |")
    w("")
    w("## 7. Limitations")
    w("")
    for k in ("same_person", "scan_limit"):
        w(f"- {e['notes'][k]}")
    w(f"- Scope-scan findings: {len(e['scope_scan'])}. Access-scan violations: {len(e['access_scan']['violations'])}.")
    w("")
    w("## 8. Reproduction")
    w("")
    w("From the project root, with the pinned environment:")
    w("")
    w("```")
    w(".venv/bin/python scripts/assemble_features.py build")
    w(".venv/bin/python scripts/assemble_features.py validate")
    w(".venv/bin/python scripts/assemble_features.py determinism")
    w(".venv/bin/python scripts/assemble_features.py regression")
    w("```")
    w("")
    w("## 9. Provenance of this run")
    w("")
    pv, g = e["provenance"], e["governance"]
    w(f"Python {pv['python']} · pandas {pv['pandas']} · pyarrow {pv['pyarrow']} · numpy {pv['numpy']}. "
      f"Governance counts: DEC {g['dec']} · DEC-049+ {g['dec_049_plus']} · `[CHƯA CHỐT]` {g['chua_chot']}.")
    w("")
    w("| Pinned evidence | SHA-256 |")
    w("|---|---|")
    for r in pv["pins"]:
        w(f"| `{r['file']}` | `{r['sha256']}` |")
    w("")
    return "\n".join(lines)


def files_under(folder: Path) -> set:
    return {p.relative_to(folder).as_posix() for p in folder.rglob("*") if p.is_file() and p.name != ".gitkeep"}


def write_scope_problems() -> list:
    problems = splits.sealed_dir_problems(PROJECT_ROOT)
    processed = files_under(PROJECT_ROOT / "data/processed")
    expected = {*(f"blocks/{b}.parquet" for b in BLOCKS), "fairness_code_gender.parquet", DEV_REL.name}
    if processed != expected:
        problems.append(f"data/processed holds {sorted(processed)}")
    interim = files_under(PROJECT_ROOT / "data/interim")
    if interim != {f"{n.removesuffix('.csv')}.parquet" for n in (config.APPLICATION_TABLE, *config.AUXILIARY_TABLES)}:
        problems.append(f"data/interim holds {sorted(interim)}")
    if files_under(PROJECT_ROOT / CONTRACT_REL.parent) != {splits.artifact_paths()[0].name, CONTRACT_REL.name}:
        problems.append("artifacts holds unexpected files")
    status = subprocess.run(["git", "status", "--porcelain=v1", "--untracked-files=all"], cwd=PROJECT_ROOT,
                            capture_output=True, text=True, check=True).stdout.splitlines()
    problems += [f"unexpected change: {line}" for line in status if line[3:] not in ALLOWED_STATUS]
    return problems


def exposure_problems(e: dict, record: dict) -> list:
    problems = []
    if set(record) != RECORD_KEYS:
        problems.append("boundary record exposes unexpected fields")
    if not all(isinstance(v, bool) for v in record["checks"].values()):
        problems.append("boundary record holds non-boolean checks")
    if set(e["holdout"]) != HOLDOUT_KEYS:
        problems.append("Holdout evidence holds fields beyond path, hashes and columns")
    text = ev.canonical_json({k: v for k, v in e.items() if k != "contract"})
    for key in ("nan_counts", "class_counts", "frequencies", "holdout_rows", "dev_rows", "target_counts",
                "target_rate", "members_total"):
        if f'"{key}"' in text:
            problems.append(f"evidence holds {key}")
    return problems


def validate(root: Path) -> int:
    e = ev.read_json(root / EVIDENCE_REL)
    results = []

    def gate(code, title, ok, detail=""):
        results.append(bool(ok))
        print(f"  {'PASS' if ok else 'FAIL':<6}{code} {title}" + (f"   [{detail}]" if detail and not ok else ""))

    snapshot = protected_snapshot()
    now = verify_raw_data()
    raw_now = {f"data/raw/{n}": sha256_of(DATA_RAW / n) for n in RAW_FILE_SPECS}
    recorded_raw = {r["file"]: r["sha256"] for r in e["provenance"]["raw_files"]}
    pre = preread_problems()
    gate("A0", "preconditions: raw integrity before and after, evidence 02-13 and the PHASE 1 manifest pinned, "
               "evidence 08-13 PASS, membership and unlock log as sealed, governance consistent",
         e["raw_integrity"]["before"] == [] == e["raw_integrity"]["after"] and not now
         and e["raw_integrity"]["sha256_unchanged"] and raw_now == recorded_raw and not pin_problems() and not pre,
         str(pin_problems() + pre))

    sources = evidence_sources()
    blocks = {block: pq.read_table(PROJECT_ROOT / s["record"]["development"]["path"]) for block, s in sources.items()}
    inputs = input_problems(sources, blocks)
    columns = expected_columns(sources)
    dev_ids = splits.load_development(PROJECT_ROOT)[ID].to_numpy()

    def outputs():
        processed = {p: p.stat().st_mtime_ns for p in (root / "data/processed").rglob("*") if p.is_file()}
        return processed, splits.sealed_file_stats(root)

    out_before = outputs()
    committed = committed_records()
    try:
        development, record = boundary(root, blocks, sources, columns, committed.get("holdout"), compare_only=True)
    except splits.HoldoutAccessError as exc:
        stop("Holdout boundary", [str(exc)])
    out_after = outputs()
    bc = record["checks"]
    table = pq.read_table(root / DEV_REL)
    dev = development_checks(blocks, dev_ids, development, columns)
    doc = contract_document(sources)
    contract = contract_problems(doc, table, sources)
    provenance = provenance_checks(doc, sources)
    gate("A1", "inputs: the seven Development blocks equal the file and content SHA-256 of evidence 10-13; the "
               "seven sealed blocks equal their recorded hashes (PASS/FAIL only)",
         not inputs and bc["inputs_verified"], str(inputs))
    gate("A2", "keys: every block's sorted keys equal the partition membership; unique, non-null, int64",
         dev["keys_equal_membership"] and bc["membership_equal"])
    gate("A3", f"rows: Development {fmt(EXPECTED_DEVELOPMENT_ROWS)}; Development + Holdout equal the application "
               "population (PASS/FAIL only)",
         dev["development_rows"] and bc["conservation"] and bc["disjointness"]
         and e["development"]["rows"] == EXPECTED_DEVELOPMENT_ROWS)
    gate("A4", f"columns: {EXPECTED_COLUMNS} = key + label + {EXPECTED_PREDICTORS} predictors; contract = table = "
               "sum of blocks; order as recorded",
         dev["columns"] and contract["columns"] and table.column_names == columns == e["development"]["columns"])
    gate("A5", "values: every output column equals its source block column bit for bit", dev["values_equal_blocks"])
    gate("A6", "independent pandas one-to-one merge oracle equals the assembly", dev["independent_oracle"])
    gate("A7", "invariance: shuffled block rows and permuted block order give identical bytes; partition "
               "equivalence inside the boundary",
         dev["row_and_block_order_invariance"] and bc["canonical_equivalence"] and bc["schema"])
    gate("A8", "contract: fourteen fields, valid, order contiguous, dtypes equal the table, categories null, entries "
               "copied verbatim",
         contract["contract_valid"] and doc == e["contract"]["document"]
         and sha256_of(root / CONTRACT_REL) == e["contract"]["sha256"] == ev.sha256_bytes(contract_bytes(doc)))
    gate("A9", "missing semantics: key and label NOT_APPLICABLE, raw UNRESOLVED, derived int64 NOT_APPLICABLE and "
               "double NO_SOURCE_ROWS", contract["missing_semantics"], str(missing_problems(doc["entries"], table)[:5]))
    gate("A10", "exclusions: no CODE_GENDER; TARGET is the only label; one key", contract["exclusions"])
    gate("A11", "ablation counts A 393, B 410, C 489, D 506 (DERIVED); block groups as recorded", contract["ablation"])
    gate("A12", f"provenance: {EXPECTED_ASSESSMENTS}/{EXPECTED_ASSESSMENTS} assessments, key assessments kept, "
                f"block provenance verbatim, {EXPECTED_AUDIT_RECORDS} audit records unchanged",
         all(provenance.values()), str(provenance))
    scope = scope_scan()
    access = splits.access_scan(PROJECT_ROOT)
    gate("A13", "scans: no-fit scan of the assembly and the boundary function, label independence, access scan",
         not scope and scope == e["scope_scan"] and label_independent() and not access["violations"]
         and access == e["access_scan"], str((scope + access["violations"])[:5]))
    exposure = exposure_problems(e, record)
    gate("A14", "Holdout boundary: whitelisted record, boolean checks, no Holdout statistic, compare-only wrote "
                "nothing, the seal equals the recorded bytes and is never replaced",
         not exposure and out_before == out_after and bc["sealed_bytes_equal"] and bc["sealed_conflict_free"]
         and {k: record[k] for k in HOLDOUT_KEYS} == e["holdout"]
         and sha256_of(root / DEV_REL) == e["development"]["sha256"]
         and splits.canonical_sha256(development) == splits.canonical_sha256(table)
         == e["development"]["content_sha256"], str(exposure))
    gate("A15.2", "report equals the rendering of the evidence",
         (root / REPORT_REL).read_text(encoding="utf-8") == render(e))
    scope_problems = write_scope_problems()
    gate("A15.3", "writes only in the allowed paths", not scope_problems, str(scope_problems[:5]))
    counts = governance_counts()
    g = e["governance"]
    gate("A15.4", f"governance counts DEC {EXPECTED_GOVERNANCE[0]} · DEC-049+ {EXPECTED_GOVERNANCE[1]} · "
                  f"[CHƯA CHỐT] {EXPECTED_GOVERNANCE[2]}",
         counts == EXPECTED_GOVERNANCE == (g["dec"], g["dec_049_plus"], g["chua_chot"]), str(counts))
    gate("—", "protected files unchanged during validation", snapshot == protected_snapshot())
    gate("—", f"verdict recorded as {VERDICT_PASS}", e["verdict"] == VERDICT_PASS, e["verdict"])
    fails = results.count(False)
    print(f"\nPASS {results.count(True)} · FAIL {fails} (A15.1 determinism, A15.5 pytest and A15.6 regression run "
          "separately)")
    return 1 if fails else 0


def determinism() -> int:
    ok = True
    with tempfile.TemporaryDirectory() as tmp:
        roots = []
        for seed in ("0", "1"):
            root = Path(tmp) / f"build-{seed}"
            env = {**os.environ, "PYTHONHASHSEED": seed, "PYTHONDONTWRITEBYTECODE": "1"}
            done = subprocess.run([sys.executable, __file__, "build", "--out-root", str(root)], env=env, check=False)
            ok &= done.returncode == 0
            roots.append(root)
        evidences = [ev.read_json(r / EVIDENCE_REL) for r in (*roots, PROJECT_ROOT) if (r / EVIDENCE_REL).exists()]
        content = [(x["development"]["content_sha256"], x["holdout"]["content_sha256"]) for x in evidences]
        same_m = len(content) == 3 and len(set(content)) == 1
        ok &= same_m
        print(f"  {'PASS' if same_m else 'FAIL':<6}M canonical content hashes")
        sealed = [x["holdout"]["file_sha256"] for x in evidences]
        same_sealed = len(sealed) == 3 and len(set(sealed)) == 1
        ok &= same_sealed
        print(f"  {'PASS' if same_sealed else 'FAIL':<6}A sealed table bytes (recorded SHA-256)")
        for layer, rels in (("A", (DEV_REL, CONTRACT_REL)), ("E", (EVIDENCE_REL, REPORT_REL))):
            for rel in rels:
                a, b, main = roots[0] / rel, roots[1] / rel, PROJECT_ROOT / rel
                same = a.exists() and b.exists() and main.exists() and ev.same_bytes(a, b) and ev.same_bytes(a, main)
                ok &= same
                print(f"  {'PASS' if same else 'FAIL':<6}{layer} {rel.as_posix()}")
    print(f"\nA15.1 {'PASS' if ok else 'FAIL'} — two builds (PYTHONHASHSEED 0 and 1) and the canonical outputs agree "
          "on content, artifact bytes and evidence")
    return 0 if ok else 1


# The historical validators this step reruns, and the listings their write-scope gates print once later
# outputs exist.
LATER_PROCESSED = sorted([*(f"blocks/{b}.parquet" for b in BLOCKS), "fairness_code_gender.parquet", DEV_REL.name])
LATER_TOP_LEVEL = ["blocks", "fairness_code_gender.parquet", DEV_REL.name]
LATER_ARTIFACTS = sorted([splits.artifact_paths()[0].name, CONTRACT_REL.name])
BASELINE = rg.Baseline(
    expected=EXPECTED_GOVERNANCE,
    validators={"STEP 2.6": "scripts/aggregate_pos_card.py", "STEP 2.5 INST": "scripts/aggregate_installments.py",
                "STEP 2.5 PREV": "scripts/aggregate_previous.py", "STEP 2.4": "scripts/aggregate_bureau.py",
                "STEP 2.3": "scripts/clean_application.py", "STEP 2.2": "scripts/split_holdout.py",
                "STEP 2.1": "scripts/prepare_inputs.py", "STEP 1.8": "scripts/phase1_handoff.py"},
    drift_steps=("STEP 2.2", "STEP 2.3"),
    later_listings={
        "STEP 2.6": {"data/processed": LATER_PROCESSED, "artifacts": LATER_ARTIFACTS},
        "STEP 2.5 INST": {"data/processed": LATER_PROCESSED, "artifacts": LATER_ARTIFACTS},
        "STEP 2.5 PREV": {"data/processed": LATER_PROCESSED, "artifacts": LATER_ARTIFACTS},
        "STEP 2.4": {"data/processed": LATER_PROCESSED, "artifacts": LATER_ARTIFACTS},
        "STEP 2.3": {"data/processed": LATER_PROCESSED, "artifacts": LATER_ARTIFACTS},
        "STEP 2.2": {"data/processed": LATER_TOP_LEVEL, "artifacts": LATER_ARTIFACTS},
        "STEP 2.1": {"data/processed": LATER_TOP_LEVEL, "artifacts": LATER_ARTIFACTS},
    },
    allowed_changes=ALLOWED_STATUS,
    write_scope=write_scope_problems,
)
# Historical determinism gates that must pass outright, with no drift accepted.
DETERMINISM_GATES = {"STEP 2.6": ("scripts/aggregate_pos_card.py", "G20"),
                     "STEP 2.5 INST": ("scripts/aggregate_installments.py", "G20"),
                     "STEP 2.5 PREV": ("scripts/aggregate_previous.py", "G20"),
                     "STEP 2.4": ("scripts/aggregate_bureau.py", "G20")}


def historical_determinism() -> list:
    problems = []
    for step, (script, gate) in DETERMINISM_GATES.items():
        env = {**os.environ, "PYTHONDONTWRITEBYTECODE": "1"}
        done = subprocess.run([sys.executable, str(PROJECT_ROOT / script), "determinism"], cwd=PROJECT_ROOT, env=env,
                              capture_output=True, text=True, check=False)
        layers, verdicts, found = rg.determinism_run(done.returncode, done.stdout, done.stderr, gate)
        if done.returncode != 0 or not layers or any(status != "PASS" for status, _, _ in layers):
            found.append(f"{gate} did not pass on every layer")
        if verdicts != [VERDICT_PASS, VERDICT_PASS]:
            found.append(f"builds reported {verdicts}")
        problems += [f"{step} {gate} determinism: {p}" for p in found]
        print(f"  {'PASS' if not found else 'FAIL':<6}{step} {gate} determinism ({len(layers)} layers)")
    return problems


def regression() -> int:
    status = rg.run(BASELINE)
    print("\nhistorical determinism:")
    problems = historical_determinism()
    for p in problems:
        print(f"  {p}")
    return 1 if status or problems else 0


def main() -> int:
    ap = argparse.ArgumentParser(description="feature-table assembly and final feature contract")
    ap.add_argument("mode", choices=["build", "validate", "determinism", "regression"])
    ap.add_argument("--out-root", type=Path, default=PROJECT_ROOT)
    args = ap.parse_args()
    if args.mode == "build":
        return build(args.out_root)
    if args.mode == "validate":
        return validate(args.out_root)
    if args.mode == "determinism":
        return determinism()
    return regression()


if __name__ == "__main__":
    raise SystemExit(main())
