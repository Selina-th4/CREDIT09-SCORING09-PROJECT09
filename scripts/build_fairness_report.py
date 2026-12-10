"""Fairness report built from a hash-checked fairness audit result file.

The first paragraph holds, in the order of the check script, the sentence of every finding, every interval that
excludes zero, every ratio beyond the bound that is not distinguishable and every group under the display floor;
after each cell sentence come the neutral words when its interval excludes zero, then one plain sentence that reads
its direction naming only F and M; the caveat comes last. The rest lists every cell with its class after a paragraph
of definitions, the groups by size share, the descriptive measures and gaps, the simulated limit by group, the fold
stability table with folds named by position, the limits of the method and what a reader must not conclude. A size is
written only as a share of the Development rows; no count of rows or positive cases, and no count of degenerate
replicates, is written; boundaries and bands are named by index. The printed lines hold the report path and two line
counts, never a value of the result.
"""

from __future__ import annotations

import argparse
import hashlib
import importlib.util
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from src.models import fairness  # noqa: E402

SHA256 = re.compile(r"[0-9a-f]{64}")
DOCS_FOLDER = "docs"
CAVEAT = "A finding is a fact to report, not a verdict of defect."
NEUTRAL_WORDS = "distinguishable from zero, no bound set"
NO_BOUND = "no bound set"
SCALAR_MEASURES = (("observed_bad_rate", "observed bad rate"), ("mean_probability", "mean predicted probability"),
                   ("auc", "AUC"), ("ks", "KS"), ("brier", "Brier score"), ("ece", "ECE"),
                   ("calibration_slope", "calibration slope"), ("calibration_intercept", "calibration intercept"))
LIST_MEASURES = (("share_at_or_better_than_boundary", "share at or better than boundary"),
                 ("false_decline_rate_at_boundary", "false decline rate at boundary"),
                 ("false_accept_rate_at_boundary", "false accept rate at boundary"),
                 ("bad_rate_in_band", "observed bad rate in band"))
LIMIT_MEASURES = (("limit_mean", "mean simulated limit"), ("limit_median", "median simulated limit"),
                  ("limit_share_with_no_limit", "share with no limit (a limit of zero)"),
                  ("limit_share_excluded", "share with no computable limit"))
# Amounts in the unit of the limit, printed as whole numbers; every other value keeps four decimals.
AMOUNT_MEASURES = ("mean simulated limit", "median simulated limit")
LIMIT_SHARE_MEASURES = ("share with no limit (a limit of zero)", "share with no computable limit")
SEED_CONSTANT = "SEED"
DEFINITIONS = (
    "Definitions. The AUC gap is the AUC of F minus the AUC of M: how well the probability ranks the rows of each "
    "group by risk. The calibration in the large gap is, for each group, the mean predicted probability minus the "
    "observed bad rate, F minus M. The calibration slope gap is the slope of the observed outcome on the logit of the "
    "probability, F minus M; a slope of one is the ideal. The band assignment ratio at boundary k is the share of F at "
    "or better than boundary k over that share of M; at or better than a boundary is the favourable side, so a ratio "
    "above one means F is more often on the favourable side. The within-band bad-rate gap in band k is the observed "
    "bad rate of F inside band k minus that of M. Band 1 is the worst grade; boundary k lies between band k and band "
    "k+1.")
CODE_NAMES = (("audit_module", "audit module"), ("run_script", "run script"), ("check_script", "check script"))
INPUT_NAMES = ("prediction", "feature_table", "gender_file", "manifest")


def _load_check_script():
    # Loaded by file path: the scripts folder is not a package.
    spec = importlib.util.spec_from_file_location("check_fairness_result", ROOT / "scripts" / "check_fairness_result.py")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


checker = _load_check_script()


class ReportRefused(Exception):
    """The report is refused before it is written; only reason codes are carried."""

    def __init__(self, reasons):
        super().__init__(", ".join(reasons))
        self.reasons = list(reasons)


