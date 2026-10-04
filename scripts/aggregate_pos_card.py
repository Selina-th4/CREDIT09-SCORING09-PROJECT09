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
from src.features import pos_card  # noqa: E402
from src.loading import RAW_FILE_SPECS, sha256_of, verify_raw_data  # noqa: E402
from src.paths import DATA_RAW, PROJECT_ROOT  # noqa: E402
from src.pipeline import evidence as ev  # noqa: E402
from src.pipeline import regression as rg  # noqa: E402
from src.pipeline import splits  # noqa: E402
from src.pipeline.regression import (  # noqa: E402
    APPLICATION_EVIDENCE_REL, HANDOFF_EVIDENCE_REL, VERDICT_PASS, VERDICT_STOP, governance_counts)
from src.pipeline.staging import PARQUET_OPTIONS  # noqa: E402

STEP = "STEP 2.6"
ID = config.ID_COLUMN
LOAN = "SK_ID_PREV"
MONTH = "MONTHS_BALANCE"
STATUS = "NAME_CONTRACT_STATUS"
SOURCES = {"pos": Path("data/interim/POS_CASH_balance.parquet"),
           "card": Path("data/interim/credit_card_balance.parquet")}
STAGED = {"pos": "POS_CASH_balance.csv", "card": "credit_card_balance.csv"}
PREVIOUS_SOURCE = Path("data/interim/previous_application.parquet")
VOCABULARY_EVIDENCE_REL = Path("docs/evidence/04-khao-sat-pos-card/evidence.json")
LEAKAGE_EVIDENCE_REL = Path("docs/evidence/06-leakage-evidence/evidence.json")
STAGING_EVIDENCE_REL = Path("docs/evidence/08-input-staging/evidence.json")
BUREAU_EVIDENCE_REL = Path("docs/evidence/11-bureau-aggregation/evidence.json")
PACKAGE_12 = Path("docs/evidence/12-previous-installments-aggregation")
PREVIOUS_EVIDENCE_REL = PACKAGE_12 / "previous/evidence.json"
INSTALLMENTS_EVIDENCE_REL = PACKAGE_12 / "installments/evidence.json"
EVIDENCE_REL = Path("docs/evidence/13-pos-card-aggregation/evidence.json")
REPORT_REL = Path("docs/13-pos-card-aggregation.md")
DEV_RELS = {"pos": Path("data/processed/blocks/pos.parquet"), "card": Path("data/processed/blocks/card.parquet")}
COVERAGE_RECORDS = {"pos": "PC_K8", "card": "CC_K8"}
SECOND_CHUNK_SIZE = 7_777

PINS = {
    "docs/evidence/02-khao-sat-bureau/evidence.json":
        "b8d8ecb17b44b364880c3270ec5297f65d47e0d72ebc0c2a9d70321e8dfa7db8",
    "docs/evidence/03-khao-sat-previous/evidence.json":
        "b9348465daa2b73761406681f5f09b80f8a7c6d147a65c13afcca6f0ef847cb2",
    VOCABULARY_EVIDENCE_REL.as_posix(): "1146b795792ca5f59ccd15dad12ca754332d78446703cb1f23d2f4e48a2576ce",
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
}
EXPECTED_GOVERNANCE = (59, 11, 8)
EXPECTED_ASSESSMENTS = {"pos": 2, "card": 2}
EXPECTED_AUDIT_RECORDS = 0
EXPECTED_COLUMN_COUNT = {"pos": 26, "card": 72}

# Column lists kept independently of the feature module.
POS_VALUES = ("CNT_INSTALMENT", "SK_DPD", "SK_DPD_DEF")
CARD_VALUES = ("AMT_BALANCE", "AMT_CREDIT_LIMIT_ACTUAL", "AMT_DRAWINGS_ATM_CURRENT", "AMT_DRAWINGS_CURRENT",
               "AMT_DRAWINGS_OTHER_CURRENT", "AMT_DRAWINGS_POS_CURRENT", "AMT_INST_MIN_REGULARITY",
               "AMT_PAYMENT_CURRENT", "AMT_PAYMENT_TOTAL_CURRENT", "AMT_RECEIVABLE_PRINCIPAL", "AMT_RECIVABLE",
               "AMT_TOTAL_RECEIVABLE", "CNT_DRAWINGS_ATM_CURRENT", "CNT_DRAWINGS_CURRENT",
               "CNT_DRAWINGS_OTHER_CURRENT", "CNT_DRAWINGS_POS_CURRENT", "CNT_INSTALMENT_MATURE_CUM", "SK_DPD",
               "SK_DPD_DEF")
VALUE_COLUMNS = {"pos": POS_VALUES, "card": CARD_VALUES}
SOURCE_COLUMNS = {block: ("SK_ID_CURR", "SK_ID_PREV", "MONTHS_BALANCE", "NAME_CONTRACT_STATUS", *VALUE_COLUMNS[block])
                  for block in SOURCES}
NOT_READ = {"pos": ("CNT_INSTALMENT_FUTURE",), "card": ()}
NAMES = {"pos": ("POS", "LOAN"), "card": ("CC", "ACCOUNT")}

