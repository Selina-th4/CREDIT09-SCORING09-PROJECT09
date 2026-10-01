import argparse
import ast
import gc
import os
import platform
import re
import resource
import subprocess
import sys
import tempfile
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402
import pyarrow as pa  # noqa: E402
import pyarrow.parquet as pq  # noqa: E402

from src import config  # noqa: E402
from src.loading import RAW_FILE_SPECS, read_header, sha256_of, verify_raw_data  # noqa: E402
from src.paths import DATA_RAW, PROJECT_ROOT  # noqa: E402
from src.pipeline import evidence as ev  # noqa: E402
from src.pipeline.duplicates import duplicate_groups  # noqa: E402
from src.pipeline.staging import (  # noqa: E402
    NA_TOKENS, PARQUET_OPTIONS, READ_OPTIONS, compare_tables, key_sequence_sha256, key_uniqueness,
    na_token_counts, oracle_passed, read_raw_text, stage_table,
)

STEP = "STEP 2.1"
TABLES = (config.APPLICATION_TABLE, *config.AUXILIARY_TABLES)
REPORT_REL = Path("docs/08-input-staging.md")
EVIDENCE_REL = Path("docs/evidence/08-input-staging/evidence.json")
INTERIM_REL = Path("data/interim")

PHASE1_PINS = {
    "docs/evidence/01-khao-sat-application-train/evidence.json":
        "6d62d55c56bedf37d5a7a5cc61f467abce9bbe8dd791953f76d1db119e6526d5",
    "docs/evidence/02-khao-sat-bureau/evidence.json":
        "b8d8ecb17b44b364880c3270ec5297f65d47e0d72ebc0c2a9d70321e8dfa7db8",
    "docs/evidence/03-khao-sat-previous/evidence.json":
        "b9348465daa2b73761406681f5f09b80f8a7c6d147a65c13afcca6f0ef847cb2",
    "docs/evidence/04-khao-sat-pos-card/evidence.json":
        "1146b795792ca5f59ccd15dad12ca754332d78446703cb1f23d2f4e48a2576ce",
    "docs/evidence/07-phase-1-handoff/evidence.json":
        "bbf9a42cea7e13d2f3cf396135d8bc25bd4d51e5bcfbb060ec525a4a49da2b76",
}

# Declared key, evidence directory, path to the key record, distinct-count field, duplicate-count field.
KEY_REFERENCES = {
    "application_train.csv": (("SK_ID_CURR",), "01-khao-sat-application-train", ("F",),
                              "id_phan_biet", "id_trung_lap"),
    "bureau.csv": (("SK_ID_BUREAU",), "02-khao-sat-bureau", ("bang", "bureau", "F"),
                   "so_to_hop_khoa_phan_biet", "trung_lap_tren_khoa"),
    "bureau_balance.csv": (("SK_ID_BUREAU", "MONTHS_BALANCE"), "02-khao-sat-bureau",
                           ("bang", "bureau_balance", "F"), "so_to_hop_khoa_phan_biet", "trung_lap_tren_khoa"),
    "previous_application.csv": (("SK_ID_CURR", "SK_ID_PREV"), "03-khao-sat-previous",
                                 ("bang", "previous_application", "F"), "so_to_hop_khoa_phan_biet",
                                 "trung_lap_tren_khoa"),
    "installments_payments.csv": (("SK_ID_CURR", "SK_ID_PREV"), "03-khao-sat-previous",
                                  ("bang", "installments_payments", "F"), "so_to_hop_khoa_phan_biet",
                                  "trung_lap_tren_khoa"),
    "POS_CASH_balance.csv": (("SK_ID_CURR", "SK_ID_PREV"), "04-khao-sat-pos-card",
                             ("bang", "POS_CASH_balance", "F"), "so_to_hop_khoa_phan_biet",
                             "trung_lap_tren_khoa"),
    "credit_card_balance.csv": (("SK_ID_CURR", "SK_ID_PREV"), "04-khao-sat-pos-card",
                                ("bang", "credit_card_balance", "F"), "so_to_hop_khoa_phan_biet",
                                "trung_lap_tren_khoa"),
}

