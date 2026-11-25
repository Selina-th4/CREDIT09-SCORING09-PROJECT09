"""Run commands of What-if: the warning and hard ranges of the editable fields, and the check of the scoring path.

Every command reads the What-if cells from ``src.config`` and compares them with the committed tokens of the PHASE 7
contract at HEAD; a cell unset, a token absent or malformed, or a cell that differs from its token refuses. Development
rows are read through the Development-only guard with an explicit column list that never holds the label. Outputs and a
run manifest are written once under ``<artifacts root>/phase7/step-7-3/<run id>``; the ranges command prints only the
rounded ends and the check prints only ``equal`` or a reason per check.
"""

from __future__ import annotations

import argparse
import json
import math
import re
import sys
from decimal import Decimal, localcontext
from fractions import Fraction
from pathlib import Path

import numpy as np

from src import config
from src.explain import development_rows as guard
from src.explain import reason_codes, tree_shap, whatif
from src.explain.locked_model import (ExplanationRefused, committed_files, decision_rows, load_locked_entry,
                                      phase5_tokens, sha256_bytes)
from src.explain.whatif import WhatifCells, WhatifRefused
from src.models import artifacts, opening
from src.models.predictor_lists import CONTRACT_PATH as FEATURE_CONTRACT
from src.pipeline import scoring_runs
from src.scoring import assessment
from src.scoring.score import ScoringRefused

CONTRACT = "plans/260925-roadmap-phase-0-10/execution-contract-phase-7.md"
PROTOCOL = "plans/260925-roadmap-phase-0-10/protocol-phase-7.md"
PROTOCOL_ROW = "OD-P7-4"
AMENDMENT_TOKEN = ("[AMENDMENT:", re.compile(r"\[AMENDMENT: OWNER-APPROVED; PROTOCOL: VERSION 2\]"))
_REGISTER_SHA = re.compile(r"SHA-256 ([0-9a-f]{64})")
ID, LABEL = config.ID_COLUMN, config.TARGET_COLUMN
APPLICATION_TABLE = config.APPLICATION_TABLE
NON_PREDICTORS = (ID, LABEL, *config.FAIRNESS_ONLY_COLUMNS)
PHASE_DIRECTORY, STEP = "phase7", "step-7-3"
RANGES, CHECK = "ranges", "check"
W4_RUN_ID = "step73-whatif-ranges-01"
CHECK_RUN_ID = "step73-whatif-check-01"
RUN_ID = re.compile(r"step73-whatif-(ranges|check)-[0-9]{2}")
RANGES_NAME, CHECK_NAME = "ranges.json", "check.json"
RANGES_RUN_KIND, CHECK_RUN_KIND = "phase7-whatif-ranges", "phase7-whatif-check"
DOWN, UP = "down", "up"
EQUAL = "equal"

FIELD_CELLS, RANGE_RULE_CELLS, CROSS_FIELD_CELLS, CODE_CELLS, RANGE_ENDS = (
    "field_cells", "range_rule_cells", "cross_field_cells", "code_cells", "range_ends")
ROW_CHOICE = "row_choice"
REQUIRED = (FIELD_CELLS, RANGE_RULE_CELLS, CROSS_FIELD_CELLS, CODE_CELLS)


def _token(name):
    # Each token is accepted only in its full form, OWNER-APPROVED right after its name, then "; KEY: value" fields.
    return (f"[P7 {name}:", re.compile(rf"\[P7 {name}: OWNER-APPROVED((?:; [A-Z0-9_-]+: [^;\]]*)+)\]"))


TOKENS = {FIELD_CELLS: _token("FIELD CELLS"), RANGE_RULE_CELLS: _token("RANGE RULE CELLS"),
          CROSS_FIELD_CELLS: _token("CROSS-FIELD CELLS"), CODE_CELLS: _token("CODE CELLS"),
          RANGE_ENDS: _token("RANGE ENDS"), ROW_CHOICE: _token("ROW CHOICE CELLS")}
