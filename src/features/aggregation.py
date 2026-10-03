from __future__ import annotations

import numpy as np
import pandas as pd

from src import config

ID = config.ID_COLUMN


def chunks(ids: np.ndarray, size: int):
    if len(ids) == 0:
        yield ids
    for start in range(0, len(ids), size):
        yield ids[start:start + size]


def customer_slice(frame: pd.DataFrame, chunk: np.ndarray) -> pd.DataFrame:
    # The frame is sorted by customer ID, so a chunk of sorted IDs is one contiguous block of rows.
    keys = frame[ID].to_numpy()
    if len(chunk) == 0:
        return frame.iloc[0:0]
    lo, hi = np.searchsorted(keys, chunk[0], "left"), np.searchsorted(keys, chunk[-1], "right")
    return frame.iloc[lo:hi]


def summary(grouped, agg: str, index: pd.Index) -> pd.Series:
    # A group without a non-missing value gives NaN, including for sum.
    series = grouped.sum(min_count=1) if agg == "sum" else getattr(grouped, agg)()
    return series.reindex(index).astype(np.float64)


def row_counts(mask: pd.Series, keys: pd.Series, index: pd.Index) -> pd.Series:
    return mask.groupby(keys, sort=True).sum().reindex(index, fill_value=0).astype(np.int64)


def code_mask(values: pd.Series, code, vocabulary) -> pd.Series:
    # code None selects UNLISTED codes. A missing code is neither a recorded category nor UNLISTED.
    return values == code if code is not None else values.notna() & ~values.isin(vocabulary)
