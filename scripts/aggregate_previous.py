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
from src.features import previous  # noqa: E402
from src.loading import RAW_FILE_SPECS, sha256_of, verify_raw_data  # noqa: E402
from src.paths import DATA_RAW, PROJECT_ROOT  # noqa: E402
from src.pipeline import evidence as ev  # noqa: E402
from src.pipeline import regression as rg  # noqa: E402
from src.pipeline import splits  # noqa: E402
from src.pipeline.regression import (  # noqa: E402
    APPLICATION_EVIDENCE_REL, HANDOFF_EVIDENCE_REL, VERDICT_PASS, VERDICT_STOP, governance_counts)
from src.pipeline.staging import PARQUET_OPTIONS  # noqa: E402

STEP = "STEP 2.5"
ID = config.ID_COLUMN
LOAN = "SK_ID_PREV"
BLOCK = "previous"
SOURCES = {BLOCK: Path("data/interim/previous_application.parquet")}
STAGED = {BLOCK: "previous_application.csv"}
VOCABULARY_EVIDENCE_REL = Path("docs/evidence/03-khao-sat-previous/evidence.json")
LEAKAGE_EVIDENCE_REL = Path("docs/evidence/06-leakage-evidence/evidence.json")
STAGING_EVIDENCE_REL = Path("docs/evidence/08-input-staging/evidence.json")
BUREAU_EVIDENCE_REL = Path("docs/evidence/11-bureau-aggregation/evidence.json")
REPORT_REL = Path("docs/12-previous-aggregation.md")
EVIDENCE_REL = Path("docs/evidence/12-previous-installments-aggregation/previous/evidence.json")
DEV_RELS = {BLOCK: Path("data/processed/blocks/previous.parquet")}
COVERAGE_RECORDS = {BLOCK: "P_K8"}
SECOND_CHUNK_SIZE = 7_777

PINS = {
    "docs/evidence/02-khao-sat-bureau/evidence.json":
        "b8d8ecb17b44b364880c3270ec5297f65d47e0d72ebc0c2a9d70321e8dfa7db8",
    VOCABULARY_EVIDENCE_REL.as_posix(): "b9348465daa2b73761406681f5f09b80f8a7c6d147a65c13afcca6f0ef847cb2",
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
}
EXPECTED_GOVERNANCE = (59, 11, 8)
EXPECTED_ASSESSMENTS = 20
EXPECTED_AUDIT_RECORDS = 0

# Column lists kept independently of the feature module: what the build may read and what it must never read.
CATEGORIES = ("NAME_CONTRACT_TYPE", "NAME_CONTRACT_STATUS", "CODE_REJECT_REASON", "FLAG_LAST_APPL_PER_CONTRACT",
              "NAME_PAYMENT_TYPE", "NAME_CLIENT_TYPE", "NAME_PORTFOLIO", "NAME_PRODUCT_TYPE", "CHANNEL_TYPE",
              "NAME_YIELD_GROUP", "NAME_TYPE_SUITE", "NAME_CASH_LOAN_PURPOSE", "NAME_GOODS_CATEGORY",
              "NAME_SELLER_INDUSTRY", "PRODUCT_COMBINATION")
MONEY = ("AMT_ANNUITY", "AMT_GOODS_PRICE", "AMT_APPLICATION", "AMT_CREDIT", "AMT_DOWN_PAYMENT")
OTHER_VALUES = ("CNT_PAYMENT", "RATE_DOWN_PAYMENT", "DAYS_DECISION")
SOURCE_COLUMNS = (ID, LOAN, *CATEGORIES, *MONEY, *OTHER_VALUES)
EXCLUDED_COLUMNS = ("DAYS_FIRST_DRAWING", "DAYS_FIRST_DUE", "DAYS_LAST_DUE_1ST_VERSION", "DAYS_LAST_DUE",
                    "DAYS_TERMINATION", "SELLERPLACE_AREA")
NOT_BUILT_COLUMNS = ("WEEKDAY_APPR_PROCESS_START", "HOUR_APPR_PROCESS_START", "RATE_INTEREST_PRIMARY",
                     "RATE_INTEREST_PRIVILEGED", "NFLAG_LAST_APPL_IN_DAY", "NFLAG_INSURED_ON_APPROVAL")
EXCLUDED_ROLE = "excluded from aggregation"
EXPECTED_COLUMN_COUNT = 183