NOTES = {
    "candidate": ("Every feature of both blocks is a CANDIDATE, built for later evaluation only. It is not a final "
                  "predictor, a selected feature or a model feature, and no final feature count is fixed. The value "
                  "`predictor` in the `kind` field is the column's role in the 14-field block schema, which has no "
                  "other value for a feature; it does not make the feature a final predictor."),
    "same_person": ("Different `SK_ID_CURR` values cannot be assumed to represent different real-world persons "
                    "beyond what the available dataset evidence can establish; same-person leakage across "
                    "`SK_ID_CURR` is not claimed to be solved."),
    "aggregation": ("Each row of both tables is one monthly observation of one `SK_ID_PREV` (a POS loan or a card "
                    "account). Every feature is computed per customer from that customer's rows only. The row count, "
                    "the presence flag and the status counts count rows per customer directly. Every other feature is "
                    "two-stage: the monthly observations of each loan or account are first reduced to one statistic, "
                    "and only these statistics are then reduced per customer. No parameter is learned from data and "
                    "no value is reinterpreted or replaced."),
    "two_stage": ("Each `_MEAN_MEAN` feature is the customer-level mean of loan-level (account-level) means: every "
                  "loan or account weighs the same, whatever its number of monthly observations. `_MIN_MIN` and "
                  "`_MAX_MAX` are the minimum of loan-level minima and the maximum of loan-level maxima."),
    "two_stage_checks": ("Two-stage correctness is checked by an independent oracle that builds its own loan-level "
                         "table, and by three invariants on Development rows: the minimum of loan minima equals the "
                         "row minimum, the maximum of loan maxima equals the row maximum, and each mean of loan means "
                         "lies within the range of its loan means. No real-data comparison of the two-stage mean with "
                         "a row-weighted mean is a gate, and none is recorded."),
    "rows": ("`_LOAN_COUNT` and `_ACCOUNT_COUNT` count the distinct `SK_ID_PREV` of a customer. The `_ROW_COUNT_MIN`, "
             "`_MAX` and `_MEAN` features reduce the number of monthly observations per loan or account; months "
             "missing inside a sequence are not counted, so this number may differ from the month span."),
    "status": ("The `NAME_CONTRACT_STATUS` features are a monthly-observation count by status: the number of a "
               "customer's monthly rows recorded with each code of the STEP 1.4 vocabulary, plus a count of recorded "
               "codes outside it (`UNLISTED`). A missing code is counted nowhere. They are not a number of loans or "
               "accounts in a status, and the codes carry no order or severity."),
    "dpd": ("The `SK_DPD` and `SK_DPD_DEF` features are observed SK_DPD aggregates (observed SK_DPD_DEF aggregates): "
            "the mean, minimum and maximum of the recorded values. They are not a risk score, a delinquency score or a "
            "credit-risk score."),
    "values": ("Money and count columns are aggregated as recorded. Negative money values of the card table are kept, "
               "with no meaning assigned; nothing is clipped, replaced or dropped."),
    "no_source_rows": ("Row counts, loan or account counts, status counts and the presence flag are 0 for a customer "
                       "without source rows; they are never missing. A two-stage statistic is missing exactly when no "
                       "non-missing value remains at its grain. A loan or account without a recorded value in a "
                       "column has a missing statistic for that column and does not contribute to the customer level; "
                       "the customer value is missing only when none of its loans or accounts has a value. Rows with "
                       "missing values still count in the row counts. All these cases carry the one missing-semantics "
                       "category `NO_SOURCE_ROWS`, and no count of any of them is recorded."),
    "temporal": ("`MONTHS_BALANCE` identifies the month of an observation within the row key and is never aggregated: "
                 "no current state, calendar date, recency, latest value, window or trend is built or inferred. "
                 "`CNT_INSTALMENT_FUTURE` is not read. U1, the as-of reference, CF-H-11.PER_TABLE_NO_POINT and the "
                 "cause of month gaps (CF-H-4.r5) stay unresolved."),
    "routing": ("Rows are routed on each table's own `SK_ID_CURR`, never through `previous_application`. Every "
                "`SK_ID_PREV` belongs to exactly one `SK_ID_CURR` and `(SK_ID_PREV, MONTHS_BALANCE)` is unique, "
                "checked on each whole table before routing and again inside the build. Loans and accounts absent "
                "from `previous_application` (M-3, M-4) stay in their blocks; their numbers are reused by reference "
                "only."),
    "provenance": ("Feature-level provenance lists, verbatim, the STEP 1.7 assessments of each feature's substantive "
                   "source column; no substantive column of either table has one, so every feature carries the "
                   "no-status marker. `SK_ID_PREV`, used only to group rows, and `MONTHS_BALANCE`, used only to "
                   "identify a monthly row, are kept at block level as structural provenance; the STEP 1.7 "
                   "assessments of `MONTHS_BALANCE` are recorded there. Eligibility is decided later."),
    "holdout_boundary": ("Holdout rows are routed and aggregated inside the access-controlled routing function; only "
                         "PASS or FAIL results leave it. No count that could reveal a Holdout figure is recorded: the "
                         "whole-table and outside-membership row counts are public, so no Development row or loan "
                         "count of a source table is recorded."),
    "seal_order": ("Each block is first routed compare-only. The Development reference oracle and invariants, "
                   "chunk-size and row-order invariance, the partition checks, the feature contract, the leakage "
                   "provenance and audit records, the scans and the governance counts are checked on these candidates. "
                   "Only when all pass is a Holdout block written, or an existing sealed block confirmed byte for byte "
                   "and never replaced; the Development files, the evidence and this report follow."),
    "scan_limit": ("The no-fit and access scans are defense in depth: they detect named calls, imports and literals, "
                   "not behaviour built at runtime by other means."),
}

