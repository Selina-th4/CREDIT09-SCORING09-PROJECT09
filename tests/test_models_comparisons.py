"""The comparison command on synthetic scores files: statistics, readings, held and blocked sides, TB1, outputs."""

import json

import pytest

from src.models import artifacts, comparisons, scorer

REFERENCE_RUN = "step34-tmain-01"
RUNS = {"CW": "step35-cw-01", "OS": "step35-os-01", "US": "step35-us-01"}
BASE = [70, 72, 71, 73, 69]


def _scores(directory, model, values, status=scorer.NOT_TRIGGERED, approval=None):
    """Write one synthetic scores file; a scores file of a configuration run carries the approval of its run."""
    path = directory / model / artifacts.SCORES_NAME
    path.parent.mkdir(parents=True, exist_ok=True)
    per_fold = [{"fold": fold, "roc_auc": value / 100} for fold, value in enumerate(values)]
    scores = {"per_fold": per_fold, "dec060_status": status}
    if approval is not None:
        scores["approval"] = approval
    path.write_bytes(artifacts.canonical_json(scores))
    return path


def _step35(tmp_path, shifts=None, statuses=None):
    """Write the scores of T and of CW, OS and US for every model; ``shifts`` adds a per-fold change to a variant."""
    root = tmp_path / "artifacts"
    reference = root / "phase3" / comparisons.REFERENCE_STEP / REFERENCE_RUN
    digests = {}
    for model in artifacts.MODELS:
        digests[model] = artifacts.file_sha256(_scores(reference, model, BASE))
        for configuration, run in RUNS.items():
            shift = (shifts or {}).get((configuration, model), [0, 0, 0, 0, 0])
            status = (statuses or {}).get((configuration, model), scorer.NOT_TRIGGERED)
            _scores(root / "phase3" / "step-3-5" / run, model, [a + b for a, b in zip(BASE, shift)], status,
                    {"configuration": configuration, "run": run})
    return root, digests


def _run(root, digests):
    paths = comparisons.scores_paths_for("3.5", root, RUNS, REFERENCE_RUN)
    return comparisons.run_comparisons("3.5", paths, digests)


def _by_id(results, identifier):
    return next(item for item in results["comparisons"] if item["id"] == identifier)


def test_the_registered_comparisons_are_listed():
    assert [row[0] for row in comparisons.COMPARISONS["3.5"]] == [f"CMP-{n:02d}" for n in range(6, 15)]
    assert [row[0] for row in comparisons.COMPARISONS["3.6"]] == [f"CMP-{n:02d}" for n in range(15, 35)]
    assert all(row[4] == "X" for row in comparisons.COMPARISONS["3.6"][:5])
    assert all(row[4] == "A" for row in comparisons.COMPARISONS["3.6"][5:])


def test_identical_scores_read_no_difference_shown(tmp_path):
    results = _run(*_step35(tmp_path))
    item = _by_id(results, "CMP-06")
    assert item["deltas"] == [0, 0, 0, 0, 0] and item["mean_delta"] == 0
    assert item["reading"] == comparisons.NO_DIFFERENCE


def test_improvement_and_contribution_words_by_purpose():
    assert comparisons.reading(comparisons.IMB, 2, 1) == comparisons.IMPROVEMENT
    assert comparisons.reading(comparisons.EXT, 2, 1) == comparisons.CONTRIBUTION
    assert comparisons.reading(comparisons.TAB, 2, 1) == comparisons.CONTRIBUTION
    assert comparisons.reading(comparisons.IMB, 1, 1) == comparisons.NO_DIFFERENCE


def test_lower_reading():
    assert comparisons.reading(comparisons.TAB, -2, 1) == comparisons.LOWER


def test_paired_statistics_use_the_same_folds():
    stats = comparisons.paired_statistics([3, 4, 5, 6, 7], [1, 1, 1, 1, 1])
    assert stats["deltas"] == [2, 3, 4, 5, 6]
    assert stats["mean_delta"] == 4
    assert stats["sd_a"] == 0


def test_held_side_gives_a_held_comparison(tmp_path):
    results = _run(*_step35(tmp_path, statuses={("OS", "xgboost"): scorer.TRIGGERED}))
    item = _by_id(results, "CMP-10")
    assert item["status"] == comparisons.HELD and "deltas" not in item
    assert results["tb1"]["xgboost"] == comparisons.HELD


def test_tb1_takes_the_largest_and_breaks_ties_cw_os_us(tmp_path):
    up = [2, 3, 2, 3, 2]
    results = _run(*_step35(tmp_path, shifts={("OS", "lightgbm"): up, ("US", "lightgbm"): up,
                                              ("CW", "xgboost"): [1, 2, 1, 2, 1], ("US", "xgboost"): [3, 4, 3, 4, 3]}))
    assert results["tb1"]["lightgbm"] == "OS"
    assert results["tb1"]["xgboost"] == "US"
    assert results["tb1"]["lr"] == comparisons.KEEP_T


def test_reference_scores_file_with_another_sha256_blocked(tmp_path):
    root, digests = _step35(tmp_path)
    with pytest.raises(comparisons.ComparisonBlocked) as blocked:
        _run(root, {**digests, "lr": "0" * 64})
    assert blocked.value.reasons == ["reference-scores-differ"]


def test_missing_side_gives_a_blocked_comparison(tmp_path):
    root, digests = _step35(tmp_path)
    (root / "phase3" / "step-3-5" / RUNS["CW"] / "rf" / artifacts.SCORES_NAME).unlink()
    results = _run(root, digests)
    assert _by_id(results, "CMP-08")["status"] == comparisons.BLOCKED
    assert results["tb1"]["rf"] == comparisons.BLOCKED


