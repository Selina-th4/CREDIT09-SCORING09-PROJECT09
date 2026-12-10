import dataclasses
import functools
import hashlib
import importlib.util
import json
import re
import sys
from pathlib import Path

import numpy as np
import pytest

from src.models import fairness
from tests.test_models_fairness import P0, SCORING, SETTINGS, Y0, make_inputs

ROOT = Path(__file__).resolve().parents[1]
FEW = dataclasses.replace(SETTINGS, replicates=40)
# Synthetic seed and fold count, chosen so that their absence from the report can be checked.
SEED, FOLDS = 9137, 6151


def _load(name, relative):
    # Loaded by file path: the scripts folder is not a package.
    spec = importlib.util.spec_from_file_location(name, ROOT / relative)
    module = importlib.util.module_from_spec(spec)
    sys.modules[name] = module
    spec.loader.exec_module(module)
    return module


builder = _load("build_fairness_report", "scripts/build_fairness_report.py")
checker = _load("check_fairness_result_for_report", "scripts/check_fairness_result.py")


def _record():
    settings = {"min_rows": FEW.min_rows, "min_positives": FEW.min_positives, "floor_rows": FEW.floor_rows,
                "floor_positives": FEW.floor_positives, "bound": list(FEW.bound), "replicates": FEW.replicates,
                "level": FEW.level, "ece_bins": FEW.ece_bins, "seed": SEED, "n_folds": FOLDS}
    return {"protocol_version": 1, "protocol_sha256": "a" * 64, "code_commit": "b" * 40,
            "code_sha256": {"audit_module": "c" * 64, "run_script": "d" * 64, "check_script": "e" * 64},
            "config_sha256": "f" * 64, "configuration": "xgboost-T", "boundary_source": f"src/config.py at {'b' * 40}",
            "settings": settings, "run_name": "step111-fairness-01", "run_number": 1,
            "input_sha256": {name: "0" * 64 for name in builder.INPUT_NAMES}, "training_input_check": "not recorded"}


@functools.lru_cache(maxsize=None)
def _audited(key):
    parts = {
        "equal": [("F", P0, Y0), ("M", P0, Y0)],
        "small-other": [("F", P0, Y0), ("M", P0, Y0), ("XNA", P0[:8], Y0[:8])],
        "small-f": [("F", P0[:10], Y0[:10]), ("M", P0, Y0)],
        "thin-band": [("F", np.concatenate([P0[P0 < 0.45], P0[P0 >= 0.45][:3]]),
                       np.concatenate([Y0[P0 < 0.45], Y0[P0 >= 0.45][:3]])), ("M", P0, Y0)],
    }[key]
    result = fairness.audit(make_inputs(parts), scoring_values=SCORING, settings=FEW)
    result["run_record"] = _record()
    return json.dumps(result, sort_keys=True, allow_nan=False)


def result(key):
    """Return a synthetic result dictionary in the layout the run script writes."""
    return json.loads(_audited(key))


def planted():
    """Return a result with a finding, an interval that excludes zero, a ratio beyond the bound that is not
    distinguishable and a third group under the display floor."""
    planted_result = result("small-other")
    cells = planted_result["cells"]
    cells[0]["class"] = fairness.EXCLUDES_ZERO
    cells[3]["class"] = fairness.FINDING
    cells[4].update({"class": fairness.INCONCLUSIVE, "beyond_bound_not_distinguishable": True})
    cells[-1]["class"] = fairness.EXCLUDES_ZERO
    return planted_result


def _report(result_dictionary):
    return builder.build_report(result_dictionary, "fairness-result-step111-fairness-01.json", "9" * 64)


def test_the_report_of_an_audit_passes_the_prominence_gate():
    for key in ("equal", "small-other", "small-f", "thin-band"):
        current = result(key)
        assert checker.prominence(current, _report(current))["passed"], key


