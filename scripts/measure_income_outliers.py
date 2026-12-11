"""Shares of extreme and of missing incomes on the Development rows of the feature table.

The run is bound to the commit given as an argument: it refuses when HEAD differs, when the tracked tree is dirty, or
when a loaded code file or the intake evidence file differs from its blob at the commit. The input is fixed and takes
no path argument: the feature table is read only when its bytes have the SHA-256 that the committed intake evidence
records, and its rows must be exactly the members of the Development part. The screen shows check names and three
shares with four decimals, never an amount, a quartile, a fence or a count; no file is written.
"""

from __future__ import annotations

import argparse
import importlib.util
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

import numpy as np  # noqa: E402

CODE_FILES = {"run_script": "scripts/measure_income_outliers.py", "audit_script": "scripts/run_fairness_audit.py",
              "intake_script": "scripts/phase3_intake.py"}
ID_COLUMN = "SK_ID_CURR"
INCOME_COLUMN = "AMT_INCOME_TOTAL"
QUARTILES = (0.25, 0.75)
QUARTILE_METHOD = "linear"
FENCE_FACTORS = (1.5, 3.0)
DECIMALS = 4


def _load(name):
    # Loaded by file path: the scripts folder is not a package. The module is registered because its dataclasses
    # resolve their annotations through sys.modules.
    path = ROOT / CODE_FILES[name]
    spec = importlib.util.spec_from_file_location(path.stem, path)
    module = importlib.util.module_from_spec(spec)
    sys.modules[path.stem] = module
    spec.loader.exec_module(module)
    return module


audit = _load("audit_script")
intake = _load("intake_script")
RunRefused = audit.RunRefused


def loaded_code() -> dict:
    """Return the path of each code file this process runs, keyed as in ``CODE_FILES``."""
    return {"run_script": Path(__file__).resolve(), "audit_script": Path(audit.__file__).resolve(),
            "intake_script": Path(intake.__file__).resolve()}


def code_bytes(root, paths) -> dict:
    """Return the bytes of each loaded code file keyed by its path relative to ``root``; a file loaded from elsewhere
    refuses."""
    repository = Path(root).resolve()
    if any(Path(paths[name]).resolve() != repository / relative for name, relative in CODE_FILES.items()):
        raise RunRefused(["repository-root-differs-from-the-loaded-code"])
    return {relative: Path(paths[name]).read_bytes() for name, relative in CODE_FILES.items()}


def recorded_hashes(evidence) -> dict:
    """Return the SHA-256 of the feature table and of the split file that a complete intake evidence records.

    Each file needs exactly one row, marked as equal, whose pinned and recomputed values are the same SHA-256.
    """
    try:
        complete = evidence["run"]["status"] == "COMPLETE"
        rows = [(row["path"], row["result"], row["pinned_sha256"], row["recomputed_sha256"])
                for row in evidence["pins"]]
    except (KeyError, TypeError):
        raise RunRefused(["input-record-malformed"]) from None
    if not complete:
        raise RunRefused(["input-record-incomplete"])
    found = {}
    for path in (intake.FEATURE_TABLE, intake.SPLITS):
        matches = [row[1:] for row in rows if row[0] == path]
        if len(matches) != 1:
            raise RunRefused(["input-record-without-the-hash"])
        result, pinned, recomputed = matches[0]
        if result != "EQUAL" or pinned != recomputed or not audit._is_sha(pinned):
            raise RunRefused(["input-record-without-the-hash"])
        found[path] = pinned
    return found


def development_incomes(root, hashes, loader) -> np.ndarray:
    """Return the incomes of the Development rows, NaN where missing, after the hash and the membership checks."""
    opener = intake.Opener(intake.Layout(root=Path(root)))
    try:
        member_ids, folds = opener.load_membership(loader, hashes[intake.SPLITS])
    except intake.Stop:
        raise RunRefused(["development-members-refused"]) from None
    try:
        table = opener.read_feature_table([ID_COLUMN, INCOME_COLUMN], hashes[intake.FEATURE_TABLE])
    except intake.Stop:
        raise RunRefused(["feature-table-refused"]) from None
    checks = intake.identifier_checks(intake.column(table, ID_COLUMN), member_ids, folds)
    if any(check["result"] != intake.PASS for check in checks):
        raise RunRefused(["rows-are-not-the-development-part"])
    return intake.column(table, INCOME_COLUMN).to_numpy(dtype=np.float64, na_value=np.nan)


def shares(income) -> dict:
    """Return the unrounded shares of rows above each upper fence and of rows with a missing income.

    The quartiles use linear interpolation between the sorted non-missing incomes. A fence is the third quartile plus
    its factor times the interquartile range, and only a value strictly above it counts. The fence shares are of the
    rows with an income; the missing share is of all rows.
    """
    income = np.asarray(income, dtype=np.float64)
    missing = np.isnan(income)
    present = income[~missing]
    if present.size == 0:
        raise RunRefused(["no-row-with-an-income"])
    if np.isinf(present).any():
        raise RunRefused(["infinite-income"])
    first, third = np.quantile(present, QUARTILES, method=QUARTILE_METHOD)
    above = {factor: float((present > third + factor * (third - first)).mean()) for factor in FENCE_FACTORS}
    return {"above": above, "missing": float(missing.mean())}


def run(root, commit, loader=None, printer=print) -> None:
    """Check the code and the input, then print the three shares."""
    code = code_bytes(root, loaded_code())
    record = (Path(root) / intake.EVIDENCE).read_bytes()
    audit.committed_state(root, commit, {**code, intake.EVIDENCE: record})
    printer("commit: pass")
    hashes = recorded_hashes(json.loads(record.decode("utf-8")))
    printer("input-record: pass")
    income = development_incomes(root, hashes, intake.default_loader if loader is None else loader)
    printer("development-rows: pass")
    found = shares(income)
    for factor, share in found["above"].items():
        printer(f"share of rows with an income above the upper fence at {factor:g} IQR: {share:.{DECIMALS}f}")
    printer(f"share of all Development rows with a missing income: {found['missing']:.{DECIMALS}f}")


def main(argv=None, loader=None) -> int:
    """Run the measurement; return 0, or 2 when refused."""
    parser = argparse.ArgumentParser(prog="measure_income_outliers",
                                     description="Shares of extreme and missing incomes on the Development rows.")
    parser.add_argument("--commit", required=True)
    arguments = parser.parse_args(argv)
    try:
        run(ROOT, arguments.commit, loader=loader)
    except RunRefused as refusal:
        print(f"REFUSED: {refusal}")
        return 2
    except Exception as error:  # noqa: BLE001
        # Only the type is shown: the message of an error raised while a file is parsed could quote a value.
        print(f"ERROR: {type(error).__name__}")
        return 2
    return 0


if __name__ == "__main__":
    sys.exit(main())