def sha256_bytes(data) -> str:
    return hashlib.sha256(data).hexdigest()


def checked_result(result_path, expected_sha256) -> dict:
    """Return the parsed result file; a malformed expected SHA-256 or a file with another SHA-256 refuses."""
    if not isinstance(expected_sha256, str) or SHA256.fullmatch(expected_sha256) is None:
        raise ReportRefused(["result-sha256-malformed"])
    data = Path(result_path).read_bytes()
    if sha256_bytes(data) != expected_sha256:
        raise ReportRefused(["result-sha256-differs"])
    return json.loads(data.decode("utf-8"))


def report_target(root, report_path, replace) -> Path:
    """Return the report path; a path outside the docs folder of ``root``, or an existing file without ``replace``,
    refuses."""
    docs = Path(root).resolve() / DOCS_FOLDER
    target = Path(report_path).resolve()
    if docs not in target.parents:
        raise ReportRefused(["report-path-outside-docs"])
    if target.exists() and not target.is_file():
        raise ReportRefused(["report-path-not-a-file"])
    if target.exists() and not replace:
        raise ReportRefused(["report-file-exists"])
    return target


def number(value) -> str:
    """Return a measured value with four decimals, or its words when it is not a number."""
    if value is None:
        return fairness.NOT_AVAILABLE
    if isinstance(value, str):
        return value
    return f"{float(value):.4f}"


def size_share(value) -> str:
    """Return a size share with four decimals; a share above zero that rounds to zero is written "< 0.0001"."""
    if isinstance(value, (int, float)) and not isinstance(value, bool) and value > 0 and f"{value:.4f}" == "0.0000":
        return "< 0.0001"
    return number(value)


def _value(words, value) -> str:
    if words in AMOUNT_MEASURES and isinstance(value, (int, float)) and not isinstance(value, bool):
        return str(int(round(float(value))))
    if words in LIMIT_SHARE_MEASURES:
        return size_share(value)
    return number(value)


def interval(value) -> str:
    if value is None:
        return fairness.NOT_AVAILABLE
    low, high = value
    return f"[{number(low)}, {number(high)}]"


def _threshold(value) -> str:
    return f"{value:.4f}" if isinstance(value, float) else str(value)


def neutral_sentence(cell) -> str:
    """Return the sentence with the neutral words for a cell whose interval excludes zero."""
    return f"The {cell['label']} is {NEUTRAL_WORDS}."


def plain_sentence(cell) -> str:
    """Return a sentence that says in plain words what the direction of a cell means, naming only F and M. The
    favourable side, in the applicant's sense, is named only for the band assignment ratio, the calibration in the
    large gap and the within-band bad-rate gap; never for the AUC gap or the calibration slope gap."""
    measure, index = cell["measure"], cell.get("index")
    higher = {"F higher than M": True, "F lower than M": False}.get(cell.get("direction"))
    if higher is None:
        return f"For the {cell['label']}, the point estimate shows no direction."
    side = "higher" if higher else "lower"
    if measure == fairness.AUC_GAP:
        return (f"The AUC of F is {side} than that of M: the probability ranks the rows of F by risk "
                f"{'better' if higher else 'less well'} than those of M.")
    if measure == fairness.CITL_GAP:
        return (f"The mean predicted probability minus the observed bad rate is {side} for F than for M: relative "
                f"to M, the predicted risk of F is {'high' if higher else 'low'} for its outcomes, the "
                f"{'unfavourable' if higher else 'favourable'} side for F.")
    if measure == fairness.SLOPE_GAP:
        return (f"The calibration slope of F is {side} than that of M; the gap alone does not say which slope is "
                "nearer the ideal of one (the slope of each group is in section 4).")
    if measure == fairness.BAND_RATIO:
        unresolved = (" at the point estimate; the interval does not exclude one"
                      if cell.get("beyond_bound_not_distinguishable") else "")
        return (f"A {'larger' if higher else 'smaller'} share of F than of M is at or better than boundary {index}, "
                f"the favourable side: F is {'more' if higher else 'less'} often on the favourable side{unresolved}.")
    return (f"Inside band {index} the observed bad rate of F is {side} than that of M: at the same grade F has the "
            f"bad outcome {'more' if higher else 'less'} often, so the grade rates F {'less' if higher else 'more'} "
            f"strictly than M relative to its outcomes, the {'favourable' if higher else 'unfavourable'} side for F.")


