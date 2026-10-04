from __future__ import annotations

import re

import numpy as np
import pandas as pd
import pyarrow as pa

from src import config
from src.contracts import feature_contract as fc
from src.contracts import leakage_audit as la
from src.features import aggregation

ID = config.ID_COLUMN
LOAN = "SK_ID_PREV"
MONTH = "MONTHS_BALANCE"
STATUS = "NAME_CONTRACT_STATUS"
CHUNK_SIZE = 50_000
UNLISTED = "UNLISTED"
BLOCKS = ("pos", "card")

TABLES = {"pos": "POS_CASH_balance.csv", "card": "credit_card_balance.csv"}
PREFIX = {"pos": "POS", "card": "CC"}
# A POS row describes a loan and a card row an account; the name only changes the feature names.
UNIT = {"pos": "LOAN", "card": "ACCOUNT"}
VALUES = {
    "pos": ("CNT_INSTALMENT", "SK_DPD", "SK_DPD_DEF"),
    "card": ("AMT_BALANCE", "AMT_CREDIT_LIMIT_ACTUAL", "AMT_DRAWINGS_ATM_CURRENT", "AMT_DRAWINGS_CURRENT",
             "AMT_DRAWINGS_OTHER_CURRENT", "AMT_DRAWINGS_POS_CURRENT", "AMT_INST_MIN_REGULARITY",
             "AMT_PAYMENT_CURRENT", "AMT_PAYMENT_TOTAL_CURRENT", "AMT_RECEIVABLE_PRINCIPAL", "AMT_RECIVABLE",
             "AMT_TOTAL_RECEIVABLE", "CNT_DRAWINGS_ATM_CURRENT", "CNT_DRAWINGS_CURRENT", "CNT_DRAWINGS_OTHER_CURRENT",
             "CNT_DRAWINGS_POS_CURRENT", "CNT_INSTALMENT_MATURE_CUM", "SK_DPD", "SK_DPD_DEF"),
}
# Loan-level statistic and the customer-level statistic applied to it, in feature order.
STAGES = (("mean", "mean"), ("min", "min"), ("max", "max"))
# The only columns the builds read. MONTHS_BALANCE is part of the row key and is never aggregated.
COLUMNS = {block: (ID, LOAN, MONTH, STATUS, *VALUES[block]) for block in BLOCKS}

ABLATION = ["C", "D"]
GRAIN = [LOAN, MONTH, ID]
STRUCTURAL_KEYS = {block: [(f"{TABLES[block]}:{LOAN}", "grouping"),
                           (f"{TABLES[block]}:{MONTH}", "month row identification")] for block in BLOCKS}


def vocabularies(evidence04: dict) -> dict:
    found = evidence04["bang"]
    return {block: [x["hang_muc"] for x in found[TABLES[block].removesuffix(".csv")]["E"][STATUS]["tan_so_day_du"]]
            for block in BLOCKS}


def token(value) -> str:
    return re.sub(r"[^A-Z0-9]+", "_", str(value).upper()).strip("_")


def _spec(name, transform, source_columns, derived_from, how) -> dict:
    return {"name": name, "transform": transform, "source_columns": source_columns, "derived_from": derived_from,
            "how": how}


def feature_specs(block: str, vocab: list) -> list:
    table, prefix, unit = TABLES[block], PREFIX[block], UNIT[block]
    rows = [f"{table} rows"]
    per_loan = [f"{table}:row_count_per_{LOAN}"]
    status = [f"{table}:{STATUS}"]
    specs = [_spec(f"{prefix}_ROW_COUNT", "aggregate.count", [], rows, ("rows",)),
             _spec(f"{prefix}_PRESENT", "aggregate.presence", [], rows, ("presence",)),
             _spec(f"{prefix}_{unit}_COUNT", "aggregate.two_stage", [], per_loan, ("loans",))]
    specs += [_spec(f"{prefix}_{unit}_ROW_COUNT_{agg.upper()}", "aggregate.two_stage", [], per_loan, ("loan_rows", agg))
              for agg in ("min", "max", "mean")]
    specs += [_spec(f"{prefix}_{STATUS}_{token(v)}_COUNT", "aggregate.count_by_category", status, status,
                    ("code_count", v)) for v in vocab]
    specs.append(_spec(f"{prefix}_{STATUS}_{UNLISTED}_COUNT", "aggregate.count_by_category", status, status,
                       ("code_count", None)))
    for col in VALUES[block]:
        source = [f"{table}:{col}"]
        specs += [_spec(f"{prefix}_{col}_{unit}_{loan.upper()}_{customer.upper()}", "aggregate.two_stage", source,
                        [f"{table}:{col} {loan} per {LOAN}"], ("two_stage", col, loan, customer))
                  for loan, customer in STAGES]
    names = [s["name"] for s in specs]
    if len(names) != len(set(names)):
        raise ValueError("feature names collide after sanitising category values")
    return specs


