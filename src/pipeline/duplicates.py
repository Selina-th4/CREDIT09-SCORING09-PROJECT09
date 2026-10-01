from __future__ import annotations

import pandas as pd


def _codes(values: pd.Series):
    if pd.api.types.is_float_dtype(values):
        # Adding 0.0 maps -0.0 to 0.0 and leaves NaN as NaN.
        values = values + 0.0
    return pd.factorize(values, use_na_sentinel=True)[0]


def duplicate_groups(frame: pd.DataFrame, ids: pd.Series) -> list[list[int]]:
    coded = pd.DataFrame({name: _codes(frame[name]) for name in frame.columns})
    mask = coded.duplicated(keep=False).to_numpy()
    if not mask.any():
        return []
    groups: dict[tuple, list[int]] = {}
    for row, identifier in zip(coded[mask].itertuples(index=False, name=None), ids.to_numpy()[mask]):
        groups.setdefault(row, []).append(int(identifier))
    return sorted(sorted(members) for members in groups.values())