NO_FIT_CALLS = {"fit", "fit_transform", "transform", "fillna", "interpolate", "replace", "clip", "quantile", "median",
                "std", "get_dummies", "drop_duplicates"}
AGGREGATION_CALLS = {"groupby", "group_by", "agg", "aggregate", "pivot", "pivot_table", "crosstab"}
ROUTING_FUNCTIONS = ("route_rows", "_settle_sealed")
# Feature code that the no-fit scan and the label-independence check read.
FEATURE_SOURCES = ("src/features/pos_card.py", "src/features/aggregation.py")
ROUTING_CALLEES = ("_verified_membership", "canonical_problems", "canonical_sha256", "_parquet_bytes", "_place",
                   "_settle_sealed")

ALLOWED_STATUS = (
    "src/features/pos_card.py", "src/pipeline/splits.py", "src/pipeline/regression.py",
    "scripts/aggregate_pos_card.py", "tests/test_pos_card.py",
    REPORT_REL.as_posix(), EVIDENCE_REL.as_posix(),
    "plans/260925-roadmap-phase-0-10/execution-contract-step-2-6.md",
    "plans/260925-roadmap-phase-0-10/execution-plan-step-2-6.md",
    "plans/260925-roadmap-phase-0-10/nhat-ky-thuc-thi.md",
    "plans/reports/code-review-261002-2236-step-2-4-review-2-report.md",
    "plans/reports/code-review-261003-1546-step-2-4-review-3-report.md",
    "docs/khao-sat-chi-so-credit-scoring.md", "docs/tieu-chi-danh-gia-du-an.md",
)
# Outputs of earlier steps that this step must leave untouched.
EARLIER_OUTPUTS = ("data/processed/blocks/application.parquet", "data/processed/fairness_code_gender.parquet",
                   "data/processed/blocks/bureau.parquet", "data/processed/blocks/bureau_balance.parquet",
                   "data/processed/blocks/previous.parquet", "data/processed/blocks/installments.parquet",
                   "docs/10-application-block.md", "docs/11-bureau-aggregation.md", "docs/12-previous-aggregation.md",
                   "docs/12-installments-aggregation.md")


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
    for rel, name in ((APPLICATION_EVIDENCE_REL, "application block"), (BUREAU_EVIDENCE_REL, "bureau aggregation"),
                      (PREVIOUS_EVIDENCE_REL, "previous aggregation"), (INSTALLMENTS_EVIDENCE_REL,
                                                                        "installments aggregation")):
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


def read_problems(ref: dict) -> list:
    # The builds read only the listed columns; CNT_INSTALMENT_FUTURE is never read.
    problems = []
    for block in SOURCES:
        if sorted(pos_card.COLUMNS[block]) != sorted(SOURCE_COLUMNS[block]):
            problems.append(f"{block}: the build's column list differs from the independently listed columns")
        if set(SOURCE_COLUMNS[block]) & set(NOT_READ[block]):
            problems.append(f"{block}: a column that must not be read is listed")
        if sorted(SOURCE_COLUMNS[block] + NOT_READ[block]) != sorted(ref[block]["dtypes"]):
            problems.append(f"{block}: read and unread columns do not partition the staged columns")
    return problems


def read_sources(ref: dict) -> dict:
    tables = {}
    for block, rel in SOURCES.items():
        table = pq.read_table(PROJECT_ROOT / rel, columns=list(SOURCE_COLUMNS[block]))
        if any(str(table.schema.field(c).type) != ref[block]["dtypes"][c] for c in table.column_names):
            stop("source dtypes", [f"{rel} column types differ from the staging evidence"])
        tables[block] = table
    return tables


def loan_customer_unique(rows: pa.Table) -> bool:
    # Every loan or account maps to exactly one customer and no key is missing.
    owners = rows.group_by(LOAN).aggregate([(ID, "count_distinct")]).column(f"{ID}_count_distinct")
    return rows.column(LOAN).null_count == 0 and (len(owners) == 0 or pc.max(owners).as_py() == 1)


def row_key_unique(rows: pa.Table) -> bool:
    sizes = rows.group_by([LOAN, MONTH]).aggregate([(ID, "count")]).column(f"{ID}_count")
    return rows.column(MONTH).null_count == 0 and (len(sizes) == 0 or pc.max(sizes).as_py() == 1)


def previous_link_consistent(rows: pa.Table, previous: pa.Table) -> bool:
    # M-5 and M-6: a loan present in both tables carries the same customer key in both.
    pairs = rows.group_by([LOAN, ID]).aggregate([])
    joined = pairs.join(previous.rename_columns([LOAN, "previous_customer"]), keys=LOAN, join_type="inner")
    return not pc.any(pc.not_equal(joined.column(ID), joined.column("previous_customer"))).as_py() \
        if joined.num_rows else True


def _token(value) -> str:
    return re.sub(r"[^A-Z0-9]+", "_", str(value).upper()).strip("_")


