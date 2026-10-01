from __future__ import annotations

import hashlib
from pathlib import Path

import numpy as np
import pandas as pd
import pyarrow as pa
import pyarrow.compute as pc
import pyarrow.csv as pv
import pyarrow.parquet as pq

from src.loading import read_header

READ_OPTIONS = {"low_memory": False, "float_precision": "round_trip"}
PARQUET_OPTIONS = {
    "engine": "pyarrow",
    "index": False,
    "compression": "zstd",
    "compression_level": 3,
    "row_group_size": 1_000_000,
    "version": "2.6",
}
# pandas 2.2 default missing-value tokens other than the empty string.
NA_TOKENS = (
    "#N/A", "#N/A N/A", "#NA", "-1.#IND", "-1.#QNAN", "-NaN", "-nan", "1.#IND", "1.#QNAN",
    "<NA>", "N/A", "NA", "NULL", "NaN", "None", "n/a", "nan", "null",
)


def stage_table(csv_path: Path, parquet_path: Path, encoding: str) -> dict:
    frame = pd.read_csv(csv_path, encoding=encoding, **READ_OPTIONS)
    parquet_path.parent.mkdir(parents=True, exist_ok=True)
    frame.to_parquet(parquet_path, **PARQUET_OPTIONS)
    return {
        "rows": int(len(frame)),
        "columns": int(frame.shape[1]),
        "dtypes": {c: str(t) for c, t in frame.dtypes.items()},
    }


def read_raw_text(csv_path: Path, encoding: str) -> pa.Table:
    columns = read_header(csv_path, encoding)
    convert = pv.ConvertOptions(
        column_types={c: pa.string() for c in columns},
        null_values=[],
        strings_can_be_null=False,
        quoted_strings_can_be_null=False,
    )
    return pv.read_csv(csv_path, read_options=pv.ReadOptions(encoding=encoding), convert_options=convert)


def na_token_counts(raw: pa.Table) -> dict:
    tokens = pa.array(NA_TOKENS)
    counts = {}
    for name in raw.column_names:
        hits = pc.is_in(raw.column(name), value_set=tokens)
        n = int(pc.sum(hits).as_py() or 0)
        if n:
            for token in NA_TOKENS:
                k = int(pc.sum(pc.equal(raw.column(name), token)).as_py() or 0)
                if k:
                    counts[f"{name}={token}"] = k
    return dict(sorted(counts.items()))


def _parsed(text: np.ndarray, kind: str) -> np.ndarray:
    return text.astype(np.int64 if kind == "int" else np.float64)


def compare_column(raw: pa.ChunkedArray, staged: pa.ChunkedArray) -> dict:
    raw_missing = pc.equal(raw, "")
    staged_missing = pc.is_null(staged, nan_is_null=True)
    missing_mismatch = int(pc.sum(pc.xor(raw_missing, staged_missing)).as_py() or 0)
    present = pc.invert(pc.or_(raw_missing, staged_missing))
    text = pc.filter(raw, present).to_numpy(zero_copy_only=False)
    values = pc.filter(staged, present)
    if pa.types.is_integer(staged.type) or pa.types.is_floating(staged.type):
        kind = "int" if pa.types.is_integer(staged.type) else "float"
        try:
            expected = _parsed(text, kind)
        except (TypeError, ValueError, OverflowError):
            return {"kind": kind, "missing": missing_mismatch, "value": int(len(text)), "parse_error": True}
        actual = values.to_numpy().astype(expected.dtype)
        if kind == "float":
            # Bitwise comparison also catches a lost sign of zero.
            expected, actual = expected.view(np.int64), actual.view(np.int64)
        value_mismatch = int(np.count_nonzero(expected != actual))
    elif pa.types.is_string(staged.type) or pa.types.is_large_string(staged.type):
        kind = "string"
        value_mismatch = int(np.count_nonzero(text != values.to_numpy(zero_copy_only=False)))
    else:
        kind = str(staged.type)
        value_mismatch = int(len(text))
    return {"kind": kind, "missing": missing_mismatch, "value": value_mismatch, "parse_error": False}


def compare_tables(raw: pa.Table, staged: pa.Table) -> dict:
    columns_equal = raw.column_names == staged.column_names
    rows_equal = raw.num_rows == staged.num_rows
    result = {"rows_equal": rows_equal, "columns_equal": columns_equal,
              "numeric_mismatches": 0, "string_mismatches": 0, "missing_mismatches": 0,
              "unsupported_columns": [], "parse_errors": []}
    if not (columns_equal and rows_equal):
        return result
    for name in raw.column_names:
        c = compare_column(raw.column(name), staged.column(name))
        result["missing_mismatches"] += c["missing"]
        if c["parse_error"]:
            result["parse_errors"].append(name)
        if c["kind"] in ("int", "float"):
            result["numeric_mismatches"] += c["value"]
        elif c["kind"] == "string":
            result["string_mismatches"] += c["value"]
        else:
            result["unsupported_columns"].append(name)
    return result


def oracle_passed(oracle: dict) -> bool:
    return (oracle["rows_equal"] and oracle["columns_equal"] and not oracle["parse_errors"]
            and not oracle["unsupported_columns"]
            and oracle["numeric_mismatches"] == oracle["string_mismatches"] == oracle["missing_mismatches"] == 0)


def key_sequence_sha256(table: pa.Table, keys: tuple[str, ...]) -> str:
    joined = pc.binary_join_element_wise(*[pc.cast(table.column(k), pa.string()) for k in keys], ",")
    digest = hashlib.sha256()
    for chunk in joined.chunks:
        digest.update(("\n".join(chunk.to_pylist()) + "\n").encode("utf-8"))
    return digest.hexdigest()


def key_uniqueness(frame: pd.DataFrame, keys: tuple[str, ...]) -> dict:
    return {
        "duplicated_rows": int(frame.duplicated(subset=list(keys), keep=False).sum()),
        "distinct": int(frame.drop_duplicates(subset=list(keys)).shape[0]),
    }
