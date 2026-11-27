import importlib.machinery
import importlib.util
import os
import sys
from pathlib import Path

import pytest
from fastapi.testclient import TestClient

from src.api import constants
from src.api.app import create_app

ROOT = Path(__file__).resolve().parents[1]
CONTRACT = ROOT / "docs" / "api-contract.md"
SECTION, NEXT_SECTION = "## 8. ", "## 9. "
HEADER = "| Code | Class | HTTP | Side | Test kind | Test |"
NOT_EMITTED = "not emitted"


def _helper():
    # Loaded by file path: under --import-mode=importlib the package ``tests`` is not importable by name.
    if "api_synthetic" not in sys.modules:
        spec = importlib.util.spec_from_file_location("api_synthetic", Path(__file__).with_name("api_synthetic.py"))
        module = importlib.util.module_from_spec(spec)
        sys.modules["api_synthetic"] = module
        spec.loader.exec_module(module)
    return sys.modules["api_synthetic"]


api = _helper()


@pytest.fixture(autouse=True, scope="module")
def isolated():
    # Only inside an isolated copy, recognised by the git ceiling of its run, must data and artifacts be absent.
    ceilings = [Path(item) for item in os.environ.get("GIT_CEILING_DIRECTORIES", "").split(os.pathsep) if item]
    if any(folder in ROOT.parents for folder in ceilings):
        for name in ("data", "artifacts"):
            assert not (ROOT / name).exists(), f"{name} exists beside the tests"


def contract_text() -> str:
    # The text comes from the import system's own file loader, as the purity tests read sources.
    return importlib.machinery.SourceFileLoader("api_contract", str(CONTRACT)).get_source("api_contract")


def section_lines(text) -> list:
    lines = text.split("\n")
    start = next(index for index, line in enumerate(lines) if line.startswith(SECTION))
    end = next(index for index in range(start + 1, len(lines)) if lines[index].startswith(NEXT_SECTION))
    return lines[start + 1:end]


def table_codes(lines) -> list:
    """Return (code, class, HTTP status, side, test kind) of each row of the code tables, in document order."""
    rows, inside = [], False
    for index, line in enumerate(lines):
        if line == HEADER:
            inside = True
            continue
        if not line.startswith("|"):
            inside = False
            continue
        if not inside or line.startswith("|---"):
            continue
        code, kind, status, side, test = [cell.strip() for cell in line.strip().split("|")[1:-1]][:5]
        rows.append((code.strip("`"), kind, None if status == NOT_EMITTED else int(status), side, test))
    return rows


@pytest.fixture(scope="module")
def served_codes(tmp_path_factory):
    world = api.world(tmp_path_factory.mktemp("codes"))
    app = create_app(repository_root=world["root"], config_source=world["config"],
                     refit_manifest_path=world["manifest"], calibrator_path=world["calibrator"],
                     goods_field=api.GOODS, comparison_fields=(api.CREDIT, api.GOODS))
    codes = TestClient(app).get(constants.PREFIX + "/codes").json()["result"]["codes"]
    return [(item["code"], item["class"], item["http_status"], item["side"], item["test"]) for item in codes]


def test_the_served_code_list_equals_the_tables_of_section_8_of_the_api_contract_in_order(served_codes):
    assert served_codes == table_codes(section_lines(contract_text()))


def test_each_code_appears_once_in_the_tables():
    codes = [row[0] for row in table_codes(section_lines(contract_text()))]
    assert codes and len(set(codes)) == len(codes)


def _without_first_row(lines) -> list:
    position = lines.index(HEADER) + 2
    return lines[:position] + lines[position + 1:]


def _with_one_more_row(lines) -> list:
    position = lines.index(HEADER) + 2
    return lines[:position] + ["| `planted-code` | input | 422 | none | api-test | planted |"] + lines[position:]


@pytest.mark.parametrize("change", [_without_first_row, _with_one_more_row], ids=["row-removed", "row-added"])
def test_a_planted_row_removed_or_added_makes_the_lists_differ(served_codes, change):
    assert served_codes != table_codes(change(section_lines(contract_text())))
