"""Run commands of the simulated scorecard: cut points, grades and gate, distributions and limits, worked examples.

Every command reads the cells from ``src.config``, compares them with the committed tokens of the PHASE 6 contract at
HEAD and refuses when a cell is unset, a token is absent or the two differ. The out-of-fold file of the calibration run
is read only after its run manifest is found among the SHA-256 values of the lock row of the PHASE 4 contract and the
file matches the digest that manifest lists. Outputs and a run manifest are written once under
``<artifacts root>/phase6/step-6-3/<run id>``; only status lines and SHA-256 values are printed, never a value.
"""

from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path

import numpy as np
import pyarrow as pa
import pyarrow.parquet as pq

from src.explain import development_rows as guard
from src.explain import reason_codes, tree_shap
from src.explain.locked_model import (ExplanationRefused, committed_files, decision_rows, load_locked_entry,
                                      phase5_tokens, sha256_bytes)
from src.explain.runs import example_positions
from src.models import artifacts, opening
from src.scoring import assessment, grades, limit, score
from src.scoring.assessment import Cells
from src.scoring.score import ScoringRefused

CONTRACT = "plans/260925-roadmap-phase-0-10/execution-contract-phase-6.md"
PROTOCOL = "plans/260925-roadmap-phase-0-10/protocol-phase-6.md"
PROTOCOL_ROW = "OD-P6-2"
LOCK_ROW = opening.LOCK_ROW
D2_MANIFEST = Path("phase4", "step-4-3", "step43-calibration-01", "run-manifest.json")
D2_FILE = "xgboost-T/calibrated-oof.parquet"
D2_RUN_KIND = "calibration-run"
LABEL = "label"
BOUNDARY_COLUMNS = ("row_position", "fold", "probability")
GRADE_COLUMNS = ("row_position", "fold", LABEL, "probability")
BOUNDARIES, GRADES, DISTRIBUTION, EXAMPLES, D2_CHECK = "boundaries", "grades", "distribution", "examples", "d2-check"
KINDS = (BOUNDARIES, GRADES, DISTRIBUTION, EXAMPLES)
PHASE_DIRECTORY, STEP = "phase6", "step-6-3"
RUN_ID = re.compile(r"step63-(boundaries|grades|distribution|examples)-[0-9]{2}")
RESULTS_NAME, BANDS_NAME = "results.json", "score_bands.json"
RUN_KIND = "phase6-scoring"
DECIMALS = 4
NOT_SHOWN = "income-based, amount not shown"

_NUMBER = r"-?[0-9]+(?:\.[0-9]+)?(?:[eE][-+]?[0-9]+)?"
_NUM = f"({_NUMBER})"
_LIST = f"({_NUMBER}(?:, {_NUMBER})*)"
_HEX = re.compile(r"(?<![0-9a-f])[0-9a-f]{64}(?![0-9a-f])")
_REGISTER_SHA = re.compile(r"SHA-256 ([0-9a-f]{64})")
AG_TOKEN = ("[AG-P6-0:", re.compile(r"\[AG-P6-0: OWNER-APPROVED; PROTOCOL: VERSION 1\]"))
SCORE_CELLS, GRADE_CELLS, LIMIT_CELLS, CUT_POINTS, MERGED_GRADES = (
    "score_cells", "grade_cells", "limit_cells", "cut_points", "merged_grades")