def test_the_first_paragraph_holds_each_required_sentence_then_its_neutral_words_and_plain_sentence_caveat_last():
    current = planted()
    cells = current["cells"]
    required = checker.required_sentences(current)
    assert len(required) == 5 and required[-1] == "Group XNA is below the display floor."
    paragraph = checker.first_paragraph(_report(current))
    expected = [required[0], "The AUC gap is distinguishable from zero, no bound set.", builder.plain_sentence(cells[0]),
                required[1], builder.plain_sentence(cells[3]), required[2], builder.plain_sentence(cells[4]),
                required[3], f"The {cells[-1]['label']} is distinguishable from zero, no bound set.",
                builder.plain_sentence(cells[-1]), required[4], "A finding is a fact to report, not a verdict of defect."]
    assert paragraph == " ".join(expected)
    assert checker.prominence(current, _report(current)) == {"missing": [], "floor_measures": [], "passed": True}


def _cell(measure, index, direction):
    return {"measure": measure, "index": index, "label": fairness.cell_label(measure, index), "direction": direction}


HIGHER, LOWER = "F higher than M", "F lower than M"
APPLICANT_SIDE = ((fairness.CITL_GAP, None), (fairness.BAND_RATIO, 1), (fairness.BAND_BAD_RATE_GAP, 1))
MODEL_QUALITY = ((fairness.AUC_GAP, None), (fairness.SLOPE_GAP, None))


def test_the_plain_sentence_reads_the_direction_naming_only_f_and_m():
    assert builder.plain_sentence(_cell(fairness.BAND_RATIO, 4, HIGHER)) == (
        "A larger share of F than of M is at or better than boundary 4, the favourable side: F is more often on the "
        "favourable side.")
    assert builder.plain_sentence(_cell(fairness.BAND_RATIO, 2, LOWER)) == (
        "A smaller share of F than of M is at or better than boundary 2, the favourable side: F is less often on the "
        "favourable side.")
    assert builder.plain_sentence(_cell(fairness.BAND_BAD_RATE_GAP, 7, LOWER)) == (
        "Inside band 7 the observed bad rate of F is lower than that of M: at the same grade F has the bad outcome "
        "less often, so the grade rates F more strictly than M relative to its outcomes, the unfavourable side for F.")
    assert builder.plain_sentence(_cell(fairness.CITL_GAP, None, HIGHER)) == (
        "The mean predicted probability minus the observed bad rate is higher for F than for M: relative to M, the "
        "predicted risk of F is high for its outcomes, the unfavourable side for F.")
    assert builder.plain_sentence(_cell(fairness.AUC_GAP, None, HIGHER)) == (
        "The AUC of F is higher than that of M: the probability ranks the rows of F by risk better than those of M.")
    assert builder.plain_sentence(_cell(fairness.SLOPE_GAP, None, LOWER)) == (
        "The calibration slope of F is lower than that of M; the gap alone does not say which slope is nearer the "
        "ideal of one (the slope of each group is in section 4).")
    for measure, index in APPLICANT_SIDE + MODEL_QUALITY:
        for direction in (HIGHER, LOWER):
            sentence = builder.plain_sentence(_cell(measure, index, direction))
            assert " F " in sentence and " M" in sentence and "XNA" not in sentence and "defaults" not in sentence
            assert sentence.count(". ") == 0 and sentence.endswith(".")


def test_the_favourable_side_is_named_only_for_the_applicant_side_measures():
    for direction in (HIGHER, LOWER):
        for measure, index in APPLICANT_SIDE:
            assert "favourable" in builder.plain_sentence(_cell(measure, index, direction)), measure
        for measure, index in MODEL_QUALITY:
            assert "favourable" not in builder.plain_sentence(_cell(measure, index, direction)), measure


def test_a_ratio_beyond_the_bound_reads_its_direction_at_the_point_estimate_only():
    cell = {**_cell(fairness.BAND_RATIO, 3, HIGHER), "beyond_bound_not_distinguishable": True}
    assert builder.plain_sentence(cell) == (
        "A larger share of F than of M is at or better than boundary 3, the favourable side: F is more often on the "
        "favourable side at the point estimate; the interval does not exclude one.")
    assert "the interval does not exclude one" not in builder.plain_sentence(_cell(fairness.BAND_RATIO, 3, HIGHER))


