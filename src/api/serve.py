"""Serve the API on the locked entry: the loopback address only, the port of the API contract.

This is the one module that names the real configuration module and binds an address; no test imports it.
"""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

from src import config

from . import constants
from .app import create_app


def main(argv=None) -> int:
    """Start the service on the locked entry named by the three paths; return 0 when the server stops."""
    import uvicorn

    parser = argparse.ArgumentParser(prog="serve", description="Serve the simulated credit assessment API.")
    parser.add_argument("--repository-root", required=True, type=Path)
    parser.add_argument("--refit-manifest", required=True, type=Path)
    parser.add_argument("--calibrator", required=True, type=Path)
    arguments = parser.parse_args(argv)
    app = create_app(repository_root=arguments.repository_root, config_source=config,
                     refit_manifest_path=arguments.refit_manifest, calibrator_path=arguments.calibrator,
                     goods_field=constants.GOODS_FIELD, comparison_fields=constants.COMPARISON_FIELDS)
    uvicorn.run(app, host=constants.HOST, port=constants.PORT, log_level="warning", access_log=False)
    return 0


if __name__ == "__main__":
    sys.exit(main())