NOTES = {
    "candidate": ("Every feature of this block is a CANDIDATE, built for later evaluation only. It is not a final "
                  "predictor, a selected feature or a model feature, and no final feature count is fixed. The value "
                  "`predictor` in the `kind` field is the column's role in the 14-field block schema, which has no "
                  "other value for a feature; it does not make the feature a final predictor."),
    "same_person": ("Different `SK_ID_CURR` values cannot be assumed to represent different real-world persons "
                    "beyond what the available dataset evidence can establish; same-person leakage across "
                    "`SK_ID_CURR` is not claimed to be solved."),
    "aggregation": ("Every feature is computed per customer from that customer's `previous_application` rows only: a "
                    "row count, a presence flag, counts per recorded category code, and the sum, mean, min and max "
                    "listed for each value column. No parameter is learned from data and no value is reinterpreted "
                    "or replaced."),
    "no_source_rows": ("Row counts, code counts and the presence flag are 0 for a customer without source rows; they "
                       "are never missing. A value aggregate is missing exactly when the customer has no non-missing "
                       "value to aggregate: either no source rows at all, or source rows whose values in that column "
                       "are all missing. Both situations carry the one missing-semantics category `NO_SOURCE_ROWS`, "
                       "and no count of either is recorded. A sum of no recorded value is missing, not 0. A 0 counts "
                       "observed rows; it carries no business meaning."),
    "categories": ("Code counts use the STEP 1.4 vocabulary of each listed column. A missing code is counted in no "
                   "category; a recorded code outside the vocabulary is counted as `UNLISTED`. No code is merged, "
                   "dropped or encoded, and `XNA` and `XAP` are counted as recorded codes with no meaning assigned."),
    "values": ("Monetary columns, `CNT_PAYMENT`, `RATE_DOWN_PAYMENT` and `DAYS_DECISION` are aggregated as recorded. "
               "Zeros of `AMT_APPLICATION` and `AMT_CREDIT` and negative `AMT_DOWN_PAYMENT` values are kept, with no "
               "meaning assigned; `DAYS_DECISION` keeps its recorded sign."),
    "excluded": ("`DAYS_FIRST_DRAWING`, `DAYS_FIRST_DUE`, `DAYS_LAST_DUE_1ST_VERSION`, `DAYS_LAST_DUE` and "
                 "`DAYS_TERMINATION` (which hold 365243) and `SELLERPLACE_AREA` (which holds -1) are excluded from "
                 "aggregation and never read by the build. `WEEKDAY_APPR_PROCESS_START`, `HOUR_APPR_PROCESS_START`, "
                 "`RATE_INTEREST_PRIMARY`, `RATE_INTEREST_PRIVILEGED`, `NFLAG_LAST_APPL_IN_DAY` and "
                 "`NFLAG_INSURED_ON_APPROVAL` have no built candidate and are not read either; this is not a finding "
                 "about their leakage, quality or usefulness."),
    "unresolved": ("365243, `SELLERPLACE_AREA` = -1, zeros, `XNA` and `XAP` keep no assigned meaning. U1 (the `DAYS_` "
                   "sign convention), the as-of reference, ZERO_NOT_DEFINED, CS-10 and CF-365243 stay unresolved; no "
                   "recency, decision date, age or ordering is inferred from `DAYS_DECISION`. Rows are not "
                   "deduplicated."),
    "provenance": ("Feature-level provenance lists, verbatim, the STEP 1.7 assessments of each feature's substantive "
                   "source column; a column without a constituent gives the no-status marker. `SK_ID_PREV`, used only "
                   "to identify rows, is kept at block level as structural provenance. The assessments of the "
                   "excluded columns are kept at block level with the role \"excluded from aggregation\". Neither is "
                   "a feature-level verdict, and complete coverage does not mean that every assessed column becomes a "
                   "feature. Eligibility, including CS-09, is decided later."),
    "holdout_boundary": ("Holdout rows are routed and aggregated inside the access-controlled routing function; only "
                         "PASS or FAIL results leave it. No count that could reveal a Holdout figure is recorded: the "
                         "whole-table and outside-membership row counts are public, so no Development row count of "
                         "the source table is recorded."),
    "seal_order": ("The block is first routed compare-only. The Development reference oracle, chunk-size and "
                   "row-order invariance, the partition checks, the feature contract, the leakage provenance and "
                   "audit records, the scans and the governance counts are checked on this candidate. Only when all "
                   "pass is the Holdout block written, or an existing sealed block confirmed byte for byte and never "
                   "replaced; the Development file, the evidence and this report follow."),
    "scan_limit": ("The no-fit and access scans are defense in depth: they detect named calls, imports and literals, "
                   "not behaviour built at runtime by other means."),
}

NO_FIT_CALLS = {"fit", "fit_transform", "transform", "fillna", "interpolate", "replace", "clip", "quantile", "median",
                "std", "get_dummies"}
AGGREGATION_CALLS = {"groupby", "group_by", "agg", "aggregate", "pivot", "pivot_table", "crosstab"}
ROUTING_FUNCTIONS = ("route_rows", "_settle_sealed")
# Feature code that the no-fit scan and the label-independence check read.
FEATURE_SOURCES = ("src/features/previous.py", "src/features/aggregation.py")
ROUTING_CALLEES = ("_verified_membership", "canonical_problems", "canonical_sha256", "_parquet_bytes", "_place",
                   "_settle_sealed")

ALLOWED_STATUS = (
    "src/features/previous.py", "src/pipeline/splits.py", "src/pipeline/regression.py", "scripts/aggregate_previous.py",
    "tests/test_previous.py",
    REPORT_REL.as_posix(), EVIDENCE_REL.as_posix(),
    "plans/260925-roadmap-phase-0-10/execution-contract-step-2-5.md",
    "plans/260925-roadmap-phase-0-10/execution-plan-step-2-5.md",
    "plans/260925-roadmap-phase-0-10/nhat-ky-thuc-thi.md",
    "plans/reports/code-review-261002-2236-step-2-4-review-2-report.md",
    "plans/reports/code-review-261003-1546-step-2-4-review-3-report.md",
    "docs/khao-sat-chi-so-credit-scoring.md", "docs/tieu-chi-danh-gia-du-an.md",
)
# Outputs of earlier steps that this step must leave untouched.
EARLIER_OUTPUTS = ("data/processed/blocks/application.parquet", "data/processed/fairness_code_gender.parquet",
                   "data/processed/blocks/bureau.parquet", "data/processed/blocks/bureau_balance.parquet",
                   "docs/10-application-block.md", "docs/11-bureau-aggregation.md")


def stop(title: str, problems: list) -> None:
    raise SystemExit(f"STOP - {title}:\n" + "\n".join(f"  {p}" for p in problems))


def pass_fail(ok) -> str:
    return "PASS" if ok else "FAIL"


def pin_problems() -> list:
    return [p for p, sha in PINS.items() if sha256_of(PROJECT_ROOT / p) != sha]


def staging_reference() -> dict:
    staged = ev.read_json(PROJECT_ROOT / STAGING_EVIDENCE_REL)
    return {"verdict": staged["verdict"],
            **{block: {"sha256": staged["tables"][name]["parquet"]["sha256"],
                       "rows": staged["tables"][name]["parquet"]["rows"],
                       "dtypes": staged["tables"][name]["parquet"]["dtypes"]}
               for block, name in STAGED.items()}}