# Each token is accepted only in its full form, with OWNER-APPROVED right after the token name.
TOKENS = {
    SCORE_CELLS: ("[P6 SCORE CELLS:", re.compile(
        rf"\[P6 SCORE CELLS: OWNER-APPROVED; PDO: {_NUM}; ANCHOR-SCORE: {_NUM}; ANCHOR-ODDS: {_NUM}; "
        rf"DECIMALS: ([0-9]+); RANGE: {_NUM}, {_NUM}\]")),
    GRADE_CELLS: ("[P6 GRADE CELLS:", re.compile(
        rf"\[P6 GRADE CELLS: OWNER-APPROVED; N-GRADES: ([0-9]+); QUANTILES: {_LIST}; MIN-GRADES: ([0-9]+)\]")),
    LIMIT_CELLS: ("[P6 LIMIT CELLS:", re.compile(
        rf"\[P6 LIMIT CELLS: OWNER-APPROVED; CAPS: {_LIST}; MULTIPLES: {_LIST}; INCOME-FIELD: ([A-Za-z0-9_]+); "
        rf"NO-LIMIT: (NONE|G[0-9]+(?:, G[0-9]+)*); UNIT: {_NUM}; MISSING-INCOME: (zero|fixed|exclude); "
        rf"MISSING-INCOME-AMOUNT: (NONE|{_NUMBER})\]")),
    CUT_POINTS: ("[P6 CUT POINTS:", re.compile(
        rf"\[P6 CUT POINTS: OWNER-APPROVED; RUN: (step63-boundaries-[0-9]{{2}}); CUTS: {_LIST}\]")),
    MERGED_GRADES: ("[P6 MERGED GRADES:", re.compile(
        r"\[P6 MERGED GRADES: OWNER-APPROVED; RUN: (step63-grades-[0-9]{2}); "
        r"MAP: ([0-9]+:[0-9]+(?:, [0-9]+:[0-9]+)*)\]")),
}
CONFIG_NAMES = {
    "pdo": "SCORE_PDO", "anchor_score": "SCORE_ANCHOR_SCORE", "anchor_odds": "SCORE_ANCHOR_ODDS",
    "decimals": "SCORE_DECIMALS", "score_low": "SCORE_LOW", "score_high": "SCORE_HIGH", "n_grades": "GRADE_COUNT",
    "quantiles": "GRADE_QUANTILES", "caps": "LIMIT_CAPS", "multiples": "LIMIT_MULTIPLES",
    "income_field": "LIMIT_INCOME_FIELD", "no_limit_grades": "LIMIT_NO_LIMIT_GRADES", "limit_unit": "LIMIT_UNIT",
    "missing_income_rule": "LIMIT_MISSING_INCOME", "missing_income_amount": "LIMIT_MISSING_INCOME_AMOUNT",
    "min_grades": "GRADE_MIN_COUNT",
}


def _numbers(text) -> tuple:
    return tuple(float(item) for item in text.split(", "))


def phase6_tokens(repository_root) -> dict:
    """Return the committed tokens of the PHASE 6 contract at HEAD; a malformed or repeated token refuses.

    The protocol at HEAD must have the SHA-256 written in its register row with the AG-P6-0 token. A token not yet
    committed is None.
    """
    state = committed_files(repository_root, (CONTRACT, PROTOCOL))
    rows = decision_rows(state["files"][CONTRACT])
    cells = [cell for code, cell in rows if code == PROTOCOL_ROW]
    register = _REGISTER_SHA.findall(cells[0]) if len(cells) == 1 else []
    if opening.row_token(rows, PROTOCOL_ROW, AG_TOKEN) is None or len(register) != 1:
        raise ScoringRefused(["protocol-register-row-missing-or-malformed"])
    if sha256_bytes(state["files"][PROTOCOL]) != register[0]:
        raise ScoringRefused(["phase6-protocol-differs-from-the-register"])
    found = {}
    for name, token in TOKENS.items():
        found[name] = opening.unique_token(rows, token)
        if found[name] is None and any(token[0] in cell for _, cell in rows):
            raise ScoringRefused([f"{name.replace('_', '-')}-token-malformed-or-repeated"])
    tokens = {"commit": state["commit"], CUT_POINTS: None, MERGED_GRADES: None, "cells": None}
    if found[CUT_POINTS] is not None:
        tokens[CUT_POINTS] = {"run": found[CUT_POINTS][0], "cuts": _numbers(found[CUT_POINTS][1])}
    if found[MERGED_GRADES] is not None:
        pairs = [item.split(":") for item in found[MERGED_GRADES][1].split(", ")]
        tokens[MERGED_GRADES] = {"run": found[MERGED_GRADES][0], "map": {int(a): int(b) for a, b in pairs}}
    missing = [name for name in (SCORE_CELLS, GRADE_CELLS, LIMIT_CELLS) if found[name] is None]
    tokens["missing"] = [f"{name.replace('_', '-')}-token-missing" for name in missing]
    if not missing:
        pdo, anchor, odds, decimals, low, high = found[SCORE_CELLS]
        n_grades, quantiles, min_grades = found[GRADE_CELLS]
        caps, multiples, income, no_limit, unit, rule, amount = found[LIMIT_CELLS]
        tokens["cells"] = Cells(
            pdo=float(pdo), anchor_score=float(anchor), anchor_odds=float(odds), decimals=int(decimals),
            score_low=float(low), score_high=float(high), n_grades=int(n_grades), quantiles=_numbers(quantiles),
            caps=_numbers(caps), multiples=_numbers(multiples), income_field=income,
            no_limit_grades=() if no_limit == "NONE" else tuple(no_limit.split(", ")), limit_unit=float(unit),
            missing_income_rule=rule, missing_income_amount=None if amount == "NONE" else float(amount),
            min_grades=int(min_grades))
    return tokens