def expected_columns(vocab: dict) -> dict:
    # Built from the recorded vocabulary and the reviewed matrix, independently of the feature module.
    out = {}
    for block, (prefix, unit) in NAMES.items():
        cols = [ID, f"{prefix}_ROW_COUNT", f"{prefix}_PRESENT", f"{prefix}_{unit}_COUNT",
                f"{prefix}_{unit}_ROW_COUNT_MIN", f"{prefix}_{unit}_ROW_COUNT_MAX", f"{prefix}_{unit}_ROW_COUNT_MEAN"]
        cols += [f"{prefix}_{STATUS}_{_token(v)}_COUNT" for v in vocab[block]] + [f"{prefix}_{STATUS}_UNLISTED_COUNT"]
        for col in VALUE_COLUMNS[block]:
            cols += [f"{prefix}_{col}_{unit}_MEAN_MEAN", f"{prefix}_{col}_{unit}_MIN_MIN",
                     f"{prefix}_{col}_{unit}_MAX_MAX"]
        out[block] = cols
    return out


# Crosstab label for codes outside the vocabulary; pandas turns a NUL-only label into an empty string.
OUTSIDE = "\x01outside"


def reference_loans(rows: pd.DataFrame, block: str) -> pd.DataFrame:
    # An independent loan table: grouped on the loan key alone, with the customer attached through the loan's own
    # rows. Within a loan the rows keep the build's full-row order, so the floating-point sums agree bit for bit.
    rows = rows.sort_values(list(SOURCE_COLUMNS[block]), kind="mergesort")
    named = {"customer": (ID, "first"), "rows": (ID, "size")}
    named.update({f"{col}_{a}": (col, a) for col in VALUE_COLUMNS[block] for a in ("mean", "min", "max")})
    return rows.groupby(LOAN, sort=True).agg(**named)


def reference_block(rows: pd.DataFrame, ids: np.ndarray, vocab: list, block: str) -> pd.DataFrame:
    # An independent pandas implementation used only as an oracle on Development rows.
    prefix, unit = NAMES[block]
    index = pd.Index(np.sort(ids), name=ID)
    loans = reference_loans(rows, block).groupby("customer", sort=True)
    out = {f"{prefix}_ROW_COUNT": rows.groupby(ID).size().reindex(index, fill_value=0).astype(np.int64)}
    out[f"{prefix}_PRESENT"] = (out[f"{prefix}_ROW_COUNT"] > 0).astype(np.int64)
    out[f"{prefix}_{unit}_COUNT"] = loans.size().reindex(index, fill_value=0).astype(np.int64)
    for a in ("min", "max", "mean"):
        out[f"{prefix}_{unit}_ROW_COUNT_{a.upper()}"] = loans["rows"].agg(a).reindex(index).astype(np.float64)
    # Missing codes drop out of the crosstab: they are neither a category nor UNLISTED.
    status = rows[STATUS]
    table = pd.crosstab(rows[ID], status.where(status.isin(vocab) | status.isna(), OUTSIDE))
    for v in vocab:
        out[f"{prefix}_{STATUS}_{_token(v)}_COUNT"] = (table[v] if v in table else pd.Series(dtype=np.int64)) \
            .reindex(index, fill_value=0).astype(np.int64)
    out[f"{prefix}_{STATUS}_UNLISTED_COUNT"] = (table[OUTSIDE] if OUTSIDE in table else pd.Series(dtype=np.int64)) \
        .reindex(index, fill_value=0).astype(np.int64)
    for col in VALUE_COLUMNS[block]:
        for a in ("mean", "min", "max"):
            out[f"{prefix}_{col}_{unit}_{a.upper()}_{a.upper()}"] = loans[f"{col}_{a}"].agg(a).reindex(index) \
                .astype(np.float64)
    return pd.DataFrame(out, index=index).reset_index()


def _same(a: pd.Series, b: pd.Series) -> bool:
    return bool(np.array_equal(a.to_numpy(dtype=np.float64), b.to_numpy(dtype=np.float64), equal_nan=True))


def invariant_checks(rows: pd.DataFrame, block_frame: pd.DataFrame, block: str) -> dict:
    # Properties a correct two-stage build must satisfy, checked against direct row-level statistics.
    prefix, unit = NAMES[block]
    block_frame = block_frame.set_index(ID)
    direct = rows.groupby(ID)
    loans = reference_loans(rows, block).groupby("customer")
    min_ok = all(_same(block_frame[f"{prefix}_{c}_{unit}_MIN_MIN"], direct[c].min().reindex(block_frame.index))
                 for c in VALUE_COLUMNS[block])
    max_ok = all(_same(block_frame[f"{prefix}_{c}_{unit}_MAX_MAX"], direct[c].max().reindex(block_frame.index))
                 for c in VALUE_COLUMNS[block])
    range_ok = True
    for c in VALUE_COLUMNS[block]:
        mean = block_frame[f"{prefix}_{c}_{unit}_MEAN_MEAN"]
        lo = loans[f"{c}_mean"].min().reindex(block_frame.index)
        hi = loans[f"{c}_mean"].max().reindex(block_frame.index)
        # Floating-point summation may land a few ulps outside the exact range.
        slack = 1e-9 * np.maximum(1.0, np.maximum(lo.abs(), hi.abs()))
        inside = (mean >= lo - slack) & (mean <= hi + slack)
        range_ok &= bool(((mean.isna() == lo.isna()) & (mean.isna() | inside)).all())
    return {"min_of_min": min_ok, "max_of_max": max_ok, "mean_of_means_range": range_ok}


BUILDERS = {"pos": pos_card.build_pos, "card": pos_card.build_card}


