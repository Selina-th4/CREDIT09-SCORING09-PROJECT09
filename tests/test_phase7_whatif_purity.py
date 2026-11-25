import ast
import builtins
import importlib
import importlib.util
import io
import os
import pathlib
import socket
import sys
from pathlib import Path

import numpy as np
import pytest

from src.explain import whatif
from src.pipeline import splits
from src.scoring import limit
from src.scoring.assessment import Cells

ROOT = Path(__file__).resolve().parents[1]
MODULE = "src.explain.whatif"
PACKAGE = "src.explain"
ALLOWED_MODULES = {
    "__future__", "math", "dataclasses", "typing", "numpy", "pandas", "src.explain.tree_shap",
    "src.explain.reason_codes", "src.explain.locked_model", "src.scoring.assessment", "src.models.opening",
}
FORBIDDEN_CALLS = {"open", "print", "input", "exec", "eval", "compile", "breakpoint", "__import__"}
NUMPY_IO = {"load", "save", "savez", "savez_compressed", "loadtxt", "savetxt", "genfromtxt", "fromfile", "tofile",
            "memmap"}
PANDAS_IO = {"to_csv", "to_parquet", "to_json", "to_pickle", "to_excel", "to_feather", "to_hdf", "to_sql", "to_html",
             "to_xml", "to_clipboard"}
LOG_EXP = {"log", "log1p", "log2", "log10", "exp", "expm1", "exp2"}
SINGLE_PATH_CALLS = {"assess", "explain_rows", "reason_codes"}
PLANTED = (
    "import src.scoring.score\n",
    "from src.scoring import grades\n",
    "from ..scoring.limit import limits\n",
    "from src.scoring import score as s\n",
    "import src.config\n",
    "from src import config\n",
    "import os\n",
    "import pickle\n",
    "open('x')\n",
    "print(1)\n",
    "input()\n",
    "exec('x = 1')\n",
    "eval('1')\n",
    "compile('1', 'x', 'eval')\n",
    "breakpoint()\n",
    "__import__('os')\n",
    "import numpy as np\nnp.load('x')\n",
    "import numpy as np\nnp.save('x', 1)\n",
    "import pandas as pd\npd.read_csv('x')\n",
    "def f(frame):\n    return frame.to_csv()\n",
    "import math\nmath.log(2.0)\n",
    "import math\nmath.exp(2.0)\n",
    "import numpy as np\nnp.log(2.0)\n",
    "import numpy as np\nnp.exp(2.0)\n",
    "import numpy as np\nnp.log1p(2.0)\n",
    "from math import log\n",
    "from numpy import exp\n",
)


def _helper():
    # Loaded by file path: under --import-mode=importlib the package ``tests`` is not importable by name.
    if "explain_synthetic" not in sys.modules:
        spec = importlib.util.spec_from_file_location("explain_synthetic",
                                                      Path(__file__).with_name("explain_synthetic.py"))
        module = importlib.util.module_from_spec(spec)
        sys.modules["explain_synthetic"] = module
        spec.loader.exec_module(module)
    return sys.modules["explain_synthetic"]


syn = _helper()


@pytest.fixture(autouse=True, scope="module")
def isolated():
    # Only inside an isolated copy, recognised by the git ceiling of its run, must data and artifacts be absent.
    ceilings = [Path(item) for item in os.environ.get("GIT_CEILING_DIRECTORIES", "").split(os.pathsep) if item]
    if any(folder in ROOT.parents for folder in ceilings):
        for name in ("data", "artifacts"):
            assert not (ROOT / name).exists(), f"{name} exists beside the tests"


def _source(name) -> str:
    # The source comes from the import system's own loader of the module.
    module = importlib.import_module(name)
    return module.__spec__.loader.get_source(name) or ""


def _absolute(module, level, package=PACKAGE) -> str:
    if level == 0:
        return module or ""
    parts = package.split(".")
    base = parts[:len(parts) - (level - 1)]
    return ".".join([*base, module] if module else base)


def import_violations(source, package=PACKAGE) -> list:
    """Return each imported module outside the allowed list, relative imports resolved against ``package``."""
    found = []
    for node in ast.walk(ast.parse(source)):
        if isinstance(node, ast.Import):
            found += [alias.name for alias in node.names if alias.name not in ALLOWED_MODULES]
        elif isinstance(node, ast.ImportFrom):
            module = _absolute(node.module, node.level, package)
            if module in ALLOWED_MODULES:
                continue
            found += [f"{module}.{alias.name}" for alias in node.names
                      if f"{module}.{alias.name}" not in ALLOWED_MODULES]
    return found


def name_violations(source) -> list:
    """Return each forbidden call, input or output name and logarithm or exponential name of ``source``."""
    found = []
    for node in ast.walk(ast.parse(source)):
        if isinstance(node, ast.Call) and isinstance(node.func, ast.Name) and node.func.id in FORBIDDEN_CALLS:
            found.append(node.func.id)
        if isinstance(node, ast.Attribute) and (node.attr in NUMPY_IO | PANDAS_IO | LOG_EXP
                                                or node.attr.startswith("read_")):
            found.append(node.attr)
        if isinstance(node, ast.Name) and node.id in LOG_EXP:
            found.append(node.id)
        if isinstance(node, ast.ImportFrom):
            found += [alias.name for alias in node.names if alias.name in LOG_EXP]
    return found