def first_paragraph(result) -> list:
    """Return the sentences of the first paragraph: the required sentences of the check script in its order; after
    each sentence of a cell, the neutral words when its interval excludes zero, then its plain sentence; the caveat
    last."""
    shown = {checker.cell_sentence(cell): cell for cell in result.get("cells", [])
             if not cell.get("below_display_floor")}
    sentences = []
    for sentence in checker.required_sentences(result):
        sentences.append(sentence)
        cell = shown.get(sentence)
        if cell is None:
            continue
        if cell.get("class") == fairness.EXCLUDES_ZERO:
            sentences.append(neutral_sentence(cell))
        sentences.append(plain_sentence(cell))
    sentences.append(CAVEAT)
    return sentences


def _table(header, rows) -> list:
    lines = ["| " + " | ".join(header) + " |", "|" + "---|" * len(header)]
    lines += ["| " + " | ".join(row) + " |" for row in rows]
    return lines


def _expanded(measures, names) -> list:
    """Return (name, value) pairs with each list measure expanded by index."""
    pairs = []
    for key, words in names:
        value = measures.get(key, fairness.NOT_AVAILABLE)
        if isinstance(value, list):
            pairs += [(f"{words} {index}", item) for index, item in enumerate(value, start=1)]
        else:
            pairs.append((words, value))
    return pairs


def _run_section(result, result_name, result_sha256) -> list:
    record = result["run_record"]
    settings = record["settings"]
    run_number = record["run_number"]
    if run_number == 1:
        runs = f"The audit was run once: run `{record['run_name']}`, run number 1."
    else:
        runs = (f"This report is built from run `{record['run_name']}`, run number {run_number}: there was more than "
                "one run, and the row of the Owner that allowed the later run names why (protocol section 10).")
    training = record["training_input_check"]
    training_line = f"- i7 (training input): {training}"
    if training == "not recorded":
        training_line += ", so the feature table was not compared with a training-run hash"
    lines = ["## 1. Run", "", runs, "",
             f"- Result file: `{result_name}`, SHA-256 `{result_sha256}`; it holds group-level aggregates only.",
             "- Run commit (HEAD at the run; it holds the reviewed code and the row of the 11.1 values): "
             f"`{record['code_commit']}`. The reviewed code is identified by the three file SHA-256 listed below.",
             f"- Protocol: version {record['protocol_version']}, SHA-256 `{record['protocol_sha256']}`."]
    lines += [f"- SHA-256 of the {words}: `{record['code_sha256'][key]}`." for key, words in CODE_NAMES]
    lines += [f"- SHA-256 of the configuration module: `{record['config_sha256']}`.",
              f"- Configuration: `{record['configuration']}`; boundary source: `{record['boundary_source']}`.",
              "- Inputs: " + ", ".join(f"`{name}`" for name in INPUT_NAMES)
              + "; the SHA-256 of each is held in the run record of the result file.",
              "- Integrity checks: " + ", ".join(f"{check} {state}" for check, state in result["checks"])
              + "; the run writes its result only after checks i0 and i8 pass.",
              training_line + ".",
              f"- Cell minimum: {settings['min_rows']} rows and {settings['min_positives']} positive cases; display "
              f"floor: {settings['floor_rows']} rows and {settings['floor_positives']} positive cases.",
              f"- Bound B of the band assignment ratio: [{_threshold(settings['bound'][0])}, "
              f"{_threshold(settings['bound'][1])}], ends included.",
              f"- Bootstrap: {settings['replicates']} replicates, percentile interval at the {settings['level']:.0%} "
              f"level; seed: the constant `{SEED_CONSTANT}`, whose value is in `src/config.py` at the configuration "
              f"SHA-256 of this section; ECE with {settings['ece_bins']} equal-frequency bins.", ""]
    return lines