CONFIG_NAMES = {
    "editable": ("WHATIF_EDITABLE_FIELDS", "W-1"), "rules": ("WHATIF_STRUCTURAL_RULES", "W-3"),
    "levels": ("WHATIF_ALLOWED_LEVELS", "W-5"), "warning_rule": ("WHATIF_WARNING_RANGE_RULE", "W-4"),
    "hard_rule": ("WHATIF_HARD_RANGE_RULE", "W-2"), "cross": ("WHATIF_CROSS_FIELD_RULES", "W-6"),
    "refusals": ("WHATIF_REFUSAL_CODES", "W-7"), "warnings": ("WHATIF_WARNING_CODES", "W-7"),
}
END_NAMES = {"warning_ends": ("WHATIF_WARNING_RANGES", "W-4"), "hard_ends": ("WHATIF_HARD_RANGES", "W-2")}
ROW_CHOICE_NAME = ("WHATIF_CHECK_ROW_CHOICE", "W-8")
ROW_CHOICE_KEYS = {"run_id", "percentiles", "method", "tie", "rows"}
# The one supported row choice: linear percentiles, the first row on a tie, the rows whose identity edit passes.
ROW_CHOICE_METHOD = "linear"
TIE_WORDS = "first-in-split-record-order"
ROWS_WORDS = "identity-edit-passes-the-field-checks"
WARNING_RULE_KEYS = {"lower_level", "upper_level", "significant_digits", "quantile_method"}
HARD_RULE_KEYS = {"lower_factor", "upper_factor", "significant_digits"}


def _fields(text) -> list:
    return [tuple(item.split(": ", 1)) for item in text[2:].split("; ")]


def phase7_tokens(repository_root) -> dict:
    """Return the fields of the committed PHASE 7 tokens at HEAD; a malformed or repeated token refuses.

    The protocol at HEAD must have the SHA-256 written in its approval row with the amendment token. A token not yet
    committed is None, and the four tokens of the cells are listed as missing.
    """
    state = committed_files(repository_root, (CONTRACT, PROTOCOL))
    rows = decision_rows(state["files"][CONTRACT])
    cells = [cell for code, cell in rows if code == PROTOCOL_ROW]
    register = _REGISTER_SHA.findall(cells[0]) if len(cells) == 1 else []
    if opening.row_token(rows, PROTOCOL_ROW, AMENDMENT_TOKEN) is None or len(register) != 1:
        raise WhatifRefused(["protocol-register-row-missing-or-malformed"])
    if sha256_bytes(state["files"][PROTOCOL]) != register[0]:
        raise WhatifRefused(["phase7-protocol-differs-from-the-register"])
    tokens = {"commit": state["commit"]}
    for name, token in TOKENS.items():
        found = opening.unique_token(rows, token)
        if found is None and any(token[0] in cell for _, cell in rows):
            raise WhatifRefused([f"{name.replace('_', '-')}-token-malformed-or-repeated"])
        tokens[name] = None if found is None else _fields(found[0])
    tokens["missing"] = [f"{name.replace('_', '-')}-token-missing" for name in REQUIRED if tokens[name] is None]
    return tokens


def _is_number(value, kinds) -> bool:
    return not isinstance(value, (bool, np.bool_)) and isinstance(value, kinds)


def _text(value) -> str:
    return repr(value) if isinstance(value, (bool, int, float)) else str(value)


def _joined(values) -> str:
    return ", ".join(_text(value) for value in values)


def _type_reasons(cells) -> list:
    reasons = []
    editable = cells["editable"]
    if (not isinstance(editable, tuple) or not editable or len(set(editable)) != len(editable)
            or any(not isinstance(name, str) or not name for name in editable)):
        return ["cell-W-1-differs"]
    rules = cells["rules"]
    if not (isinstance(rules, dict) and set(rules) == set(editable) and all(
            isinstance(rule, dict) and set(rule) == {"integer", "sign"} and isinstance(rule["integer"], bool)
            and isinstance(rule["sign"], str) for rule in rules.values())):
        reasons.append("cell-W-3-differs")
    if not isinstance(cells["levels"], dict):
        reasons.append("cell-W-5-differs")
    rule = cells["warning_rule"]
    if not (isinstance(rule, dict) and set(rule) == WARNING_RULE_KEYS and _is_number(rule["lower_level"], float)
            and _is_number(rule["upper_level"], float) and _is_number(rule["significant_digits"], int)
            and isinstance(rule["quantile_method"], str)):
        reasons.append("cell-W-4-differs")
    rule = cells["hard_rule"]
    if not (isinstance(rule, dict) and set(rule) == HARD_RULE_KEYS and _is_number(rule["lower_factor"], (int, float))
            and _is_number(rule["upper_factor"], (int, float)) and _is_number(rule["significant_digits"], int)):
        reasons.append("cell-W-2-differs")
    cross = cells["cross"]
    if not (isinstance(cross, dict) and all(
            isinstance(name, str) and isinstance(item, dict) and set(item) == {"edited_field", "base_field"}
            and all(isinstance(value, str) for value in item.values()) for name, item in cross.items())):
        reasons.append("cell-W-6-differs")
    for name in ("refusals", "warnings"):
        codes = cells[name]
        if not (isinstance(codes, tuple) and len(set(codes)) == len(codes) and all(isinstance(c, str) for c in codes)):
            reasons.append("cell-W-7-differs")
    return reasons


