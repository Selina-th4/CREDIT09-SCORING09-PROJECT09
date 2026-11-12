"""Predictor-list builder: the configuration files of X, A, B and C, derived from configuration D and the frozen contract.

The frozen contract is read from the committed tree with ``git show main:<path>`` into memory and refused unless its
SHA-256 is the one given. Only its ``entries`` are accessed, and of each entry only its name, kind and ablation groups.
X is D without the three EXT_SOURCE predictors; A, B and C are the predictors of D that the contract tags with that
group. Every file is written once; the command prints the SHA-256 and the counts of each file, never a column name.
"""

from __future__ import annotations

import argparse
import json
import os
import subprocess
import sys
from pathlib import Path

from . import artifacts, runner
from . import pipeline_common as common

CONTRACT_PATH = "docs/evidence/15-quality-leakage-audit/feature_contract.json"
EXT_SOURCES = ("EXT_SOURCE_1", "EXT_SOURCE_2", "EXT_SOURCE_3")
TAGGED_CONFIGURATIONS = ("A", "B", "C")
CONFIGURATIONS = ("X", *TAGGED_CONFIGURATIONS)
PREDICTOR = "predictor"
GIT_PATH = "/usr/bin:/bin"
LIST_FIELDS = ("numeric_predictors", "string_predictors", "eligible_predictors")


class BuilderRefused(ValueError):
    """An input of the builder is missing, differs from its SHA-256 or breaks a check of the lists."""


def list_file_name(configuration) -> str:
    """Return the file name of the predictor lists of ``configuration``."""
    return f"configuration-{configuration.lower()}.json"


def read_contract(repository_root, expected_sha256) -> bytes:
    """Return the bytes of the frozen contract at ``main``, refused unless their SHA-256 is ``expected_sha256``."""
    environment = {"PATH": GIT_PATH, "GIT_CONFIG_NOSYSTEM": "1", "GIT_CONFIG_GLOBAL": os.devnull, "LC_ALL": "C"}
    result = subprocess.run(
        ["git", "-C", str(repository_root), "show", f"main:{CONTRACT_PATH}"], env=environment,
        stdin=subprocess.DEVNULL, capture_output=True, check=False,
    )
    if result.returncode != 0:
        raise BuilderRefused("the frozen contract cannot be read from main")
    if artifacts.sha256_bytes(result.stdout) != expected_sha256:
        raise BuilderRefused("the frozen contract differs from the SHA-256 given with it")
    return result.stdout


def allowed_view(contract) -> dict:
    """Return the part of the contract the builder uses: its entries, and no other key."""
    return {"entries": contract["entries"]}


def predictor_tags(view) -> dict:
    """Return the ablation groups of each predictor entry, by predictor name."""
    tags = {}
    for entry in view["entries"]:
        if entry["kind"] == PREDICTOR:
            tags[entry["name"]] = set(entry["ablation_groups"])
    return tags


def _subset(configuration, keep) -> dict:
    return {field: [name for name in configuration[field] if keep(name)] for field in LIST_FIELDS}


def _predictors(lists) -> set:
    return {*lists["numeric_predictors"], *lists["string_predictors"]}


def build_lists(configuration_d, tags) -> dict:
    """Return the predictor lists of X, A, B and C from configuration D and the contract's tags; raise on a failed check.

    X drops the three EXT_SOURCE predictors, which must all be in D, and lists them as excluded sources; A, B and C keep
    the predictors of D tagged with their group. A lies within B and C, B and C within D, each set is not empty and
    passes the column guard.
    """
    d_predictors = _predictors(configuration_d)
    if not set(EXT_SOURCES) <= d_predictors:
        raise BuilderRefused("configuration D does not hold the three EXT_SOURCE predictors")
    untagged = d_predictors - set(tags)
    if untagged:
        raise BuilderRefused("a predictor of configuration D has no entry in the contract")
    lists = {
        "X": {
            **_subset(configuration_d, lambda name: name not in EXT_SOURCES),
            "excluded_sources": sorted({*configuration_d["excluded_sources"], *EXT_SOURCES}),
        }
    }
    for group in TAGGED_CONFIGURATIONS:
        lists[group] = {
            **_subset(configuration_d, lambda name, group=group: group in tags[name]),
            "excluded_sources": list(configuration_d["excluded_sources"]),
        }
    sets = {name: _predictors(value) for name, value in lists.items()}
    if sets["X"] != d_predictors - set(EXT_SOURCES):
        raise BuilderRefused("X is not D without the three EXT_SOURCE predictors")
    if not (sets["A"] <= sets["B"] and sets["A"] <= sets["C"] and sets["B"] <= d_predictors and sets["C"] <= d_predictors):
        raise BuilderRefused("the sets are not nested as A within B and C, and B and C within D")
    for name, value in lists.items():
        if not sets[name]:
            raise BuilderRefused(f"the set of {name} is empty")
        common.check_predictor_columns(value["numeric_predictors"], value["string_predictors"], value["eligible_predictors"])
    return lists


def write_lists(directory, lists) -> dict:
    """Write each configuration file once in ``directory``, which must exist; return the SHA-256 of each by name."""
    directory = Path(directory)
    if not directory.is_dir():
        raise BuilderRefused("the output directory does not exist")
    written = {}
    for name in CONFIGURATIONS:
        payload = artifacts.canonical_json(lists[name])
        with open(directory / list_file_name(name), "xb") as handle:
            handle.write(payload)
        written[name] = artifacts.sha256_bytes(payload)
    return written


def main(argv=None) -> int:
    """Build the four predictor-list files and print, for each, its name, SHA-256 and counts; return 0, or 2 when refused."""
    parser = argparse.ArgumentParser(prog="predictor_lists", description="Build the predictor lists of X, A, B and C.")
    parser.add_argument("--repository-root", required=True, type=Path)
    parser.add_argument("--contract-sha256", required=True)
    parser.add_argument("--configuration-d", required=True, type=Path)
    parser.add_argument("--configuration-d-sha256", required=True)
    parser.add_argument("--output-directory", required=True, type=Path)
    arguments = parser.parse_args(argv)
    try:
        view = allowed_view(json.loads(read_contract(arguments.repository_root, arguments.contract_sha256)))
        configuration_d = runner.load_configuration(arguments.configuration_d, arguments.configuration_d_sha256)
        lists = build_lists(configuration_d, predictor_tags(view))
        written = write_lists(arguments.output_directory, lists)
    except (BuilderRefused, runner.LaunchRefused) as refusal:
        print(f"REFUSED: {refusal}")
        return 2
    except (OSError, ValueError, KeyError, TypeError) as error:
        # Only the type is shown: the message of a column-guard error names the columns.
        print(f"REFUSED: {type(error).__name__}")
        return 2
    print("CONTRACT: SHA-256 OK")
    for name in CONFIGURATIONS:
        counts = ", ".join(f"{field} {len(lists[name][field])}" for field in LIST_FIELDS)
        print(f"{list_file_name(name)}: SHA-256 {written[name]}; {counts}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