def preread_problems(ref: dict) -> list:
    problems = []
    if ref["verdict"] != "PASS":
        problems.append("staging evidence is not PASS")
    for block, rel in SOURCES.items():
        if sha256_of(PROJECT_ROOT / rel) != ref[block]["sha256"]:
            problems.append(f"{rel} differs from the staging evidence")
    seal = ev.read_json(PROJECT_ROOT / splits.SEAL_EVIDENCE_REL)
    hashes = {k: v for k, v in seal["membership"]["hashes"].items() if k != "provenance"}
    now = splits.seal_record(PROJECT_ROOT)
    if seal["verdict"] != "PASS" or splits.stored_hashes(PROJECT_ROOT) != hashes:
        problems.append("sealed membership differs from the seal evidence")
    if now["artifacts"] != seal["artifacts"] or now[splits.LOG_KEY]["state"] != splits.initial_unlock_log():
        problems.append("sealed artifacts or unlock log differ from the seal evidence")
    for rel, name in ((APPLICATION_EVIDENCE_REL, "application block"), (BUREAU_EVIDENCE_REL, "bureau aggregation")):
        if ev.read_json(PROJECT_ROOT / rel)["verdict"] != "PASS":
            problems.append(f"{name} evidence is not PASS")
    return problems


def protected_snapshot() -> dict:
    out = {rel.as_posix(): (sha256_of(PROJECT_ROOT / rel), (PROJECT_ROOT / rel).stat().st_mtime_ns)
           for rel in splits.artifact_paths()}
    # Files written by this step are excluded: only earlier outputs must stay untouched.
    out["sealed"] = {k: v for k, v in splits.sealed_file_stats(PROJECT_ROOT).items() if k not in SOURCES}
    for rel in EARLIER_OUTPUTS:
        path = PROJECT_ROOT / rel
        out[rel] = (sha256_of(path), path.stat().st_mtime_ns) if path.exists() else None
    return out


def staged_columns(ref: dict) -> list:
    return sorted(ref[BLOCK]["dtypes"])


def read_problems(ref: dict) -> list:
    # The build reads only the columns with a built candidate; excluded and not-built columns stay unread.
    problems = []
    if tuple(previous.COLUMNS) != SOURCE_COLUMNS:
        problems.append("the build's column list differs from the independently listed source columns")
    if set(SOURCE_COLUMNS) & set(EXCLUDED_COLUMNS + NOT_BUILT_COLUMNS):
        problems.append("an excluded or not-built column is listed for reading")
    if sorted(SOURCE_COLUMNS + EXCLUDED_COLUMNS + NOT_BUILT_COLUMNS) != staged_columns(ref):
        problems.append("read, excluded and not-built columns do not partition the staged columns")
    return problems


def read_sources(ref: dict) -> dict:
    rel = SOURCES[BLOCK]
    table = pq.read_table(PROJECT_ROOT / rel, columns=list(previous.COLUMNS))
    if any(str(table.schema.field(c).type) != ref[BLOCK]["dtypes"][c] for c in table.column_names):
        stop("source dtypes", [f"{rel} column types differ from the staging evidence"])
    return {BLOCK: table}


def loan_key_unique(rows: pa.Table) -> bool:
    loans = rows.column(LOAN)
    return loans.null_count == 0 and pc.count_distinct(loans).as_py() == rows.num_rows


def _token(value) -> str:
    return re.sub(r"[^A-Z0-9]+", "_", str(value).upper()).strip("_")


def expected_columns(vocab: dict) -> dict:
    # Built from the recorded category vocabulary, independently of the feature module.
    cols = [ID, "PREV_ROW_COUNT", "PREV_PRESENT"]
    for col in CATEGORIES:
        cols += [f"PREV_{col}_{_token(v)}_COUNT" for v in vocab[col]] + [f"PREV_{col}_UNLISTED_COUNT"]
    for col in MONEY:
        cols += [f"PREV_{col}_{a}" for a in ("SUM", "MEAN", "MIN", "MAX")]
    for col in OTHER_VALUES:
        cols += [f"PREV_{col}_{a}" for a in ("MIN", "MAX", "MEAN")]
    return {BLOCK: cols}


# Crosstab label for codes outside the vocabulary; pandas turns a NUL-only label into an empty string.
OUTSIDE = "\x01outside"


def reference_previous(rows: pd.DataFrame, ids: np.ndarray, vocab: dict) -> pd.DataFrame:
    # An independent pandas implementation used only as an oracle on Development rows.
    rows = rows.sort_values([ID, LOAN], kind="mergesort")
    index = pd.Index(np.sort(ids), name=ID)
    out = {"PREV_ROW_COUNT": rows.groupby(ID).size().reindex(index, fill_value=0).astype(np.int64)}
    out["PREV_PRESENT"] = (out["PREV_ROW_COUNT"] > 0).astype(np.int64)
    for col in CATEGORIES:
        # Missing codes drop out of the crosstab: they are neither a category nor UNLISTED.
        table = pd.crosstab(rows[ID], rows[col].where(rows[col].isin(vocab[col]) | rows[col].isna(), OUTSIDE))
        for v in vocab[col]:
            out[f"PREV_{col}_{_token(v)}_COUNT"] = (table[v] if v in table else pd.Series(dtype=np.int64)) \
                .reindex(index, fill_value=0).astype(np.int64)
        out[f"PREV_{col}_UNLISTED_COUNT"] = (table[OUTSIDE] if OUTSIDE in table else pd.Series(dtype=np.int64)) \
            .reindex(index, fill_value=0).astype(np.int64)
    for cols, aggs in ((MONEY, ("sum", "mean", "min", "max")), (OTHER_VALUES, ("min", "max", "mean"))):
        for col in cols:
            grouped = rows.groupby(ID)[col]
            for agg in aggs:
                series = grouped.sum(min_count=1) if agg == "sum" else grouped.agg(agg)
                out[f"PREV_{col}_{agg.upper()}"] = series.reindex(index).astype(np.float64)
    return pd.DataFrame(out, index=index).reset_index()


BUILDERS = {BLOCK: previous.build_previous}
REFERENCES = {BLOCK: reference_previous}