def _expected(cells) -> dict:
    editable, rules, warning, hard = cells["editable"], cells["rules"], cells["warning_rule"], cells["hard_rule"]
    levels = cells["levels"]
    return {
        FIELD_CELLS: [("EDITABLE", _joined(editable), "W-1"),
                      ("INTEGER", _joined(rules[name]["integer"] for name in editable), "W-3"),
                      ("SIGN", _joined(rules[name]["sign"] for name in editable), "W-3"),
                      ("LEVELS", "NONE" if not levels else _joined(
                          f"{name}={'|'.join(values)}" for name, values in levels.items()), "W-5")],
        RANGE_RULE_CELLS: [("WARNING-LEVELS", _joined((warning["lower_level"], warning["upper_level"])), "W-4"),
                           ("WARNING-DIGITS", _text(warning["significant_digits"]), "W-4"),
                           ("QUANTILE-METHOD", warning["quantile_method"], "W-4"),
                           ("HARD-FACTORS", _joined((hard["lower_factor"], hard["upper_factor"])), "W-2"),
                           ("HARD-DIGITS", _text(hard["significant_digits"]), "W-2")],
        CROSS_FIELD_CELLS: [("RULES", _joined(cells["cross"]), "W-6"), *[
            (name.upper(), _joined((item["edited_field"], item["base_field"])), "W-6")
            for name, item in cells["cross"].items()]],
        CODE_CELLS: [("REFUSALS", _joined(cells["refusals"]), "W-7"),
                     ("WARNINGS", _joined(cells["warnings"]), "W-7")],
    }


def _end_reasons(cells, fields) -> list:
    reasons = []
    editable = cells["editable"]
    if fields is None:
        return ["range-ends-token-missing"]
    expected_keys = ["RUN", *editable]
    if [key for key, _ in fields] != expected_keys or not RUN_ID.fullmatch(dict(fields)["RUN"]):
        return ["range-ends-token-differs"]
    values = dict(fields)
    for key, cell in (("warning_ends", "W-4"), ("hard_ends", "W-2")):
        ends = cells[key]
        if not (isinstance(ends, dict) and set(ends) == set(editable) and all(
                isinstance(ends[name], tuple) and len(ends[name]) == 2
                and all(_is_number(end, float) for end in ends[name]) for name in editable)):
            reasons.append(f"cell-{cell}-differs")
            continue
        offset = 0 if key == "warning_ends" else 2
        for name in editable:
            texts = values[name].split(", ")
            try:
                committed = [float(Decimal(text)) for text in texts]
            except ArithmeticError:
                committed = None
            if committed is None or len(committed) != 4 or list(ends[name]) != committed[offset:offset + 2]:
                reasons.append(f"cell-{cell}-differs")
                break
    return reasons