def _command(root, digests, number=1, runs=RUNS):
    arguments = ["--step", "3.5", "--artifacts-root", str(root), "--comparison-number", str(number),
                 "--reference-run-id", REFERENCE_RUN]
    for configuration, run in runs.items():
        arguments += ["--run", f"{configuration}={run}"]
    for model, digest in digests.items():
        arguments += ["--reference-scores-sha256", f"{model}={digest}"]
    return comparisons.main(arguments)


def test_command_writes_the_results_once_and_prints_no_value(tmp_path, capsys):
    root, digests = _step35(tmp_path)
    assert _command(root, digests) == 0
    out = capsys.readouterr().out
    directory = root / "phase3" / "step-3-5" / "comparisons-01"
    results = json.loads((directory / artifacts.COMPARISON_RESULTS_NAME).read_bytes())
    assert len(results["comparisons"]) == 9
    assert artifacts.comparison_storage_violations(directory) == []
    assert out.startswith("COMPARISONS 3.5: written; results SHA-256 ") and out.count("\n") == 1


def test_existing_comparison_directory_blocked(tmp_path, capsys):
    root, digests = _step35(tmp_path)
    (root / "phase3" / "step-3-5" / "comparisons-01").mkdir(parents=True)
    assert _command(root, digests) == 2
    assert "comparison-directory-exists" in capsys.readouterr().out


def test_blocked_command_writes_the_marker(tmp_path, capsys):
    root, digests = _step35(tmp_path)
    assert _command(root, {**digests, "lr": "0" * 64}) == 2
    directory = root / "phase3" / "step-3-5" / "comparisons-01"
    assert (directory / artifacts.COMPARISON_BLOCKED_NAME).is_file()
    assert not (directory / artifacts.COMPARISON_RESULTS_NAME).exists()


def test_run_mapped_to_another_configuration_blocked(tmp_path, capsys):
    root, digests = _step35(tmp_path)
    swapped = {"CW": RUNS["OS"], "OS": RUNS["CW"], "US": RUNS["US"]}
    assert _command(root, digests, runs=swapped) == 2
    directory = root / "phase3" / "step-3-5" / "comparisons-01"
    assert "run-mapping-differs" in capsys.readouterr().out
    assert (directory / artifacts.COMPARISON_BLOCKED_NAME).is_file()
    assert not (directory / artifacts.COMPARISON_RESULTS_NAME).exists()


def test_scores_approval_of_another_run_blocked(tmp_path, capsys):
    root, digests = _step35(tmp_path)
    _scores(root / "phase3" / "step-3-5" / RUNS["CW"], "lr", BASE, approval={"configuration": "CW", "run": "step35-cw-02"})
    assert _command(root, digests) == 2
    assert "run-mapping-differs" in capsys.readouterr().out


RUNS36 = {"X": "step36-x-01", "A": "step36-a-01", "B": "step36-b-01", "C": "step36-c-01"}


def test_step36_comparisons_read_d_from_the_reference_step(tmp_path):
    root = tmp_path / "artifacts"
    reference = root / "phase3" / comparisons.REFERENCE_STEP / REFERENCE_RUN
    up = [3, 4, 3, 4, 3]
    digests = {}
    for model in artifacts.MODELS:
        digests[model] = artifacts.file_sha256(_scores(reference, model, [a + b for a, b in zip(BASE, up)]))
        for configuration, run in RUNS36.items():
            _scores(root / "phase3" / "step-3-6" / run, model, BASE,
                    approval={"configuration": configuration, "run": run})
    paths = comparisons.scores_paths_for("3.6", root, RUNS36, REFERENCE_RUN)
    assert paths[(comparisons.REFERENCE, "lr")] == reference / "lr" / artifacts.SCORES_NAME
    comparisons.check_run_sides(paths, RUNS36)
    results = comparisons.run_comparisons("3.6", paths, digests)
    ext, tab, same = _by_id(results, "CMP-15"), _by_id(results, "CMP-22"), _by_id(results, "CMP-20")
    assert (ext["purpose"], ext["new"], ext["reference"]) == (comparisons.EXT, comparisons.REFERENCE, "X")
    assert (tab["purpose"], tab["new"], tab["reference"]) == (comparisons.TAB, comparisons.REFERENCE, "A")
    assert ext["reading"] == tab["reading"] == comparisons.CONTRIBUTION
    assert same["reading"] == comparisons.NO_DIFFERENCE
    assert "tb1" not in results


def test_sd_b_is_the_sample_sd_of_the_differences_and_decides_the_reading():
    new, reference = [9, 10, 9, 11, -4], [1, 2, 1, 3, 1]
    stats = comparisons.paired_statistics(new, reference)
    # The expectations are computed here, with n - 1 for the sample SD and n for the population SD.
    deltas = [a - b for a, b in zip(new, reference)]
    mean = sum(deltas) / len(deltas)
    sample_sd = (sum((d - mean) ** 2 for d in deltas) / (len(deltas) - 1)) ** (1 / 2)
    population_sd = (sum((d - mean) ** 2 for d in deltas) / len(deltas)) ** (1 / 2)
    reference_mean = sum(reference) / len(reference)
    reference_sd = (sum((r - reference_mean) ** 2 for r in reference) / (len(reference) - 1)) ** (1 / 2)
    assert population_sd < mean < sample_sd
    assert stats["sd_b"] == pytest.approx(sample_sd) and stats["sd_a"] == pytest.approx(reference_sd)
    assert comparisons.reading(comparisons.IMB, stats["mean_delta"], stats["sd_b"]) == comparisons.NO_DIFFERENCE
    assert comparisons.reading(comparisons.IMB, stats["mean_delta"], population_sd) == comparisons.IMPROVEMENT