def development_checks(block: str, rows: pa.Table, dev_block: pa.Table, vocab: dict) -> dict:
    prefix, unit = NAMES[block]
    dev_ids = splits.load_development(PROJECT_ROOT)[ID].to_numpy()
    dev_rows = rows.filter(pc.is_in(rows.column(ID), value_set=pa.array(dev_ids)))
    target = splits.canonical_sha256(dev_block)
    build = BUILDERS[block]
    frame = dev_rows.to_pandas()
    reference = pa.Table.from_pandas(reference_block(frame, dev_ids, vocab[block], block), preserve_index=False)
    shuffled = dev_rows.take(np.random.default_rng(config.SEED).permutation(dev_rows.num_rows))
    out = dev_block.to_pandas()
    return {
        "reference_oracle": not splits.canonical_problems(dev_block, reference.replace_schema_metadata(None)),
        **invariant_checks(frame, out, block),
        "row_conservation": int(out[f"{prefix}_ROW_COUNT"].sum()) == dev_rows.num_rows,
        "loan_conservation": int(out[f"{prefix}_{unit}_COUNT"].sum())
        == pc.count_distinct(dev_rows.column(LOAN)).as_py(),
        "chunk_size_invariance": splits.canonical_sha256(build(dev_rows, dev_ids, vocab[block], SECOND_CHUNK_SIZE))
        == target,
        "row_order_invariance": splits.canonical_sha256(build(shuffled, dev_ids, vocab[block])) == target,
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
        "chunk_sizes": [pos_card.CHUNK_SIZE, SECOND_CHUNK_SIZE],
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


def structural_problems(block: str, by_column: dict, entries: list, structural: list) -> list:
    # Every assessed column is either a feature source or a recorded structural key; the loan key has no assessment.
    table = pos_card.TABLES[block]
    built = {c for e in entries[1:] for c in e["source_columns"]}
    keys = {s["key"] for s in structural}
    problems = [f"{k}: assessed column without a record" for k in sorted(set(by_column) - built - keys)]
    expected = [(f"{table}:{LOAN}", "grouping"), (f"{table}:{MONTH}", "month row identification")]
    if [(s["key"], s["role"]) for s in structural] != expected or structural[0]["assessments"]:
        problems.append("structural provenance differs from the grouping and month keys")
    return problems


def leakage_section(vocab: dict) -> tuple:
    e6 = ev.read_json(PROJECT_ROOT / LEAKAGE_EVIDENCE_REL)
    by_column = {block: la.table_assessments(e6, (pos_card.TABLES[block],)) for block in SOURCES}
    entries = {block: pos_card.contract_entries(block, vocab[block], by_column[block]) for block in SOURCES}
    structural = {block: la.structural_provenance(by_column[block], pos_card.STRUCTURAL_KEYS[block])
                  for block in SOURCES}
    all_entries = entries["pos"] + entries["card"]
    records = la.derived_records(all_entries, EVIDENCE_REL.as_posix())
    contract = {
        "derived_transforms": dict(fc.DERIVED_TRANSFORMS),
        "derived_missing_semantics": list(fc.DERIVED_MISSING_SEMANTICS),
        "entries": entries,
        "problems": {block: fc.validate(entries[block]) for block in SOURCES},
    }
    provenance = {"structural": structural,
                  "structural_problems": {block: structural_problems(block, by_column[block], entries[block],
                                                                     structural[block]) for block in SOURCES},
                  "coverage": {block: {**la.inheritance_coverage(by_column[block], entries[block], structural[block]),
                                       "provenance": ev.DERIVED} for block in SOURCES}}
    audit = {"records": records, "problems": la.validate_derived(records, all_entries)}
    return contract, provenance, audit


def leakage_ok(contract: dict, provenance: dict, audit: dict) -> bool:
    # Each assessment appears exactly once: at feature level or at block level, never both.
    covered = all(
        c["expected"] == EXPECTED_ASSESSMENTS[block] == c["feature_level"] + c["block_level"]
        and not c["missing"] and not c["altered"]
        for block, c in provenance["coverage"].items())
    return (not any(contract["problems"].values()) and not audit["problems"]
            and len(audit["records"]) == EXPECTED_AUDIT_RECORDS and covered
            and not any(provenance["structural_problems"].values()))


class SealRefused(RuntimeError):
    pass


def block_inputs(vocab: dict) -> tuple:
    handoff = ev.read_json(PROJECT_ROOT / HANDOFF_EVIDENCE_REL)["records"]
    builds = {block: (lambda rows, ids, b=BUILDERS[block], v=vocab[block]: b(rows, ids, v)) for block in SOURCES}
    covered = {block: handoff[COVERAGE_RECORDS[block]]["value"] for block in SOURCES}
    return builds, expected_columns(vocab), covered


def route(membership_root: Path, out_root: Path, tables: dict, builds: dict, expected: dict, covered: dict,
          recorded: dict, compare_only: bool) -> dict:
    return {block: splits.route_rows(membership_root, out_root, rows, ID, builds[block], block, expected[block],
                                     covered.get(block), recorded.get(block), compare_only)
            for block, rows in tables.items()}


def seal_after_checks(membership_root: Path, out_root: Path, tables: dict, builds: dict, expected: dict,
                      covered: dict, recorded: dict, checks) -> dict:
    # Every block is built and checked compare-only first. No Holdout block is written unless all checks pass, and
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


def key_checks(tables: dict) -> dict:
    previous = pq.read_table(PROJECT_ROOT / PREVIOUS_SOURCE, columns=[LOAN, ID])
    return {block: {"loan_customer_unique": loan_customer_unique(rows), "row_key_unique": row_key_unique(rows),
                    "previous_link_consistent": previous_link_consistent(rows, previous)}
            for block, rows in tables.items()}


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

    vocab = pos_card.vocabularies(ev.read_json(PROJECT_ROOT / VOCABULARY_EVIDENCE_REL))
    tables = read_sources(ref)
    keys = key_checks(tables)
    failed = [f"{block}: {name}" for block, found in keys.items() for name, ok in found.items() if not ok]
    if failed:
        stop("row keys", failed)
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
            "key_checks": {k: pass_fail(v) for k, v in keys[block].items()},
            "orphans": {**record["orphans"], "provenance": ev.NEW},
            "coverage_reference": {"record": COVERAGE_RECORDS[block], "provenance": ev.REUSED,
                                   "source": HANDOFF_EVIDENCE_REL.as_posix()},
        }

    after = verify_raw_data()
    raw_unchanged = raw_before == {n: sha256_of(DATA_RAW / n) for n in RAW_FILE_SPECS}
    protected = snapshot == protected_snapshot() and not preread_problems(ref)
    dec, dec_new, open_items = governance_counts()
    ok = (all(v == "PASS" for b in blocks.values()
              for v in (*b["checks"].values(), *b["development_checks"].values(), *b["key_checks"].values()))
          and leakage_ok(contract, provenance, audit) and not scope and not access["violations"]
          and independent and not after and raw_unchanged and protected
          and (dec, dec_new, open_items) == EXPECTED_GOVERNANCE)
    seal = ev.read_json(PROJECT_ROOT / splits.SEAL_EVIDENCE_REL)
    evidence = {
        "step": STEP,
        "title": "POS_CASH_balance and credit_card_balance aggregation",
        "provenance": provenance_block(),
        "raw_integrity": {"before": before, "after": after, "sha256_unchanged": raw_unchanged},
        "sources": {block: {"path": SOURCES[block].as_posix(), "sha256": sha256_of(PROJECT_ROOT / SOURCES[block]),
                            "rows": {"value": ref[block]["rows"], "provenance": ev.REUSED,
                                     "source": f"{STAGING_EVIDENCE_REL.as_posix()} · tables.{STAGED[block]}"}}
                    for block in SOURCES},
        "columns_read": {block: {"read": list(SOURCE_COLUMNS[block]), "not_read": list(NOT_READ[block])}
                         for block in SOURCES} | {"verified": pass_fail(not read_problems(ref))},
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
    w("# POS_CASH_balance and credit_card_balance aggregation")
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
    for block in SOURCES:
        s = e["sources"][block]
        w(f"| `{s['path']}` | `{s['sha256']}` | {fmt(s['rows']['value'])} |")
    ri = e["raw_integrity"]
    w("")
    w(f"Raw integrity problems before / after: {len(ri['before'])} / {len(ri['after'])}. Raw SHA-256 unchanged: "
      f"{'yes' if ri['sha256_unchanged'] else 'no'}. Sealed membership and protected outputs verified: "
      f"{e['membership']['verified']}.")
    w("")
    w("## 2. Grain, keys and columns read")
    w("")
    w(e["notes"]["routing"])
    w("")
    w("| Check | POS | CARD |")
    w("|---|---|---|")
    pos, card = e["blocks"]["pos"], e["blocks"]["card"]
    for k in sorted(pos["key_checks"]):
        w(f"| `{k}` | {pos['key_checks'][k]} | {card['key_checks'][k]} |")
    w("")
    cr = e["columns_read"]
    for block in SOURCES:
        unread = ", ".join(f"`{c}`" for c in cr[block]["not_read"]) or "none"
        w(f"- {block}: reads " + ", ".join(f"`{c}`" for c in cr[block]["read"]) + f"; not read: {unread}.")
    w("")
    w(f"Column lists verified against the staged tables: {cr['verified']}.")
    w("")
    w(e["notes"]["temporal"])
    w("")
    w("## 3. Routing, partition invariance and two-stage checks")
    w("")
    w("| Check | POS | CARD |")
    w("|---|---|---|")
    for k in sorted(pos["checks"]):
        w(f"| `{k}` | {pos['checks'][k]} | {card['checks'].get(k, '—')} |")
    for k in sorted(pos["development_checks"]):
        w(f"| `{k}` (Development rows) | {pos['development_checks'][k]} | {card['development_checks'][k]} |")
    w(f"| `label_independence` | {e['label_independence']} | {e['label_independence']} |")
    w("")
    w(e["notes"]["two_stage_checks"])
    w("")
    for block in SOURCES:
        c = e["blocks"][block]["coverage_reference"]
        w(f"- {block}: coverage checked against `{c['record']}` ({c['provenance']}, `{c['source']}`); only PASS or "
          "FAIL is recorded.")
    w("")
    w(e["notes"]["holdout_boundary"])
    w("")
    w(e["notes"]["seal_order"])
    w("")
    w("## 4. Orphans")
    w("")
    w("| Block | Rows with no customer key | Rows outside the membership | Keys outside the membership |")
    w("|---|---:|---:|---:|")
    for block in SOURCES:
        o = e["blocks"][block]["orphans"]
        w(f"| {block} | {fmt(o['rows_null_key'])} | {fmt(o['rows_outside_membership'])} | "
          f"{fmt(o['keys_outside_membership'])} |")
    w("")
    w("Orphan rows are excluded from the aggregates and counted; their origin is not inferred.")
    w("")
    w("## 5. Blocks and artifacts")
    w("")
    w("| Block | Columns | Development file SHA-256 | Holdout file SHA-256 |")
    w("|---|---:|---|---|")
    for block in SOURCES:
        x = e["blocks"][block]
        w(f"| {block} | {len(x['columns'])} | `{x['development']['sha256']}` | `{x['holdout']['file_sha256']}` |")
    w("")
    w(f"Development rows per block: {fmt(pos['development']['rows'])} (the Development membership).")
    w("")
    w("## 6. Feature contract")
    w("")
    for block in SOURCES:
        entries = e["contract"]["entries"][block]
        transforms = {}
        for x in entries[1:]:
            transforms[x["transform_ref"]] = transforms.get(x["transform_ref"], 0) + 1
        w(f"- {block}: {len(entries) - 1} candidate features, grain path `{entries[1]['grain_path']}`, ablation "
          f"groups `{entries[1]['ablation_groups']}`, problems {len(e['contract']['problems'][block])}; transforms "
          + ", ".join(f"`{k}` {v}" for k, v in sorted(transforms.items())) + ".")
    w("")
    w("| Block | Feature | Transform | Source columns | Derived from |")
    w("|---|---|---|---|---|")
    for block in SOURCES:
        for x in e["contract"]["entries"][block][1:]:
            w(f"| {block} | `{x['name']}` | `{x['transform_ref']}` | "
              f"{', '.join(f'`{c}`' for c in x['source_columns']) or '—'} | "
              f"{', '.join(f'`{c}`' for c in x['derived_from'])} |")
    w("")
    for k in ("candidate", "two_stage", "rows", "status", "dpd", "values", "no_source_rows"):
        w(e["notes"][k])
        w("")
    w("## 7. Leakage provenance and audit")
    w("")
    w(e["notes"]["provenance"])
    w("")
    w("| Block | Block-level key | Role | Assessments |")
    w("|---|---|---|---|")
    for block in SOURCES:
        for s in e["leakage_provenance"]["structural"][block]:
            items = "; ".join(f"{a['assessment_id']} {a['status']}" for a in s["assessments"]) or "—"
            w(f"| {block} | `{s['key']}` | {s['role']} | {items} |")
    w("")
    for block in SOURCES:
        cov = e["leakage_provenance"]["coverage"][block]
        w(f"- {block}: {cov['expected']} assessments expected, {cov['feature_level']} at feature level, "
          f"{cov['block_level']} at block level, missing {len(cov['missing'])}, altered {len(cov['altered'])}; "
          f"structural provenance problems {len(e['leakage_provenance']['structural_problems'][block])}.")
    w(f"- Audit records: {len(e['leakage_audit']['records'])}.")
    w("")
    w("## 8. Limitations")
    w("")
    for k in ("same_person", "scan_limit"):
        w(f"- {e['notes'][k]}")
    w(f"- Scope-scan findings: {len(e['scope_scan'])}. Access-scan violations: {len(e['access_scan']['violations'])}.")
    w("")
    w("## 9. Reproduction")
    w("")
    w("From the project root, with the pinned environment:")
    w("")
    w("```")
    w(".venv/bin/python scripts/aggregate_pos_card.py build")
    w(".venv/bin/python scripts/aggregate_pos_card.py validate")
    w(".venv/bin/python scripts/aggregate_pos_card.py determinism")
    w(".venv/bin/python scripts/aggregate_pos_card.py regression")
    w("```")
    w("")
    w("## 10. Provenance")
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
                "blocks/card.parquet", "blocks/installments.parquet", "blocks/pos.parquet", "blocks/previous.parquet",
                "fairness_code_gender.parquet"}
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
    for key in ("nan_counts", "class_counts", "frequencies", "covered", "dev_rows", "holdout_rows", "dev_loans",
                "holdout_loans"):
        if f'"{key}"' in text:
            problems.append(f"evidence holds {key}")
    return problems