def config_cells(source=None) -> Cells:
    """Return the cells written in ``source`` (``src.config`` by default); a name not present counts as unset."""
    if source is None:
        from src import config as source
    return Cells(**{field: getattr(source, name, None) for field, name in CONFIG_NAMES.items()})


def _normalised(value):
    if isinstance(value, (bool, np.bool_)) or value is None or isinstance(value, str):
        return value
    if isinstance(value, (tuple, list)):
        return tuple(_normalised(item) for item in value)
    if isinstance(value, (int, float, np.integer, np.floating)):
        return float(value)
    return value


def compare_with_tokens(cells, tokens) -> Cells:
    """Return the cells after checking them and their equality with the committed tokens, cell by cell."""
    assessment.validate_cells(cells)
    if tokens["missing"]:
        raise ScoringRefused(tokens["missing"])
    differing = []
    for field, cell in assessment.CELL_OF_FIELD.items():
        reason = f"cell-{cell}-differs"
        if _normalised(getattr(cells, field)) != _normalised(getattr(tokens["cells"], field)) and reason not in differing:
            differing.append(reason)
    if differing:
        raise ScoringRefused(differing)
    return cells


def committed_cut_points(source, tokens) -> tuple:
    """Return the cut points written in the configuration after checking them against their committed token."""
    written = getattr(source, "SCORE_CUT_POINTS", None)
    if written is None:
        raise ScoringRefused(["cut-points-unset"])
    if tokens[CUT_POINTS] is None:
        raise ScoringRefused(["cut-points-token-missing"])
    cuts = grades.check_cut_points(written)
    if _normalised(cuts) != _normalised(tokens[CUT_POINTS]["cuts"]):
        raise ScoringRefused(["cut-points-differ"])
    return cuts


def committed_grade_map(source, tokens):
    """Return the merged-grade map of the configuration, or None, after checking it against its committed token."""
    written = getattr(source, "SCORE_MERGED_GRADE_MAP", None)
    committed = None if tokens[MERGED_GRADES] is None else tokens[MERGED_GRADES]["map"]
    if written is None and committed is None:
        return None
    if written is None or committed is None or not isinstance(written, dict):
        raise ScoringRefused(["merged-grade-map-differs"])
    if {int(k): int(v) for k, v in written.items()} != committed:
        raise ScoringRefused(["merged-grade-map-differs"])
    return committed


def merged_cut_points(cut_points, old_to_new) -> tuple:
    """Return the cut points that remain after the merges of ``old_to_new``."""
    cuts = grades.check_cut_points(cut_points)
    n = len(cuts) + 1
    if old_to_new is None:
        return cuts
    new = [old_to_new.get(old) for old in range(1, n + 1)]
    if (sorted(old_to_new) != list(range(1, n + 1)) or new[0] != 1
            or any(b - a not in (0, 1) for a, b in zip(new, new[1:]))):
        raise ScoringRefused(["merged-grade-map-malformed"])
    return tuple(cuts[old - 1] for old in range(1, n) if new[old - 1] != new[old])


def lock_row_hashes(repository_root) -> set:
    """Return the set of 64-hex strings of the lock row of the PHASE 4 contract at HEAD; the row is never printed."""
    data = committed_files(repository_root, (opening.CONTRACT_PATH,))["files"][opening.CONTRACT_PATH]
    cells = [cell for code, cell in decision_rows(data) if code == LOCK_ROW]
    if len(cells) != 1:
        raise ScoringRefused(["lock-row-missing-or-repeated"])
    return set(_HEX.findall(cells[0]))