VERDICT_PASS = "PASS"
VERDICT_N2 = "N2 FINDING — OWNER REVIEW REQUIRED"
VERDICT_STOP = "STOP"

SAME_PERSON_NOTE = ("N2 compares column values only. A group of identical rows does not show that the rows "
                    "belong to one person, and the absence of groups does not show that every "
                    "`SK_ID_CURR` is a different person.")
ORPHAN_NOTE = ("Counts only: the origin of `SK_ID_CURR` values absent from `application_train.csv` is not "
               "inferred.")
LIMITATIONS = (
    "For a column parsed as numeric, the Parquet file keeps the parsed value, not the source text: two "
    "texts that parse to the same number (for example `1.50` and `1.5`) are not distinguished.",
    "Numeric values are compared bit for bit with a correctly rounded parse of the raw text (Python "
    "float and int conversion through numpy). The `round_trip` reader uses the same correctly rounded "
    "conversion, which has a single correct result; the check therefore proves that staging, typing and "
    "writing preserved every value, not that two different algorithms agree.",
    "Missing is defined as an empty raw field; any other default missing-value token stops the STEP.",
    "CSV and Parquet are compared by value; byte equality is claimed only between two Parquet builds.",
)
LIBRARY_FILES = ("src/pipeline/evidence.py", "src/pipeline/staging.py", "src/pipeline/duplicates.py")
CODE_FILES = (*LIBRARY_FILES, "scripts/prepare_inputs.py")


def stem(table: str) -> str:
    return table.removesuffix(".csv")


def paths(out_root: Path) -> dict:
    return {"interim": out_root / INTERIM_REL, "report": out_root / REPORT_REL, "evidence": out_root / EVIDENCE_REL}


def pin_problems() -> list:
    return [p for p, sha in PHASE1_PINS.items() if sha256_of(PROJECT_ROOT / p) != sha]


def phase1_key_reference(table: str) -> dict:
    _, ev_dir, path, distinct_key, dup_key = KEY_REFERENCES[table]
    node = ev.read_json(PROJECT_ROOT / "docs" / "evidence" / ev_dir / "evidence.json")
    for part in path:
        node = node[part]
    return {"distinct": node[distinct_key], "duplicated_rows": node[dup_key],
            "source": f"docs/evidence/{ev_dir}/evidence.json · {'.'.join(path)}", "provenance": ev.REUSED}


def measure_table(table: str, parquet: Path, stage: bool) -> dict:
    spec = RAW_FILE_SPECS[table]
    csv_path = DATA_RAW / table
    if stage:
        stage_table(csv_path, parquet, spec.encoding)
    raw = read_raw_text(csv_path, spec.encoding)
    staged = pq.read_table(parquet)
    keys = KEY_REFERENCES[table][0]
    oracle = compare_tables(raw, staged)
    na = na_token_counts(raw)
    key_sha_csv = key_sequence_sha256(raw, keys)
    key_sha_parquet = key_sequence_sha256(staged, keys)
    header = read_header(csv_path, spec.encoding)
    dtypes = {f.name: str(f.type) for f in staged.schema}
    rows, columns, staged_rows = raw.num_rows, raw.num_columns, staged.num_rows
    del raw, staged
    gc.collect()
    measured = key_uniqueness(pd.read_parquet(parquet, columns=list(keys)), keys)
    record = {
        "csv": {"sha256": sha256_of(csv_path), "rows": rows, "columns": columns, "ordered_columns": header,
                "key_sequence_sha256": key_sha_csv},
        "parquet": {"path": f"{INTERIM_REL.as_posix()}/{parquet.name}", "sha256": sha256_of(parquet),
                    "rows": staged_rows, "columns": len(dtypes), "dtypes": dtypes,
                    "key_sequence_sha256": key_sha_parquet},
        "expected_rows": {"value": spec.rows, "provenance": ev.REUSED, "source": "src/loading.py · RAW_FILE_SPECS"},
        "oracle": {**oracle, "key_order_equal": key_sha_csv == key_sha_parquet},
        "na_tokens": na,
        "keys": {"columns": list(keys), "unique": measured["duplicated_rows"] == 0,
                 "duplicates": {**measured, "provenance": ev.NEW},
                 "phase1_reference": phase1_key_reference(table)},
    }
    return record