def _cell_row(cell, bound) -> list:
    if cell.get("below_display_floor"):
        point = band = direction = fairness.BELOW_FLOOR
    else:
        point, band, direction = number(cell.get("point")), interval(cell.get("interval")), cell.get("direction")
    notes = []
    if cell.get("class") == fairness.EXCLUDES_ZERO:
        notes.append(NEUTRAL_WORDS)
    if cell.get("beyond_bound_not_distinguishable"):
        notes.append(checker.FLAG_WORDS)
    if cell.get("below_minimum"):
        notes.append("below the cell minimum")
    notes.append(f"degenerate replicates: {'present' if cell.get('degenerate_replicates') else 'none'}")
    limit = f"B = {bound}" if cell.get("bounded") else NO_BOUND
    return [cell["label"], cell["class"], point, band, direction, limit, "; ".join(notes)]


def _cells_section(result) -> list:
    settings = result["run_record"]["settings"]
    bound = f"[{_threshold(settings['bound'][0])}, {_threshold(settings['bound'][1])}]"
    counts = result["class_counts"]
    lines = ["## 2. Cells and classes", "",
             "The pair is F against M: every gap is F minus M and every ratio is F over M. Group XNA forms no pair and "
             "is never classed. Each cell has exactly one class; a class of a measure with no bound states only "
             "whether its interval excludes zero, and is never read as fair.", "", DEFINITIONS, "",
             f"Number of cells: {result['cell_count']}.", ""]
    lines += _table(["Class", "Cells"], [[name, str(counts[name])] for name in fairness.CLASSES])
    lines += ["", *_table(["Cell", "Class", "Point", "Interval", "Direction", "Bound", "Notes"],
                          [_cell_row(cell, bound) for cell in result["cells"]]), ""]
    return lines


def _groups_section(result) -> list:
    groups = result["groups"]
    names = sorted(groups)
    lines = ["## 3. Groups", "",
             "Sizes are shares of the Development rows, with four decimals; a share above zero that rounds to zero "
             "is written < 0.0001. A group under the display floor shows its overall size share only: no measure, no "
             "direction and no share by band. The rows of a group inside a band under the display floor show their "
             "size share only, with no measure and no direction.", ""]
    lines += _table(["Group", "Share of the Development rows", "Display floor"],
                    [[name, size_share(groups[name]["share_of_development_rows"]),
                      fairness.BELOW_FLOOR if groups[name]["below_display_floor"] else "at or above"]
                     for name in names])
    bands = [band["band"] for band in groups[names[0]]["bands"]] if names else []
    rows = []
    for name in names:
        if groups[name]["below_display_floor"]:
            rows.append([name, *[fairness.BELOW_FLOOR] * len(groups[name]["bands"])])
            continue
        rows.append([name, *[size_share(band["share_of_development_rows"])
                             + (" (below the display floor)" if band["below_display_floor"] else "")
                             for band in groups[name]["bands"]]])
    lines += ["", *_table(["Group", *[f"band {band}" for band in bands]], rows), ""]
    return lines


def _measure_table(groups, names, measure_names) -> list:
    shown = [name for name in names if groups[name]["measures"] != fairness.BELOW_FLOOR]
    lines = [f"Group {name} is {fairness.BELOW_FLOOR}: no measure of it is shown." for name in names
             if name not in shown]
    if lines:
        lines.append("")
    if shown:
        columns = {name: dict(_expanded(groups[name]["measures"], measure_names)) for name in shown}
        keys = [key for key, _ in _expanded(groups[shown[0]]["measures"], measure_names)]
        lines += _table(["Measure", *shown], [[key, *[_value(key, columns[name][key]) for name in shown]]
                                              for key in keys])
        lines.append("")
    return lines


