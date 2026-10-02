import argparse
import ast
import os
import platform
import re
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
from src.contracts import leakage_audit as la  # noqa: E402
from src.features import application  # noqa: E402
from src.loading import RAW_FILE_SPECS, sha256_of, verify_raw_data  # noqa: E402
from src.paths import DATA_RAW, PROJECT_ROOT  # noqa: E402
from src.pipeline import evidence as ev  # noqa: E402
from src.pipeline import splits  # noqa: E402
from src.pipeline.staging import PARQUET_OPTIONS  # noqa: E402

STEP = "STEP 2.3"
ID, TARGET = config.ID_COLUMN, config.TARGET_COLUMN
APP = config.APPLICATION_TABLE
SOURCE_REL = Path("data/interim/application_train.parquet")
STAGING_EVIDENCE_REL = Path("docs/evidence/08-input-staging/evidence.json")
LEAKAGE_EVIDENCE_REL = Path("docs/evidence/06-leakage-evidence/evidence.json")
REPORT_REL = Path("docs/10-application-block.md")
EVIDENCE_REL = Path("docs/evidence/10-application-block/evidence.json")
DEV_BLOCK_REL = Path("data/processed/blocks/application.parquet")
DEV_FAIRNESS_REL = Path("data/processed/fairness_code_gender.parquet")

PINS = {
    "docs/evidence/01-khao-sat-application-train/evidence.json":
        "6d62d55c56bedf37d5a7a5cc61f467abce9bbe8dd791953f76d1db119e6526d5",
    "docs/evidence/05-temporal-semantics/evidence.json":
        "6f5e4b271ef441ea3d1b6965fffcee1668bb8b2feca577757ed18d036f2d9983",
    LEAKAGE_EVIDENCE_REL.as_posix(): "ecde38cc8b1578d894dc8b83a8c8e0e9fa5b2e9ba3ec50ca7ba58df18988be0d",
    "docs/evidence/07-phase-1-handoff/evidence.json":
        "bbf9a42cea7e13d2f3cf396135d8bc25bd4d51e5bcfbb060ec525a4a49da2b76",
    STAGING_EVIDENCE_REL.as_posix(): "d8ce45e401931142080d2cbdfc9eb1e816a2ebce5e946c1a2a96a9fdf8d8668a",
    splits.SEAL_EVIDENCE_REL.as_posix(): "a08e2708d85a6d4fd1f81d7ab402eb8ee647c6eefa49441f1f79acd4d3973508",
}
EXPECTED_GOVERNANCE = (57, 9, 8)
EXPECTED_AUDIT = (7, 14)
DECISION_REFS = {"CS-01": "P7 (2026-10-01)", "CS-02": "W7 (2026-10-01)"}
HOLDOUT_FIELDS = ("path", "file_sha256", "content_sha256", "columns")

VERDICT_PASS = "PASS"
VERDICT_STOP = "STOP"

NOTES = {
    "same_person": ("Different `SK_ID_CURR` values cannot be assumed to represent different real-world persons "
                    "beyond what the available dataset evidence can establish; same-person leakage across "
                    "`SK_ID_CURR` is not claimed to be solved."),
    "no_fit": ("The block is built by column selection and sorting by `SK_ID_CURR` only. No parameter is learned "
               "from data; every value, missing value and occurrence of 365243 is kept exactly."),
    "unresolved_preserved": ("365243, XNA, Unknown, 0, -1 and missing values keep their values and their "
                             "unresolved status; no meaning is assigned to them."),
    "seal_scope": ("Holdout rows are built inside the access-controlled routing function and written straight to "
                   "the sealed directory. Every comparison on Holdout rows runs inside that function and is "
                   "reported as PASS or FAIL only; no Holdout statistic is recorded."),
    "clip_reconciliation": ("The fourteen-field contract schema has no clip field; no clip policy is "
                            "instantiated here."),
    "scan_limit": ("The no-fit scan and the access scan are defense in depth: they detect named calls, imports "
                   "and literals, not behaviour built at runtime by other means. The routing function hands Holdout "
                   "rows to the caller-supplied build function; that function is reviewed code, and the scans do not "
                   "prove what it does with them."),
}

NO_FIT_CALLS = {"fit", "fit_transform", "transform", "fillna", "interpolate", "replace", "clip", "quantile", "mean",
                "median", "std", "groupby", "agg", "aggregate", "get_dummies"}
NO_FIT_FILES = ("src/features/application.py", "src/contracts/feature_contract.py", "src/contracts/leakage_audit.py")
ROUTING_FUNCTIONS = ("_is_numeric", "_missing", "canonical", "_column_equal", "canonical_problems", "canonical_sha256",
                     "_value_count", "_counts", "_parquet_bytes", "settle_parquet", "sealed_file_stats",
                     "sealed_dir_problems", "_verified_membership", "route_block")

