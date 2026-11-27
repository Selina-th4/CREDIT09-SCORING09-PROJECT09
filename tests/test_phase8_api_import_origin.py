"""Checks that the API code comes from the tree that holds these tests and the new packages from the environment."""

import importlib
import sys
from pathlib import Path

import pytest

# Import src from the tree that holds this file, ahead of anything else on sys.path.
TREE_ROOT = Path(__file__).resolve().parents[1]
if sys.path[:1] != [str(TREE_ROOT)]:
    sys.path.insert(0, str(TREE_ROOT))

TREE_MODULES = ("src", "src.api", "src.api.app", "src.api.envelope", "src.pipeline.demo_profiles",
                "src.pipeline.display_labels")
PACKAGES = ("fastapi", "starlette", "uvicorn", "httpx", "pydantic")


@pytest.mark.parametrize("name", TREE_MODULES)
def test_the_api_modules_come_from_the_tree_of_this_run(name):
    module = importlib.import_module(name)
    assert Path(module.__file__).resolve().is_relative_to(TREE_ROOT / "src"), name


@pytest.mark.parametrize("name", PACKAGES)
def test_the_new_packages_come_from_the_environment_of_the_interpreter(name):
    path = Path(importlib.import_module(name).__file__).resolve()
    assert not path.is_relative_to(TREE_ROOT), name
    prefixes = {Path(sys.prefix).resolve(), Path(sys.base_prefix).resolve()}
    assert any(path.is_relative_to(prefix) for prefix in prefixes), name