def compare_whatif_cells(source, tokens, *, with_ends) -> dict:
    """Return the What-if cells of ``source`` after checking their types and their equality with the tokens.

    Each token field is rebuilt as text from the literals and compared with the committed text; with ``with_ends`` the
    ends of W-2 and W-4 are compared with the ends token too. Every reason found is carried together.
    """
    names = {**CONFIG_NAMES, **(END_NAMES if with_ends else {})}
    cells = {key: getattr(source, name, None) for key, (name, _) in names.items()}
    unset = []
    for key, (_, cell) in names.items():
        if cells[key] is None and f"cell-{cell}-unset" not in unset:
            unset.append(f"cell-{cell}-unset")
    if unset:
        raise WhatifRefused(unset)
    if tokens["missing"]:
        raise WhatifRefused(tokens["missing"])
    reasons = _type_reasons(cells)
    if not reasons:
        try:
            expected = _expected(cells)
        except (KeyError, TypeError):
            expected = None
            reasons.append("cell-W-3-differs")
        for token, items in (expected or {}).items():
            committed = tokens[token]
            if [key for key, _ in committed] != [key for key, _, _ in items]:
                reasons += [f"cell-{cell}-differs" for _, _, cell in items]
                continue
            for (_, text), (_, built, cell) in zip(committed, items):
                if text != built:
                    reasons.append(f"cell-{cell}-differs")
    if with_ends and not reasons:
        reasons += _end_reasons(cells, tokens[RANGE_ENDS])
    unique = [reason for index, reason in enumerate(reasons) if reason not in reasons[:index]]
    if unique:
        raise WhatifRefused(unique)
    if cells["refusals"] != whatif.REFUSAL_CODES or cells["warnings"] != whatif.warning_codes(cells["cross"]):
        raise WhatifRefused(["engine-codes-differ-from-W-7"])
    return cells


def compare_row_choice(source, tokens) -> dict:
    """Return the row-choice cell of ``source`` after checking its type and its equality with the committed token.

    The cell is a dict with a check run ID, a tuple of float percentiles and the words of the method, the tie rule and
    the rows; each token field is rebuilt as text and compared with the committed text. A cell equal to its token but
    naming a choice other than the supported one refuses, and so does a malformed percentile set.
    """
    name, cell = ROW_CHOICE_NAME
    value = getattr(source, name, None)
    if value is None:
        raise WhatifRefused([f"cell-{cell}-unset"])
    committed = tokens[ROW_CHOICE]
    if committed is None:
        raise WhatifRefused(["row-choice-token-missing"])
    typed = (isinstance(value, dict) and set(value) == ROW_CHOICE_KEYS
             and all(isinstance(value[key], str) for key in ("run_id", "method", "tie", "rows")))
    found = RUN_ID.fullmatch(value["run_id"]) if typed else None
    typed = (typed and found is not None and found.group(1) == CHECK and isinstance(value["percentiles"], tuple)
             and all(_is_number(item, float) for item in value["percentiles"]))
    if not typed:
        raise WhatifRefused([f"cell-{cell}-differs"])
    built = [("RUN", value["run_id"]), ("PERCENTILES", _joined(value["percentiles"])), ("METHOD", value["method"]),
             ("TIE", value["tie"]), ("ROWS", value["rows"])]
    if committed != built:
        raise WhatifRefused([f"cell-{cell}-differs"])
    if (value["method"], value["tie"], value["rows"]) != (ROW_CHOICE_METHOD, TIE_WORDS, ROWS_WORDS):
        raise WhatifRefused(["row-choice-cell-not-supported"])
    percentile_rule(value["percentiles"])
    return value


def _exponent(value) -> int:
    # The exponent e of the leading digit, 10 ** e <= |value| < 10 ** (e + 1), found on exact fractions.
    size = abs(value)
    e = len(str(size.numerator)) - len(str(size.denominator))
    while Fraction(10) ** e > size:
        e -= 1
    while Fraction(10) ** (e + 1) <= size:
        e += 1
    return e


def round_outward(value, digits, direction) -> Fraction:
    """Return ``value`` rounded down or up to ``digits`` significant digits, exactly from its binary or fraction value."""
    exact = Fraction(value)
    if exact == 0:
        return Fraction(0)
    quantum = Fraction(10) ** (_exponent(exact) - digits + 1)
    steps = math.floor(exact / quantum) if direction == DOWN else math.ceil(exact / quantum)
    return steps * quantum


def decimal_text(value) -> str:
    """Return the exact decimal text of a fraction whose denominator divides a power of ten."""
    with localcontext() as context:
        context.prec = 100
        return format(Decimal(value.numerator) / Decimal(value.denominator), "f")


def _valid_method(method) -> bool:
    try:
        np.quantile(np.asarray([0.0, 1.0]), 0.5, method=method)
    except (TypeError, ValueError):
        return False
    return True


