import argparse
import ast
import os
import platform
import re
import subprocess
import sys
import tempfile
from importlib.metadata import version
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402
import pyarrow as pa  # noqa: E402
import pyarrow.parquet as pq  # noqa: E402

from src import config  # noqa: E402
from src.loading import RAW_FILE_SPECS, sha256_of, verify_raw_data  # noqa: E402
from src.paths import DATA_RAW, PROJECT_ROOT  # noqa: E402
from src.pipeline import evidence as ev  # noqa: E402
from src.pipeline import splits  # noqa: E402
from src.pipeline.staging import PARQUET_OPTIONS  # noqa: E402

STEP = "STEP 2.2"
ID, TARGET = config.ID_COLUMN, config.TARGET_COLUMN
SOURCE_REL = Path("data/interim/application_train.parquet")
STAGING_EVIDENCE_REL = Path("docs/evidence/08-input-staging/evidence.json")
PHASE1_EVIDENCE_REL = Path("docs/evidence/01-khao-sat-application-train/evidence.json")
REPORT_REL = Path("docs/09-holdout-seal.md")
EVIDENCE_REL = splits.SEAL_EVIDENCE_REL
APP = config.APPLICATION_TABLE

PINS = {
    PHASE1_EVIDENCE_REL.as_posix(): "6d62d55c56bedf37d5a7a5cc61f467abce9bbe8dd791953f76d1db119e6526d5",
    "docs/evidence/07-phase-1-handoff/evidence.json":
        "bbf9a42cea7e13d2f3cf396135d8bc25bd4d51e5bcfbb060ec525a4a49da2b76",
    STAGING_EVIDENCE_REL.as_posix(): "d8ce45e401931142080d2cbdfc9eb1e816a2ebce5e946c1a2a96a9fdf8d8668a",
}
EXPECTED_GOVERNANCE = (57, 9, 8)

VERDICT_PASS = "PASS"
VERDICT_STOP = "STOP"

SAME_PERSON = ("Different `SK_ID_CURR` values cannot be assumed to represent different real-world persons "
               "beyond what the available dataset evidence can establish; same-person leakage across "
               "`SK_ID_CURR` is not claimed to be solved.")
SEAL_SCOPE = ("The seal is a procedural governance seal, not encryption: `TARGET` of every Holdout customer "
              "remains in the raw source and the staged Parquet file. The seal makes any use of the Holdout "
              "detectable through the access-controlled loader, the committed unlock log, the recorded hashes "
              "and the static access scan.")
HOLDOUT_COUNTS_NOTE = ("Holdout class counts are derived as source minus Development. They are split-integrity "
                       "evidence only, not an analytical statistic for any model decision.")
SCAN_LIMIT = ("The static access scan is defense in depth, not proof: it detects literal sealed paths (any case, "
              "text or bytes) and any reference to the gated loader, unlock and path names, including aliased "
              "imports, but it cannot detect a path built at runtime by other means.")

CODE_FILES = ("src/pipeline/splits.py", "scripts/split_holdout.py")
FORBIDDEN_CALLS = {"fit", "fit_transform", "transform", "fillna", "interpolate", "clip", "groupby", "agg",
                   "aggregate", "get_dummies"}
FORBIDDEN_MODULES = {"xgboost", "lightgbm", "catboost", "shap", "optuna", "scipy", "statsmodels"}
SKLEARN_NAMES = {"train_test_split", "StratifiedKFold"}

ALLOWED_STATUS = (
    "src/pipeline/splits.py", "scripts/split_holdout.py", "tests/test_holdout_seal.py",
    "docs/09-holdout-seal.md", *splits.seal_evidence_files(), "docs/quyet-dinh-da-chot.md",
    "plans/260925-roadmap-phase-0-10/execution-contract-step-2-2.md",
    "plans/260925-roadmap-phase-0-10/execution-plan-step-2-2.md",
    "plans/260925-roadmap-phase-0-10/nhat-ky-thuc-thi.md",
    "docs/khao-sat-chi-so-credit-scoring.md", "docs/tieu-chi-danh-gia-du-an.md",
)


