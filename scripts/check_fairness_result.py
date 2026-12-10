"""Coverage and prominence gates of a fairness audit result file.

The expected number of cells is computed here from the cut points of the configuration, not from the result: three
whole-group cells, one cell per boundary and one per band, for the one pair; each cell must carry one class allowed for
its measure. The prominence gate builds from the result one required sentence for every finding, every interval that
excludes zero, every ratio beyond the bound that is not distinguishable and every group under the display floor, and
requires each sentence verbatim in the first paragraph of the report; a sentence of that paragraph that names a group
under the floor together with a measure fails the gate.
"""

from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from src.models import fairness  # noqa: E402

WHOLE_GROUP_CELLS = 3
BOUNDED_CLASSES = (fairness.NO_FINDING, fairness.FINDING, fairness.INCONCLUSIVE)
UNBOUNDED_CLASSES = (fairness.EXCLUDES_ZERO, fairness.INCLUDES_ZERO, fairness.INCONCLUSIVE)
FLAG_WORDS = "beyond the bound, not distinguishable"
MEASURE_WORDS = ("AUC", "KS", "Brier", "ECE", "calibration", "slope", "intercept", "bad rate", "bad-rate",
                 "band assignment", "false decline", "false accept", "limit", "probability", "ratio", "gap")


def expected_cells(cut_points) -> list:
    """Return the (measure, index) key of every expected cell for the given cut points."""
    boundaries = len(tuple(cut_points))
    keys = [(fairness.AUC_GAP, None), (fairness.CITL_GAP, None), (fairness.SLOPE_GAP, None)]
    keys += [(fairness.BAND_RATIO, index) for index in range(1, boundaries + 1)]
    keys += [(fairness.BAND_BAD_RATE_GAP, index) for index in range(1, boundaries + 2)]
    assert len(keys) == WHOLE_GROUP_CELLS + boundaries + boundaries + 1
    return keys


def allowed_class(cell) -> bool:
    """Return whether the class of ``cell`` is one its measure can take."""
    allowed = BOUNDED_CLASSES if cell.get("measure") in fairness.BOUNDED_MEASURES else UNBOUNDED_CLASSES
    return cell.get("class") in allowed


def coverage(result, cut_points) -> dict:
    """Return the expected and classified cell counts and whether each expected cell has exactly one allowed class."""
    expected = expected_cells(cut_points)
    cells = result.get("cells", [])
    found = [(cell.get("measure"), cell.get("index")) for cell in cells if allowed_class(cell)]
    passed = len(found) == len(expected) == len(cells) and sorted(found, key=str) == sorted(expected, key=str)
    return {"expected": len(expected), "classified": len(found), "passed": passed}


def cell_sentence(cell) -> str:
    """Return the sentence the first paragraph must hold for a prominent cell: its name, class words and direction."""
    flag = f", {FLAG_WORDS}" if cell.get("beyond_bound_not_distinguishable") else ""
    return f"The {cell['label']} is classed {cell['class']}{flag}; {cell['direction']}."


def floor_sentence(group) -> str:
    """Return the sentence the first paragraph must hold for a group under the display floor."""
    label = fairness.group_floor_label(group)
    return f"{label[:1].upper()}{label[1:]}."


def floor_groups(result) -> list:
    return [group for group, record in sorted(result.get("groups", {}).items()) if record.get("below_display_floor")]


def required_sentences(result) -> list:
    """Return the sentences the first paragraph must hold, cells first, then groups under the floor."""
    sentences = []
    for cell in result.get("cells", []):
        if cell.get("below_display_floor"):
            continue
        if cell.get("class") in (fairness.FINDING, fairness.EXCLUDES_ZERO) or cell.get("beyond_bound_not_distinguishable"):
            sentences.append(cell_sentence(cell))
    sentences += [floor_sentence(group) for group in floor_groups(result)]
    return sentences


def first_paragraph(text) -> str:
    """Return the first paragraph of a markdown report that is not a heading."""
    for block in text.replace("\r\n", "\n").split("\n\n"):
        lines = [line for line in block.strip().splitlines() if not line.lstrip().startswith("#")]
        if lines:
            return " ".join(line.strip() for line in lines)
    return ""


def holds(paragraph, sentence) -> bool:
    """Return whether ``sentence`` stands whole in ``paragraph``, bounded by whitespace or the paragraph ends."""
    return re.search(rf"(?<!\S){re.escape(sentence)}(?!\S)", paragraph) is not None


def _names(sentence, word, ignore_case) -> bool:
    flags = re.IGNORECASE if ignore_case else 0
    return re.search(rf"(?<![\w-]){re.escape(word)}(?![\w-])", sentence, flags) is not None


def floor_measures(result, paragraph) -> list:
    """Return the groups under the floor that a sentence of ``paragraph`` names together with a measure word."""
    sentences = [part for part in re.split(r"(?<=\.)\s+", paragraph) if part]
    named = []
    for group in floor_groups(result):
        own = floor_sentence(group)
        for sentence in sentences:
            if sentence == own or not _names(sentence, group, ignore_case=False):
                continue
            if any(_names(sentence, word, ignore_case=True) for word in MEASURE_WORDS):
                named.append(group)
                break
    return named


def prominence(result, report_text) -> dict:
    """Return the required sentences missing from the first paragraph, the groups under the floor named with a
    measure, and whether neither occurs."""
    paragraph = first_paragraph(report_text)
    missing = [sentence for sentence in required_sentences(result) if not holds(paragraph, sentence)]
    measured = floor_measures(result, paragraph)
    return {"missing": missing, "floor_measures": measured, "passed": not missing and not measured}


def class_counts(result) -> dict:
    """Return the number of cells of each class, counted from the cells themselves."""
    cells = result.get("cells", [])
    return {name: sum(cell.get("class") == name for cell in cells) for name in fairness.CLASSES}


def main(argv=None, config_source=None) -> int:
    """Print the coverage counts and gate, the class counts and, with a report, the prominence gate."""
    parser = argparse.ArgumentParser(prog="check_fairness_result",
                                     description="Coverage and prominence gates of a fairness audit result.")
    parser.add_argument("--result-path", required=True, type=Path)
    parser.add_argument("--report-path", type=Path)
    arguments = parser.parse_args(argv)
    try:
        if config_source is None:
            from src import config as config_source
        result = json.loads(arguments.result_path.read_text(encoding="utf-8"))
        gate = coverage(result, config_source.SCORE_CUT_POINTS)
        print(f"expected cells: {gate['expected']}")
        print(f"classified cells: {gate['classified']}")
        print(f"coverage gate: {'pass' if gate['passed'] else 'fail'}")
        for name, count in class_counts(result).items():
            print(f"class {name}: {count}")
        passed = gate["passed"]
        if arguments.report_path is not None:
            check = prominence(result, arguments.report_path.read_text(encoding="utf-8"))
            print(f"prominence gate: {'pass' if check['passed'] else 'fail'}")
            for sentence in check["missing"]:
                print(f"missing from the first paragraph: {sentence}")
            for group in check["floor_measures"]:
                print(f"measure named for a group below the display floor: {group}")
            passed = passed and check["passed"]
    except Exception as error:  # noqa: BLE001
        # Only the type is shown: the message of an error raised while a file is parsed could quote a value.
        print(f"ERROR: {type(error).__name__}")
        return 2
    return 0 if passed else 1


if __name__ == "__main__":
    sys.exit(main())