def called_names(source) -> set:
    names = set()
    for node in ast.walk(ast.parse(source)):
        if isinstance(node, ast.Call):
            if isinstance(node.func, ast.Name):
                names.add(node.func.id)
            elif isinstance(node.func, ast.Attribute):
                names.add(node.func.attr)
    return names


def test_whatif_imports_only_the_allowed_modules():
    assert import_violations(_source(MODULE)) == []


def test_whatif_calls_no_input_or_output_function_and_holds_no_logarithm_or_exponential():
    assert name_violations(_source(MODULE)) == []


@pytest.mark.parametrize("source", PLANTED)
def test_each_planted_forbidden_import_or_name_is_refused(source):
    assert import_violations(source) or name_violations(source), source


def test_the_planted_relative_import_resolves_to_the_scoring_module():
    assert import_violations("from ..scoring.limit import limits\n") == ["src.scoring.limit.limits"]
    assert import_violations("from . import tree_shap\n") == []


def test_whatif_reaches_the_score_only_through_assess_and_explains_through_the_locked_path():
    source = _source(MODULE)
    assert SINGLE_PATH_CALLS <= called_names(source)
    for node in ast.walk(ast.parse(source)):
        if isinstance(node, ast.ImportFrom):
            module = _absolute(node.module, node.level)
            names = {f"{module}.{alias.name}" for alias in node.names}
            assert not {module, *names} & {"src.scoring.score", "src.scoring.grades", "src.scoring.limit"}


def test_new_sources_and_tests_hold_no_seal_marker_or_gated_name():
    paths = [ROOT / "src" / "explain" / "whatif.py", *sorted(ROOT.glob("tests/test_phase7_whatif_*.py"))]
    assert len(paths) >= 4
    for path in paths:
        rel = path.relative_to(ROOT).as_posix()
        # The source comes from the import system's own file loader, as for the module above.
        source = importlib.util.spec_from_file_location(path.stem, path).loader.get_source(path.stem) or ""
        assert splits.scan_source(rel, source) == [], rel


def _refuse(*arguments, **options):
    raise AssertionError("file or network access")


def test_every_public_function_runs_with_file_and_network_access_refused(tmp_path, monkeypatch):
    entry, setup = syn.locked_entry(tmp_path)
    rows = setup["rows"].drop(columns=["label"])
    base_row = rows.loc[rows["N1"] > 0.6].iloc[[0]].reset_index(drop=True)
    preprocessing = entry.fitted["preprocessing"]
    cells = Cells(pdo=37.0, anchor_score=512.0, anchor_odds=13.0, decimals=0, score_low=101.0, score_high=977.0,
                  n_grades=3, quantiles=(0.31, 0.67), caps=(1300.0, 3500.0, 7000.0), multiples=(0.75, 1.5, 2.25),
                  income_field="N1", no_limit_grades=("G1",), limit_unit=25.0, missing_income_rule=limit.ZERO,
                  missing_income_amount=None, min_grades=2)
    whatif_cells = whatif.WhatifCells(
        editable_fields=("N1", "N2"),
        structural_rules={"N1": {"integer": False, "sign": "positive"}, "N2": {"integer": False, "sign": "positive"}},
        allowed_levels={}, hard_ranges={"N1": (0.05, 4.0), "N2": (0.05, 4.0)},
        warning_ranges={"N1": (0.5, 2.0), "N2": (0.5, 2.0)},
        cross_field_rules={"n1-above-n2": {"edited_field": "N1", "base_field": "N2"}})
    options = {"whatif_cells": whatif_cells, "cells": cells, "cut_points": (360.0, 480.0), "tau": 1e-3, "k": 2,
               "order": list(syn.SOURCES), "non_predictors": (syn.ID, "label")}
    # One evaluation before the patch, so every library the path imports lazily is already loaded.
    whatif.run_scenario(entry, base_row, [("N1", 1.25)], **options)
    for target, attribute in ((builtins, "open"), (io, "open"), (os, "open"), (socket, "socket"),
                              (pathlib.Path, "open")):
        monkeypatch.setattr(target, attribute, _refuse)
    result = whatif.run_scenario(entry, base_row, [("N1", 1.5), ("N2", 0.75)], **options)
    assert result["status"] == whatif.EVALUATED
    whatif.validate_cells(whatif_cells, preprocessing)
    whatif.check_scenario([("N1", 9.0)], base_row, whatif_cells=whatif_cells, preprocessing=preprocessing,
                          non_predictors=(syn.ID,))
    whatif.model_clip_bounds(preprocessing)
    whatif.warning_codes(whatif_cells.cross_field_rules)
    whatif.required_columns(preprocessing, whatif_cells, "N1")
    whatif.editable_guard([], ("N1",), application_table="application_train.csv")
    assert np.isfinite(result["difference"]["score_change"])
