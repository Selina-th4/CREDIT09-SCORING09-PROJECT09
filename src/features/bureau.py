from __future__ import annotations

import re

import numpy as np
import pandas as pd
import pyarrow as pa
import pyarrow.compute as pc

from src import config
from src.contracts import feature_contract as fc
from src.contracts import leakage_audit as la

ID = config.ID_COLUMN
LOAN = "SK_ID_BUREAU"
MONTH = "MONTHS_BALANCE"
STATUS = "STATUS"
BUREAU = "bureau.csv"
BALANCE = "bureau_balance.csv"
CHUNK_SIZE = 50_000
MONETARY_CURRENCY = "currency 1"
UNLISTED = "UNLISTED"

CATEGORY_COLUMNS = {"bureau": ("CREDIT_ACTIVE", "CREDIT_CURRENCY", "CREDIT_TYPE"), "bureau_balance": (STATUS,)}
MONETARY = ("AMT_CREDIT_SUM", "AMT_CREDIT_SUM_DEBT", "AMT_CREDIT_SUM_LIMIT", "AMT_CREDIT_SUM_OVERDUE",
            "AMT_CREDIT_MAX_OVERDUE", "AMT_ANNUITY")
NUMERIC = ("CREDIT_DAY_OVERDUE", "CNT_CREDIT_PROLONG")
DAYS = ("DAYS_CREDIT", "DAYS_CREDIT_ENDDATE", "DAYS_ENDDATE_FACT", "DAYS_CREDIT_UPDATE")
SUMMARIES = ("sum", "mean", "min", "max")
DAY_SUMMARIES = ("min", "max", "mean")
BUREAU_COLUMNS = (ID, LOAN, *CATEGORY_COLUMNS["bureau"], *MONETARY, *NUMERIC, *DAYS)
BALANCE_COLUMNS = (LOAN, MONTH, STATUS)

TABLES = {"bureau": [BUREAU], "bureau_balance": [BALANCE, BUREAU]}
ABLATION = {"bureau": ["A", "B", "C", "D"], "bureau_balance": ["B", "D"]}
GRAIN = {"bureau": [LOAN, ID], "bureau_balance": [LOAN, MONTH, ID]}
KEY_SOURCE = {"bureau": f"{BUREAU}:{ID}", "bureau_balance": f"{BUREAU}:{ID}"}
STRUCTURAL_KEYS = {
    "bureau": [(f"{BUREAU}:{LOAN}", "entity identification")],
    "bureau_balance": [(f"{BUREAU}:{LOAN}", "join into bureau"), (f"{BALANCE}:{LOAN}", "grouping"),
                       (f"{BALANCE}:{MONTH}", "month row identification")],
}


def vocabularies(evidence02: dict) -> dict:
    tables = {"bureau": CATEGORY_COLUMNS["bureau"], "bureau_balance": CATEGORY_COLUMNS["bureau_balance"]}
    return {col: [x["hang_muc"] for x in evidence02["bang"][table]["E"][col]["tan_so_day_du"]]
            for table, cols in tables.items() for col in cols}


def token(value) -> str:
    return re.sub(r"[^A-Z0-9]+", "_", str(value).upper()).strip("_")


def _spec(name, transform, source_columns, derived_from, how) -> dict:
    return {"name": name, "transform": transform, "source_columns": source_columns, "derived_from": derived_from,
            "how": how}


def _category_specs(prefix: str, table: str, col: str, vocab: dict) -> list:
    source = [f"{table}:{col}"]
    specs = [_spec(f"{prefix}_{col}_{token(v)}_COUNT", "aggregate.count_by_category", source, source,
                   ("code_count", col, v)) for v in vocab[col]]
    specs.append(_spec(f"{prefix}_{col}_{UNLISTED}_COUNT", "aggregate.count_by_category", source, source,
                       ("code_count", col, None)))
    return specs