def _contract_order(entries: list) -> list:
    # Canonical JSON sorts keys; the contract field order is restored before validation.
    return [{k: e[k] for k in fc.FIELDS} if set(e) == set(fc.FIELDS) else e for e in entries]


def earlier_contract_problems() -> list:
    problems = fc.validate(_contract_order(ev.read_json(PROJECT_ROOT / APPLICATION_EVIDENCE_REL)["contract"]["entries"]))
    for rel in (BUREAU_EVIDENCE_REL, PREVIOUS_EVIDENCE_REL, INSTALLMENTS_EVIDENCE_REL):
        for block, entries in ev.read_json(PROJECT_ROOT / rel)["contract"]["entries"].items():
            problems += [f"{block}: {p}" for p in fc.validate(_contract_order(entries))]
    return problems


def forbidden_features(entries: dict) -> list:
    # No month, future-instalment, sum, ratio or recency feature may appear in either block.
    names = [x["name"] for block in SOURCES for x in entries[block]]
    pattern = re.compile(r"MONTHS_BALANCE|INSTALMENT_FUTURE|_SUM\b|_SUM_|RATIO|RATE|RECENT|LATEST|LAST|TREND|WINDOW")
    return [n for n in names if pattern.search(n)]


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
    gate("G3", "pinned evidence 02-12 and the PHASE 1 baseline manifest intact", not pin_problems(),
         str(pin_problems()))
    ref = staging_reference()
    pre = preread_problems(ref)
    gate("G4", "source SHA-256 equals the staging evidence; staging, seal, application, bureau, previous and "
               "installments evidence PASS",
         not pre and all(e["sources"][b]["sha256"] == ref[b]["sha256"] for b in SOURCES), str(pre))
    gate("G5", "sealed membership, seal hashes and unlock log verified; unlock_count = 0", not pre)

    vocab = pos_card.vocabularies(ev.read_json(PROJECT_ROOT / VOCABULARY_EVIDENCE_REL))
    expected = expected_columns(vocab)
    files = {block: pq.read_table(root / DEV_RELS[block]) for block in SOURCES}
    gate("G6", f"schemas: POS {EXPECTED_COLUMN_COUNT['pos']} and CARD {EXPECTED_COLUMN_COUNT['card']} columns, equal "
               "to the independently built column lists",
         all(files[b].column_names == expected[b] == e["blocks"][b]["columns"]
             and len(expected[b]) == EXPECTED_COLUMN_COUNT[b] for b in SOURCES))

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
    dev_checks = {block: development_checks(block, tables[block], routed[block][0], vocab) for block in SOURCES}
    layers = ("conservation", "disjointness", "membership_equal", "canonical_equivalence")
    gate("G7", "partition invariance: conservation, disjointness and membership, canonical value equivalence; "
               "row and loan conservation on Development rows",
         all(checks[b][k] for b in SOURCES for k in layers)
         and all(dev_checks[b]["row_conservation"] and dev_checks[b]["loan_conservation"] for b in SOURCES))
    two_stage = ("reference_oracle", "min_of_min", "max_of_max", "mean_of_means_range")
    gate("G8", "independent two-stage reference oracle; min-of-min, max-of-max and mean-of-means range invariants",
         all(dev_checks[b][k] for b in SOURCES for k in two_stage))
    gate("G9", "coverage against PC_K8 and CC_K8 (internal; PASS/FAIL only)",
         all(checks[b]["coverage"] for b in SOURCES))
    keys = key_checks(tables)
    gate("G10", "every SK_ID_PREV maps to one SK_ID_CURR; (SK_ID_PREV, MONTHS_BALANCE) unique; M-5 = M-6 = 0",
         all(all(found.values()) for found in keys.values())
         and all(set(e["blocks"][b]["key_checks"].values()) == {"PASS"} for b in SOURCES))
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
    gate("G15", "feature contract valid; the STEP 2.3, 2.4 and 2.5 contracts still valid",
         not any(contract["problems"].values()) and contract == e["contract"] and not earlier, str(earlier[:5]))
    gate("G16", "leakage provenance: structural records, coverage 4/4, 0 audit records",
         leakage_ok(contract, provenance, audit) and provenance == e["leakage_provenance"]
         and audit == e["leakage_audit"], str(provenance["coverage"]))
    scope = scope_scan()
    gate("G17", "no-fit scan of the feature code and the shared aggregation module, drop_duplicates included",
         not scope and scope == e["scope_scan"], str(scope[:5]))
    access = splits.access_scan(PROJECT_ROOT)
    gate("G18", "access scan clean", not access["violations"] and access == e["access_scan"],
         str(access["violations"][:5]))
    gate("G19", "sealed blocks equal the recorded bytes and are never replaced; Development files equal the rebuild",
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
    forbidden = forbidden_features(entries)
    gate("G24", "columns read equal the listed columns; CNT_INSTALMENT_FUTURE never read; no month, sum, ratio or "
                "recency feature",
         not unread and not forbidden and all(tables[b].column_names == list(SOURCE_COLUMNS[b]) for b in SOURCES)
         and e["columns_read"]["verified"] == "PASS", str(unread + forbidden))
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
                   "blocks/card.parquet", "blocks/installments.parquet", "blocks/pos.parquet",
                   "blocks/previous.parquet", "fairness_code_gender.parquet"]