def row_key_problems(frame: pd.DataFrame) -> list:
    # The frame is sorted by customer, loan and month, so repeated keys and split loans show up between neighbours.
    if frame[LOAN].isna().any() or frame[MONTH].isna().any():
        return [f"{LOAN} or {MONTH} has missing values"]
    customers, loans, months = frame[ID].to_numpy(), frame[LOAN].to_numpy(), frame[MONTH].to_numpy()
    same_loan = (customers[1:] == customers[:-1]) & (loans[1:] == loans[:-1])
    if (same_loan & (months[1:] == months[:-1])).any():
        return [f"({LOAN}, {MONTH}) is repeated"]
    starts = np.ones(len(frame), dtype=bool)
    starts[1:] = ~same_loan
    pair_loans = loans[starts]
    return [] if np.unique(pair_loans).size == pair_loans.size else [f"a {LOAN} belongs to more than one customer"]


def _loan_table(sub: pd.DataFrame, block: str) -> pd.DataFrame:
    # Stage one: one row per loan, complete before any customer-level statistic. A loan without a recorded value
    # in a column gets a missing statistic for that column.
    grouped = sub.groupby([ID, LOAN], sort=True)
    loans = {"rows": grouped.size()}
    for col in VALUES[block]:
        for loan, _ in STAGES:
            loans[f"{col}:{loan}"] = getattr(grouped[col], loan)()
    return pd.DataFrame(loans)


def _chunk_frame(sub: pd.DataFrame, chunk: np.ndarray, block: str, specs: list, vocab: list) -> pd.DataFrame:
    index = pd.Index(chunk, name=ID)
    rows = sub.groupby(ID, sort=True).size().reindex(index, fill_value=0).astype(np.int64)
    # Stage two works on loan rows only; missing loan statistics are skipped, so a customer is missing only when
    # none of its loans has a value.
    by_customer = _loan_table(sub, block).groupby(level=0, sort=True)
    out = {}
    for spec in specs:
        how = spec["how"]
        if how[0] == "rows":
            out[spec["name"]] = rows
        elif how[0] == "presence":
            out[spec["name"]] = (rows > 0).astype(np.int64)
        elif how[0] == "loans":
            out[spec["name"]] = by_customer.size().reindex(index, fill_value=0).astype(np.int64)
        elif how[0] == "loan_rows":
            out[spec["name"]] = aggregation.summary(by_customer["rows"], how[1], index)
        elif how[0] == "code_count":
            mask = aggregation.code_mask(sub[STATUS], how[1], vocab)
            out[spec["name"]] = aggregation.row_counts(mask, sub[ID], index)
        else:
            col, loan, customer = how[1], how[2], how[3]
            out[spec["name"]] = aggregation.summary(by_customer[f"{col}:{loan}"], customer, index)
    return pd.DataFrame(out, index=index).reset_index()


def build_block(rows: pa.Table, ids, block: str, vocab: list, chunk_size: int = CHUNK_SIZE) -> pa.Table:
    specs = feature_specs(block, vocab)
    frame = rows.select(list(COLUMNS[block])).to_pandas()
    # A stable sort on every read column makes the row order, and so every floating-point statistic, independent of
    # the input order.
    frame = frame.sort_values(list(COLUMNS[block]), kind="mergesort").reset_index(drop=True)
    problems = row_key_problems(frame)
    if problems:
        raise ValueError(problems[0])
    ids = np.sort(np.asarray(ids, dtype=np.int64))
    parts = [_chunk_frame(aggregation.customer_slice(frame, chunk), chunk, block, specs, vocab)
             for chunk in aggregation.chunks(ids, chunk_size)]
    table = pa.Table.from_pandas(pd.concat(parts, ignore_index=True), preserve_index=False)
    return table.replace_schema_metadata(None)


def build_pos(rows: pa.Table, ids, vocab: list, chunk_size: int = CHUNK_SIZE) -> pa.Table:
    return build_block(rows, ids, "pos", vocab, chunk_size)


def build_card(rows: pa.Table, ids, vocab: list, chunk_size: int = CHUNK_SIZE) -> pa.Table:
    return build_block(rows, ids, "card", vocab, chunk_size)


def contract_entries(block: str, vocab: list, by_column: dict) -> list:
    table = TABLES[block]
    key_source = [f"{table}:{ID}"]
    entries = [{
        "name": ID, "order": 0, "dtype": "int64", "categories": None, "kind": "key",
        "source_tables": [table], "source_columns": key_source, "transform_ref": "identity",
        "grain_path": [ID], "ablation_groups": list(ABLATION),
        "leakage": la.inherited_leakage(by_column, key_source), "missing_semantics": fc.NOT_APPLICABLE,
        "is_raw_input": True, "derived_from": [],
    }]
    for order, spec in enumerate(feature_specs(block, vocab), start=1):
        counted = spec["how"][0] in ("rows", "presence", "loans", "code_count")
        entries.append({
            "name": spec["name"], "order": order, "dtype": "int64" if counted else "double", "categories": None,
            "kind": "predictor", "source_tables": [table], "source_columns": list(spec["source_columns"]),
            "transform_ref": spec["transform"], "grain_path": list(GRAIN), "ablation_groups": list(ABLATION),
            "leakage": la.inherited_leakage(by_column, spec["source_columns"]),
            "missing_semantics": fc.NOT_APPLICABLE if counted else fc.NO_SOURCE_ROWS,
            "is_raw_input": False, "derived_from": list(spec["derived_from"]),
        })
    return entries