def table_ok(t: dict) -> bool:
    keys = t["keys"]
    return (oracle_passed(t["oracle"]) and t["oracle"]["key_order_equal"] and not t["na_tokens"]
            and t["csv"]["rows"] == t["parquet"]["rows"] == t["expected_rows"]["value"]
            and keys["duplicates"]["distinct"] == keys["phase1_reference"]["distinct"]
            and keys["duplicates"]["duplicated_rows"] == keys["phase1_reference"]["duplicated_rows"])


def orphan_customers(interim: Path) -> dict:
    app_ids = pd.Index(pd.read_parquet(interim / f"{stem(config.APPLICATION_TABLE)}.parquet",
                                       columns=[config.ID_COLUMN])[config.ID_COLUMN].unique())
    out = {}
    for table in config.AUXILIARY_TABLES:
        parquet = interim / f"{stem(table)}.parquet"
        if config.ID_COLUMN not in pq.read_schema(parquet).names:
            continue
        ids = pd.read_parquet(parquet, columns=[config.ID_COLUMN])[config.ID_COLUMN]
        absent = ~ids.isin(app_ids)
        out[table] = {"distinct_ids_absent": int(ids[absent].nunique()), "rows_with_absent_ids": int(absent.sum()),
                      "provenance": ev.NEW}
    return out


def n2_columns(parquet: Path) -> list:
    names = pq.read_schema(parquet).names
    return [c for c in names if c not in (config.ID_COLUMN, config.TARGET_COLUMN)]


def run_n2(parquet: Path) -> dict:
    compared = n2_columns(parquet)
    frame = pd.read_parquet(parquet, columns=compared)
    ids = pd.read_parquet(parquet, columns=[config.ID_COLUMN])[config.ID_COLUMN]
    groups = duplicate_groups(frame, ids)
    return {
        "table": config.APPLICATION_TABLE,
        "compared_columns": compared,
        "excluded_columns": [config.ID_COLUMN, config.TARGET_COLUMN],
        "groups": len(groups),
        "rows_in_groups": sum(len(g) for g in groups),
        "group_sizes": sorted(len(g) for g in groups),
        "group_ids": groups,
        "verdict": "FINDING" if groups else "PASS",
        "provenance": ev.NEW,
    }


def provenance_block() -> dict:
    return {
        "python": platform.python_version(),
        "pandas": pd.__version__,
        "pyarrow": pa.__version__,
        "numpy": np.__version__,
        "read_options": READ_OPTIONS,
        "parquet_writer_options": PARQUET_OPTIONS,
        "na_tokens_checked": list(NA_TOKENS),
        "raw_files": [{"file": f"data/raw/{n}", "sha256": sha256_of(DATA_RAW / n)} for n in sorted(RAW_FILE_SPECS)],
        "phase1_pins": [{"file": p, "sha256": s} for p, s in PHASE1_PINS.items()],
    }


def build(out_root: Path) -> int:
    p = paths(out_root)
    before = verify_raw_data()
    if before:
        raise SystemExit("STOP - raw integrity before the build:\n" + "\n".join(before))
    pins = pin_problems()
    if pins:
        raise SystemExit("STOP - PHASE 1 pins differ:\n" + "\n".join(pins))
    raw_sha_before = {n: sha256_of(DATA_RAW / n) for n in RAW_FILE_SPECS}

    tables = {}
    for table in TABLES:
        tables[table] = measure_table(table, p["interim"] / f"{stem(table)}.parquet", stage=True)
        print(f"  staged {table:<28} rows={tables[table]['csv']['rows']:,}", flush=True)

    app_ok = table_ok(tables[config.APPLICATION_TABLE])
    n2 = run_n2(p["interim"] / f"{stem(config.APPLICATION_TABLE)}.parquet") if app_ok else None
    orphans = orphan_customers(p["interim"])

    after = verify_raw_data()
    raw_unchanged = raw_sha_before == {n: sha256_of(DATA_RAW / n) for n in RAW_FILE_SPECS}
    if not all(table_ok(t) for t in tables.values()) or after or not raw_unchanged or n2 is None:
        verdict = VERDICT_STOP
    elif n2["groups"]:
        verdict = VERDICT_N2
    else:
        verdict = VERDICT_PASS

    evidence = {
        "step": STEP,
        "title": "Input validation and data preparation",
        "provenance": provenance_block(),
        "raw_integrity": {"before": before, "after": after, "sha256_unchanged": raw_unchanged},
        "tables": tables,
        "n2": n2,
        "orphan_customers": orphans,
        "orphan_note": ORPHAN_NOTE,
        "same_person_note": SAME_PERSON_NOTE,
        "limitations": list(LIMITATIONS),
        "verdict": verdict,
    }
    ev.write_json(p["evidence"], evidence)
    ev.write_text(p["report"], render(evidence))
    peak = resource.getrusage(resource.RUSAGE_SELF).ru_maxrss / 1048576
    print(f"verdict: {verdict} · peak RSS {peak:,.0f} MB")
    return 0 if verdict == VERDICT_PASS else 2