def _gap_table(gaps, measure_names) -> list:
    if gaps == fairness.BELOW_FLOOR:
        return ["A group of the pair is below the display floor: no gap is shown.", ""]
    return [*_table(["Measure", "F minus M"], [[key, _value(key, value)]
                                               for key, value in _expanded(gaps, measure_names)]), ""]


def _measures_section(result) -> list:
    groups = result["groups"]
    names = sorted(groups)
    lines = ["## 4. Measures by group (descriptive)", "",
             "These measures have no class and give no finding; the primary cells are those of section 2.", ""]
    lines += _measure_table(groups, names, SCALAR_MEASURES + LIST_MEASURES)
    lines += ["Descriptive gaps:", "", *_gap_table(result["descriptive_gaps"], SCALAR_MEASURES + LIST_MEASURES)]
    lines += ["## 5. Simulated limit by group (descriptive)", "",
              "The limit is simulated. It is reported by group over all rows of the group with a computable limit, "
              "zero limits included; the share with no computable limit is shown below. It is descriptive only: no "
              "class, no finding and no cut. It is computed from the grade of the out-of-fold probability, not from "
              "the product-path probability. A median can equal a grade cap, because limits are capped by grade. "
              "Amounts (the mean, the median and their gaps) are whole numbers in the unit of the limit; the two "
              "shares keep four decimals, and a share above zero that rounds to zero is written < 0.0001. The last "
              "row, the share with no computable limit, is an addition to the list of the protocol.", ""]
    lines += _measure_table(groups, names, LIMIT_MEASURES)
    lines += ["Descriptive gaps:", "", *_gap_table(result["descriptive_gaps"], LIMIT_MEASURES)]
    return lines


def _fold_order(key) -> tuple:
    return (0, int(key), "") if key.isdigit() else (1, 0, key)


def _fold_section(result) -> list:
    """Return the fold stability table: one row per cell, its pooled point, then one column per fold named by its
    position in the sorted fold keys, never by the key itself."""
    table = result["fold_stability"]
    keys = sorted({key for values in table.values() for key in values}, key=_fold_order)
    rows = []
    for cell in result["cells"]:
        if cell.get("below_display_floor"):
            rows.append([cell["label"], *[fairness.BELOW_FLOOR] * (len(keys) + 1)])
            continue
        values = table.get(cell["label"], {})
        rows.append([cell["label"], number(cell.get("point")),
                     *[number(values.get(key, fairness.NOT_AVAILABLE)) for key in keys]])
    return ["## 6. Fold stability (descriptive)", "",
            "Descriptive only: no class and no finding. Each fold value is the point of the cell computed on the rows "
            "of one fold, beside the pooled point of section 2. The fold structure is not modelled by the resampling. "
            "A fold cell under the cell minimum is not available; a cell below the display floor shows no fold "
            "value.", "",
            *_table(["Cell", "pooled", *[f"fold {position}" for position in range(1, len(keys) + 1)]], rows), ""]