def checked_d2(repository_root, artifacts_root) -> bytes:
    """Return the bytes of the out-of-fold file after the run-manifest check and the file check pass."""
    manifest_path = Path(artifacts_root) / D2_MANIFEST
    if manifest_path.is_symlink() or not manifest_path.is_file():
        raise ScoringRefused(["d2-manifest-missing"])
    data = manifest_path.read_bytes()
    if sha256_bytes(data) not in lock_row_hashes(repository_root):
        raise ScoringRefused(["d2-manifest-not-in-the-lock-row"])
    try:
        manifest = json.loads(data.decode("utf-8"))
    except (UnicodeDecodeError, ValueError):
        raise ScoringRefused(["d2-manifest-malformed"]) from None
    if not isinstance(manifest, dict) or manifest.get("run_kind") != D2_RUN_KIND or not isinstance(
            manifest.get("files"), dict):
        raise ScoringRefused(["d2-manifest-malformed"])
    digest = manifest["files"].get(D2_FILE)
    if not isinstance(digest, str) or not _HEX.fullmatch(digest):
        raise ScoringRefused(["d2-manifest-does-not-list-the-file"])
    path = manifest_path.parent / D2_FILE
    if path.is_symlink() or not path.is_file():
        raise ScoringRefused(["d2-file-missing"])
    content = path.read_bytes()
    if sha256_bytes(content) != digest:
        raise ScoringRefused(["d2-file-differs"])
    return content


def read_d2(content, columns, *, allow_label) -> dict:
    """Return the listed columns of the out-of-fold file as arrays; the label column refuses unless allowed."""
    columns = list(columns)
    if LABEL in columns and not allow_label:
        raise ScoringRefused(["label-column-requested"])
    table = pq.read_table(pa.BufferReader(content), columns=columns)
    if table.column_names != columns:
        raise ScoringRefused(["d2-columns-differ"])
    return {name: table.column(name).to_numpy() for name in columns}


def run_directory(artifacts_root, run_id, kind) -> Path:
    found = RUN_ID.fullmatch(run_id or "")
    if found is None or found.group(1) != kind:
        raise ScoringRefused(["run-id-malformed"])
    directory = Path(artifacts_root) / PHASE_DIRECTORY / STEP / run_id
    if directory.exists():
        raise ScoringRefused(["run-directory-exists"])
    return directory


def _rounded(value):
    if isinstance(value, dict):
        return {key: _rounded(item) for key, item in value.items()}
    if isinstance(value, (list, tuple)):
        return [_rounded(item) for item in value]
    if isinstance(value, (float, np.floating)):
        return round(float(value), DECIMALS)
    return value


def _formula(cells) -> dict:
    return {"pdo": cells.pdo, "anchor_score": cells.anchor_score, "anchor_odds": cells.anchor_odds}


def _renumbered(grade, old_to_new) -> np.ndarray:
    return grade if old_to_new is None else np.asarray([old_to_new[int(g)] for g in grade], dtype=np.int64)


def _per_fold_monotone(grade, labels, folds, n_grades) -> list:
    result = []
    for fold in artifacts.FOLDS:
        rows = folds == fold
        try:
            rates = grades.bad_rates(grade[rows], labels[rows], n_grades=n_grades)
        except ScoringRefused:
            result.append(None)
            continue
        result.append(bool((np.diff(rates) < 0).all()))
    return result


def _development_rows(repository_root, entry, income_field, reader):
    columns = opening.predictor_columns(entry.fitted["preprocessing"])
    if income_field not in columns:
        columns = [*columns, income_field]
    split_sha256 = guard.committed_split_sha256(repository_root)
    feature_path, feature_sha256 = guard.committed_feature_file(repository_root)
    development = guard.development_identifiers(repository_root, split_sha256)
    identifiers = guard.checked_request(development, development)
    return guard.development_feature_rows(feature_path, feature_sha256, identifiers, columns, reader=reader)


def _limit_parameters(cells, old_to_new) -> dict:
    if old_to_new is None:
        return {"caps": tuple(cells.caps), "multiples": tuple(cells.multiples),
                "no_limit_grades": tuple(cells.no_limit_grades)}
    return limit.merged_parameters(old_to_new, caps=list(cells.caps), multiples=list(cells.multiples),
                                   no_limit_grades=list(cells.no_limit_grades))


def _shown_limit(value, excluded, grade_index, parameters) -> object:
    if excluded:
        return "excluded: " + limit.EXCLUDED_REASON
    names = grades.grade_names(len(parameters["caps"]))
    if value == 0.0 or value == parameters["caps"][grade_index] or names[grade_index] in parameters["no_limit_grades"]:
        return value
    return NOT_SHOWN


