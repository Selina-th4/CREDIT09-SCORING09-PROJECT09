"""Checks that the src package under test is the one in the tree that holds these tests."""

import sys
from pathlib import Path

# Import src from the tree that holds this file, ahead of anything else on sys.path.
TREE_ROOT = Path(__file__).resolve().parents[1]
if sys.path[:1] != [str(TREE_ROOT)]:
    sys.path.insert(0, str(TREE_ROOT))

import src  # noqa: E402
from src.models import pipeline_common, pipeline_onehot  # noqa: E402


def test_src_package_is_imported_from_the_tree_of_this_run():
    package_root = TREE_ROOT / "src"
    for module in (src, pipeline_common, pipeline_onehot):
        assert Path(module.__file__).resolve().is_relative_to(package_root), module.__name__