def check_rules(warning_rule, hard_rule) -> None:
    """Refuse a quantile rule or a factor rule outside the validation of its cells."""
    reasons = []
    lower, upper = warning_rule["lower_level"], warning_rule["upper_level"]
    digits = warning_rule["significant_digits"]
    if not (0.0 < lower < upper < 1.0 and digits >= 1 and _valid_method(warning_rule["quantile_method"])):
        reasons.append("warning-rule-malformed")
    if not (hard_rule["lower_factor"] >= 1 and hard_rule["upper_factor"] >= 1 and hard_rule["significant_digits"] >= 1):
        reasons.append("hard-rule-malformed")
    if reasons:
        raise WhatifRefused(reasons)


def _allowed(end, rule) -> bool:
    return (not rule["integer"] or end.denominator == 1) and (rule["sign"] != "positive" or end > 0)


def w4_ranges(values, *, editable, rules, warning_rule, hard_rule) -> dict:
    """Return, per editable field, the rounded W-4 interval of its non-missing values and the W-2 interval from it.

    W-4 is the pair of quantiles at the two levels, rounded outward to the significant digits; W-2 divides the W-4
    lower end by the lower factor and multiplies the upper end by the upper factor, rounded outward. Only the ends are
    returned, as exact fractions.
    """
    check_rules(warning_rule, hard_rule)
    ends, reasons = {}, []
    for name in editable:
        data = np.asarray(values[name], dtype=np.float64)
        present = data[~np.isnan(data)]
        if present.size == 0:
            reasons.append(f"field-without-value: {name}")
            continue
        if not np.isfinite(present).all():
            reasons.append(f"value-not-finite: {name}")
            continue
        low, high = np.quantile(present, [warning_rule["lower_level"], warning_rule["upper_level"]],
                                method=warning_rule["quantile_method"])
        digits = warning_rule["significant_digits"]
        warning = (round_outward(float(low), digits, DOWN), round_outward(float(high), digits, UP))
        if not warning[0] < warning[1]:
            reasons.append(f"warning-interval-degenerate: {name}")
            continue
        digits = hard_rule["significant_digits"]
        hard = (round_outward(warning[0] / Fraction(hard_rule["lower_factor"]), digits, DOWN),
                round_outward(warning[1] * Fraction(hard_rule["upper_factor"]), digits, UP))
        if not (hard[0] <= warning[0] and warning[1] <= hard[1]):
            reasons.append(f"warning-interval-outside-the-hard-interval: {name}")
            continue
        if not all(_allowed(end, rules[name]) for end in (*warning, *hard)):
            reasons.append(f"end-not-allowed-by-W-3: {name}")
            continue
        ends[name] = {"warning": warning, "hard": hard}
    if reasons:
        raise WhatifRefused(reasons)
    return ends


def w4_columns(editable, label=LABEL) -> list:
    """Return the columns the ranges run reads besides the key; the label among them refuses."""
    if label in editable:
        raise WhatifRefused(["label-column-requested"])
    return list(editable)


def run_directory(artifacts_root, run_id, kind) -> Path:
    found = RUN_ID.fullmatch(run_id or "")
    if found is None or found.group(1) != kind:
        raise WhatifRefused(["run-id-malformed"])
    directory = Path(artifacts_root) / PHASE_DIRECTORY / STEP / run_id
    if directory.exists():
        raise WhatifRefused(["run-directory-exists"])
    return directory


def _development_rows(repository_root, columns, reader):
    if LABEL in columns:
        raise WhatifRefused(["label-column-requested"])
    split_sha256 = guard.committed_split_sha256(repository_root)
    feature_path, feature_sha256 = guard.committed_feature_file(repository_root)
    development = guard.development_identifiers(repository_root, split_sha256)
    identifiers = guard.checked_request(development, development)
    rows = guard.development_feature_rows(feature_path, feature_sha256, identifiers, columns, reader=reader)
    if LABEL in rows.columns:
        raise WhatifRefused(["label-column-present"])
    return rows


def _write_once(directory, name, payload, manifest) -> str:
    directory.mkdir(parents=True)
    with open(directory / name, "xb") as handle:
        handle.write(payload)
    return artifacts.write_run_manifest(directory, {**manifest, "files": {name: sha256_bytes(payload)}})