def fmt(n) -> str:
    return f"{n:,}"


def ordered_tables(e: dict) -> list:
    return [(t, e["tables"][t]) for t in TABLES if t in e["tables"]]


def render(e: dict) -> str:
    lines = []
    w = lines.append
    w("# Input validation and data preparation")
    w("")
    w(f"**Verdict: {e['verdict']}**")
    w("")
    w("Raw data → integrity verification → deterministic Parquet staging → N2 structural check. "
      "No value is cleaned, imputed, encoded, scaled, clipped or aggregated, and no Development/Holdout "
      "split exists at this point.")
    w("")
    w("## 1. Raw integrity")
    w("")
    ri = e["raw_integrity"]
    w("| Check | Result |")
    w("|---|---|")
    w(f"| Problems before the build | {len(ri['before'])} |")
    w(f"| Problems after the build | {len(ri['after'])} |")
    w(f"| Raw SHA-256 unchanged | {'yes' if ri['sha256_unchanged'] else 'no'} |")
    w("")
    w("| Raw file | SHA-256 |")
    w("|---|---|")
    for r in e["provenance"]["raw_files"]:
        w(f"| `{r['file']}` | `{r['sha256']}` |")
    w("")
    w("## 2. Staging")
    w("")
    w("| Table | Rows (CSV) | Rows (expected, REUSED) | Columns | Parquet SHA-256 |")
    w("|---|---:|---:|---:|---|")
    for table, t in ordered_tables(e):
        w(f"| `{table}` | {fmt(t['csv']['rows'])} | {fmt(t['expected_rows']['value'])} | "
          f"{fmt(t['csv']['columns'])} | `{t['parquet']['sha256']}` |")
    w("")
    w("## 3. CSV ↔ Parquet value oracle")
    w("")
    w("| Table | Rows equal | Ordered columns equal | Ordered keys equal | Numeric mismatches | "
      "String mismatches | Missing mismatches | NA tokens |")
    w("|---|---|---|---|---:|---:|---:|---:|")
    for table, t in ordered_tables(e):
        o = t["oracle"]
        keys_equal = o["key_order_equal"]
        w(f"| `{table}` | {'yes' if o['rows_equal'] else 'no'} | {'yes' if o['columns_equal'] else 'no'} | "
          f"{'yes' if keys_equal else 'no'} | {fmt(o['numeric_mismatches'])} | {fmt(o['string_mismatches'])} | "
          f"{fmt(o['missing_mismatches'])} | {fmt(sum(t['na_tokens'].values()))} |")
    w("")
    w("## 4. Keys")
    w("")
    w("| Table | Key | Distinct (NEW) | Distinct (PHASE 1, REUSED) | Rows in duplicated keys (NEW) | "
      "Rows in duplicated keys (PHASE 1, REUSED) |")
    w("|---|---|---:|---:|---:|---:|")
    for table, t in ordered_tables(e):
        k = t["keys"]
        w(f"| `{table}` | `{', '.join(k['columns'])}` | {fmt(k['duplicates']['distinct'])} | "
          f"{fmt(k['phase1_reference']['distinct'])} | {fmt(k['duplicates']['duplicated_rows'])} | "
          f"{fmt(k['phase1_reference']['duplicated_rows'])} |")
    w("")
    w("## 5. `SK_ID_CURR` values absent from `application_train.csv`")
    w("")
    w("| Table | Distinct absent IDs (NEW) | Rows with absent IDs (NEW) |")
    w("|---|---:|---:|")
    for table in config.AUXILIARY_TABLES:
        o = e["orphan_customers"].get(table)
        if o:
            w(f"| `{table}` | {fmt(o['distinct_ids_absent'])} | {fmt(o['rows_with_absent_ids'])} |")
    w("")
    w(e["orphan_note"])
    w("")
    w("## 6. N2 structural duplicate check")
    w("")
    n2 = e["n2"]
    if n2 is None:
        w("N2 did not run because the staging of `application_train.csv` did not pass.")
    else:
        w(f"Compared columns: {fmt(len(n2['compared_columns']))} — every column of `{n2['table']}` except "
          f"`{n2['excluded_columns'][0]}` and `{n2['excluded_columns'][1]}`. Missing equals missing in the same "
          "column; numbers compare by parsed value with -0.0 equal to 0.0; strings compare exactly.")
        w("")
        w("| Measure | Value |")
        w("|---|---:|")
        w(f"| Duplicate groups | {fmt(n2['groups'])} |")
        w(f"| Rows in groups | {fmt(n2['rows_in_groups'])} |")
        if n2["groups"]:
            w("")
            w("| Group | Size | `SK_ID_CURR` members |")
            w("|---:|---:|---|")
            for i, g in enumerate(n2["group_ids"], 1):
                w(f"| {i} | {len(g)} | {', '.join(str(x) for x in g)} |")
        w("")
        w(e["same_person_note"])
    w("")
    w("## 7. Limitations")
    w("")
    for item in e["limitations"]:
        w(f"- {item}")
    w("")
    w("## 8. Reproduction")
    w("")
    w("From the project root, with the pinned environment:")
    w("")
    w("```")
    w(".venv/bin/python scripts/prepare_inputs.py build")
    w(".venv/bin/python scripts/prepare_inputs.py validate")
    w(".venv/bin/python scripts/prepare_inputs.py determinism")
    w("```")
    w("")
    w("## 9. Provenance")
    w("")
    pv = e["provenance"]
    w(f"Python {pv['python']} · pandas {pv['pandas']} · pyarrow {pv['pyarrow']} · numpy {pv['numpy']}.")
    w("")
    opts = ", ".join(f"`{k}={v}`" for k, v in sorted(pv["parquet_writer_options"].items()))
    w(f"Parquet writer options: {opts}.")
    w("")
    return "\n".join(lines)