def test_a_cell_with_no_direction_gets_a_plain_sentence_that_states_none():
    for direction in ("F equal to M", fairness.NOT_AVAILABLE):
        assert builder.plain_sentence(_cell(fairness.AUC_GAP, None, direction)) == (
            "For the AUC gap, the point estimate shows no direction.")


def test_section_two_defines_each_primary_measure_and_the_direction_of_the_indices():
    text = _report(planted())
    section = text[text.index("## 2. Cells and classes"):text.index("## 3. Groups")]
    assert builder.DEFINITIONS in section
    for words in ("a ratio above one means F is more often on the favourable side", "Band 1 is the worst grade",
                  "boundary k lies between band k and band k+1", "AUC gap", "calibration in the large gap",
                  "calibration slope gap", "band assignment ratio at boundary k", "within-band bad-rate gap in band k"):
        assert words in builder.DEFINITIONS, words


def test_with_nothing_prominent_the_first_paragraph_is_the_caveat_alone():
    assert checker.first_paragraph(_report(result("equal"))) == builder.CAVEAT


def test_every_cell_is_listed_with_its_class_and_no_bound_set_for_the_unbounded_measures():
    current = planted()
    text = _report(current)
    rows = [line for line in text.splitlines()
            if line.startswith("| ") and (" | B = " in line or " | no bound set | " in line)]
    assert len(rows) == current["cell_count"]
    for cell in current["cells"]:
        row = next(line for line in rows if line.startswith(f"| {cell['label']} | "))
        assert f" | {cell['class']} | " in row
        assert (" | B = [0.8000, 1.2500] | " in row) is cell["bounded"]
        assert (" | no bound set | " in row) is (not cell["bounded"])
    for name, count in current["class_counts"].items():
        assert f"| {name} | {count} |" in text
    assert "degenerate replicates: none" in text and not re.search(r"degenerate replicates: \d", text)


def test_a_group_below_the_floor_shows_its_share_and_no_measure():
    current = result("small-f")
    text = _report(current)
    assert checker.first_paragraph(text).startswith("Group F is below the display floor.")
    assert "| Measure | M |" in text and "| Measure | F |" not in text
    assert "A group of the pair is below the display floor: no gap is shown." in text
    share = builder.size_share(current["groups"]["F"]["share_of_development_rows"])
    assert f"| F | {share} | below the display floor |" in text
    bands = len(current["groups"]["F"]["bands"])
    assert "| F | " + " | ".join([fairness.BELOW_FLOOR] * bands) + " |" in text
    assert "Group F is below the display floor: no measure of it is shown." in text
    assert "no value of it is shown" not in text
    for cell in current["cells"]:
        assert f"| {cell['label']} | inconclusive | below the display floor | below the display floor | " in text


def test_the_rows_of_a_group_inside_a_band_under_the_floor_show_no_measure():
    current = result("thin-band")
    text = _report(current)
    label = fairness.cell_label(fairness.BAND_BAD_RATE_GAP, 1)
    assert f"| {label} | inconclusive | below the display floor | below the display floor | " in text
    row = next(line for line in text.splitlines() if line.startswith("| observed bad rate in band 1 | "))
    assert row.split(" | ")[1] == fairness.BELOW_FLOOR
    assert "(below the display floor)" in text


def _counts(current):
    found = []
    for record in current["groups"].values():
        found += [record["rows"], record["positives"]]
        for band in record["bands"]:
            found += [band["rows"], band["positives"]]
    return found


# The one label of the report whose digits read as a value with one decimal.
RUN_COMMIT_LABEL = "the row of the 11.1 values"


def _amount_row(line):
    return any(line.startswith(f"| {name} | ") for name in builder.AMOUNT_MEASURES)