def w4_run(repository_root, artifacts_root, run_id=W4_RUN_ID, *, config_source=None, reader=None) -> dict:
    """Compute the rounded ends of W-4 and W-2 on the Development rows and write them once with a run manifest."""
    directory = run_directory(artifacts_root, run_id, RANGES)
    if config_source is None:
        config_source = config
    tokens = phase7_tokens(repository_root)
    cells = compare_whatif_cells(config_source, tokens, with_ends=False)
    columns = w4_columns(cells["editable"])
    rows = _development_rows(repository_root, columns, reader)
    values = {name: rows[name].to_numpy(dtype=np.float64, na_value=np.nan) for name in columns}
    ends = w4_ranges(values, editable=cells["editable"], rules=cells["rules"], warning_rule=cells["warning_rule"],
                     hard_rule=cells["hard_rule"])
    record = {name: {side: [decimal_text(end) for end in pair] for side, pair in item.items()}
              for name, item in ends.items()}
    manifest = {"run_kind": RANGES_RUN_KIND, "run_id": run_id, "code_commit": tokens["commit"],
                "columns_read": [ID, *columns]}
    manifest_sha256 = _write_once(directory, RANGES_NAME, artifacts.canonical_json(record), manifest)
    return {"status": "completed", "ends": record, "manifest_sha256": manifest_sha256,
            "manifest": {**manifest, "files": {RANGES_NAME: sha256_bytes(artifacts.canonical_json(record))}}}


def percentile_rule(percentiles):
    """Return a row-choice rule: the rows whose calibrated PD is closest to each percentile of the PD over the rows.

    Percentiles use linear interpolation; on a tie the first row in the order given is taken. The rule receives the
    identifiers and the calibrated log-odds only, never a label.
    """
    if (not isinstance(percentiles, tuple) or not percentiles
            or not all(_is_number(p, (int, float)) and 0.0 < p < 100.0 for p in percentiles)
            or any(b <= a for a, b in zip(percentiles, percentiles[1:]))):
        raise WhatifRefused(["row-choice-rule-malformed"])

    def choose(identifiers, log_odds) -> list:
        probability = 1.0 / (1.0 + np.exp(-np.asarray(log_odds, dtype=np.float64)))
        targets = np.percentile(probability, percentiles, method="linear")
        positions = [int(np.argmin(np.abs(probability - target))) for target in targets]
        if len(set(positions)) != len(positions):
            raise WhatifRefused(["row-choice-rows-repeated"])
        return positions

    return choose


def identity_eligible(rows, editable, rules, hard_ends) -> np.ndarray:
    """Return a mask of the rows whose identity edit passes the field checks of the engine.

    A row passes when every editable field is present and finite, integer where its rule says so, of the allowed sign
    and inside its closed hard interval. Only the editable columns are read.
    """
    mask = np.ones(len(rows), dtype=bool)
    for name in editable:
        if name not in rules or name not in hard_ends:
            raise WhatifRefused(["row-choice-field-not-numeric"])
        values = rows[name].to_numpy(dtype=np.float64, na_value=np.nan)
        rule, (low, high) = rules[name], hard_ends[name]
        with np.errstate(invalid="ignore"):
            passed = np.isfinite(values) & whatif.SIGNS[rule["sign"]](values) & (values >= low) & (values <= high)
            if rule["integer"]:
                passed &= values == np.floor(values)
        mask &= passed
    return mask


def feature_contract_entries(repository_root) -> list:
    """Return the entries of the frozen feature contract committed at HEAD; nothing else of it is used."""
    data = committed_files(repository_root, (FEATURE_CONTRACT,))["files"][FEATURE_CONTRACT]
    try:
        entries = json.loads(data.decode("utf-8"))["entries"]
    except (UnicodeDecodeError, ValueError, KeyError, TypeError):
        raise WhatifRefused(["feature-contract-malformed"]) from None
    if not isinstance(entries, list):
        raise WhatifRefused(["feature-contract-malformed"])
    return entries