FORBIDDEN_CALLS = {"fillna", "interpolate", "clip", "groupby", "agg", "aggregate", "get_dummies", "transform",
                   "train_test_split", "fit", "fit_transform"}
FORBIDDEN_MODULES = {"sklearn", "xgboost", "lightgbm", "shap", "optuna", "catboost", "scipy", "statsmodels"}


def static_scan() -> list:
    problems = []
    for rel in CODE_FILES:
        src = (PROJECT_ROOT / rel).read_text(encoding="utf-8")
        tree = ast.parse(src)
        for node in ast.walk(tree):
            if isinstance(node, ast.Call):
                f = node.func
                name = f.attr if isinstance(f, ast.Attribute) else getattr(f, "id", "")
                if name in FORBIDDEN_CALLS:
                    problems.append(f"{rel}:{node.lineno} call {name}")
            elif isinstance(node, (ast.Import, ast.ImportFrom)):
                mods = [a.name for a in node.names] if isinstance(node, ast.Import) else [node.module or ""]
                for m in mods:
                    if m.split(".")[0] in FORBIDDEN_MODULES:
                        problems.append(f"{rel}:{node.lineno} import {m}")
            elif isinstance(node, ast.Constant) and isinstance(node.value, str) and rel in LIBRARY_FILES:
                if re.search(r"(?i)holdout|sealed|splits\.json", node.value):
                    problems.append(f"{rel}:{node.lineno} Holdout path literal")
    duplicates_src = (PROJECT_ROOT / "src/pipeline/duplicates.py").read_text(encoding="utf-8")
    if "TARGET" in duplicates_src:
        problems.append("src/pipeline/duplicates.py refers to the label column")
    return problems


