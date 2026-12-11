import ast
import importlib.util
from collections import Counter
from pathlib import Path

import pandas as pd
import pytest

from src.api import constants
from src.explain import whatif

ROOT = Path(__file__).resolve().parents[1]
CODE, NAME = "base-row-not-development", "BASE_ROW_NOT_DEVELOPMENT"
# Every statement of the source that may mention the code: its definition and the code lists and tables that hold it.
KNOWN = {
    "src/explain/whatif.py": {NAME: 2, "REFUSAL_CODES": 1},
    "src/config.py": {"WHATIF_REFUSAL_CODES": 1},
    "src/api/constants.py": {"_REFUSAL_TESTS": 1, "_REFUSAL_CLASSES": 1, "_code_list": 1},
}


def _validation_helpers():
    # Loaded by file path: under --import-mode=importlib the package ``tests`` is not importable by name.
    spec = importlib.util.spec_from_file_location("whatif_validation_helpers",
                                                  Path(__file__).with_name("test_phase7_whatif_validation.py"))
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


helpers = _validation_helpers()


def _mentions(node) -> bool:
    if isinstance(node, ast.Constant):
        return isinstance(node.value, str) and (CODE in node.value or NAME in node.value)
    return NAME in (getattr(node, "id", None), getattr(node, "attr", None)) or (
        isinstance(node, ast.alias) and node.name == NAME)


def _owner(statement) -> str:
    """Return the name a top-level statement defines, or its kind when it defines none."""
    if isinstance(statement, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)):
        return statement.name
    if isinstance(statement, ast.Assign) and len(statement.targets) == 1 and isinstance(statement.targets[0], ast.Name):
        return statement.targets[0].id
    return type(statement).__name__


def mentions(source) -> dict:
    """Return how often each top-level statement of ``source`` mentions the code, by its constant or by its text."""
    return dict(Counter(_owner(statement) for statement in ast.parse(source).body
                        for node in ast.walk(statement) if _mentions(node)))


def test_the_code_is_mentioned_only_where_it_is_defined_and_listed():
    found = {path.relative_to(ROOT).as_posix(): mentions(path.read_text(encoding="utf-8"))
             for path in sorted((ROOT / "src").rglob("*.py")) if "__pycache__" not in path.parts}
    # Only file names are compared, so that a failure shows no line of a source file.
    unexpected_files = [name for name, places in found.items() if places != KNOWN.get(name, {})]
    missing_files = [name for name in KNOWN if name not in found]
    assert (unexpected_files, missing_files) == ([], [])


@pytest.mark.parametrize("source", [
    f"def check(row):\n    return [_code({NAME})]\n",
    f"def check(row):\n    return [whatif.{NAME}]\n",
    f"def check(row):\n    return [{{'code': '{CODE}'}}]\n",
    f"def check(row):\n    return f'{CODE}: {{row}}'\n",
    f"def check(row):\n    return getattr(whatif, '{NAME}')\n",
    f"from src.explain.whatif import {NAME} as code\n",
    f"class Check:\n    code = '{CODE}'\n",
])
def test_each_way_to_emit_the_code_is_found(source):
    assert sum(mentions(source).values()) == 1


def test_a_second_use_inside_a_known_statement_changes_its_count():
    table = f"{NAME} = '{CODE}'\nREFUSAL_CODES = ({NAME},)\n"
    assert mentions(table) == KNOWN["src/explain/whatif.py"]
    assert mentions(table.replace(f"({NAME},)", f"({NAME}, {NAME})")) != KNOWN["src/explain/whatif.py"]


@pytest.mark.parametrize("row, expected", [
    (None, whatif.BASE_ROW_MALFORMED),
    ({"INCOME_SYN": 100.0}, whatif.BASE_ROW_MALFORMED),
    (helpers.base_row().iloc[:0], whatif.BASE_ROW_MALFORMED),
    (pd.concat([helpers.base_row(), helpers.base_row()]), whatif.BASE_ROW_MALFORMED),
    (helpers.base_row().drop(columns=["REGION_SYN"]), whatif.PREDICTOR_COLUMN_MISSING),
], ids=["none", "not-a-frame", "no-row", "two-rows", "column-missing"])
def test_a_faulty_base_row_gives_another_code(row, expected):
    found = whatif.check_scenario([("INCOME_SYN", 120.0)], row, whatif_cells=helpers.CELLS,
                                  preprocessing=helpers.preprocessing(), non_predictors=helpers.NON_PREDICTORS)
    assert [item["code"] for item in found["refusals"]] == [expected]


def test_a_complete_base_row_with_an_unknown_identifier_is_not_refused():
    found = helpers.check([("INCOME_SYN", 120.0)], row=helpers.base_row(SK_ID_CURR=-1))
    assert found["refusals"] == []


def test_the_served_code_list_marks_the_code_as_not_reachable_without_a_status():
    records = [record for record in constants.CODES if record["code"] == CODE]
    assert [(record["http_status"], record["test"]) for record in records] == [(None, constants.NOT_REACHABLE)]