def test_sizes_are_shares_with_four_decimals_and_no_count_appears():
    current = planted()
    text = _report(current)
    for name, record in current["groups"].items():
        assert f"| {name} | {builder.size_share(record['share_of_development_rows'])} |" in text
    lines = text.replace(RUN_COMMIT_LABEL, "").splitlines()
    assert all(len(decimals) == 4 for line in lines if not _amount_row(line)
               for decimals in re.findall(r"\d\.(\d+)", line))
    for count in _counts(current):
        if count >= 100:
            assert not re.search(rf"(?<![\d.]){count}(?![\d.])", text), count
    assert not re.search(rf"(?<!\d){SEED}(?!\d)", text) and not re.search(rf"(?<!\d){FOLDS}(?!\d)", text)
    assert "0" * 64 not in text


def test_no_row_or_positive_count_of_a_group_or_band_reaches_the_report():
    current = planted()
    sentinels = []
    for record in current["groups"].values():
        for holder in (record, *record["bands"]):
            for field in ("rows", "positives"):
                holder[field] = 8_100_001 + len(sentinels)
                sentinels.append(str(holder[field]))
    text = _report(current)
    assert len(set(sentinels)) == len(sentinels) > 0
    assert [sentinel for sentinel in sentinels if sentinel in text] == []


def test_a_share_above_zero_that_rounds_to_zero_is_not_shown_as_zero():
    current = planted()
    current["groups"]["XNA"]["share_of_development_rows"] = 0.00003
    current["groups"]["M"]["bands"][0]["share_of_development_rows"] = 0.00002
    current["groups"]["M"]["bands"][1]["share_of_development_rows"] = 0.0
    text = _report(current)
    assert "| XNA | < 0.0001 | below the display floor |" in text
    bands = len(current["groups"]["XNA"]["bands"])
    assert "| XNA | " + " | ".join([fairness.BELOW_FLOOR] * bands) + " |" in text
    band_row = next(line for line in text.splitlines() if line.startswith("| M | ") and line.count(" | ") > 3)
    assert band_row.split(" | ")[1].startswith("< 0.0001") and band_row.split(" | ")[2].startswith("0.0000")
    assert builder.size_share(0.0) == "0.0000" and builder.size_share(0.00005) == "0.0001"


def test_the_limit_section_keeps_the_protocol_words_and_prints_amounts_as_whole_numbers():
    current = planted()
    text = _report(current)
    section = text[text.index("## 5. Simulated limit by group"):text.index("## 6. Fold stability")]
    for words in ("over all rows of the group with a computable limit, zero limits included; the share with no "
                  "computable limit is shown below.", "A median can equal a grade cap, because limits are capped by "
                  "grade.", "is an addition to the list of the protocol.",
                  "Group XNA is below the display floor: no measure of it is shown.",
                  "| share with no limit (a limit of zero) | ", "| share with no computable limit | "):
        assert words in section, words
    assert "share with a zero limit" not in text
    amount_rows = [line for line in section.splitlines() if _amount_row(line)]
    assert len(amount_rows) == 4
    for line in amount_rows:
        assert all(re.fullmatch(r"-?\d+", value) for value in line.strip("| ").split(" | ")[1:]), line
    share_rows = [line for line in section.splitlines() if line.startswith("| share with ")]
    assert share_rows and all(re.fullmatch(r"-?\d\.\d{4}|< 0\.0001", value)
                              for line in share_rows for value in line.strip("| ").split(" | ")[1:])


def test_a_limit_share_above_zero_that_rounds_to_zero_is_not_shown_as_zero():
    current = planted()
    current["groups"]["F"]["measures"]["limit_share_excluded"] = 0.00002
    current["groups"]["M"]["measures"]["limit_share_with_no_limit"] = 0.0
    section = _report(current).split("## 5. Simulated limit by group")[1].split("Descriptive gaps:")[0]
    row = next(line for line in section.splitlines() if line.startswith("| share with no computable limit | "))
    assert row.split(" | ")[1] == "< 0.0001"
    row = next(line for line in section.splitlines() if line.startswith("| share with no limit (a limit of zero) | "))
    assert row.split(" | ")[2] == "0.0000 |"
    assert "a share above zero that rounds to zero is written < 0.0001" in section