def phase6_composition(entry, rows, *, income_field, tau, k, cells, cut_points, order=None) -> dict:
    """Return the PHASE 6 composition of ``rows``: ``explain_rows``, ``reason_codes`` and ``assess`` in that order.

    The order of the reason codes is the grouped names of the explanation unless ``order`` is given.
    """
    explanation = tree_shap.explain_rows(entry, rows, tau=tau)
    order = explanation["names"] if order is None else order
    codes, chosen = [], []
    for index in range(len(rows)):
        row_codes = reason_codes.reason_codes(entry, explanation["names"], explanation["parts"][index], order, k)
        codes.append(row_codes)
        chosen.append([(code["feature"], code["contribution"]) for code in row_codes])
    income = rows[income_field].to_numpy(dtype=np.float64)
    assessed = assessment.assess(explanation["value"], explanation["base"], chosen, income, cells=cells,
                                 cut_points=cut_points, old_to_new=None)
    return {"explanation": explanation, "reason_codes": codes, "assessed": assessed}


def same(a, b) -> bool:
    """Return whether two outputs are exactly equal, field by field; two missing floats count as equal."""
    if isinstance(a, np.ndarray) or isinstance(b, np.ndarray):
        a, b = np.asarray(a), np.asarray(b)
        return a.shape == b.shape and a.dtype == b.dtype and bool(np.array_equal(a, b, equal_nan=a.dtype.kind == "f"))
    if isinstance(a, dict) and isinstance(b, dict):
        return list(a) == list(b) and all(same(a[key], b[key]) for key in a)
    if isinstance(a, (list, tuple)) and isinstance(b, (list, tuple)):
        return type(a) is type(b) and len(a) == len(b) and all(same(x, y) for x, y in zip(a, b))
    if isinstance(a, float) and isinstance(b, float):
        return a == b or (math.isnan(a) and math.isnan(b))
    return type(a) is type(b) and a == b


def _check_lines(index, result, reference) -> tuple:
    if result["status"] != whatif.EVALUATED:
        reason = ", ".join(item["code"] for item in result["refusals"])
        return [f"row {index} base: {reason}", f"row {index} identity: {reason}"], False
    base_ok = same(result["base"], reference)
    if result["scenario"] is result["base"] or result["scenario"]["explanation"] is result["base"]["explanation"]:
        identity = "identity-returned-the-base"
    else:
        identity = EQUAL if same(result["scenario"], result["base"]) else "identity-differs-from-the-base"
    base = EQUAL if base_ok else "base-differs-from-the-scoring-composition"
    return [f"row {index} base: {base}", f"row {index} identity: {identity}"], base_ok and identity == EQUAL