def development_checks(block: str, rows: pa.Table, dev_block: pa.Table, vocab: dict) -> dict:
    dev_ids = splits.load_development(PROJECT_ROOT)[ID].to_numpy()
    dev_rows = rows.filter(pc.is_in(rows.column(ID), value_set=pa.array(dev_ids)))
    target = splits.canonical_sha256(dev_block)
    build = BUILDERS[block]
    reference = pa.Table.from_pandas(REFERENCES[block](dev_rows.to_pandas(), dev_ids, vocab), preserve_index=False)
    shuffled = dev_rows.take(np.random.default_rng(config.SEED).permutation(dev_rows.num_rows))
    return {
        "reference_oracle": not splits.canonical_problems(dev_block, reference.replace_schema_metadata(None)),
        "chunk_size_invariance": splits.canonical_sha256(build(dev_rows, dev_ids, vocab, SECOND_CHUNK_SIZE)) == target,
        "row_order_invariance": splits.canonical_sha256(build(shuffled, dev_ids, vocab)) == target,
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
                if node.func.id not in ROUTING_CALLEES:
                    problems.append(f"{name} calls {node.func.id}, which is not a reviewed routing helper")
    return problems


def scope_scan() -> list:
    problems = [p for rel in FEATURE_SOURCES for p in no_fit_problems(rel, (PROJECT_ROOT / rel).read_text(
        encoding="utf-8"))]
    rel = "src/pipeline/splits.py"
    source = (PROJECT_ROOT / rel).read_text(encoding="utf-8")
    return problems + no_fit_problems(rel, source, ROUTING_FUNCTIONS) + routing_coverage_problems(source)


def provenance_block() -> dict:
    return {
        "python": platform.python_version(), "pandas": pd.__version__, "pyarrow": pa.__version__,
        "numpy": np.__version__, "parquet_writer_options": PARQUET_OPTIONS,
        "chunk_sizes": [previous.CHUNK_SIZE, SECOND_CHUNK_SIZE],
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
    return {block: {"holdout": e["blocks"][block]["holdout"],
                    "development": e["blocks"][block]["development"]["sha256"]} for block in SOURCES}


def excluded_problems(by_column: dict, entries: list, structural: list) -> list:
    # Every assessed column without a built candidate is recorded at block level as excluded, and nothing else is.
    built = {c for e in entries[1:] for c in e["source_columns"]}
    assessed = {k for k in by_column if k != f"{previous.PREVIOUS}:{LOAN}"} - built
    recorded = {s["key"] for s in structural if s["role"] == EXCLUDED_ROLE}
    expected = {f"{previous.PREVIOUS}:{c}" for c in EXCLUDED_COLUMNS} & set(by_column)
    problems = [] if recorded == assessed == expected else [f"excluded-column provenance {sorted(recorded)}"]
    if [s["key"] for s in structural if s["role"] != EXCLUDED_ROLE] != [f"{previous.PREVIOUS}:{LOAN}"]:
        problems.append("structural provenance holds keys other than the loan key")
    return problems


def leakage_section(vocab: dict) -> tuple:
    by_column = la.table_assessments(ev.read_json(PROJECT_ROOT / LEAKAGE_EVIDENCE_REL), (previous.PREVIOUS,))
    entries = {BLOCK: previous.contract_entries(vocab, by_column)}
    structural = {BLOCK: la.structural_provenance(by_column, previous.STRUCTURAL_KEYS)}
    records = la.derived_records(entries[BLOCK], EVIDENCE_REL.as_posix())
    contract = {
        "derived_transforms": dict(fc.DERIVED_TRANSFORMS),
        "derived_missing_semantics": list(fc.DERIVED_MISSING_SEMANTICS),
        "entries": entries,
        "problems": {BLOCK: fc.validate(entries[BLOCK])},
    }
    provenance = {"structural": structural,
                  "excluded_problems": excluded_problems(by_column, entries[BLOCK], structural[BLOCK]),
                  "coverage": {**la.inheritance_coverage(by_column, entries[BLOCK], structural[BLOCK]),
                               "provenance": ev.DERIVED}}
    audit = {"records": records, "problems": la.validate_derived(records, entries[BLOCK])}
    return contract, provenance, audit


def leakage_ok(contract: dict, provenance: dict, audit: dict) -> bool:
    cov = provenance["coverage"]
    # Each assessment appears exactly once: at feature level or at block level, never both.
    return (not any(contract["problems"].values()) and not audit["problems"]
            and len(audit["records"]) == EXPECTED_AUDIT_RECORDS and not provenance["excluded_problems"]
            and cov["expected"] == EXPECTED_ASSESSMENTS == cov["feature_level"] + cov["block_level"]
            and not cov["missing"] and not cov["altered"])


class SealRefused(RuntimeError):
    pass


def block_inputs(vocab: dict) -> tuple:
    handoff = ev.read_json(PROJECT_ROOT / HANDOFF_EVIDENCE_REL)["records"]
    builds = {block: (lambda rows, ids, b=BUILDERS[block]: b(rows, ids, vocab)) for block in SOURCES}
    covered = {block: handoff[COVERAGE_RECORDS[block]]["value"] for block in SOURCES}
    return builds, expected_columns(vocab), covered


def route(membership_root: Path, out_root: Path, tables: dict, builds: dict, expected: dict, covered: dict,
          recorded: dict, compare_only: bool) -> dict:
    return {block: splits.route_rows(membership_root, out_root, rows, ID, builds[block], block, expected[block],
                                     covered.get(block), recorded.get(block), compare_only)
            for block, rows in tables.items()}


def seal_after_checks(membership_root: Path, out_root: Path, tables: dict, builds: dict, expected: dict,
                      covered: dict, recorded: dict, checks) -> dict:
    # The block is built and checked compare-only first. No Holdout block is written unless all checks pass, and
    # the write then only places, or confirms, the bytes of the checked candidate.
    candidates = route(membership_root, out_root, tables, builds, expected, covered, recorded, compare_only=True)
    problems = [f"{block}: {name}" for block, (_, record) in candidates.items()
                for name, ok in record["checks"].items() if not ok and name != "sealed_bytes_equal"]
    problems += checks({block: dev for block, (dev, _) in candidates.items()})
    if problems:
        raise SealRefused(problems)
    sealed = route(membership_root, out_root, tables, builds, expected, covered,
                   {block: record for block, (_, record) in candidates.items()}, compare_only=False)
    changed = [block for block in sealed
               if splits.canonical_sha256(sealed[block][0]) != splits.canonical_sha256(candidates[block][0])]
    if changed:
        raise SealRefused([f"{block}: Development rebuild differs from the checked candidate" for block in changed])
    return sealed


def development_conflicts(out_root: Path, candidates: dict, committed: dict) -> list:
    # Runs before any Holdout write: a Development file that could not be settled stops the run first.
    problems = []
    for block, dev in candidates.items():
        sha = splits.parquet_sha256(dev)
        recorded = committed.get(block, {}).get("development")
        if recorded is not None and recorded != sha:
            problems.append(f"{block}: Development rebuild differs from the recorded block")
        path = out_root / DEV_RELS[block]
        if path.exists() and sha256_of(path) != sha:
            problems.append(f"{block}: Development file on disk differs from the rebuild")
    return problems


def build(out_root: Path) -> int:
    before = verify_raw_data()
    if before:
        stop("raw integrity before the build", before)
    ref = staging_reference()
    problems = pin_problems() + preread_problems(ref) + read_problems(ref)
    if problems:
        stop("pre-read checks", problems)
    snapshot = protected_snapshot()
    raw_before = {n: sha256_of(DATA_RAW / n) for n in RAW_FILE_SPECS}

    vocab = previous.vocabularies(ev.read_json(PROJECT_ROOT / VOCABULARY_EVIDENCE_REL))
    tables = read_sources(ref)
    unique = loan_key_unique(tables[BLOCK])
    if not unique:
        stop("loan key", [f"{LOAN} is not unique and non-null in {SOURCES[BLOCK]}"])
    committed = committed_records()
    builds, expected, covered = block_inputs(vocab)
    contract, provenance, audit = leakage_section(vocab)
    scope = scope_scan()
    access = splits.access_scan(PROJECT_ROOT)
    independent = label_independent()
    governance = governance_counts()
    dev_checks = {}

    def checks(candidates: dict) -> list:
        problems = []
        for block, dev in candidates.items():
            dev_checks[block] = development_checks(block, tables[block], dev, vocab)
            problems += [f"{block}: {k}" for k, ok in dev_checks[block].items() if not ok]
        problems += development_conflicts(out_root, candidates, committed)
        if not leakage_ok(contract, provenance, audit):
            problems.append("feature contract, leakage provenance or audit records")
        problems += [f"scope scan: {p}" for p in scope] + [f"access scan: {p}" for p in access["violations"]]
        if not independent:
            problems.append("label independence")
        if governance != EXPECTED_GOVERNANCE:
            problems.append(f"governance counts {governance}")
        return problems

    try:
        routed = seal_after_checks(PROJECT_ROOT, out_root, tables, builds, expected, covered,
                                   {block: c["holdout"] for block, c in committed.items()}, checks)
    except SealRefused as exc:
        stop("checks before the Holdout write", exc.args[0])
    except splits.HoldoutAccessError as exc:
        stop("routing", [str(exc)])
    blocks = {}
    for block, (dev, record) in routed.items():
        try:
            sha = splits.settle_parquet(out_root / DEV_RELS[block], dev, committed.get(block, {}).get("development"))
        except splits.ArtifactMismatch as exc:
            stop(f"Development {block} block", [str(exc)])
        blocks[block] = {
            "columns": dev.column_names,
            "dtypes": {f.name: str(f.type) for f in dev.schema},
            "development": {"path": DEV_RELS[block].as_posix(), "sha256": sha,
                            "content_sha256": splits.canonical_sha256(dev), "rows": dev.num_rows,
                            "provenance": ev.NEW},
            "holdout": {k: record[k] for k in ("path", "file_sha256", "content_sha256", "columns")},
            "checks": {k: pass_fail(v) for k, v in record["checks"].items()},
            "development_checks": {k: pass_fail(v) for k, v in dev_checks[block].items()},
            "orphans": {**record["orphans"], "provenance": ev.NEW},
            "coverage_reference": {"record": COVERAGE_RECORDS[block], "provenance": ev.REUSED,
                                   "source": HANDOFF_EVIDENCE_REL.as_posix()},
        }

    after = verify_raw_data()
    raw_unchanged = raw_before == {n: sha256_of(DATA_RAW / n) for n in RAW_FILE_SPECS}
    protected = snapshot == protected_snapshot() and not preread_problems(ref)
    dec, dec_new, open_items = governance_counts()
    ok = (all(v == "PASS" for b in blocks.values() for v in (*b["checks"].values(), *b["development_checks"].values()))
          and unique and leakage_ok(contract, provenance, audit) and not scope and not access["violations"]
          and independent and not after and raw_unchanged and protected
          and (dec, dec_new, open_items) == EXPECTED_GOVERNANCE)
    seal = ev.read_json(PROJECT_ROOT / splits.SEAL_EVIDENCE_REL)
    evidence = {
        "step": STEP,
        "title": "previous_application aggregation",
        "provenance": provenance_block(),
        "raw_integrity": {"before": before, "after": after, "sha256_unchanged": raw_unchanged},
        "sources": {block: {"path": SOURCES[block].as_posix(), "sha256": sha256_of(PROJECT_ROOT / SOURCES[block]),
                            "rows": {"value": ref[block]["rows"], "provenance": ev.REUSED,
                                     "source": f"{STAGING_EVIDENCE_REL.as_posix()} · tables.{STAGED[block]}"}}
                    for block in SOURCES},
        "columns_read": {"read": list(previous.COLUMNS), "excluded": list(EXCLUDED_COLUMNS),
                         "not_built": list(NOT_BUILT_COLUMNS), "verified": pass_fail(not read_problems(ref))},
        "loan_key_unique": pass_fail(unique),
        "membership": {"hashes": {"value": {k: v for k, v in seal["membership"]["hashes"].items() if k != "provenance"},
                                  "provenance": ev.REUSED, "source": splits.SEAL_EVIDENCE_REL.as_posix()},
                       "verified": pass_fail(protected), "verified_provenance": ev.NEW},
        "vocabularies": {"value": vocab, "provenance": ev.REUSED, "source": VOCABULARY_EVIDENCE_REL.as_posix()},
        "blocks": blocks,
        "label_independence": pass_fail(independent),
        "contract": contract,
        "leakage_provenance": provenance,
        "leakage_audit": audit,
        "scope_scan": scope,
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
    b = e["blocks"][BLOCK]
    w("# previous_application aggregation")
    w("")
    w(f"**Verdict: {e['verdict']}**")
    w("")
    w(e["notes"]["candidate"])
    w("")
    w(e["notes"]["aggregation"])
    w("")
    w("## 1. Sources and integrity")
    w("")
    w("| Source | SHA-256 | Rows (REUSED) |")
    w("|---|---|---:|")
    s = e["sources"][BLOCK]
    w(f"| `{s['path']}` | `{s['sha256']}` | {fmt(s['rows']['value'])} |")
    ri = e["raw_integrity"]
    w("")
    w(f"Raw integrity problems before / after: {len(ri['before'])} / {len(ri['after'])}. Raw SHA-256 unchanged: "
      f"{'yes' if ri['sha256_unchanged'] else 'no'}. Sealed membership and protected outputs verified: "
      f"{e['membership']['verified']}.")
    w("")
    w("## 2. Grain, key and columns read")
    w("")
    w(f"Each `previous_application` row is one `SK_ID_PREV`; the rows are grouped by `SK_ID_CURR`. `SK_ID_PREV` "
      f"unique and non-null on the staged table: {e['loan_key_unique']}.")
    w("")
    cr = e["columns_read"]
    w(f"The build reads {len(cr['read'])} columns: " + ", ".join(f"`{c}`" for c in cr["read"]) + ". "
      f"Excluded and not-built columns not read: {cr['verified']}.")
    w("")
    w(e["notes"]["excluded"])
    w("")
    w("## 3. Routing and partition invariance")
    w("")
    w("| Check | previous |")
    w("|---|---|")
    for k in sorted(b["checks"]):
        w(f"| `{k}` | {b['checks'][k]} |")
    for k in sorted(b["development_checks"]):
        w(f"| `{k}` (Development rows) | {b['development_checks'][k]} |")
    w(f"| `label_independence` | {e['label_independence']} |")
    w("")
    w(f"Coverage is checked against `{b['coverage_reference']['record']}` "
      f"({b['coverage_reference']['provenance']}, `{b['coverage_reference']['source']}`); only PASS or FAIL is "
      "recorded.")
    w("")
    w(e["notes"]["holdout_boundary"])
    w("")
    w(e["notes"]["seal_order"])
    w("")
    w("## 4. Orphans")
    w("")
    w("| Block | Rows with no customer key | Rows outside the membership | Keys outside the membership |")
    w("|---|---:|---:|---:|")
    o = b["orphans"]
    w(f"| previous | {fmt(o['rows_null_key'])} | {fmt(o['rows_outside_membership'])} | "
      f"{fmt(o['keys_outside_membership'])} |")
    w("")
    w("Orphan rows are excluded and counted; their origin is not inferred.")
    w("")
    w("## 5. Block and artifacts")
    w("")
    w("| Block | Columns | Development file SHA-256 | Holdout file SHA-256 |")
    w("|---|---:|---|---|")
    w(f"| previous | {len(b['columns'])} | `{b['development']['sha256']}` | `{b['holdout']['file_sha256']}` |")
    w("")
    w(f"Development rows: {fmt(b['development']['rows'])} (the Development membership).")
    w("")
    w("## 6. Feature contract")
    w("")
    entries = e["contract"]["entries"][BLOCK]
    transforms = {}
    for x in entries[1:]:
        transforms[x["transform_ref"]] = transforms.get(x["transform_ref"], 0) + 1
    w(f"- previous: {len(entries) - 1} candidate features, grain path `{entries[1]['grain_path']}`, ablation groups "
      f"`{entries[1]['ablation_groups']}`, problems {len(e['contract']['problems'][BLOCK])}; transforms "
      + ", ".join(f"`{k}` {v}" for k, v in sorted(transforms.items())) + ".")
    w("")
    w(e["notes"]["candidate"])
    w("")
    w(e["notes"]["no_source_rows"])
    w("")
    w(e["notes"]["categories"])
    w("")
    w(e["notes"]["values"])
    w("")
    w("## 7. Leakage provenance and audit")
    w("")
    w(e["notes"]["provenance"])
    w("")
    w("| Block-level key | Role | Assessments |")
    w("|---|---|---|")
    for s in e["leakage_provenance"]["structural"][BLOCK]:
        items = "; ".join(f"{a['assessment_id']} {a['status']}" for a in s["assessments"]) or "—"
        w(f"| `{s['key']}` | {s['role']} | {items} |")
    w("")
    w("| Feature-level source column | Features | Assessments |")
    w("|---|---:|---|")
    inherited = {}
    for x in entries[1:]:
        if isinstance(x["leakage"]["direct"], list):
            key = ", ".join(x["source_columns"])
            names, items = inherited.get(key, (0, x["leakage"]["direct"]))
            inherited[key] = (names + 1, items)
    for key, (count, items) in inherited.items():
        w(f"| `{key}` | {count} | {'; '.join(a['assessment_id'] + ' ' + a['status'] for a in items)} |")
    cov = e["leakage_provenance"]["coverage"]
    w("")
    w(f"Coverage: {cov['expected']} assessments expected, {cov['feature_level']} at feature level, "
      f"{cov['block_level']} at block level, missing {len(cov['missing'])}, altered {len(cov['altered'])}. "
      f"Excluded-column provenance problems: {len(e['leakage_provenance']['excluded_problems'])}. Audit records: "
      f"{len(e['leakage_audit']['records'])}.")
    w("")
    w("## 8. Preserved unresolved items")
    w("")
    w(e["notes"]["unresolved"])
    w("")
    w("## 9. Limitations")
    w("")
    for k in ("same_person", "scan_limit"):
        w(f"- {e['notes'][k]}")
    w(f"- Scope-scan findings: {len(e['scope_scan'])}. Access-scan violations: {len(e['access_scan']['violations'])}.")
    w("")
    w("## 10. Reproduction")
    w("")
    w("From the project root, with the pinned environment:")
    w("")
    w("```")
    w(".venv/bin/python scripts/aggregate_previous.py build")
    w(".venv/bin/python scripts/aggregate_previous.py validate")
    w(".venv/bin/python scripts/aggregate_previous.py determinism")
    w(".venv/bin/python scripts/aggregate_previous.py regression")
    w("```")
    w("")
    w("## 11. Provenance")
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
    expected = {"blocks/application.parquet", "blocks/bureau.parquet", "blocks/bureau_balance.parquet",
                "blocks/previous.parquet", "fairness_code_gender.parquet"}
    if processed != expected:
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
        if set(r) != {"block", "path", "file_sha256", "content_sha256", "columns", "checks", "orphans"}:
            problems.append(f"routing record {r.get('block')} exposes unexpected fields")
        if not all(isinstance(v, bool) for v in r["checks"].values()):
            problems.append(f"routing record {r.get('block')} holds non-boolean checks")
    for block in SOURCES:
        if set(e["blocks"][block]["holdout"]) != {"path", "file_sha256", "content_sha256", "columns"}:
            problems.append("Holdout evidence holds fields beyond path, hashes and columns")
    text = ev.canonical_json(e)
    for key in ("nan_counts", "class_counts", "frequencies", "covered", "dev_rows", "holdout_rows"):
        if f'"{key}"' in text:
            problems.append(f"evidence holds {key}")
    return problems


def _contract_order(entries: list) -> list:
    # Canonical JSON sorts keys; the contract field order is restored before validation.
    return [{k: e[k] for k in fc.FIELDS} if set(e) == set(fc.FIELDS) else e for e in entries]


def earlier_contract_problems() -> list:
    problems = fc.validate(_contract_order(ev.read_json(PROJECT_ROOT / APPLICATION_EVIDENCE_REL)["contract"]["entries"]))
    for block, entries in ev.read_json(PROJECT_ROOT / BUREAU_EVIDENCE_REL)["contract"]["entries"].items():
        problems += [f"{block}: {p}" for p in fc.validate(_contract_order(entries))]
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
    gate("G1-G2", "raw integrity before and after; raw SHA-256 unchanged",
         e["raw_integrity"]["before"] == [] == e["raw_integrity"]["after"] and not now
         and e["raw_integrity"]["sha256_unchanged"] and raw_now == recorded_raw)
    gate("G3", "pinned evidence 02-11 and the PHASE 1 baseline manifest intact", not pin_problems(), str(pin_problems()))
    ref = staging_reference()
    pre = preread_problems(ref)
    gate("G4", "source SHA-256 equals the staging evidence; staging, seal, application and bureau evidence PASS",
         not pre and all(e["sources"][b]["sha256"] == ref[b]["sha256"] for b in SOURCES), str(pre))
    gate("G5", "sealed membership, seal hashes and unlock log verified; unlock_count = 0", not pre)

    vocab = previous.vocabularies(ev.read_json(PROJECT_ROOT / VOCABULARY_EVIDENCE_REL))
    expected = expected_columns(vocab)
    files = {block: pq.read_table(root / DEV_RELS[block]) for block in SOURCES}
    gate("G6", f"schema: PREV {EXPECTED_COLUMN_COUNT} columns, equal to the independently built column list",
         all(files[b].column_names == expected[b] == e["blocks"][b]["columns"] for b in SOURCES)
         and len(expected[BLOCK]) == EXPECTED_COLUMN_COUNT)

    tables = read_sources(ref)

    def outputs():
        processed = {p: p.stat().st_mtime_ns for p in (root / "data/processed").rglob("*") if p.is_file()}
        return processed, splits.sealed_file_stats(root)

    out_before = outputs()
    builds, _, covered = block_inputs(vocab)
    recorded = {block: c["holdout"] for block, c in committed_records().items()}
    try:
        routed = route(PROJECT_ROOT, root, tables, builds, expected, covered, recorded, compare_only=True)
    except splits.HoldoutAccessError as exc:
        stop("routing", [str(exc)])
    out_after = outputs()
    checks = {block: record["checks"] for block, (_, record) in routed.items()}
    layers = ("conservation", "disjointness", "membership_equal", "canonical_equivalence")
    gate("G7", "partition invariance: conservation, disjointness and membership, canonical value equivalence",
         all(checks[b][k] for b in SOURCES for k in layers))
    dev_checks = {block: development_checks(block, tables[block], routed[block][0], vocab) for block in SOURCES}
    gate("G8", "reference oracle on Development rows", all(dev_checks[b]["reference_oracle"] for b in SOURCES))
    gate("G9", "coverage against P_K8 (internal; PASS/FAIL only)", all(checks[b]["coverage"] for b in SOURCES))
    gate("G10", f"{LOAN} unique and non-null in previous_application",
         loan_key_unique(tables[BLOCK]) and e["loan_key_unique"] == "PASS")
    entries = {b: e["contract"]["entries"][b] for b in SOURCES}
    counted = [x for b in SOURCES for x in entries[b][1:] if x["missing_semantics"] == fc.NOT_APPLICABLE]
    no_missing = all(pc.sum(pc.is_null(files[b].column(x["name"]), nan_is_null=True)).as_py() == 0
                     for b in SOURCES for x in entries[b] if x["missing_semantics"] == fc.NOT_APPLICABLE)
    gate("G11", "no-source rule: counts and flags never missing; value aggregates marked NO_SOURCE_ROWS",
         no_missing and counted and all(x["missing_semantics"] in (fc.NOT_APPLICABLE, fc.NO_SOURCE_ROWS)
                                        for b in SOURCES for x in entries[b][1:]))
    gate("G12", "chunk-size and row-order invariance on Development rows",
         all(dev_checks[b]["chunk_size_invariance"] and dev_checks[b]["row_order_invariance"] for b in SOURCES))
    gate("G13", "label independence", label_independent())
    exposure = exposure_problems(e, [record for _, record in routed.values()])
    gate("G14", "routing exposes only Development data and allowed metadata; compare-only wrote nothing",
         not exposure and out_before == out_after, str(exposure))
    contract, provenance, audit = leakage_section(vocab)
    earlier = earlier_contract_problems()
    gate("G15", "feature contract valid; the STEP 2.3 and STEP 2.4 contracts still valid",
         not any(contract["problems"].values()) and contract == e["contract"] and not earlier, str(earlier[:5]))
    gate("G16", f"leakage provenance: inheritance, structural and excluded-column provenance, coverage "
                f"{EXPECTED_ASSESSMENTS}/{EXPECTED_ASSESSMENTS}, {EXPECTED_AUDIT_RECORDS} audit records",
         leakage_ok(contract, provenance, audit) and provenance == e["leakage_provenance"]
         and audit == e["leakage_audit"], str(provenance["coverage"]))
    scope = scope_scan()
    gate("G17", "no-fit scan, including the shared aggregation module", not scope and scope == e["scope_scan"],
         str(scope[:5]))
    access = splits.access_scan(PROJECT_ROOT)
    gate("G18", "access scan clean", not access["violations"] and access == e["access_scan"],
         str(access["violations"][:5]))
    gate("G19", "sealed block equals the recorded bytes and is never replaced; Development file equals the rebuild",
         all(checks[b]["sealed_bytes_equal"] and checks[b]["sealed_conflict_free"] for b in SOURCES)
         and all({k: routed[b][1][k] for k in ("path", "file_sha256", "content_sha256", "columns")}
                 == e["blocks"][b]["holdout"] for b in SOURCES)
         and all(sha256_of(root / DEV_RELS[b]) == e["blocks"][b]["development"]["sha256"]
                 and splits.canonical_sha256(routed[b][0]) == splits.canonical_sha256(files[b])
                 == e["blocks"][b]["development"]["content_sha256"] for b in SOURCES))
    gate("G21", "report equals the rendering of the evidence",
         (root / REPORT_REL).read_text(encoding="utf-8") == render(e))
    scope_problems = write_scope_problems()
    gate("G23", "writes only in the allowed paths", not scope_problems, str(scope_problems[:5]))
    unread = read_problems(ref)
    gate("G24", "excluded and not-built columns not read by the build; their values untouched",
         not unread and tables[BLOCK].column_names == list(SOURCE_COLUMNS) and e["columns_read"]["verified"] == "PASS"
         and not pre, str(unread))
    counts = governance_counts()
    g = e["governance"]
    gate("G25", f"governance counts DEC {EXPECTED_GOVERNANCE[0]} · DEC-049+ {EXPECTED_GOVERNANCE[1]} · "
                f"[CHƯA CHỐT] {EXPECTED_GOVERNANCE[2]}",
         counts == EXPECTED_GOVERNANCE == (g["dec"], g["dec_049_plus"], g["chua_chot"]), str(counts))
    gate("—", "protected files unchanged during validation", snapshot == protected_snapshot())
    gate("—", f"verdict recorded as {VERDICT_PASS}", e["verdict"] == VERDICT_PASS, e["verdict"])
    fails = results.count(False)
    print(f"\nPASS {results.count(True)} · FAIL {fails} (G20 determinism and G22 pytest run separately)")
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
        content = [tuple((x["blocks"][b]["development"]["content_sha256"], x["blocks"][b]["holdout"]["content_sha256"])
                         for b in SOURCES) for x in evidences]
        same_m = len(content) == 3 and len(set(content)) == 1
        ok &= same_m
        print(f"  {'PASS' if same_m else 'FAIL':<6}M canonical content hashes")
        sealed = [tuple(x["blocks"][b]["holdout"]["file_sha256"] for b in SOURCES) for x in evidences]
        same_sealed = len(sealed) == 3 and len(set(sealed)) == 1
        ok &= same_sealed
        print(f"  {'PASS' if same_sealed else 'FAIL':<6}A sealed block bytes (recorded SHA-256)")
        for layer, rels in (("A", tuple(DEV_RELS.values())), ("E", (EVIDENCE_REL, REPORT_REL))):
            for rel in rels:
                a, b, main = roots[0] / rel, roots[1] / rel, PROJECT_ROOT / rel
                same = a.exists() and b.exists() and main.exists() and ev.same_bytes(a, b) and ev.same_bytes(a, main)
                ok &= same
                print(f"  {'PASS' if same else 'FAIL':<6}{layer} {rel.as_posix()}")
    print(f"\nG20 {'PASS' if ok else 'FAIL'} — two builds (PYTHONHASHSEED 0 and 1) and the canonical outputs agree "
          "on content, artifact bytes and evidence")
    return 0 if ok else 1


# The historical validators this step reruns, and the listings their write-scope gates print once later
# outputs exist.
LATER_PROCESSED = ["blocks/application.parquet", "blocks/bureau.parquet", "blocks/bureau_balance.parquet",
                   "blocks/previous.parquet", "fairness_code_gender.parquet"]
BASELINE = rg.Baseline(
    expected=EXPECTED_GOVERNANCE,
    validators={"STEP 2.4": "scripts/aggregate_bureau.py", "STEP 2.3": "scripts/clean_application.py",
                "STEP 2.2": "scripts/split_holdout.py", "STEP 2.1": "scripts/prepare_inputs.py",
                "STEP 1.8": "scripts/phase1_handoff.py"},
    drift_steps=("STEP 2.2", "STEP 2.3"),
    later_listings={
        "STEP 2.4": {"data/processed": LATER_PROCESSED},
        "STEP 2.3": {"data/processed": LATER_PROCESSED},
        "STEP 2.2": {"data/processed": ["blocks", "fairness_code_gender.parquet"]},
        "STEP 2.1": {"data/processed": ["blocks", "fairness_code_gender.parquet"], "artifacts": ["splits.json"]},
    },
    allowed_changes=ALLOWED_STATUS,
    write_scope=write_scope_problems,
)
# Historical determinism gates that must pass outright, with no drift accepted.
DETERMINISM_GATES = {"STEP 2.4": ("scripts/aggregate_bureau.py", "G20")}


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
    ap = argparse.ArgumentParser(description="previous_application aggregation")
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