def feature_specs(block: str, vocab: dict) -> list:
    if block == "bureau":
        if MONETARY_CURRENCY not in vocab["CREDIT_CURRENCY"]:
            raise ValueError(f"{MONETARY_CURRENCY!r} is not in the recorded CREDIT_CURRENCY vocabulary")
        rows = [f"{BUREAU} rows"]
        specs = [_spec("BUR_ROW_COUNT", "aggregate.count", [], rows, ("rows",)),
                 _spec("BUR_PRESENT", "aggregate.presence", [], rows, ("presence",))]
        for col in CATEGORY_COLUMNS["bureau"]:
            specs += _category_specs("BUR", BUREAU, col, vocab)
        for col in MONETARY:
            source = [f"{BUREAU}:{col}", f"{BUREAU}:CREDIT_CURRENCY"]
            specs += [_spec(f"BUR_{col}_CUR1_{agg.upper()}", f"aggregate.{agg}", source, source,
                            ("value", col, agg, True)) for agg in SUMMARIES]
        for col in NUMERIC:
            source = [f"{BUREAU}:{col}"]
            specs += [_spec(f"BUR_{col}_{agg.upper()}", f"aggregate.{agg}", source, source, ("value", col, agg, False))
                      for agg in SUMMARIES]
        for col in DAYS:
            source = [f"{BUREAU}:{col}"]
            specs += [_spec(f"BUR_{col}_{agg.upper()}", f"aggregate.{agg}", source, source, ("value", col, agg, False))
                      for agg in DAY_SUMMARIES]
    else:
        rows = [f"{BALANCE} rows"]
        per_loan = [f"{BALANCE}:month_count_per_{LOAN}"]
        specs = [_spec("BB_ROW_COUNT", "aggregate.count", [], rows, ("rows",)),
                 _spec("BB_PRESENT", "aggregate.presence", [], rows, ("presence",)),
                 _spec("BB_LOAN_COUNT", "aggregate.two_stage", [], per_loan, ("loans",))]
        specs += [_spec(f"BB_LOAN_MONTH_COUNT_{agg.upper()}", "aggregate.two_stage", [], per_loan,
                        ("loan_months", agg)) for agg in ("min", "max", "mean")]
        specs += _category_specs("BB", BALANCE, STATUS, vocab)
        source = [f"{BALANCE}:{MONTH}"]
        specs += [_spec(f"BB_{MONTH}_{agg.upper()}", f"aggregate.{agg}", source, source, ("value", MONTH, agg, False))
                  for agg in ("min", "max")]
    names = [s["name"] for s in specs]
    if len(names) != len(set(names)):
        raise ValueError("feature names collide after sanitising category values")
    return specs


def attach_customer(balance: pa.Table, bureau_keys: pa.Table) -> pa.Table:
    # Key-only join: a loan without a bureau row gets a null customer key.
    loans = bureau_keys.column(LOAN)
    if loans.null_count or pc.count_distinct(loans).as_py() != bureau_keys.num_rows:
        raise ValueError(f"{LOAN} is not a unique, non-null key of the bureau rows")
    position = pc.index_in(balance.column(LOAN), value_set=loans)
    return balance.append_column(ID, pc.take(bureau_keys.column(ID), position))


def _chunks(ids: np.ndarray, size: int):
    if len(ids) == 0:
        yield ids
    for start in range(0, len(ids), size):
        yield ids[start:start + size]


def _slice(frame: pd.DataFrame, chunk: np.ndarray) -> pd.DataFrame:
    keys = frame[ID].to_numpy()
    if len(chunk) == 0:
        return frame.iloc[0:0]
    lo, hi = np.searchsorted(keys, chunk[0], "left"), np.searchsorted(keys, chunk[-1], "right")
    return frame.iloc[lo:hi]


def _summary(grouped, agg: str, index: pd.Index) -> pd.Series:
    # A group without a non-missing value gives NaN, including for sum.
    series = grouped.sum(min_count=1) if agg == "sum" else getattr(grouped, agg)()
    return series.reindex(index).astype(np.float64)


def _counts(mask: pd.Series, keys: pd.Series, index: pd.Index) -> pd.Series:
    return mask.groupby(keys, sort=True).sum().reindex(index, fill_value=0).astype(np.int64)