def pin_problems() -> list:
    return [p for p, sha in PINS.items() if sha256_of(PROJECT_ROOT / p) != sha]


def staging_reference() -> dict:
    staged = ev.read_json(PROJECT_ROOT / STAGING_EVIDENCE_REL)
    table = staged["tables"][APP]
    return {"verdict": staged["verdict"], "n2_groups": staged["n2"]["groups"],
            "parquet_sha256": table["parquet"]["sha256"], "rows": table["parquet"]["rows"],
            "csv_sha256": table["csv"]["sha256"]}


def source_identity_problems(ref: dict) -> list:
    problems = []
    if ref["verdict"] != "PASS" or ref["n2_groups"] != 0:
        problems.append(f"staging evidence verdict {ref['verdict']}, N2 groups {ref['n2_groups']}")
    actual = sha256_of(PROJECT_ROOT / SOURCE_REL)
    if actual != ref["parquet_sha256"]:
        problems.append(f"{SOURCE_REL} SHA-256 {actual} differs from the staging evidence")
    return problems


def phase1_class_counts() -> dict:
    block = ev.read_json(PROJECT_ROOT / PHASE1_EVIDENCE_REL)["B"]
    return {"0": block["lop_0"], "1": block["lop_1"]}


def read_source() -> pd.DataFrame:
    return pq.read_table(PROJECT_ROOT / SOURCE_REL, columns=[ID, TARGET]).to_pandas()


def source_record(frame: pd.DataFrame, ref: dict) -> dict:
    return {
        "path": SOURCE_REL.as_posix(),
        "sha256": sha256_of(PROJECT_ROOT / SOURCE_REL),
        "sha256_reference": {"value": ref["parquet_sha256"], "provenance": ev.REUSED,
                             "source": f"{STAGING_EVIDENCE_REL.as_posix()} · tables.{APP}.parquet.sha256"},
        "raw_csv": {"file": f"data/raw/{APP}", "sha256": ref["csv_sha256"], "provenance": ev.REUSED,
                    "source": f"{STAGING_EVIDENCE_REL.as_posix()} · tables.{APP}.csv.sha256"},
        "columns_read": [ID, TARGET],
        "ordering": f"{ID} ascending",
        "expected_rows": {"value": ref["rows"], "provenance": ev.REUSED,
                          "source": f"{STAGING_EVIDENCE_REL.as_posix()} · tables.{APP}.parquet.rows"},
        "checks": {**splits.source_checks(frame), "provenance": ev.NEW},
        "class_counts_phase1": {**phase1_class_counts(), "provenance": ev.REUSED,
                                "source": f"{PHASE1_EVIDENCE_REL.as_posix()} · B.lop_0, B.lop_1"},
    }


def source_problems(src: dict) -> list:
    c = src["checks"]
    phase1 = {k: src["class_counts_phase1"][k] for k in ("0", "1")}
    problems = []
    if not c["rows"] == c["distinct_ids"] == src["expected_rows"]["value"] or c["null_ids"]:
        problems.append(f"rows {c['rows']}, distinct IDs {c['distinct_ids']}, null IDs {c['null_ids']}")
    if c["null_targets"] or not set(c["target_values"]) <= {0, 1}:
        problems.append(f"{TARGET} values {c['target_values']}, nulls {c['null_targets']}")
    if c["class_counts"] != phase1:
        problems.append(f"class counts {c['class_counts']} differ from the reused values {phase1}")
    return problems


def membership_record(frame: pd.DataFrame, split: dict) -> dict:
    counts = splits.partition_counts(frame, split)
    return {
        "hashes": {**splits.membership_hashes(split), "provenance": ev.NEW},
        "development": {**counts["development"], "provenance": ev.NEW},
        "holdout": {**counts["holdout"], "provenance": {"rows": ev.NEW, "class_counts": ev.DERIVED},
                    "class_counts_basis": "source minus development"},
        "folds": {**counts["folds"], "provenance": ev.NEW},
        "checks": {**splits.membership_checks(frame[ID], split), "provenance": ev.NEW},
        "expected": {**splits.expected_sizes(len(frame)), "provenance": ev.DERIVED,
                     "basis": "ceil(holdout_ratio × rows); rows − holdout; development rows / n_folds"},
    }