def _limits_section(result) -> list:
    settings = result["run_record"]["settings"]
    training = result["run_record"]["training_input_check"]
    return [
        "## 7. Limits of the method", "",
        f"- Each interval is a percentile interval of {settings['replicates']} bootstrap replicates that resample rows "
        "within group and within label. The fold structure is not modelled by the resampling, although the "
        "predictions come from separate fold models.",
        "- No multiplicity correction is applied: the interval is read at one level for every boundary, band, measure "
        "and pair.",
        "- A replicate whose value cannot be computed is degenerate; it makes its cell inconclusive and is counted, "
        "never dropped.",
        "- The out-of-fold predictions come from the fold models, not from the refit model that serves.",
        "- The calibrator and the tuning used the same Development rows, so calibration by group looks better than it "
        "would on new data.",
        "- The result is not on a set never seen.",
        "- The audit applies the committed scoring functions to the calibrated out-of-fold probability, which "
        "approximates the serving path; the serving path uses the refit model and its calibrator.",
        "- The cut points are quantiles of the same out-of-fold scores this audit measures, and the monotone gate of "
        "the scoring protocol used their labels.",
        "- The limit by group is computed from the grade of the out-of-fold probability, not from the product-path "
        "probability on which the scoring protocol computed its limits.",
        "- The rows are joined by position. The equality of the label and the target at every position is one bit per "
        "position: a swap among rows with the same label passes, and then the gender value is attached to the wrong "
        "prediction row for those rows. The comparison with a recorded hash of the training input is stronger; here "
        f"it is {training}.",
        "",
    ]


def _not_done_section() -> list:
    return [
        "## 8. What was not done, and what must not be concluded", "",
        "- Not done: no mitigation, no retuning and no model change; the gender column only, with no intersections; "
        "the held-out test split was not used; no multiplicity correction; no causal analysis; no legal assessment.",
        "- A gap between groups is a measured fact; it is not shown to be caused by gender.",
        "- \"No finding\" and \"interval only: includes zero\" do not mean that the system is fair.",
        "- The scores, grades and limits are simulated; the system is not for real lending decisions.",
        "",
    ]


def build_report(result, result_name, result_sha256) -> str:
    """Return the text of the report for a result file already checked against ``result_sha256``."""
    lines = ["# Fairness report", "", *first_paragraph(result), "",
             "This report is generated by script from the hash-checked audit result file; every value comes from that "
             "file. The class of each cell is fixed by the fairness protocol before the run.", ""]
    lines += _run_section(result, result_name, result_sha256)
    lines += _cells_section(result)
    lines += _groups_section(result)
    lines += _measures_section(result)
    lines += _fold_section(result)
    lines += _limits_section(result)
    lines += _not_done_section()
    return "\n".join(lines).rstrip("\n") + "\n"


def write_report(root, result_path, result_sha256, report_path, replace=False) -> dict:
    """Check the result file, build the report, check its prominence gate and write it."""
    target = report_target(root, report_path, replace)
    result = checked_result(result_path, result_sha256)
    text = build_report(result, Path(result_path).name, result_sha256)
    if not checker.prominence(result, text)["passed"]:
        raise ReportRefused(["prominence-gate-failed"])
    with open(target, "w" if replace else "x", encoding="utf-8") as handle:
        handle.write(text)
    return {"path": target, "lines": len(text.splitlines()), "sentences": len(first_paragraph(result))}


def main(argv=None) -> int:
    """Write the report and print its path, its number of lines and the number of first-paragraph sentences."""
    parser = argparse.ArgumentParser(prog="build_fairness_report",
                                     description="Fairness report from a hash-checked audit result file.")
    parser.add_argument("--repository-root", required=True, type=Path)
    parser.add_argument("--result-path", required=True, type=Path)
    parser.add_argument("--result-sha256", required=True)
    parser.add_argument("--report-path", required=True, type=Path)
    parser.add_argument("--replace", action="store_true")
    arguments = parser.parse_args(argv)
    try:
        outcome = write_report(arguments.repository_root, arguments.result_path, arguments.result_sha256,
                               arguments.report_path, arguments.replace)
    except ReportRefused as refusal:
        print(f"REFUSED: {refusal}")
        return 2
    except Exception as error:  # noqa: BLE001
        # Only the type is shown: the message of an error raised while a file is parsed could quote a value.
        print(f"ERROR: {type(error).__name__}")
        return 2
    print(f"report written: {outcome['path']}")
    print(f"report lines: {outcome['lines']}")
    print(f"first-paragraph sentences: {outcome['sentences']}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