def _chunk_frame(sub: pd.DataFrame, chunk: np.ndarray, specs: list, vocab: dict) -> pd.DataFrame:
    index = pd.Index(chunk, name=ID)
    rows = sub.groupby(ID, sort=True).size().reindex(index, fill_value=0).astype(np.int64)
    out = {}
    for spec in specs:
        how = spec["how"]
        if how[0] == "rows":
            out[spec["name"]] = rows
        elif how[0] == "presence":
            out[spec["name"]] = (rows > 0).astype(np.int64)
        elif how[0] == "code_count":
            col, value = how[1], how[2]
            # A missing code is neither a recorded category nor UNLISTED.
            mask = sub[col] == value if value is not None else sub[col].notna() & ~sub[col].isin(vocab[col])
            out[spec["name"]] = _counts(mask, sub[ID], index)
        elif how[0] == "value":
            col, agg, monetary = how[1], how[2], how[3]
            part = sub[sub["CREDIT_CURRENCY"] == MONETARY_CURRENCY] if monetary else sub
            out[spec["name"]] = _summary(part.groupby(ID, sort=True)[col], agg, index)
        else:
            per_loan = sub.groupby([ID, LOAN], sort=True).size()
            by_customer = per_loan.groupby(level=0, sort=True)
            if how[0] == "loans":
                out[spec["name"]] = by_customer.size().reindex(index, fill_value=0).astype(np.int64)
            else:
                out[spec["name"]] = _summary(by_customer, how[1], index)
    return pd.DataFrame(out, index=index).reset_index()


def _build(rows: pa.Table, ids, block: str, vocab: dict, chunk_size: int, columns: tuple, order: list) -> pa.Table:
    specs = feature_specs(block, vocab)
    frame = rows.select(list(columns)).to_pandas()
    # A fixed row order inside each customer keeps floating-point sums independent of the input order.
    frame = frame.sort_values(order, kind="mergesort").reset_index(drop=True)
    ids = np.sort(np.asarray(ids, dtype=np.int64))
    parts = [_chunk_frame(_slice(frame, chunk), chunk, specs, vocab) for chunk in _chunks(ids, chunk_size)]
    table = pa.Table.from_pandas(pd.concat(parts, ignore_index=True), preserve_index=False)
    return table.replace_schema_metadata(None)


def build_bureau(rows: pa.Table, ids, vocab: dict, chunk_size: int = CHUNK_SIZE) -> pa.Table:
    return _build(rows, ids, "bureau", vocab, chunk_size, BUREAU_COLUMNS, [ID, LOAN])


def build_bureau_balance(rows: pa.Table, ids, vocab: dict, chunk_size: int = CHUNK_SIZE) -> pa.Table:
    return _build(rows, ids, "bureau_balance", vocab, chunk_size, (ID, *BALANCE_COLUMNS), [ID, LOAN, MONTH])


def contract_entries(block: str, vocab: dict, by_column: dict) -> list:
    key_source = [KEY_SOURCE[block]]
    entries = [{
        "name": ID, "order": 0, "dtype": "int64", "categories": None, "kind": "key",
        "source_tables": list(TABLES[block]), "source_columns": key_source, "transform_ref": "identity",
        "grain_path": [ID], "ablation_groups": list(ABLATION[block]),
        "leakage": la.inherited_leakage(by_column, key_source), "missing_semantics": fc.NOT_APPLICABLE,
        "is_raw_input": True, "derived_from": [],
    }]
    for order, spec in enumerate(feature_specs(block, vocab), start=1):
        counted = spec["transform"] in fc.COUNT_TRANSFORMS or spec["how"][0] == "loans"
        entries.append({
            "name": spec["name"], "order": order, "dtype": "int64" if counted else "double", "categories": None,
            "kind": "predictor", "source_tables": list(TABLES[block]), "source_columns": list(spec["source_columns"]),
            "transform_ref": spec["transform"], "grain_path": list(GRAIN[block]),
            "ablation_groups": list(ABLATION[block]),
            "leakage": la.inherited_leakage(by_column, spec["source_columns"]),
            "missing_semantics": fc.NOT_APPLICABLE if counted else fc.NO_SOURCE_ROWS,
            "is_raw_input": False, "derived_from": list(spec["derived_from"]),
        })
    return entries