ALLOWED_STATUS = (
    "src/features/application.py", "src/contracts/feature_contract.py", "src/contracts/leakage_audit.py",
    "src/pipeline/splits.py", "scripts/clean_application.py", "tests/test_application.py",
    "tests/test_feature_contract.py", "tests/test_leakage_audit.py", REPORT_REL.as_posix(), EVIDENCE_REL.as_posix(),
    "plans/260925-roadmap-phase-0-10/execution-contract-step-2-3.md",
    "plans/260925-roadmap-phase-0-10/execution-plan-step-2-3.md",
    "plans/260925-roadmap-phase-0-10/nhat-ky-thuc-thi.md",
    "docs/khao-sat-chi-so-credit-scoring.md", "docs/tieu-chi-danh-gia-du-an.md",
)


def stop(title: str, problems: list) -> None:
    raise SystemExit(f"STOP - {title}:\n" + "\n".join(f"  {p}" for p in problems))


def pass_fail(ok) -> str:
    return "PASS" if ok else "FAIL"


def membership_hashes() -> dict:
    seal = ev.read_json(PROJECT_ROOT / splits.SEAL_EVIDENCE_REL)
    return {k: v for k, v in seal["membership"]["hashes"].items() if k != "provenance"}


def pin_problems() -> list:
    return [p for p, sha in PINS.items() if sha256_of(PROJECT_ROOT / p) != sha]


def staging_reference() -> dict:
    staged = ev.read_json(PROJECT_ROOT / STAGING_EVIDENCE_REL)
    table = staged["tables"][APP]
    return {"verdict": staged["verdict"], "n2_groups": staged["n2"]["groups"],
            "sha256": table["parquet"]["sha256"], "rows": table["parquet"]["rows"],
            "columns": table["csv"]["ordered_columns"], "dtypes": table["parquet"]["dtypes"]}


def seal_problems() -> list:
    seal = ev.read_json(PROJECT_ROOT / splits.SEAL_EVIDENCE_REL)
    hashes = {k: v for k, v in seal["membership"]["hashes"].items() if k != "provenance"}
    now = splits.seal_record(PROJECT_ROOT)
    problems = []
    if seal["verdict"] != "PASS":
        problems.append("Holdout seal evidence is not PASS")
    if splits.stored_hashes(PROJECT_ROOT) != hashes:
        problems.append("stored membership differs from the seal evidence")
    if now["artifacts"] != seal["artifacts"] or now[splits.LOG_KEY] != seal[splits.LOG_KEY]:
        problems.append("sealed membership artifacts or unlock log differ from the seal evidence")
    if now[splits.LOG_KEY]["state"] != splits.initial_unlock_log():
        problems.append("unlock log is not in its initial state")
    if not splits.sealed_access_refused(PROJECT_ROOT):
        problems.append("the access-controlled loader does not refuse")
    return problems


def source_problems(ref: dict) -> list:
    problems = []
    if ref["verdict"] != "PASS" or ref["n2_groups"] != 0:
        problems.append("staging evidence is not PASS with N2 = 0")
    if sha256_of(PROJECT_ROOT / SOURCE_REL) != ref["sha256"]:
        problems.append(f"{SOURCE_REL} differs from the staging evidence")
    return problems


def seal_snapshot() -> dict:
    out = {}
    for rel in splits.artifact_paths():
        path = PROJECT_ROOT / rel
        s = path.stat()
        out[rel.as_posix()] = (sha256_of(path), s.st_size, s.st_mtime_ns)
    return out


def expected_columns(ref: dict) -> dict:
    excluded = set(config.FAIRNESS_ONLY_COLUMNS)
    return {"application": [c for c in ref["columns"] if c not in excluded],
            "fairness_code_gender": [ID, *config.FAIRNESS_ONLY_COLUMNS]}


def expected_dtype_counts(ref: dict) -> dict:
    predictors = [c for c in expected_columns(ref)["application"] if c not in (ID, TARGET)]
    types = [ref["dtypes"][c] for c in predictors]
    return {t: types.count(t) for t in sorted(set(types))}


def read_source(ref: dict) -> pa.Table:
    source = pq.read_table(PROJECT_ROOT / SOURCE_REL)
    if source.column_names != ref["columns"]:
        stop("source columns", ["column names or order differ from the staging evidence"])
    if {f.name: str(f.type) for f in source.schema} != ref["dtypes"]:
        stop("source dtypes", ["column types differ from the staging evidence"])
    return source