BASELINE = rg.Baseline(
    expected=EXPECTED_GOVERNANCE,
    validators={"STEP 2.5 INST": "scripts/aggregate_installments.py", "STEP 2.5 PREV": "scripts/aggregate_previous.py",
                "STEP 2.4": "scripts/aggregate_bureau.py", "STEP 2.3": "scripts/clean_application.py",
                "STEP 2.2": "scripts/split_holdout.py", "STEP 2.1": "scripts/prepare_inputs.py",
                "STEP 1.8": "scripts/phase1_handoff.py"},
    drift_steps=("STEP 2.2", "STEP 2.3"),
    later_listings={
        "STEP 2.5 INST": {"data/processed": LATER_PROCESSED},
        "STEP 2.5 PREV": {"data/processed": LATER_PROCESSED},
        "STEP 2.4": {"data/processed": LATER_PROCESSED},
        "STEP 2.3": {"data/processed": LATER_PROCESSED},
        "STEP 2.2": {"data/processed": ["blocks", "fairness_code_gender.parquet"]},
        "STEP 2.1": {"data/processed": ["blocks", "fairness_code_gender.parquet"], "artifacts": ["splits.json"]},
    },
    allowed_changes=ALLOWED_STATUS,
    write_scope=write_scope_problems,
)
# Historical determinism gates that must pass outright, with no drift accepted.
DETERMINISM_GATES = {"STEP 2.5 INST": ("scripts/aggregate_installments.py", "G20"),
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
    ap = argparse.ArgumentParser(description="POS_CASH_balance and credit_card_balance aggregation")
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