def governance_counts() -> tuple:
    dec = (PROJECT_ROOT / "docs/quyet-dinh-da-chot.md").read_text(encoding="utf-8")
    heads = [int(h) for h in re.findall(r"^## DEC-(\d{3}) ", dec, re.M)]
    scope = (PROJECT_ROOT / "docs/00-pham-vi-du-an.md").read_text(encoding="utf-8")
    section = scope.split("## 13. ", 1)[1].split("\n## ", 1)[0]
    open_items = sum(1 for line in section.split("\n") if re.match(r"^\| \d+ \|", line))
    return len(heads), sum(1 for h in heads if h >= 49), open_items


ALLOWED_STATUS = (
    "src/pipeline/", "scripts/prepare_inputs.py", "tests/test_staging.py", "tests/test_duplicates.py",
    "docs/08-input-staging.md", "docs/evidence/08-input-staging/",
    "plans/260925-roadmap-phase-0-10/execution-contract-step-2-1.md",
    "plans/260925-roadmap-phase-0-10/nhat-ky-thuc-thi.md",
    "docs/khao-sat-chi-so-credit-scoring.md", "docs/tieu-chi-danh-gia-du-an.md",
)


def write_scope_problems() -> list:
    problems = []
    interim = sorted(x.name for x in (PROJECT_ROOT / INTERIM_REL).iterdir())
    expected = sorted([".gitkeep"] + [f"{stem(t)}.parquet" for t in TABLES])
    if interim != expected:
        problems.append(f"data/interim holds {interim}")
    for rel in ("data/processed", "artifacts"):
        extra = sorted(x.name for x in (PROJECT_ROOT / rel).iterdir() if x.name != ".gitkeep")
        if extra:
            problems.append(f"{rel} holds {extra}")
    if (PROJECT_ROOT / "data/sealed").exists():
        problems.append("data/sealed exists")
    status = subprocess.run(["git", "status", "--porcelain=v1", "--untracked-files=all"], cwd=PROJECT_ROOT,
                            capture_output=True, text=True, check=True).stdout.splitlines()
    for line in status:
        path = line[3:]
        if not path.startswith(ALLOWED_STATUS):
            problems.append(f"unexpected change: {line}")
    return problems