def check_run(repository_root, artifacts_root, run_id=CHECK_RUN_ID, *, refit_manifest_path, calibrator_path, choose,
              config_source=None, reader=None) -> dict:
    """Check on the chosen Development rows that the What-if base equals the PHASE 6 composition and that the
    identity scenario equals the base; write the per-row lines once and return them with the total.

    ``choose`` ranges only over the rows whose identity edit passes the field checks, in the order of the rows read.
    """
    directory = run_directory(artifacts_root, run_id, CHECK)
    if config_source is None:
        config_source = config
    p6 = scoring_runs.phase6_tokens(repository_root)
    cells = scoring_runs.compare_with_tokens(scoring_runs.config_cells(config_source), p6)
    cuts = scoring_runs.committed_cut_points(config_source, p6)
    if scoring_runs.committed_grade_map(config_source, p6) is not None:
        raise WhatifRefused(["merged-grades-not-expected"])
    p5 = phase5_tokens(repository_root)
    if p5["tau"] is None:
        raise WhatifRefused(["tau-token-missing"])
    tokens = phase7_tokens(repository_root)
    w = compare_whatif_cells(config_source, tokens, with_ends=True)
    entry = load_locked_entry(repository_root, refit_manifest_path, calibrator_path)
    preprocessing = entry.fitted["preprocessing"]
    whatif_cells = WhatifCells(editable_fields=w["editable"], structural_rules=w["rules"], allowed_levels=w["levels"],
                               hard_ranges=w["hard_ends"], warning_ranges=w["warning_ends"],
                               cross_field_rules=w["cross"])
    whatif.validate_cells(whatif_cells, preprocessing)
    guard_reasons = whatif.editable_guard(feature_contract_entries(repository_root), w["editable"],
                                          application_table=APPLICATION_TABLE)
    if guard_reasons:
        raise WhatifRefused([item["code"] for item in guard_reasons])
    columns = whatif.required_columns(preprocessing, whatif_cells, cells.income_field)
    rows = _development_rows(repository_root, columns, reader)
    eligible = np.flatnonzero(identity_eligible(rows, w["editable"], w["rules"], w["hard_ends"]))
    if eligible.size == 0:
        raise WhatifRefused(["row-choice-no-eligible-row"])
    candidates = rows.iloc[eligible].reset_index(drop=True)
    chosen = choose(candidates[ID].to_numpy(), tree_shap.production_value(entry, candidates))
    if not chosen or any(not 0 <= p < len(candidates) for p in chosen):
        raise WhatifRefused(["row-choice-positions-malformed"])
    positions = [int(eligible[p]) for p in chosen]
    options = {"income_field": cells.income_field, "tau": p5["tau"], "k": p5["k"], "cells": cells, "cut_points": cuts}
    lines, records, equal = [], [], 0
    for index, position in enumerate(positions, start=1):
        row = rows.iloc[[position]].reset_index(drop=True)
        reference = phase6_composition(entry, row.loc[:, columns], **options)
        edits = [(name, row[name].iloc[0]) for name in w["editable"]]
        result = whatif.run_scenario(entry, row, edits, whatif_cells=whatif_cells, cells=cells, cut_points=cuts,
                                     tau=p5["tau"], k=p5["k"], order=reference["explanation"]["names"],
                                     non_predictors=NON_PREDICTORS)
        row_lines, ok = _check_lines(index, result, reference)
        lines += row_lines
        records.append({"row": index, "base": row_lines[0].split(": ", 1)[1],
                        "identity": row_lines[1].split(": ", 1)[1]})
        equal += int(ok)
    lines.append(f"{EQUAL} {equal} of {len(positions)}")
    manifest = {"run_kind": CHECK_RUN_KIND, "run_id": run_id, "code_commit": tokens["commit"],
                "columns_read": [ID, *columns]}
    payload = artifacts.canonical_json({"rows": records, "total": lines[-1]})
    manifest_sha256 = _write_once(directory, CHECK_NAME, payload, manifest)
    return {"status": "completed", "lines": lines, "equal": equal, "total": len(positions),
            "manifest_sha256": manifest_sha256, "manifest": {**manifest, "files": {CHECK_NAME: sha256_bytes(payload)}}}


def main(argv=None) -> int:
    """Run one command and print its lines; return 0 when it completed and 2 otherwise."""
    parser = argparse.ArgumentParser(prog="whatif_runs", description="Runs of the What-if ranges and check.")
    commands = parser.add_subparsers(dest="command", required=True)
    for name in ("w4-ranges", "check"):
        command = commands.add_parser(name)
        command.add_argument("--repository-root", required=True, type=Path)
        command.add_argument("--artifacts-root", required=True, type=Path)
        if name == "check":
            command.add_argument("--refit-manifest", required=True, type=Path)
            command.add_argument("--calibrator", required=True, type=Path)
    arguments = parser.parse_args(argv)
    try:
        if arguments.command == "check":
            choice = compare_row_choice(config, phase7_tokens(arguments.repository_root))
            outcome = check_run(arguments.repository_root, arguments.artifacts_root, choice["run_id"],
                                refit_manifest_path=arguments.refit_manifest, calibrator_path=arguments.calibrator,
                                choose=percentile_rule(choice["percentiles"]))
        else:
            outcome = w4_run(arguments.repository_root, arguments.artifacts_root)
    except (WhatifRefused, ScoringRefused, ExplanationRefused, opening.OpeningRefused) as refused:
        print(f"REFUSED: {refused}")
        return 2
    except Exception as error:  # noqa: BLE001
        # Only the type is shown: the message of an error raised while a file is parsed could quote a value.
        print(f"ERROR: {type(error).__name__}")
        return 2
    if arguments.command == "check":
        for line in outcome["lines"]:
            print(line)
        return 0
    for name, item in outcome["ends"].items():
        print(f"{name}: W-4 {item['warning'][0]}, {item['warning'][1]}; W-2 {item['hard'][0]}, {item['hard'][1]}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