def _example(row, decimals, parameters) -> dict:
    shown = row["shown"]
    grade_index = int(row["grade"][1:]) - 1
    lines = {"score": score.from_units(shown["score"], decimals=decimals),
             "base": score.from_units(shown["base"], decimals=decimals),
             "features": [{"feature": name, "points": score.from_units(units, decimals=decimals)}
                          for name, units in shown["features"]],
             "other": None if shown["other"] is None else score.from_units(shown["other"], decimals=decimals),
             "approximate": shown["approximate"]}
    return {**lines, "grade": row["grade"],
            "limit": _shown_limit(row["limit"], row["limit_excluded"], grade_index, parameters)}


def run(kind, repository_root, artifacts_root, run_id, *, refit_manifest_path=None, calibrator_path=None,
        config_source=None, reader=None) -> dict:
    """Run one command and write its outputs once; return the status, the manifest SHA-256, the record and manifest."""
    if kind not in KINDS:
        raise ScoringRefused(["unknown-run-kind"])
    directory = run_directory(artifacts_root, run_id, kind)
    if config_source is None:
        from src import config as config_source
    tokens = phase6_tokens(repository_root)
    cells = compare_with_tokens(config_cells(config_source), tokens)
    formula = _formula(cells)
    files, columns_read = {}, None
    if kind in (BOUNDARIES, GRADES):
        columns_read = list(BOUNDARY_COLUMNS if kind == BOUNDARIES else GRADE_COLUMNS)
        d2 = read_d2(checked_d2(repository_root, artifacts_root), columns_read, allow_label=kind == GRADES)
        scores = score.score_from_pd(d2["probability"], **formula)
    if kind == BOUNDARIES:
        cuts = grades.boundaries(scores, quantiles=cells.quantiles)
        record = {"cut_points": list(cuts),
                  "cut_points_outside_range": [bool(c < cells.score_low or c > cells.score_high) for c in cuts]}
    elif kind == GRADES:
        cuts = committed_cut_points(config_source, tokens)
        if len(cuts) + 1 != cells.n_grades:
            raise ScoringRefused(["cut-points-differ-from-the-grade-count"])
        labels = d2[LABEL].astype(np.int64)
        merged = grades.monotone_merge(grades.assign_grades(scores, cut_points=cuts), labels, cut_points=cuts,
                                       min_grades=cells.min_grades)
        final = _renumbered(grades.assign_grades(scores, cut_points=cuts), merged["old_to_new"])
        n_final = len(merged["cut_points"]) + 1
        record = {
            "gate": grades.gate_line(merged["merges"]), "merges": merged["merges"],
            "old_to_new": {str(k): v for k, v in sorted(merged["old_to_new"].items())},
            "cut_points": list(merged["cut_points"]), "bad_rates": list(merged["bad_rates"]),
            "lift": grades.lift(merged["bad_rates"], float(labels.mean())).tolist(),
            "shares": grades.shares(final, n_grades=n_final).tolist(),
            "per_fold_monotone": _per_fold_monotone(final, labels, d2["fold"], n_final),
        }
    else:
        old_to_new = committed_grade_map(config_source, tokens)
        cuts = merged_cut_points(committed_cut_points(config_source, tokens), old_to_new)
        if old_to_new is None and len(cuts) + 1 != cells.n_grades:
            raise ScoringRefused(["cut-points-differ-from-the-grade-count"])
        parameters = _limit_parameters(cells, old_to_new)
        entry = load_locked_entry(repository_root, refit_manifest_path, calibrator_path)
        rows = _development_rows(repository_root, entry, cells.income_field, reader)
        value = tree_shap.production_value(entry, rows)
        income = rows[cells.income_field].to_numpy(dtype=np.float64)
        if kind == DISTRIBUTION:
            columns_read = list(BOUNDARY_COLUMNS)
            d2 = read_d2(checked_d2(repository_root, artifacts_root), columns_read, allow_label=False)
            d1_scores = score.score_from_log_odds(value, **formula)
            d2_scores = score.score_from_pd(d2["probability"], **formula)
            n_final = len(cuts) + 1
            d1_grades = grades.assign_grades(d1_scores, cut_points=cuts)
            limits = limit.limits(d1_grades, income, caps=list(parameters["caps"]),
                                  multiples=list(parameters["multiples"]),
                                  no_limit_grades=list(parameters["no_limit_grades"]), unit=cells.limit_unit,
                                  missing_income_rule=cells.missing_income_rule,
                                  missing_income_amount=cells.missing_income_amount)
            band = {"score_low": cells.score_low, "score_high": cells.score_high}
            record = {"d1": score.distribution(d1_scores, **band), "d2": score.distribution(d2_scores, **band),
                      "d1_grade_shares": grades.shares(d1_grades, n_grades=n_final).tolist(),
                      "d1_excluded_share": float(limits["excluded"].mean()),
                      "d1_limits": list(limit.limit_summary(limits["limits"], d1_grades, n_grades=n_final))}
            bands = artifacts.canonical_json(assessment.score_bands(cells, cut_points=cuts, merged_map=old_to_new))
            files[BANDS_NAME] = bands
        else:
            p5 = phase5_tokens(repository_root)
            if p5["tau"] is None:
                raise ScoringRefused(["tau-token-missing"])
            positions = example_positions(1.0 / (1.0 + np.exp(-value)))
            chosen_rows = rows.iloc[positions].reset_index(drop=True)
            result = tree_shap.explain_rows(entry, chosen_rows, tau=p5["tau"])
            chosen = []
            for index in range(len(positions)):
                codes = reason_codes.reason_codes(entry, result["names"], result["parts"][index], result["names"],
                                                  p5["k"])
                chosen.append([(code["feature"], code["contribution"]) for code in codes])
            assessed = assessment.assess(result["value"], result["base"], chosen, income[positions], cells=cells,
                                         cut_points=cuts, old_to_new=old_to_new)
            record = {"examples": [_example(row, cells.decimals, parameters) for row in assessed["rows"]]}
    # Cut points keep their full binary value, since they are written into the configuration; the rest is rounded.
    record = record if kind == BOUNDARIES else _rounded(record)
    payloads = {RESULTS_NAME: artifacts.canonical_json(record), **files}
    directory.mkdir(parents=True)
    written = {}
    for name, data in payloads.items():
        with open(directory / name, "xb") as handle:
            handle.write(data)
        written[name] = sha256_bytes(data)
    manifest = {"run_kind": RUN_KIND, "kind": kind, "run_id": run_id, "code_commit": tokens["commit"],
                "columns_read": columns_read, "files": written}
    return {"status": "completed", "manifest_sha256": artifacts.write_run_manifest(directory, manifest),
            "record": record, "manifest": manifest}


