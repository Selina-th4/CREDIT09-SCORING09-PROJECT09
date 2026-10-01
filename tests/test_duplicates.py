import ast
from pathlib import Path

import numpy as np
import pandas as pd

from src.pipeline.duplicates import duplicate_groups

IDS = pd.Series([10, 11, 12, 13, 14, 15])


def _frame():
    return pd.DataFrame({
        "AMOUNT": [1.0, 1.0, np.nan, np.nan, 0.0, -0.0],
        "NAME": ["a", "a", "b", "b", "c", "c"],
    })


def test_groups_treat_missing_and_signed_zero_as_equal():
    assert duplicate_groups(_frame(), IDS) == [[10, 11], [12, 13], [14, 15]]


def test_missing_differs_from_a_value():
    frame = _frame()
    frame.loc[3, "AMOUNT"] = 5.0
    assert duplicate_groups(frame, IDS) == [[10, 11], [14, 15]]


def test_strings_are_exact():
    frame = _frame()
    frame.loc[1, "NAME"] = "A"
    frame.loc[3, "NAME"] = "b "
    assert duplicate_groups(frame, IDS) == [[14, 15]]


def test_no_groups_when_rows_differ():
    frame = pd.DataFrame({"AMOUNT": [1.0, 2.0, 3.0], "NAME": ["a", "a", "a"]})
    assert duplicate_groups(frame, pd.Series([1, 2, 3])) == []


def test_ids_are_reported_but_never_compared():
    frame = pd.DataFrame({"AMOUNT": [1.0, 1.0], "NAME": ["a", "a"]})
    assert duplicate_groups(frame, pd.Series([7, 99])) == [[7, 99]]


def test_module_does_not_reference_the_label_column():
    src = Path(__file__).resolve().parents[1].joinpath("src/pipeline/duplicates.py").read_text(encoding="utf-8")
    names = {n.id for n in ast.walk(ast.parse(src)) if isinstance(n, ast.Name)}
    assert "TARGET" not in src and "TARGET_COLUMN" not in names