def membership_problems(m: dict, src: dict) -> list:
    c = m["checks"]
    problems = []
    if c["overlap"]:
        problems.append(f"overlap {c['overlap']}")
    if not c["union_equals_source"] or c["missing"] or c["extra"]:
        problems.append(f"union equals source {c['union_equals_source']}, missing {c['missing']}, extra {c['extra']}")
    if c["duplicates_development"] or c["duplicates_holdout"]:
        problems.append(f"duplicates {c['duplicates_development']} / {c['duplicates_holdout']}")
    if m["development"]["rows"] + m["holdout"]["rows"] != src["checks"]["rows"]:
        problems.append("development + holdout rows differ from the source")
    problems += splits.stratification_problems(src["checks"]["class_counts"], m["holdout"]["class_counts"],
                                               m["holdout"]["rows"])
    problems += splits.fold_partition_problems(m["development"]["rows"], m["folds"])
    problems += splits.fold_stratification_problems(m["development"]["class_counts"], m["folds"])
    return problems


def recorded_hashes(path: Path):
    if not path.exists():
        return None
    hashes = dict(ev.read_json(path)["membership"]["hashes"])
    hashes.pop("provenance", None)
    return hashes


def stop(title: str, problems: list) -> None:
    raise SystemExit(f"STOP - {title}:\n" + "\n".join(f"  {p}" for p in problems))


def scope_scan() -> list:
    problems = []
    for rel in CODE_FILES:
        tree = ast.parse((PROJECT_ROOT / rel).read_text(encoding="utf-8"))
        for node in ast.walk(tree):
            if isinstance(node, ast.Call):
                f = node.func
                name = f.attr if isinstance(f, ast.Attribute) else getattr(f, "id", "")
                if name in FORBIDDEN_CALLS:
                    problems.append(f"{rel}:{node.lineno} call {name}")
            elif isinstance(node, ast.Import):
                for a in node.names:
                    root = a.name.split(".")[0]
                    if root in FORBIDDEN_MODULES or root == "sklearn":
                        problems.append(f"{rel}:{node.lineno} import {a.name}")
            elif isinstance(node, ast.ImportFrom):
                module = node.module or ""
                if module.split(".")[0] in FORBIDDEN_MODULES:
                    problems.append(f"{rel}:{node.lineno} import {module}")
                if module.split(".")[0] == "sklearn" and (
                        module != "sklearn.model_selection" or {a.name for a in node.names} - SKLEARN_NAMES):
                    problems.append(f"{rel}:{node.lineno} import from {module}")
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
        "scikit_learn": version("scikit-learn"),
        "parquet_writer_options": PARQUET_OPTIONS,
        "raw_files": [{"file": f"data/raw/{n}", "sha256": sha256_of(DATA_RAW / n)} for n in sorted(RAW_FILE_SPECS)],
        "pins": [{"file": p, "sha256": s} for p, s in PINS.items()],
    }