def target_independent(source: pa.Table) -> bool:
    # Development rows only: no Holdout row is built outside the routing function.
    dev_ids = pa.array(splits.load_development(PROJECT_ROOT)[ID].to_numpy())
    dev = source.filter(pc.is_in(source.column(ID), value_set=dev_ids))
    flipped = dev.set_column(dev.column_names.index(TARGET), TARGET, pa.array(1 - dev.column(TARGET).to_numpy()))
    a, b = application.build_block(dev), application.build_block(flipped)
    return a.drop_columns([TARGET]).equals(b.drop_columns([TARGET]))


def roles_ok(block: pa.Table, entries: list, expected: list) -> bool:
    kinds = {e["name"]: e["kind"] for e in entries}
    predictors = [n for n in expected if n not in (ID, TARGET)]
    return (block.column_names == expected and [e["name"] for e in entries] == expected
            and kinds.get(ID) == "key" and kinds.get(TARGET) == "label"
            and all(kinds[n] == "predictor" for n in predictors)
            and not set(config.FAIRNESS_ONLY_COLUMNS) & set(block.column_names))


def shape_ok(block: pa.Table, ref: dict) -> bool:
    expected = expected_columns(ref)["application"]
    predictors = [f for f in block.schema if f.name not in (ID, TARGET)]
    counts = {}
    for f in predictors:
        counts[str(f.type)] = counts.get(str(f.type), 0) + 1
    return (block.column_names == expected and counts == expected_dtype_counts(ref)
            and all(str(block.schema.field(c).type) == ref["dtypes"][c] for c in expected))


def no_fit_problems(rel: str, source: str, functions=None) -> list:
    problems = []
    tree = ast.parse(source)
    if functions is None:
        roots = [tree]
    else:
        roots = [n for n in ast.walk(tree) if isinstance(n, ast.FunctionDef) and n.name in functions]
    for root in roots:
        for node in ast.walk(root):
            if isinstance(node, ast.Call):
                f = node.func
                name = f.attr if isinstance(f, ast.Attribute) else getattr(f, "id", "")
                if name in NO_FIT_CALLS:
                    problems.append(f"{rel}:{node.lineno} call {name}")
            elif isinstance(node, ast.Constant) and node.value == "category":
                problems.append(f"{rel}:{node.lineno} category cast")
            elif functions is None and isinstance(node, (ast.Import, ast.ImportFrom)):
                modules = [a.name for a in node.names] if isinstance(node, ast.Import) else [node.module or ""]
                if any(m.split(".")[0] == "sklearn" for m in modules):
                    problems.append(f"{rel}:{node.lineno} import sklearn")
    return problems


def routing_coverage_problems(source: str) -> list:
    tree = ast.parse(source)
    functions = {n.name: n for n in tree.body if isinstance(n, ast.FunctionDef)}
    problems = [f"routing function {name} not found" for name in ROUTING_FUNCTIONS if name not in functions]
    for name in ROUTING_FUNCTIONS:
        for node in ast.walk(functions.get(name, ast.Module(body=[], type_ignores=[]))):
            if isinstance(node, ast.Call) and isinstance(node.func, ast.Name) and node.func.id in functions:
                if node.func.id not in ROUTING_FUNCTIONS + splits.MEMBERSHIP_HELPERS:
                    problems.append(f"{name} calls {node.func.id}, which the no-fit scan does not cover")
    return problems


def no_fit_scan() -> list:
    problems = []
    for rel in NO_FIT_FILES:
        problems += no_fit_problems(rel, (PROJECT_ROOT / rel).read_text(encoding="utf-8"))
    rel = "src/pipeline/splits.py"
    source = (PROJECT_ROOT / rel).read_text(encoding="utf-8")
    problems += no_fit_problems(rel, source, ROUTING_FUNCTIONS)
    problems += routing_coverage_problems(source)
    return problems


def governance_counts() -> tuple:
    dec = (PROJECT_ROOT / "docs/quyet-dinh-da-chot.md").read_text(encoding="utf-8")
    heads = [int(h) for h in re.findall(r"^## DEC-(\d{3}) ", dec, re.M)]
    scope = (PROJECT_ROOT / "docs/00-pham-vi-du-an.md").read_text(encoding="utf-8")
    section = scope.split("## 13. ", 1)[1].split("\n## ", 1)[0]
    open_items = sum(1 for line in section.split("\n") if re.match(r"^\| \d+ \|", line))
    return len(heads), sum(1 for h in heads if h >= 49), open_items