def test_the_report_states_the_runs_the_hashes_and_what_was_not_done():
    text = _report(planted())
    assert "The audit was run once: run `step111-fairness-01`, run number 1." in text
    for value in ("a" * 64, "b" * 40, "c" * 64, "d" * 64, "e" * 64, "f" * 64, "9" * 64):
        assert value in text
    assert ("- Run commit (HEAD at the run; it holds the reviewed code and the row of the 11.1 values): "
            f"`{'b' * 40}`. The reviewed code is identified by the three file SHA-256 listed below.") in text
    assert "Code commit" not in text
    assert ("- i7 (training input): not recorded, so the feature table was not compared with a training-run "
            "hash.") in text
    assert "seed: the constant `SEED`, whose value is in `src/config.py` at the configuration SHA-256" in text
    for words in ("No multiplicity correction is applied", "The fold structure is not modelled",
                  "no mitigation", "not shown to be caused by gender", "not for real lending decisions"):
        assert words in text
    second = planted()
    second["run_record"].update({"run_name": "step111-fairness-02", "run_number": 2})
    assert "there was more than one run" in _report(second)


def _fold_rows(text):
    lines = text.splitlines()
    start = lines.index("## 6. Fold stability (descriptive)")
    table = [line for line in lines[start:lines.index("## 7. Limits of the method")] if line.startswith("|")]
    return table[0], table[2:]


def test_the_fold_table_has_one_column_per_fold_named_by_position():
    current = planted()
    header, rows = _fold_rows(_report(current))
    assert header == "| Cell | pooled | fold 1 | fold 2 | fold 3 | fold 4 | fold 5 |"
    assert [row.split(" | ")[0][2:] for row in rows] == [cell["label"] for cell in current["cells"]]
    first = current["cells"][0]
    values = current["fold_stability"][first["label"]]
    expected = [builder.number(first["point"]), *[builder.number(values[key]) for key in sorted(values, key=int)]]
    assert rows[0] == f"| {first['label']} | " + " | ".join(expected) + " |"
    assert "Descriptive only: no class and no finding." in _report(current)
    assert "not shown here" not in _report(current)


def test_the_fold_columns_follow_the_sorted_keys_and_never_show_a_key():
    current = planted()
    renamed = {str(7 * int(key) + 3): key for key in current["fold_stability"][current["cells"][0]["label"]]}
    for label, values in current["fold_stability"].items():
        current["fold_stability"][label] = {new: values[old] for new, old in renamed.items()}
    header, rows = _fold_rows(_report(current))
    assert header == "| Cell | pooled | fold 1 | fold 2 | fold 3 | fold 4 | fold 5 |"
    assert all(f"fold {key}" not in header for key in renamed if int(key) > 5)
    first = current["cells"][0]
    values = current["fold_stability"][first["label"]]
    in_order = [builder.number(values[key]) for key in sorted(values, key=int)]
    assert rows[0].split(" | ")[2:] == [*in_order[:-1], f"{in_order[-1]} |"]


def test_a_fold_value_that_is_not_available_is_written_as_such():
    current = planted()
    label = current["cells"][1]["label"]
    first_key = sorted(current["fold_stability"][label], key=int)[0]
    current["fold_stability"][label][first_key] = fairness.NOT_AVAILABLE
    _, rows = _fold_rows(_report(current))
    assert rows[1].split(" | ")[2] == fairness.NOT_AVAILABLE


def test_a_cell_below_the_floor_shows_no_fold_value():
    current = result("thin-band")
    label = fairness.cell_label(fairness.BAND_BAD_RATE_GAP, 1)
    _, rows = _fold_rows(_report(current))
    row = next(line for line in rows if line.startswith(f"| {label} | "))
    assert row == f"| {label} | " + " | ".join([fairness.BELOW_FLOOR] * 6) + " |"


def _environment(tmp_path, result_dictionary):
    root = tmp_path / "repo"
    (root / "docs").mkdir(parents=True)
    data = (json.dumps(result_dictionary, sort_keys=True, indent=2) + "\n").encode("utf-8")
    path = tmp_path / "results" / "fairness-result-step111-fairness-01.json"
    path.parent.mkdir()
    path.write_bytes(data)
    return {"root": root, "result": path, "sha": hashlib.sha256(data).hexdigest(),
            "report": root / "docs" / "fairness-report.md"}