def d2_check(repository_root, artifacts_root) -> str:
    """Return ``equal`` when the run manifest and the out-of-fold file pass their checks; otherwise refuse."""
    checked_d2(repository_root, artifacts_root)
    return "equal"


def main(argv=None) -> int:
    """Run one command and print its status line; return 0 when it completed and 2 otherwise."""
    parser = argparse.ArgumentParser(prog="scoring_runs", description="Runs of the simulated scorecard.")
    commands = parser.add_subparsers(dest="command", required=True)
    for name in (*KINDS, D2_CHECK):
        command = commands.add_parser(name)
        command.add_argument("--repository-root", required=True, type=Path)
        command.add_argument("--artifacts-root", required=True, type=Path)
        if name != D2_CHECK:
            command.add_argument("--run-id", required=True)
        if name in (DISTRIBUTION, EXAMPLES):
            command.add_argument("--refit-manifest", required=True, type=Path)
            command.add_argument("--calibrator", required=True, type=Path)
    arguments = parser.parse_args(argv)
    try:
        if arguments.command == D2_CHECK:
            print("d2: " + d2_check(arguments.repository_root, arguments.artifacts_root))
            return 0
        outcome = run(arguments.command, arguments.repository_root, arguments.artifacts_root, arguments.run_id,
                      refit_manifest_path=getattr(arguments, "refit_manifest", None),
                      calibrator_path=getattr(arguments, "calibrator", None))
    except (ScoringRefused, ExplanationRefused, opening.OpeningRefused) as refused:
        print(f"REFUSED: {refused}")
        return 2
    except Exception as error:  # noqa: BLE001
        # Only the type is shown: the message of an error raised while a file is parsed could quote a value.
        print(f"ERROR: {type(error).__name__}")
        return 2
    print(f"{arguments.command}: {outcome['status']}; manifest SHA-256 {outcome['manifest_sha256']}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