def provenance_block() -> dict:
    return {
        "python": platform.python_version(),
        "pandas": pd.__version__,
        "pyarrow": pa.__version__,
        "numpy": np.__version__,
        "parquet_writer_options": PARQUET_OPTIONS,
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
    return {"application": e["block"]["holdout"], "fairness_code_gender": e["fairness"]["holdout"],
            "development": e["block"]["development"]["sha256"], "fairness": e["fairness"]["development"]["sha256"]}


def holdout_entry(record: dict) -> dict:
    return {k: record[k] for k in HOLDOUT_FIELDS}


def leakage_section(block: pa.Table) -> tuple:
    e06 = ev.read_json(PROJECT_ROOT / LEAKAGE_EVIDENCE_REL)
    assessments = la.application_assessments(e06)
    entries = application.contract_entries(block.schema, assessments)
    records = la.records_from_step17(assessments, block.column_names, DECISION_REFS, EVIDENCE_REL.as_posix())
    block_level = assessments["block"]
    cov = la.coverage(assessments, entries, block_level)
    contract = {
        "fields": list(fc.FIELDS),
        "vocabularies": {"kind": list(fc.KINDS), "dtype": list(fc.DTYPES), "missing_semantics": list(fc.MISSING_SEMANTICS),
                         "ablation_groups": list(fc.ABLATION_GROUPS), "leakage_status": list(fc.LEAKAGE_STATUSES)},
        "transforms": dict(fc.TRANSFORMS),
        "entries": entries,
        "excluded": dict(fc.EXCLUDED_SOURCE_COLUMNS),
        "problems": fc.validate(entries),
    }
    audit = {"records": records, "problems": la.validate(records, assessments)}
    provenance = {"block_level": block_level, "coverage": {**cov, "provenance": ev.DERIVED}}
    return contract, audit, provenance


def leakage_ok(contract: dict, audit: dict, provenance: dict) -> bool:
    cov = provenance["coverage"]
    n_records = len(audit["records"])
    n_assessments = sum(len(r["step17_assessments"]) for r in audit["records"])
    return (not contract["problems"] and not audit["problems"] and (n_records, n_assessments) == EXPECTED_AUDIT
            and not cov["missing"] and not cov["duplicated"]
            and cov["expected"] == cov["feature_level"] + cov["block_level"])


def route(out_root: Path, source: pa.Table, ref: dict, committed: dict, compare_only: bool) -> tuple:
    columns = expected_columns(ref)
    try:
        dev_block, block_rec = splits.route_block(PROJECT_ROOT, out_root, source, application.build_block,
                                                  "application", columns["application"],
                                                  committed.get("application"), compare_only)
        dev_fair, fair_rec = splits.route_block(PROJECT_ROOT, out_root, source, application.build_fairness,
                                                "fairness_code_gender", columns["fairness_code_gender"],
                                                committed.get("fairness_code_gender"), compare_only)
    except splits.HoldoutAccessError as exc:
        stop("routing", [str(exc)])
    return dev_block, block_rec, dev_fair, fair_rec


def build(out_root: Path) -> int:
    before = verify_raw_data()
    if before:
        stop("raw integrity before the build", before)
    ref = staging_reference()
    problems = pin_problems() + source_problems(ref) + seal_problems()
    if problems:
        stop("pre-read checks", problems)
    snapshot = seal_snapshot()
    raw_before = {n: sha256_of(DATA_RAW / n) for n in RAW_FILE_SPECS}

    source = read_source(ref)
    committed = committed_records()
    dev_block, block_rec, dev_fair, fair_rec = route(out_root, source, ref, committed, compare_only=False)
    try:
        dev_sha = splits.settle_parquet(out_root / DEV_BLOCK_REL, dev_block, committed.get("development"))
        fair_sha = splits.settle_parquet(out_root / DEV_FAIRNESS_REL, dev_fair, committed.get("fairness"))
    except splits.ArtifactMismatch as exc:
        stop("Development artifacts", [str(exc)])

    contract, audit, provenance = leakage_section(dev_block)
    independent = target_independent(source)
    roles = roles_ok(dev_block, contract["entries"], expected_columns(ref)["application"])
    shape = shape_ok(dev_block, ref)
    fit_scan = no_fit_scan()
    access = splits.access_scan(PROJECT_ROOT)

    after = verify_raw_data()
    raw_unchanged = raw_before == {n: sha256_of(DATA_RAW / n) for n in RAW_FILE_SPECS}
    seal_unchanged = snapshot == seal_snapshot() and not seal_problems()
    dec, dec_new, open_items = governance_counts()
    checks_ok = all(block_rec["checks"].values()) and all(fair_rec["checks"].values())
    ok = (checks_ok and independent and roles and shape and leakage_ok(contract, audit, provenance) and not fit_scan
          and not access["violations"] and not after and raw_unchanged and seal_unchanged
          and (dec, dec_new, open_items) == EXPECTED_GOVERNANCE)

    evidence = {
        "step": STEP,
        "title": "Application block, feature contract and leakage-audit template",
        "provenance": provenance_block(),
        "raw_integrity": {"before": before, "after": after, "sha256_unchanged": raw_unchanged},
        "source": {"path": SOURCE_REL.as_posix(), "sha256": sha256_of(PROJECT_ROOT / SOURCE_REL),
                   "sha256_reference": {"value": ref["sha256"], "provenance": ev.REUSED,
                                        "source": f"{STAGING_EVIDENCE_REL.as_posix()} · tables.{APP}.parquet.sha256"},
                   "rows": {"value": ref["rows"], "provenance": ev.REUSED,
                            "source": f"{STAGING_EVIDENCE_REL.as_posix()} · tables.{APP}.parquet.rows"},
                   "columns": source.num_columns},
        "membership": {"hashes": {"value": membership_hashes(), "provenance": ev.REUSED,
                                  "source": f"{splits.SEAL_EVIDENCE_REL.as_posix()} · membership.hashes"},
                       "verified": pass_fail(seal_unchanged), "verified_provenance": ev.NEW},
        "block": {
            "columns": dev_block.column_names,
            "excluded_columns": sorted(fc.EXCLUDED_SOURCE_COLUMNS),
            "dtypes": {f.name: str(f.type) for f in dev_block.schema},
            "development": {"path": DEV_BLOCK_REL.as_posix(), "sha256": dev_sha,
                            "content_sha256": splits.canonical_sha256(dev_block), "rows": dev_block.num_rows,
                            "provenance": ev.NEW},
            "holdout": holdout_entry(block_rec),
            "checks": {k: pass_fail(v) for k, v in block_rec["checks"].items()},
            "target_independence": pass_fail(independent),
            "roles": {"key": ID, "label": TARGET, "predictors": len(dev_block.column_names) - 2,
                      "check": pass_fail(roles)},
            "shape": {"predictor_dtypes": expected_dtype_counts(ref), "provenance": ev.DERIVED,
                      "source": f"{STAGING_EVIDENCE_REL.as_posix()} · tables.{APP}.parquet.dtypes",
                      "check": pass_fail(shape)},
        },
        "fairness": {
            "columns": dev_fair.column_names,
            "development": {"path": DEV_FAIRNESS_REL.as_posix(), "sha256": fair_sha,
                            "content_sha256": splits.canonical_sha256(dev_fair), "rows": dev_fair.num_rows,
                            "provenance": ev.NEW},
            "holdout": holdout_entry(fair_rec),
            "checks": {k: pass_fail(v) for k, v in fair_rec["checks"].items()},
        },
        "contract": contract,
        "leakage_audit": audit,
        "leakage_provenance": provenance,
        "scope_scan": fit_scan,
        "access_scan": access,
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
    b, f = e["block"], e["fairness"]
    entries = e["contract"]["entries"]
    w("# Application block, feature contract and leakage-audit template")
    w("")
    w(f"**Verdict: {e['verdict']}**")
    w("")
    w(e["notes"]["no_fit"])
    w("")
    w("## 1. Source and integrity")
    w("")
    s, ri = e["source"], e["raw_integrity"]
    w("| Check | Value |")
    w("|---|---|")
    w(f"| Source | `{s['path']}` |")
    w(f"| Source SHA-256 (NEW) | `{s['sha256']}` |")
    w(f"| Source SHA-256 in the staging evidence (REUSED) | `{s['sha256_reference']['value']}` |")
    w(f"| Source rows (REUSED) · columns | {fmt(s['rows']['value'])} · {s['columns']} |")
    w(f"| Raw integrity problems before / after | {len(ri['before'])} / {len(ri['after'])} |")
    w(f"| Raw SHA-256 unchanged | {'yes' if ri['sha256_unchanged'] else 'no'} |")
    w(f"| Sealed membership verified against `{e['membership']['hashes']['source']}` | {e['membership']['verified']} |")
    w("")
    w("## 2. Block schema and roles")
    w("")
    kinds = [x["kind"] for x in entries]
    w(f"{len(b['columns'])} columns in staged order; excluded: "
      f"{', '.join(f'`{c}`' for c in b['excluded_columns'])}. Key `{ID}`, label `{TARGET}`, "
      f"{kinds.count('predictor')} predictors. Roles check: {b['roles']['check']}. Shape check against the staging "
      f"evidence: {b['shape']['check']}.")
    w("")
    dtypes = [b["dtypes"][c] for c in b["columns"] if c not in (ID, TARGET)]
    w("| Predictor dtype | Columns |")
    w("|---|---:|")
    for t in sorted(set(dtypes)):
        w(f"| `{t}` | {dtypes.count(t)} |")
    w("")
    w("## 3. Routing and partition invariance")
    w("")
    w("Development and Holdout blocks are built inside the access-controlled routing function. Every check "
      "below compares the full source with the two partitions inside that function; only the result leaves it.")
    w("")
    w("| Check | Application block | Fairness artifact |")
    w("|---|---|---|")
    for k in sorted(b["checks"]):
        w(f"| `{k}` | {b['checks'][k]} | {f['checks'].get(k, '—')} |")
    w(f"| `target_independence` | {b['target_independence']} | — |")
    w("")
    w("## 4. Artifacts")
    w("")
    w("| Artifact | Path | File SHA-256 | Content SHA-256 |")
    w("|---|---|---|---|")
    for label, part in (("Development block", b["development"]), ("Fairness, Development", f["development"])):
        w(f"| {label} ({fmt(part['rows'])} rows) | `{part['path']}` | `{part['sha256']}` | `{part['content_sha256']}` |")
    for label, part in (("Holdout block", b["holdout"]), ("Fairness, Holdout", f["holdout"])):
        w(f"| {label} | `{part['path']}` | `{part['file_sha256']}` | `{part['content_sha256']}` |")
    w("")
    w(e["notes"]["seal_scope"])
    w("")
    w("## 5. Feature contract")
    w("")
    w(f"Fields ({len(e['contract']['fields'])}): {', '.join(f'`{x}`' for x in e['contract']['fields'])}. "
      f"Entries: {len(entries)}. Problems: {len(e['contract']['problems'])}. `categories` is null in every entry; "
      "every entry is a raw input with transform `identity` and parameter source "
      f"`{e['contract']['transforms']['identity']}`.")
    w("")
    w("| Column | Kind | Direct STEP 1.7 assessments | Block references |")
    w("|---|---|---|---|")
    for x in entries:
        leak = x["leakage"]
        if leak == fc.NOT_APPLICABLE:
            w(f"| `{x['name']}` | {x['kind']} | {fc.NOT_APPLICABLE} | — |")
        elif isinstance(leak["direct"], list):
            direct = "; ".join(f"{a['assessment_id']} {a['status']}" for a in leak["direct"])
            w(f"| `{x['name']}` | {x['kind']} | {direct} | {', '.join(leak['block_references']) or '—'} |")
    others = [x for x in entries if isinstance(x["leakage"], dict) and x["leakage"]["direct"] == fc.NO_STATUS]
    w("")
    w(f"The other {len(others)} predictors carry `{fc.NO_STATUS}` with the block reference to the set-level "
      "assessment below.")
    w("")
    w("## 6. Leakage provenance and audit records")
    w("")
    for blk in e["leakage_provenance"]["block_level"]:
        statuses = "; ".join(f"{a['assessment_id']} {a['status']}" for a in blk["assessments"])
        w(f"Block-level assessment `{blk['constituent_id']}` over {len(blk['columns'])} columns: {statuses}. It is "
          "not split into per-feature statuses.")
    cov = e["leakage_provenance"]["coverage"]
    w("")
    w(f"Coverage of the STEP 1.7 application assessments: {cov['expected']} expected, {cov['feature_level']} "
      f"feature-level, {cov['block_level']} block-level, missing {len(cov['missing'])}, duplicated "
      f"{len(cov['duplicated'])}.")
    w("")
    w("| Audit record | Assessments | Decision reference |")
    w("|---|---|---|")
    for r in e["leakage_audit"]["records"]:
        w(f"| `{r['feature']}` | {'; '.join(a['assessment_id'] + ' ' + a['status'] for a in r['step17_assessments'])} "
          f"| {r['owner_decision_ref']} |")
    w("")
    w(f"Finding wording: {e['leakage_audit']['records'][0]['finding'] if e['leakage_audit']['records'] else '—'}")
    w("")
    w("## 7. Preserved unresolved items")
    w("")
    w(e["notes"]["unresolved_preserved"])
    w("")
    w("## 8. Limitations")
    w("")
    for k in ("same_person", "clip_reconciliation", "scan_limit"):
        w(f"- {e['notes'][k]}")
    w(f"- No-fit scan findings: {len(e['scope_scan'])}. Access-scan violations: {len(e['access_scan']['violations'])}.")
    w("")
    w("## 9. Reproduction")
    w("")
    w("From the project root, with the pinned environment:")
    w("")
    w("```")
    w(".venv/bin/python scripts/clean_application.py build")
    w(".venv/bin/python scripts/clean_application.py validate")
    w(".venv/bin/python scripts/clean_application.py determinism")
    w("```")
    w("")
    w("## 10. Provenance")
    w("")
    pv = e["provenance"]
    g = e["governance"]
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
    problems = []
    problems += splits.sealed_dir_problems(PROJECT_ROOT)
    processed = files_under(PROJECT_ROOT / "data/processed")
    if processed != {DEV_BLOCK_REL.relative_to("data/processed").as_posix(),
                     DEV_FAIRNESS_REL.relative_to("data/processed").as_posix()}:
        problems.append(f"data/processed holds {sorted(processed)}")
    interim = files_under(PROJECT_ROOT / "data/interim")
    if interim != {f"{n.removesuffix('.csv')}.parquet" for n in (config.APPLICATION_TABLE, *config.AUXILIARY_TABLES)}:
        problems.append(f"data/interim holds {sorted(interim)}")
    if files_under(PROJECT_ROOT / "artifacts") != {splits.artifact_paths()[0].name}:
        problems.append("artifacts holds unexpected files")
    status = subprocess.run(["git", "status", "--porcelain=v1", "--untracked-files=all"], cwd=PROJECT_ROOT,
                            capture_output=True, text=True, check=True).stdout.splitlines()
    problems += [f"unexpected change: {line}" for line in status if line[3:] not in ALLOWED_STATUS]
    return problems


def exposure_problems(e: dict, records: list) -> list:
    problems = []
    for r in records:
        if set(r) != {"block", "path", "file_sha256", "content_sha256", "columns", "checks"}:
            problems.append(f"routing record {r.get('block')} exposes unexpected fields")
        if not all(isinstance(v, bool) for v in r["checks"].values()):
            problems.append(f"routing record {r.get('block')} holds non-boolean checks")
    for part in (e["block"]["holdout"], e["fairness"]["holdout"]):
        if set(part) != set(HOLDOUT_FIELDS):
            problems.append("Holdout evidence holds fields beyond path, hashes and columns")
    text = ev.canonical_json(e)
    for key in ("nan_counts", "value_365243_counts", "class_counts", "frequencies"):
        if f'"{key}"' in text:
            problems.append(f"evidence holds {key}")
    return problems


def validate(root: Path) -> int:
    e = ev.read_json(root / EVIDENCE_REL)
    results = []

    def gate(code, title, ok, detail=""):
        results.append(bool(ok))
        print(f"  {'PASS' if ok else 'FAIL':<6}{code} {title}" + (f"   [{detail}]" if detail and not ok else ""))

    snapshot = seal_snapshot()
    now = verify_raw_data()
    gate("G1", "raw integrity 8/8 before the build", e["raw_integrity"]["before"] == [] and not now, str(now))
    raw_now = {f"data/raw/{n}": sha256_of(DATA_RAW / n) for n in RAW_FILE_SPECS}
    recorded_raw = {r["file"]: r["sha256"] for r in e["provenance"]["raw_files"]}
    gate("G2", "raw integrity 8/8 after the build; raw SHA-256 unchanged",
         e["raw_integrity"]["after"] == [] and e["raw_integrity"]["sha256_unchanged"] and raw_now == recorded_raw)
    gate("G3", "pinned evidence intact (01, 05, 06, 07, 08, 09)", not pin_problems(), str(pin_problems()))
    ref = staging_reference()
    gate("G4", "source SHA-256 equals the staging evidence; staging and seal evidence PASS",
         not source_problems(ref) and e["source"]["sha256"] == ref["sha256"], str(source_problems(ref)))
    gate("G5", "sealed membership, seal hashes and unlock log verified; unlock_count = 0", not seal_problems(),
         str(seal_problems()))

    source = read_source(ref)
    columns = expected_columns(ref)
    dev_file = pq.read_table(root / DEV_BLOCK_REL)
    fair_file = pq.read_table(root / DEV_FAIRNESS_REL)
    gate("G6", "schema: staged columns minus the fairness column, staged dtypes and dtype counts",
         shape_ok(dev_file, ref) and dev_file.column_names == e["block"]["columns"]
         and fair_file.column_names == columns["fairness_code_gender"])

    def outputs():
        processed = {p: p.stat().st_mtime_ns for p in (root / "data/processed").rglob("*") if p.is_file()}
        return processed, splits.sealed_file_stats(root)

    out_before = outputs()
    dev_block, block_rec, dev_fair, fair_rec = route(root, source, ref, committed_records(), compare_only=True)
    out_after = outputs()
    bc, fcks = block_rec["checks"], fair_rec["checks"]
    layers = ("conservation", "disjointness", "membership_equal", "canonical_equivalence")
    gate("G7", "partition invariance: conservation, disjointness and membership, canonical value equivalence",
         all(bc[k] and fcks[k] for k in layers))
    gate("G8", "value-preservation oracle: values, dtypes and TARGET equal the source",
         all(bc[k] and fcks[k] for k in ("value_preservation", "dtypes_equal")) and bc["target_preserved"]
         and "target_preserved" not in fcks)
    gate("G9", "missing values and 365243 preserved per column",
         all(bc[k] and fcks[k] for k in ("missing_preserved", "value_365243_preserved")))
    contract, audit, provenance = leakage_section(dev_block)
    gate("G10", "roles: key, label, predictors; fairness column only in the fairness artifact; TARGET-independent",
         roles_ok(dev_block, contract["entries"], columns["application"]) and target_independent(source)
         and "CODE_GENDER" not in dev_block.column_names and "CODE_GENDER" in dev_fair.column_names)
    exposure = exposure_problems(e, [block_rec, fair_rec])
    gate("G11", "routing exposes only Development data and non-sensitive metadata; compare-only wrote nothing",
         not exposure and out_before == out_after, str(exposure))
    gate("G12", "feature contract: 14 fields, vocabularies, categories null, identity, leakage shape",
         not contract["problems"] and contract == e["contract"], str(contract["problems"][:3]))
    gate("G13", "leakage: 7 audit records with 14 assessments; STEP 1.7 provenance complete and verbatim",
         leakage_ok(contract, audit, provenance) and audit == e["leakage_audit"] and provenance == e["leakage_provenance"],
         str(provenance["coverage"]))
    fit_scan = no_fit_scan()
    gate("G14", "no-fit scan", not fit_scan and fit_scan == e["scope_scan"], str(fit_scan[:5]))
    access = splits.access_scan(PROJECT_ROOT)
    gate("G15", "access scan clean", not access["violations"] and access == e["access_scan"],
         str(access["violations"][:5]))
    gate("G16", "sealed blocks equal the recorded bytes; nothing overwritten",
         bc["sealed_bytes_equal"] and fcks["sealed_bytes_equal"]
         and holdout_entry(block_rec) == e["block"]["holdout"] and holdout_entry(fair_rec) == e["fairness"]["holdout"]
         and sha256_of(root / DEV_BLOCK_REL) == e["block"]["development"]["sha256"]
         and sha256_of(root / DEV_FAIRNESS_REL) == e["fairness"]["development"]["sha256"]
         and splits.canonical_sha256(dev_block) == splits.canonical_sha256(dev_file) == e["block"]["development"]["content_sha256"]
         and splits.canonical_sha256(dev_fair) == splits.canonical_sha256(fair_file) == e["fairness"]["development"]["content_sha256"])
    gate("G17", "report equals the rendering of the evidence",
         (root / REPORT_REL).read_text(encoding="utf-8") == render(e))
    scope = write_scope_problems()
    gate("G19", "writes only in the allowed paths", not scope, str(scope[:5]))
    counts = governance_counts()
    g = e["governance"]
    gate("G21", "governance counts DEC 57 · DEC-049+ 9 · [CHƯA CHỐT] 8",
         counts == EXPECTED_GOVERNANCE == (g["dec"], g["dec_049_plus"], g["chua_chot"]), str(counts))
    gate("—", "seal files unchanged during validation", snapshot == seal_snapshot())
    gate("—", f"verdict recorded as {VERDICT_PASS}", e["verdict"] == VERDICT_PASS, e["verdict"])
    fails = results.count(False)
    print(f"\nPASS {results.count(True)} · FAIL {fails} (G18 determinism and G20 pytest run separately)")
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
        content = [(x["block"]["development"]["content_sha256"], x["block"]["holdout"]["content_sha256"],
                    x["fairness"]["development"]["content_sha256"], x["fairness"]["holdout"]["content_sha256"])
                   for x in evidences]
        same_m = len(content) == 3 and len(set(content)) == 1
        ok &= same_m
        print(f"  {'PASS' if same_m else 'FAIL':<6}M canonical content hashes")
        sealed = [(x["block"]["holdout"]["file_sha256"], x["fairness"]["holdout"]["file_sha256"]) for x in evidences]
        same_sealed = len(sealed) == 3 and len(set(sealed)) == 1
        ok &= same_sealed
        print(f"  {'PASS' if same_sealed else 'FAIL':<6}A sealed block bytes (recorded SHA-256)")
        for layer, rels in (("A", (DEV_BLOCK_REL, DEV_FAIRNESS_REL)), ("E", (EVIDENCE_REL, REPORT_REL))):
            for rel in rels:
                a, b, main = roots[0] / rel, roots[1] / rel, PROJECT_ROOT / rel
                same = a.exists() and b.exists() and main.exists() and ev.same_bytes(a, b) and ev.same_bytes(a, main)
                ok &= same
                print(f"  {'PASS' if same else 'FAIL':<6}{layer} {rel.as_posix()}")
    print(f"\nG18 {'PASS' if ok else 'FAIL'} — two builds (PYTHONHASHSEED 0 and 1) and the canonical outputs agree "
          "on content, artifact bytes and evidence")
    return 0 if ok else 1


def main() -> int:
    ap = argparse.ArgumentParser(description="Application block, feature contract and leakage-audit template")
    ap.add_argument("mode", choices=["build", "validate", "determinism"])
    ap.add_argument("--out-root", type=Path, default=PROJECT_ROOT)
    args = ap.parse_args()
    if args.mode == "build":
        return build(args.out_root)
    if args.mode == "validate":
        return validate(args.out_root)
    return determinism()


if __name__ == "__main__":
    raise SystemExit(main())