def _arguments(env, **changes):
    values = {"--repository-root": env["root"], "--result-path": env["result"], "--result-sha256": env["sha"],
              "--report-path": env["report"], **changes}
    return [item for key, value in values.items() for item in (key, str(value))]


def test_main_writes_the_report_and_prints_its_path_and_line_counts_only(tmp_path, capsys):
    env = _environment(tmp_path, planted())
    assert builder.main(_arguments(env)) == 0
    out = capsys.readouterr().out.strip().splitlines()
    text = env["report"].read_text(encoding="utf-8")
    assert out == [f"report written: {env['report'].resolve()}", f"report lines: {len(text.splitlines())}",
                   "first-paragraph sentences: 12"]
    assert checker.prominence(planted(), text)["passed"]


def test_a_result_file_with_another_sha256_refuses_and_writes_nothing(tmp_path, capsys):
    env = _environment(tmp_path, planted())
    assert builder.main(_arguments(env, **{"--result-sha256": "1" * 64})) == 2
    assert builder.main(_arguments(env, **{"--result-sha256": "short"})) == 2
    out = capsys.readouterr().out.strip().splitlines()
    assert out == ["REFUSED: result-sha256-differs", "REFUSED: result-sha256-malformed"]
    assert not env["report"].exists()


def test_a_report_path_outside_docs_or_an_existing_report_refuses_unless_replaced(tmp_path, capsys):
    env = _environment(tmp_path, planted())
    outside = [env["root"] / "fairness-report.md", env["root"] / "docs" / ".." / "fairness-report.md",
               tmp_path / "docs" / "fairness-report.md"]
    for path in outside:
        assert builder.main(_arguments(env, **{"--report-path": path})) == 2
        assert not path.exists()
    env["report"].write_text("earlier\n", encoding="utf-8")
    assert builder.main(_arguments(env)) == 2
    assert env["report"].read_text(encoding="utf-8") == "earlier\n"
    out = capsys.readouterr().out.strip().splitlines()
    assert out == ["REFUSED: report-path-outside-docs"] * 3 + ["REFUSED: report-file-exists"]
    assert builder.main([*_arguments(env), "--replace"]) == 0
    assert env["report"].read_text(encoding="utf-8").startswith("# Fairness report\n")


def test_a_report_path_that_is_a_folder_refuses(tmp_path, capsys):
    env = _environment(tmp_path, planted())
    env["report"].mkdir()
    assert builder.main(_arguments(env)) == 2
    assert builder.main([*_arguments(env), "--replace"]) == 2
    assert capsys.readouterr().out.strip().splitlines() == ["REFUSED: report-path-not-a-file"] * 2
    assert env["report"].is_dir() and not any(env["report"].iterdir())


def test_an_unreadable_result_prints_the_error_type_only(tmp_path, capsys):
    env = _environment(tmp_path, planted())
    env["result"].write_bytes(b"not json\n")
    sha = hashlib.sha256(b"not json\n").hexdigest()
    assert builder.main(_arguments(env, **{"--result-sha256": sha})) == 2
    assert capsys.readouterr().out.strip() == "ERROR: JSONDecodeError"
    assert not env["report"].exists()


def test_a_report_that_fails_the_prominence_gate_is_not_written(tmp_path, monkeypatch):
    env = _environment(tmp_path, planted())
    monkeypatch.setattr(builder, "first_paragraph", lambda current: [builder.CAVEAT])
    with pytest.raises(builder.ReportRefused, match="prominence-gate-failed"):
        builder.write_report(env["root"], env["result"], env["sha"], env["report"])
    assert not env["report"].exists()


def test_the_first_paragraph_reuses_the_sentences_of_the_check_script():
    assert Path(builder.checker.__file__).resolve() == ROOT / "scripts" / "check_fairness_result.py"
    source = (ROOT / "scripts" / "build_fairness_report.py").read_text(encoding="utf-8")
    assert "def required_sentences" not in source and "def cell_sentence" not in source