def validate(out_root: Path) -> int:
    p = paths(out_root)
    e = ev.read_json(p["evidence"])
    results = []

    def gate(code, title, ok, detail=""):
        results.append(ok)
        print(f"  {'PASS' if ok else 'FAIL':<6}{code} {title}" + (f"   [{detail}]" if detail and not ok else ""))

    now = verify_raw_data()
    gate("G1", "raw integrity 8/8 before the build", e["raw_integrity"]["before"] == [] and not now, str(now))
    raw_now = {f"data/raw/{n}": sha256_of(DATA_RAW / n) for n in RAW_FILE_SPECS}
    recorded = {r["file"]: r["sha256"] for r in e["provenance"]["raw_files"]}
    gate("G2", "raw integrity 8/8 after the build; raw SHA-256 unchanged",
         e["raw_integrity"]["after"] == [] and e["raw_integrity"]["sha256_unchanged"] and raw_now == recorded)
    gate("G3", "PHASE 1 pins intact", not pin_problems(), str(pin_problems()))

    fresh = {}
    for table in TABLES:
        fresh[table] = measure_table(table, p["interim"] / f"{stem(table)}.parquet", stage=False)
        print(f"  re-measured {table}", flush=True)
    t_rec = e["tables"]
    gate("G4", "rows: Parquet = CSV = expected", all(
        f["csv"]["rows"] == f["parquet"]["rows"] == f["expected_rows"]["value"] for f in fresh.values()))
    gate("G5", "ordered columns equal", all(f["oracle"]["columns_equal"] for f in fresh.values()))
    gate("G6", "ordered row identity (key sequence)", all(f["oracle"]["key_order_equal"] for f in fresh.values()))
    gate("G7", "numeric values equal the independent numpy parse", all(
        f["oracle"]["numeric_mismatches"] == 0 and not f["oracle"]["parse_errors"]
        and not f["oracle"]["unsupported_columns"] for f in fresh.values()))
    gate("G8", "string values and missing positions equal the raw text", all(
        f["oracle"]["string_mismatches"] == 0 and f["oracle"]["missing_mismatches"] == 0 for f in fresh.values()))
    gate("G9", "no non-empty default missing-value token", all(not f["na_tokens"] for f in fresh.values()))
    gate("G10", "key uniqueness equals PHASE 1", all(
        f["keys"]["duplicates"]["distinct"] == f["keys"]["phase1_reference"]["distinct"]
        and f["keys"]["duplicates"]["duplicated_rows"] == f["keys"]["phase1_reference"]["duplicated_rows"]
        for f in fresh.values()))
    gate("G4-G10", "fresh measurements equal the recorded evidence", fresh == t_rec)

    app_parquet = p["interim"] / f"{stem(config.APPLICATION_TABLE)}.parquet"
    compared = n2_columns(app_parquet)
    header = read_header(DATA_RAW / config.APPLICATION_TABLE, RAW_FILE_SPECS[config.APPLICATION_TABLE].encoding)
    gate("G11", "N2 compares exactly the columns other than the ID and the label",
         e["n2"] is not None and e["n2"]["compared_columns"] == compared
         and len(compared) == len(header) - 2 and config.TARGET_COLUMN not in compared
         and config.ID_COLUMN not in compared)
    n2_now = run_n2(app_parquet) if e["n2"] is not None else None
    expected_verdict = VERDICT_N2 if n2_now and n2_now["groups"] else VERDICT_PASS
    gate("G12", "N2 result reproduced and verdict follows DEC-049",
         n2_now == e["n2"] and e["verdict"] == expected_verdict, e["verdict"])
    gate("G10b", "absent SK_ID_CURR counts reproduced",
         orphan_customers(p["interim"]) == e["orphan_customers"])
    gate("G13", "report equals the rendering of the evidence",
         p["report"].read_text(encoding="utf-8") == render(e))
    gate("G15", "writes only in the allowed paths", not write_scope_problems(), str(write_scope_problems()[:5]))
    scan = static_scan()
    gate("G16", "static scope scan", not scan, str(scan[:5]))
    counts = governance_counts()
    gate("G18", "governance counts DEC 54 · DEC-049+ 6 · [CHƯA CHỐT] 8", counts == (54, 6, 8), str(counts))
    fails = results.count(False)
    print(f"\nPASS {results.count(True)} · FAIL {fails} (G14 determinism and G17 pytest run separately)")
    return 1 if fails else 0


def determinism() -> int:
    roots = []
    with tempfile.TemporaryDirectory() as tmp:
        for seed in ("0", "1"):
            root = Path(tmp) / f"build-{seed}"
            env = {**os.environ, "PYTHONHASHSEED": seed, "PYTHONDONTWRITEBYTECODE": "1"}
            subprocess.run([sys.executable, __file__, "build", "--out-root", str(root)], env=env, check=False)
            roots.append(root)
        rels = [EVIDENCE_REL, REPORT_REL] + [INTERIM_REL / f"{stem(t)}.parquet" for t in TABLES]
        ok = True
        for rel in rels:
            a, b, main = roots[0] / rel, roots[1] / rel, PROJECT_ROOT / rel
            same = a.exists() and b.exists() and ev.same_bytes(a, b)
            same_main = main.exists() and same and ev.same_bytes(a, main)
            ok &= same and same_main
            print(f"  {'PASS' if same and same_main else 'FAIL':<6}{rel.as_posix()}")
    print(f"\nG14 {'PASS' if ok else 'FAIL'} — two builds (PYTHONHASHSEED 0 and 1) and the committed outputs "
          "are byte-identical")
    return 0 if ok else 1


def main() -> int:
    ap = argparse.ArgumentParser(description="STEP 2.1 - input validation and data preparation")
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