def build(out_root: Path) -> int:
    before = verify_raw_data()
    if before:
        stop("raw integrity before the build", before)
    if pin_problems():
        stop("pinned evidence differs", pin_problems())
    ref = staging_reference()
    identity = source_identity_problems(ref)
    if identity:
        stop("source identity", identity)
    raw_before = {n: sha256_of(DATA_RAW / n) for n in RAW_FILE_SPECS}

    frame = read_source()
    src = source_record(frame, ref)
    if source_problems(src):
        stop("source checks", source_problems(src))
    split = splits.make_split(frame)
    membership = membership_record(frame, split)
    if membership_problems(membership, src):
        stop("membership checks", membership_problems(membership, src))
    committed = PROJECT_ROOT / EVIDENCE_REL
    try:
        seal = splits.seal_split(out_root, split, {"path": SOURCE_REL.as_posix(), "sha256": src["sha256"]},
                                 ev.read_json(committed) if committed.exists() else None)
    except splits.HoldoutAccessError as exc:
        stop("seal", [str(exc)])
    scan = splits.access_scan(PROJECT_ROOT)
    scope = scope_scan()

    after = verify_raw_data()
    raw_unchanged = raw_before == {n: sha256_of(DATA_RAW / n) for n in RAW_FILE_SPECS}
    dec, dec_new, open_items = governance_counts()
    ok = not after and raw_unchanged and not scan["violations"] and not scope \
        and (dec, dec_new, open_items) == EXPECTED_GOVERNANCE
    evidence = {
        "step": STEP,
        "title": "Development/Holdout split and Holdout seal",
        "provenance": provenance_block(),
        "raw_integrity": {"before": before, "after": after, "sha256_unchanged": raw_unchanged},
        "source": src,
        "params": splits.split_params(),
        "membership": membership,
        **seal,
        "access_scan": scan,
        "scope_scan": scope,
        "governance": {"dec": dec, "dec_049_plus": dec_new, "chua_chot": open_items, "provenance": ev.NEW},
        "notes": {"same_person": SAME_PERSON, "seal_scope": SEAL_SCOPE,
                  "holdout_class_counts": HOLDOUT_COUNTS_NOTE, "scan_limit": SCAN_LIMIT},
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
    src, m, p = e["source"], e["membership"], e["params"]
    holdout_file = e["artifacts"][splits.HOLDOUT_KEY]
    log = e[splits.LOG_KEY]
    w("# Development/Holdout split and Holdout seal")
    w("")
    w(f"**Verdict: {e['verdict']}**")
    w("")
    w(f"`{src['path']}` → one stratified {1 - p['holdout_ratio']:.0%} / {p['holdout_ratio']:.0%} split by "
      f"`{ID}` → {p['n_folds']} stratified folds on Development → sealed Holdout membership. No feature is "
      "built and no statistic beyond the split counts is computed.")
    w("")
    w("## 1. Source and integrity")
    w("")
    c = src["checks"]
    w("| Check | Value |")
    w("|---|---|")
    w(f"| Source SHA-256 (NEW) | `{src['sha256']}` |")
    w(f"| Source SHA-256 in the staging evidence (REUSED) | `{src['sha256_reference']['value']}` |")
    w(f"| Raw CSV SHA-256 (REUSED) | `{src['raw_csv']['sha256']}` |")
    w(f"| Columns read | {', '.join(f'`{x}`' for x in src['columns_read'])} |")
    w(f"| Rows (NEW) / expected (REUSED) | {fmt(c['rows'])} / {fmt(src['expected_rows']['value'])} |")
    w(f"| Distinct `{ID}` · null IDs | {fmt(c['distinct_ids'])} · {fmt(c['null_ids'])} |")
    w(f"| `{TARGET}` values · nulls | {c['target_values']} · {fmt(c['null_targets'])} |")
    w(f"| Class counts 0 / 1 (NEW) | {fmt(c['class_counts']['0'])} / {fmt(c['class_counts']['1'])} |")
    w(f"| Class counts 0 / 1 (PHASE 1, REUSED) | {fmt(src['class_counts_phase1']['0'])} / "
      f"{fmt(src['class_counts_phase1']['1'])} |")
    ri = e["raw_integrity"]
    w(f"| Raw integrity problems before / after | {len(ri['before'])} / {len(ri['after'])} |")
    w(f"| Raw SHA-256 unchanged | {'yes' if ri['sha256_unchanged'] else 'no'} |")
    w("")
    w("## 2. Split parameters")
    w("")
    w("| Parameter | Value |")
    w("|---|---|")
    for k in sorted(p):
        w(f"| `{k}` | `{p[k]}` |")
    w("")
    w("## 3. Membership")
    w("")
    w("| Partition | Rows | Class 0 | Class 1 | Class-count provenance |")
    w("|---|---:|---:|---:|---|")
    d, h = m["development"], m["holdout"]
    w(f"| Development | {fmt(d['rows'])} | {fmt(d['class_counts']['0'])} | {fmt(d['class_counts']['1'])} | NEW |")
    w(f"| Holdout | {fmt(h['rows'])} | {fmt(h['class_counts']['0'])} | {fmt(h['class_counts']['1'])} | "
      "DERIVED — split-integrity evidence |")
    w("")
    x = m["expected"]
    w(f"Expected sizes (DERIVED): Holdout {fmt(x['holdout_rows'])}, Development {fmt(x['development_rows'])}, "
      f"fold sizes {' or '.join(fmt(s) for s in x['fold_sizes'])}.")
    w("")
    w("| Check | Value |")
    w("|---|---|")
    for k in ("overlap", "union_equals_source", "missing", "extra", "duplicates_development", "duplicates_holdout"):
        w(f"| `{k}` | {m['checks'][k]} |")
    w("")
    w("| Membership text | SHA-256 |")
    w("|---|---|")
    for k in sorted(m["hashes"]):
        if k != "provenance":
            w(f"| `{k}` | `{m['hashes'][k]}` |")
    w("")
    w("## 4. Folds")
    w("")
    w("| Fold | Rows | Class 0 | Class 1 |")
    w("|---:|---:|---:|---:|")
    for i, size in enumerate(m["folds"]["sizes"]):
        cc = m["folds"]["class_counts"][i]
        w(f"| {i} | {fmt(size)} | {fmt(cc['0'])} | {fmt(cc['1'])} |")
    w("")
    w(f"Development IDs without a fold: {m['folds']['unassigned']}. Development IDs listed more than once: "
      f"{m['folds']['multiple']}. No Holdout ID is part of fold assignment.")
    w("")
    w("## 5. Seal")
    w("")
    w("| Artifact | SHA-256 |")
    w("|---|---|")
    w(f"| `{e['artifacts']['splits']['path']}` | `{e['artifacts']['splits']['sha256']}` |")
    w(f"| `{holdout_file['path']}` — file bytes | `{holdout_file['file_sha256']}` |")
    w(f"| `{holdout_file['path']}` — content (ascending IDs) | `{holdout_file['content_sha256']}` |")
    w("")
    w(f"The Holdout file holds {fmt(holdout_file['rows'])} rows and the columns "
      f"{', '.join(f'`{x}`' for x in holdout_file['columns'])}; it holds no `{TARGET}`. Neither artifact is "
      "committed; both are pinned here.")
    w("")
    w("## 6. Unlock log")
    w("")
    w(f"`{log['path']}` — SHA-256 `{log['sha256']}`, state `{ev.canonical_json(log['state']).strip()}`.")
    w("")
    w("## 7. Access boundary and scan")
    w("")
    s = e["access_scan"]
    scope = ", ".join(f"`{x}/`" for x in s["scope"])
    owners = ", ".join(f"`{x}`" for x in s["owners"])
    allowed = ", ".join("`{literal}` in `{file}`".format(**a) for a in s["allowed_literals"])
    w(f"Scope: {scope}. Owners of the sealed paths: {owners}. Allowed literal: {allowed}.")
    w("")
    w(f"Access violations: {len(s['violations'])}. Scope-scan violations: {len(e['scope_scan'])}.")
    w("")
    g = e["governance"]
    w(f"Governance counts: DEC {g['dec']} · DEC-049+ {g['dec_049_plus']} · `[CHƯA CHỐT]` {g['chua_chot']}.")
    w("")
    w("## 8. Limitations")
    w("")
    for k in ("same_person", "seal_scope", "holdout_class_counts", "scan_limit"):
        w(f"- {e['notes'][k]}")
    w("")
    w("## 9. Reproduction")
    w("")
    w("From the project root, with the pinned environment:")
    w("")
    w("```")
    w(".venv/bin/python scripts/split_holdout.py build")
    w(".venv/bin/python scripts/split_holdout.py validate")
    w(".venv/bin/python scripts/split_holdout.py determinism")
    w("```")
    w("")
    w("A rebuild never replaces the stored membership: a different membership stops the build.")
    w("")
    w("## 10. Provenance")
    w("")
    pv = e["provenance"]
    w(f"Python {pv['python']} · pandas {pv['pandas']} · pyarrow {pv['pyarrow']} · numpy {pv['numpy']} · "
      f"scikit-learn {pv['scikit_learn']}.")
    w("")
    w("| Pinned evidence | SHA-256 |")
    w("|---|---|")
    for r in pv["pins"]:
        w(f"| `{r['file']}` | `{r['sha256']}` |")
    w("")
    return "\n".join(lines)


def write_scope_problems() -> list:
    problems = splits.local_artifact_problems(PROJECT_ROOT)
    interim = sorted(x.name for x in (PROJECT_ROOT / "data/interim").iterdir())
    expected = sorted([".gitkeep"] + [f"{n.removesuffix('.csv')}.parquet" for n in
                                      (config.APPLICATION_TABLE, *config.AUXILIARY_TABLES)])
    if interim != expected:
        problems.append(f"data/interim holds {interim}")
    processed = sorted(x.name for x in (PROJECT_ROOT / "data/processed").iterdir() if x.name != ".gitkeep")
    if processed:
        problems.append(f"data/processed holds {processed}")
    status = subprocess.run(["git", "status", "--porcelain=v1", "--untracked-files=all"], cwd=PROJECT_ROOT,
                            capture_output=True, text=True, check=True).stdout.splitlines()
    problems += [f"unexpected change: {line}" for line in status if line[3:] not in ALLOWED_STATUS]
    return problems


def validate(root: Path) -> int:
    e = ev.read_json(root / EVIDENCE_REL)
    results = []

    def gate(code, title, ok, detail=""):
        results.append(bool(ok))
        print(f"  {'PASS' if ok else 'FAIL':<6}{code} {title}" + (f"   [{detail}]" if detail and not ok else ""))

    now = verify_raw_data()
    gate("G1", "raw integrity 8/8 before the build", e["raw_integrity"]["before"] == [] and not now, str(now))
    raw_now = {f"data/raw/{n}": sha256_of(DATA_RAW / n) for n in RAW_FILE_SPECS}
    recorded_raw = {r["file"]: r["sha256"] for r in e["provenance"]["raw_files"]}
    gate("G2", "raw integrity 8/8 after the build; raw SHA-256 unchanged",
         e["raw_integrity"]["after"] == [] and e["raw_integrity"]["sha256_unchanged"] and raw_now == recorded_raw)
    gate("G3", "pinned evidence intact (01, 07, 08)", not pin_problems(), str(pin_problems()))
    ref = staging_reference()
    identity = source_identity_problems(ref)
    gate("G4", "source SHA-256 equals the staging evidence; staging PASS with N2 = 0",
         not identity and e["source"]["sha256"] == ref["parquet_sha256"], str(identity))

    frame = read_source()
    src = source_record(frame, ref)
    s_problems = source_problems(src)
    c = src["checks"]
    gate("G5", "source rows, distinct IDs and null IDs",
         c["rows"] == c["distinct_ids"] == src["expected_rows"]["value"] and not c["null_ids"])
    gate("G6", "TARGET in {0, 1}, no null; class counts equal PHASE 1",
         not s_problems and src == e["source"], str(s_problems))

    split = splits.make_split(frame)
    m = membership_record(frame, split)
    mc = m["checks"]
    gate("G7", "Development ∩ Holdout = ∅", mc["overlap"] == 0)
    gate("G8", "union equals the source ID set; missing 0; extra 0",
         mc["union_equals_source"] and mc["missing"] == 0 and mc["extra"] == 0)
    gate("G9", "no duplicate in either partition; rows add up",
         mc["duplicates_development"] == mc["duplicates_holdout"] == 0
         and m["development"]["rows"] + m["holdout"]["rows"] == c["rows"])
    strat = splits.stratification_problems(c["class_counts"], m["holdout"]["class_counts"], m["holdout"]["rows"])
    gate("G10", "Holdout size and class tolerance", not strat, str(strat))
    partition = splits.fold_partition_problems(m["development"]["rows"], m["folds"])
    gate("G11", "folds partition Development; fold sizes", not partition, str(partition))
    fold_strat = splits.fold_stratification_problems(m["development"]["class_counts"], m["folds"])
    gate("G12", "fold class tolerance", not fold_strat, str(fold_strat))
    hashes = splits.membership_hashes(split)
    gate("G13", "membership reproduced = evidence = stored artifacts",
         m == e["membership"] and recorded_hashes(root / EVIDENCE_REL) == hashes
         and splits.stored_hashes(root) == hashes and not splits.authority_problems(root, hashes, hashes))

    seal = splits.seal_record(root)
    gate("G14", "seal hashes equal the evidence",
         seal["artifacts"] == e["artifacts"] and not splits.seal_problems(seal, hashes))
    log = seal[splits.LOG_KEY]
    gate("G15", "unlock log in its initial state; unlock_count = 0",
         log == e[splits.LOG_KEY] and log["state"] == splits.initial_unlock_log())
    gate("G16", "access-controlled loader refuses on the real log", splits.sealed_access_refused(root))
    scan = splits.access_scan(PROJECT_ROOT)
    gate("G17", "static access scan clean", not scan["violations"] and scan == e["access_scan"],
         str(scan["violations"][:5]))
    gate("G18", "report equals the rendering of the evidence",
         (root / REPORT_REL).read_text(encoding="utf-8") == render(e))
    scope_problems = write_scope_problems()
    gate("G20", "writes only in the allowed paths", not scope_problems, str(scope_problems[:5]))
    counts = governance_counts()
    g = e["governance"]
    gate("G22", f"governance counts DEC {EXPECTED_GOVERNANCE[0]} · DEC-049+ {EXPECTED_GOVERNANCE[1]} · "
                f"[CHƯA CHỐT] {EXPECTED_GOVERNANCE[2]}",
         counts == EXPECTED_GOVERNANCE == (g["dec"], g["dec_049_plus"], g["chua_chot"]), str(counts))
    scope = scope_scan()
    gate("G23", "scope scan of the split code", not scope and scope == e["scope_scan"], str(scope[:5]))
    gate("—", f"verdict recorded as {VERDICT_PASS}", e["verdict"] == VERDICT_PASS, e["verdict"])
    fails = results.count(False)
    print(f"\nPASS {results.count(True)} · FAIL {fails} (G19 determinism and G21 pytest run separately)")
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
        members = [recorded_hashes(r / EVIDENCE_REL) for r in (*roots, PROJECT_ROOT)]
        same_m = members[0] is not None and members[0] == members[1] == members[2]
        ok &= same_m
        print(f"  {'PASS' if same_m else 'FAIL':<6}M membership hashes")
        for layer, rels in (("A", splits.artifact_paths()), ("E", (EVIDENCE_REL, REPORT_REL))):
            for rel in rels:
                a, b, main = roots[0] / rel, roots[1] / rel, PROJECT_ROOT / rel
                same = a.exists() and b.exists() and main.exists() and ev.same_bytes(a, b) and ev.same_bytes(a, main)
                ok &= same
                print(f"  {'PASS' if same else 'FAIL':<6}{layer} {rel.as_posix()}")
    print(f"\nG19 {'PASS' if ok else 'FAIL'} — two builds (PYTHONHASHSEED 0 and 1) and the canonical outputs agree "
          "on membership, artifact bytes and evidence")
    return 0 if ok else 1


def main() -> int:
    ap = argparse.ArgumentParser(description="Development/Holdout split and Holdout seal")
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
