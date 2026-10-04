from __future__ import annotations

import numpy as np
import pandas as pd
import pyarrow as pa

from src import config
from src.contracts import feature_contract as fc
from src.contracts import leakage_audit as la
from src.features import aggregation

ID = config.ID_COLUMN
LOAN = "SK_ID_PREV"
INSTALLMENTS = "installments_payments.csv"
CHUNK_SIZE = 50_000

VALUES = ("AMT_INSTALMENT", "AMT_PAYMENT", "DAYS_INSTALMENT", "DAYS_ENTRY_PAYMENT")
SEQUENCES = ("NUM_INSTALMENT_NUMBER", "NUM_INSTALMENT_VERSION")
# Loan-level statistic and the customer-level statistic applied to it, in feature order.
VALUE_STAGES = (("mean", "mean"), ("min", "min"), ("max", "max"))
# All eight columns, in the order of the full-row sort that fixes floating-point results.
COLUMNS = (ID, LOAN, "NUM_INSTALMENT_VERSION", "NUM_INSTALMENT_NUMBER", "DAYS_INSTALMENT", "DAYS_ENTRY_PAYMENT",
           "AMT_INSTALMENT", "AMT_PAYMENT")

TABLES = [INSTALLMENTS]
ABLATION = ["A", "B", "C", "D"]
GRAIN = [LOAN, ID]
KEY_SOURCE = f"{INSTALLMENTS}:{ID}"
STRUCTURAL_KEYS = [(f"{INSTALLMENTS}:{LOAN}", "grouping")]


def _spec(name, transform, source_columns, derived_from, how) -> dict:
    return {"name": name, "transform": transform, "source_columns": source_columns, "derived_from": derived_from,
            "how": how}


def feature_specs() -> list:
    rows = [f"{INSTALLMENTS} rows"]
    per_loan = [f"{INSTALLMENTS}:row_count_per_{LOAN}"]
    specs = [_spec("INST_ROW_COUNT", "aggregate.count", [], rows, ("rows",)),
             _spec("INST_PRESENT", "aggregate.presence", [], rows, ("presence",)),
             _spec("INST_LOAN_COUNT", "aggregate.two_stage", [], per_loan, ("loans",))]
    specs += [_spec(f"INST_LOAN_ROW_COUNT_{agg.upper()}", "aggregate.two_stage", [], per_loan, ("loan_rows", agg))
              for agg in ("min", "max", "mean")]
    stages = [(col, VALUE_STAGES) for col in VALUES] + [(col, (("max", "max"),)) for col in SEQUENCES]
    for col, pairs in stages:
        source = [f"{INSTALLMENTS}:{col}"]
        specs += [_spec(f"INST_{col}_LOAN_{loan.upper()}_{customer.upper()}", "aggregate.two_stage", source,
                        [f"{INSTALLMENTS}:{col} {loan} per {LOAN}"], ("two_stage", col, loan, customer))
                  for loan, customer in pairs]
    return specs


def loan_owner_problems(frame: pd.DataFrame) -> list:
    # A row without a loan key belongs to no loan and would silently drop out of every two-stage statistic.
    if frame[LOAN].isna().any():
        return [f"{LOAN} has missing values"]
    # The frame is sorted by customer and loan, so each (customer, loan) pair is one contiguous run of rows.
    customers, loans = frame[ID].to_numpy(), frame[LOAN].to_numpy()
    starts = np.ones(len(frame), dtype=bool)
    starts[1:] = (customers[1:] != customers[:-1]) | (loans[1:] != loans[:-1])
    pair_loans = loans[starts]
    return [] if np.unique(pair_loans).size == pair_loans.size else [f"a {LOAN} belongs to more than one customer"]


def _loan_table(sub: pd.DataFrame) -> pd.DataFrame:
    # Stage one: one row per loan, complete before any customer-level statistic. A loan without a recorded value
    # in a column gets a missing statistic for that column.
    grouped = sub.groupby([ID, LOAN], sort=True)
    loans = {"rows": grouped.size()}
    for col in VALUES:
        for loan, _ in VALUE_STAGES:
            loans[f"{col}:{loan}"] = getattr(grouped[col], loan)()
    for col in SEQUENCES:
        loans[f"{col}:max"] = grouped[col].max()
    return pd.DataFrame(loans)


def _chunk_frame(sub: pd.DataFrame, chunk: np.ndarray, specs: list) -> pd.DataFrame:
    index = pd.Index(chunk, name=ID)
    rows = sub.groupby(ID, sort=True).size().reindex(index, fill_value=0).astype(np.int64)
    # Stage two works on loan rows only; missing loan statistics are skipped, so a customer is missing only when
    # none of its loans has a value.
    by_customer = _loan_table(sub).groupby(level=0, sort=True)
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
        else:
            col, loan, customer = how[1], how[2], how[3]
            out[spec["name"]] = aggregation.summary(by_customer[f"{col}:{loan}"], customer, index)
    return pd.DataFrame(out, index=index).reset_index()


def build_installments(rows: pa.Table, ids, chunk_size: int = CHUNK_SIZE) -> pa.Table:
    specs = feature_specs()
    frame = rows.select(list(COLUMNS)).to_pandas()
    # Rows equal on every column are interchangeable, so the full-row order makes every floating-point statistic
    # independent of the input order, repeated triples included.
    frame = frame.sort_values(list(COLUMNS), kind="mergesort").reset_index(drop=True)
    problems = loan_owner_problems(frame)
    if problems:
        raise ValueError(problems[0])
    ids = np.sort(np.asarray(ids, dtype=np.int64))
    parts = [_chunk_frame(aggregation.customer_slice(frame, chunk), chunk, specs)
             for chunk in aggregation.chunks(ids, chunk_size)]
    table = pa.Table.from_pandas(pd.concat(parts, ignore_index=True), preserve_index=False)
    return table.replace_schema_metadata(None)


def contract_entries(by_column: dict) -> list:
    key_source = [KEY_SOURCE]
    entries = [{
        "name": ID, "order": 0, "dtype": "int64", "categories": None, "kind": "key",
        "source_tables": list(TABLES), "source_columns": key_source, "transform_ref": "identity",
        "grain_path": [ID], "ablation_groups": list(ABLATION),
        "leakage": la.inherited_leakage(by_column, key_source), "missing_semantics": fc.NOT_APPLICABLE,
        "is_raw_input": True, "derived_from": [],
    }]
    for order, spec in enumerate(feature_specs(), start=1):
        counted = spec["how"][0] in ("rows", "presence", "loans")
        entries.append({
            "name": spec["name"], "order": order, "dtype": "int64" if counted else "double", "categories": None,
            "kind": "predictor", "source_tables": list(TABLES), "source_columns": list(spec["source_columns"]),
            "transform_ref": spec["transform"], "grain_path": list(GRAIN), "ablation_groups": list(ABLATION),
            "leakage": la.inherited_leakage(by_column, spec["source_columns"]),
            "missing_semantics": fc.NOT_APPLICABLE if counted else fc.NO_SOURCE_ROWS,
            "is_raw_input": False, "derived_from": list(spec["derived_from"]),
        })
    return entries
