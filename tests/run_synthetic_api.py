"""Serve the API on a fully synthetic world built in a new temporary folder, on the address of the API constants.

The world holds synthetic contracts, cells, label documents, profiles and a synthetic locked entry; no project data,
model or artifact is read. No test imports this file.
"""

from __future__ import annotations

import importlib.util
import sys
import tempfile
from pathlib import Path

TREE_ROOT = Path(__file__).resolve().parents[1]


def _synthetic_helper():
    # Loaded by file path, as the tests load it: the package ``tests`` is not importable by name.
    spec = importlib.util.spec_from_file_location("api_synthetic", Path(__file__).with_name("api_synthetic.py"))
    module = importlib.util.module_from_spec(spec)
    sys.modules["api_synthetic"] = module
    spec.loader.exec_module(module)
    return module


def main() -> int:
    """Build the synthetic world, start the service on it and return 0 when the server stops."""
    if sys.path[:1] != [str(TREE_ROOT)]:
        sys.path.insert(0, str(TREE_ROOT))
    import uvicorn

    from src.api.app import create_app
    from src.api.constants import HOST, PORT

    api = _synthetic_helper()
    world = api.world(Path(tempfile.mkdtemp(prefix="synthetic-api-")))
    app = create_app(repository_root=world["root"], config_source=world["config"],
                     refit_manifest_path=world["manifest"], calibrator_path=world["calibrator"],
                     goods_field=api.GOODS, comparison_fields=(api.CREDIT, api.GOODS))
    uvicorn.run(app, host=HOST, port=PORT, log_level="warning", access_log=False)
    return 0


if __name__ == "__main__":
    sys.exit(main())
