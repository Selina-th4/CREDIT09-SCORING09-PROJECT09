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
PREVIOUS = "previous_application.csv"
CHUNK_SIZE = 50_000
UNLISTED = "UNLISTED"

CATEGORY_COLUMNS = ("NAME_CONTRACT_TYPE", "NAME_CONTRACT_STATUS", "CODE_REJECT_REASON", "FLAG_LAST_APPL_PER_CONTRACT",
                    "NAME_PAYMENT_TYPE", "NAME_CLIENT_TYPE", "NAME_PORTFOLIO", "NAME_PRODUCT_TYPE", "CHANNEL_TYPE",
                    "NAME_YIELD_GROUP", "NAME_TYPE_SUITE", "NAME_CASH_LOAN_PURPOSE", "NAME_GOODS_CATEGORY",
                    "NAME_SELLER_INDUSTRY", "PRODUCT_COMBINATION")
MONETARY = ("AMT_ANNUITY", "AMT_GOODS_PRICE", "AMT_APPLICATION", "AMT_CREDIT", "AMT_DOWN_PAYMENT")
NUMERIC = ("CNT_PAYMENT", "RATE_DOWN_PAYMENT", "DAYS_DECISION")
SUMMARIES = ("sum", "mean", "min", "max")
NUMERIC_SUMMARIES = ("min", "max", "mean")
# The only columns the build reads; every other column of the table stays out of the block.
COLUMNS = (ID, LOAN, *CATEGORY_COLUMNS, *MONETARY, *NUMERIC)
# Assessed columns with no aggregate: their assessments are kept at block level, never on a feature.
EXCLUDED = ("DAYS_FIRST_DRAWING", "DAYS_FIRST_DUE", "DAYS_LAST_DUE_1ST_VERSION", "DAYS_LAST_DUE", "DAYS_TERMINATION")

TABLES = [PREVIOUS]
ABLATION = ["A", "B", "C", "D"]
GRAIN = [LOAN, ID]
KEY_SOURCE = f"{PREVIOUS}:{ID}"
STRUCTURAL_KEYS = [(f"{PREVIOUS}:{LOAN}", "entity identification"),
                   *((f"{PREVIOUS}:{col}", "excluded from aggregation") for col in EXCLUDED)]


def vocabularies(evidence03: dict) -> dict:
    found = evidence03["bang"]["previous_application"]["E"]
    return {col: [x["hang_muc"] for x in found[col]["tan_so_day_du"]] for col in CATEGORY_COLUMNS}


def token(value) -> str:
    return re.sub(r"[^A-Z0-9]+", "_", str(value).upper()).strip("_")


def _spec(name, transform, source_columns, derived_from, how) -> dict:
    return {"name": name, "transform": transform, "source_columns": source_columns, "derived_from": derived_from,
            "how": how}


def feature_specs(vocab: dict) -> list:
    rows = [f"{PREVIOUS} rows"]
    specs = [_spec("PREV_ROW_COUNT", "aggregate.count", [], rows, ("rows",)),
             _spec("PREV_PRESENT", "aggregate.presence", [], rows, ("presence",))]
    for col in CATEGORY_COLUMNS:
        source = [f"{PREVIOUS}:{col}"]
        specs += [_spec(f"PREV_{col}_{token(v)}_COUNT", "aggregate.count_by_category", source, source,
                        ("code_count", col, v)) for v in vocab[col]]
        specs.append(_spec(f"PREV_{col}_{UNLISTED}_COUNT", "aggregate.count_by_category", source, source,
                           ("code_count", col, None)))
    for cols, aggs in ((MONETARY, SUMMARIES), (NUMERIC, NUMERIC_SUMMARIES)):
        for col in cols:
            source = [f"{PREVIOUS}:{col}"]
            specs += [_spec(f"PREV_{col}_{agg.upper()}", f"aggregate.{agg}", source, source, ("value", col, agg))
                      for agg in aggs]
    names = [s["name"] for s in specs]
    if len(names) != len(set(names)):
        raise ValueError("feature names collide after sanitising category values")
    return specs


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
            mask = aggregation.code_mask(sub[col], value, vocab[col])
            out[spec["name"]] = aggregation.row_counts(mask, sub[ID], index)
        else:
            col, agg = how[1], how[2]
            out[spec["name"]] = aggregation.summary(sub.groupby(ID, sort=True)[col], agg, index)
    return pd.DataFrame(out, index=index).reset_index()


def build_previous(rows: pa.Table, ids, vocab: dict, chunk_size: int = CHUNK_SIZE) -> pa.Table:
    specs = feature_specs(vocab)
    frame = rows.select(list(COLUMNS)).to_pandas()
    if frame[LOAN].isna().any() or not frame[LOAN].is_unique:
        raise ValueError(f"{LOAN} is not a unique, non-null key of the previous applications")
    # SK_ID_PREV is unique, so this order is total and floating-point sums do not depend on the input order.
    frame = frame.sort_values([ID, LOAN], kind="mergesort").reset_index(drop=True)
    ids = np.sort(np.asarray(ids, dtype=np.int64))
    parts = [_chunk_frame(aggregation.customer_slice(frame, chunk), chunk, specs, vocab)
             for chunk in aggregation.chunks(ids, chunk_size)]
    table = pa.Table.from_pandas(pd.concat(parts, ignore_index=True), preserve_index=False)
    return table.replace_schema_metadata(None)


def contract_entries(vocab: dict, by_column: dict) -> list:
    key_source = [KEY_SOURCE]
    entries = [{
        "name": ID, "order": 0, "dtype": "int64", "categories": None, "kind": "key",
        "source_tables": list(TABLES), "source_columns": key_source, "transform_ref": "identity",
        "grain_path": [ID], "ablation_groups": list(ABLATION),
        "leakage": la.inherited_leakage(by_column, key_source), "missing_semantics": fc.NOT_APPLICABLE,
        "is_raw_input": True, "derived_from": [],
    }]
    for order, spec in enumerate(feature_specs(vocab), start=1):
        counted = spec["transform"] in fc.COUNT_TRANSFORMS
        entries.append({
            "name": spec["name"], "order": order, "dtype": "int64" if counted else "double", "categories": None,
            "kind": "predictor", "source_tables": list(TABLES), "source_columns": list(spec["source_columns"]),
            "transform_ref": spec["transform"], "grain_path": list(GRAIN), "ablation_groups": list(ABLATION),
            "leakage": la.inherited_leakage(by_column, spec["source_columns"]),
            "missing_semantics": fc.NOT_APPLICABLE if counted else fc.NO_SOURCE_ROWS,
            "is_raw_input": False, "derived_from": list(spec["derived_from"]),
        })
    return entries
