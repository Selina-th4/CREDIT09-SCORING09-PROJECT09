import ast
import builtins
import importlib
import io
import os
import pathlib
import socket
from pathlib import Path

import numpy as np
import pytest

from src.scoring import assessment, grades, limit, score

ROOT = Path(__file__).resolve().parents[1]
MODULES = ("src.scoring", "src.scoring.score", "src.scoring.grades", "src.scoring.limit", "src.scoring.assessment")
ALLOWED_IMPORTS = {"__future__", "math", "fractions", "dataclasses", "typing", "numpy"}
FORBIDDEN_CALLS = {"open", "print", "input", "exec", "eval", "compile", "breakpoint", "__import__"}
NUMPY_IO = {"load", "save", "savez", "savez_compressed", "loadtxt", "savetxt", "genfromtxt", "fromfile", "tofile",
            "memmap"}


@pytest.fixture(autouse=True, scope="module")
def isolated():
    # Only inside an isolated copy, recognised by the git ceiling of its run, must data and artifacts be absent.
    ceilings = [Path(item) for item in os.environ.get("GIT_CEILING_DIRECTORIES", "").split(os.pathsep) if item]
    if any(folder in ROOT.parents for folder in ceilings):
        for name in ("data", "artifacts"):
            assert not (ROOT / name).exists(), f"{name} exists beside the tests"


def _tree(name) -> ast.Module:
    # The source comes from the import system's own loader of the module.
    module = importlib.import_module(name)
    return ast.parse(module.__spec__.loader.get_source(name) or "")


def _imports(tree) -> list:
    found = []
    for node in ast.walk(tree):
        if isinstance(node, ast.Import):
            found += [(alias.name, 0) for alias in node.names]
        elif isinstance(node, ast.ImportFrom):
            found.append((node.module or "", node.level))
    return found


@pytest.mark.parametrize("name", MODULES)
def test_scoring_modules_import_only_the_allowed_libraries_and_never_the_configuration(name):
    for module, level in _imports(_tree(name)):
        if level > 0:
            continue
        assert module.split(".")[0] in ALLOWED_IMPORTS, f"{name} imports {module}"
        assert module != "src.config", f"{name} imports the configuration"


@pytest.mark.parametrize("name", MODULES)
def test_scoring_modules_call_no_input_or_output_function(name):
    for node in ast.walk(_tree(name)):
        if isinstance(node, ast.Call) and isinstance(node.func, ast.Name):
            assert node.func.id not in FORBIDDEN_CALLS, f"{name} calls {node.func.id}"
        if isinstance(node, ast.Attribute):
            assert node.attr not in NUMPY_IO, f"{name} uses {node.attr}"


def test_the_configuration_imports_nothing_that_does_input_or_output():
    assert {module for module, _ in _imports(_tree("src.config"))} <= {"__future__"}


def _refuse(*arguments, **options):
    raise AssertionError("file or network access")


def test_every_public_function_runs_with_file_and_network_access_refused(monkeypatch):
    for target, attribute in ((builtins, "open"), (io, "open"), (os, "open"), (socket, "socket"),
                              (pathlib.Path, "open")):
        monkeypatch.setattr(target, attribute, _refuse)
    formula = {"pdo": 37.0, "anchor_score": 512.0, "anchor_odds": 13.0}
    values = score.score_from_pd([0.07, 0.31, 0.64], **formula)
    score.score_from_log_odds([-1.1, 0.2], **formula)
    score.points([-1.0], [[0.2, -0.1]], **formula)
    score.shown_lines(444.4, 401.2, [("A", 23.3)], decimals=1)
    score.clip(values, score_low=101.0, score_high=977.0)
    score.distribution(values, score_low=101.0, score_high=977.0)
    cuts = grades.boundaries(np.linspace(130.0, 870.0, 31), quantiles=(0.31, 0.67))
    assigned = grades.assign_grades(np.linspace(130.0, 870.0, 31), cut_points=cuts)
    labels = (np.arange(31) < 11).astype(np.int64)
    grades.monotone_merge(assigned, labels, cut_points=cuts, min_grades=2)
    grades.lift(grades.bad_rates(assigned, labels, n_grades=3), float(labels.mean()))
    grades.shares(assigned, n_grades=3)
    grades.gate_line(0)
    result = limit.limits(assigned, np.full(31, 1000.0), caps=(1300.0, 3500.0, 7000.0), multiples=(0.75, 1.5, 2.25),
                          no_limit_grades=("G1",), unit=25.0, missing_income_rule=limit.ZERO)
    limit.limit_summary(result["limits"], assigned, n_grades=3)
    limit.merged_parameters({1: 1, 2: 2, 3: 2}, caps=(1.0, 2.0, 3.0), multiples=(0.1, 0.2, 0.3), no_limit_grades=())
    cells = assessment.Cells(pdo=37.0, anchor_score=512.0, anchor_odds=13.0, decimals=0, score_low=101.0,
                             score_high=977.0, n_grades=3, quantiles=(0.31, 0.67), caps=(1300.0, 3500.0, 7000.0),
                             multiples=(0.75, 1.5, 2.25), income_field="SYNTHETIC_INCOME", no_limit_grades=("G1",),
                             limit_unit=25.0, missing_income_rule=limit.ZERO, min_grades=2)
    assessment.assess([-1.2, 0.3], [-1.0, 0.1], [[("A", -0.2)], [("A", 0.2)]], [1000.0, 1000.0], cells=cells,
                      cut_points=cuts)
    assessment.score_bands(cells, cut_points=cuts)


def test_scoring_modules_and_their_tests_hold_no_seal_marker_or_gated_name():
    import importlib.util

    from src.pipeline import splits

    paths = sorted(ROOT.glob("src/scoring/*.py")) + sorted(ROOT.glob("tests/test_phase6_scoring_*.py"))
    assert len(paths) >= 10
    for path in paths:
        rel = path.relative_to(ROOT).as_posix()
        # The source comes from the import system's own file loader, as for the modules above.
        source = importlib.util.spec_from_file_location(path.stem, path).loader.get_source(path.stem) or ""
        assert splits.scan_source(rel, source) == [], rel
