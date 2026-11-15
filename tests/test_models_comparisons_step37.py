"""The analysis step of the comparison command on synthetic scores files read through a synthetic pin file: the tuning
and cross-model comparisons, the reading words, held and blocked sides, rankings, fold stability and pin checks."""

import json
import statistics

import pytest

from src.models import artifacts, comparisons, pin_files, scorer

REFERENCE_RUN = "step34-tmain-01"
RUNS = {
    "U": "step33-uscoring-01", "CW": "step35-cw-01", "OS": "step35-os-01", "US": "step35-us-01",
    "X": "step36-x-01", "A": "step36-a-01", "B": "step36-b-01", "C": "step36-c-01",
}
BASE = [70, 72, 71, 73, 69]
PROTOCOL_VERSION = "11"


def _run_of(configuration):
    return REFERENCE_RUN if configuration == comparisons.REFERENCE else RUNS[configuration]


def _write_scores(path, values, status=scorer.NOT_TRIGGERED, approval=None, record_status=True):
    per_fold = [{"fold": fold, "roc_auc": value / 100} for fold, value in enumerate(values)]
    scores = {"per_fold": per_fold}
    if record_status:
        scores["dec060_status"] = status
    if approval is not None:
        scores["approval"] = approval
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_bytes(artifacts.canonical_json(scores))


def _setup(tmp_path, shifts=None, statuses=None, unrecorded=()):
    """Write every scores file of the analysis step, a pin file of all of them and a protocol file.

    ``shifts`` adds a per-fold change to a (configuration, model); ``statuses`` sets its status; ``unrecorded`` lists
    the sides whose file records no status.
    """
    repository = tmp_path / "repository"
    root = repository / "artifacts"
    paths = comparisons.analysis_scores_paths(root, RUNS, REFERENCE_RUN)
    for (configuration, model), path in paths.items():
        values = [a + b for a, b in zip(BASE, (shifts or {}).get((configuration, model), [0, 0, 0, 0, 0]))]
        approval = None
        if configuration not in (comparisons.REFERENCE, comparisons.UNTUNED):
            approval = {"configuration": configuration, "run": RUNS[configuration]}
        _write_scores(path, values, (statuses or {}).get((configuration, model), scorer.NOT_TRIGGERED), approval,
                      (configuration, model) not in unrecorded)
    pin_file = _write_pin_file(tmp_path, repository, paths)
    protocol = tmp_path / "protocol.md"
    protocol.write_bytes(b"synthetic protocol\n")
    return repository, root, paths, pin_file, protocol


def _write_pin_file(tmp_path, repository, paths, skip=None):
    lines = []
    for (configuration, model), path in paths.items():
        if (configuration, model) == skip:
            continue
        relative = path.relative_to(repository).as_posix()
        lines.append((relative, f"{artifacts.file_sha256(path)}\t{pin_files.SCORES}\t{_run_of(configuration)}\t{relative}"))
    pin_file = tmp_path / "pins" / "pin-file-1.txt"
    pin_file.parent.mkdir(parents=True, exist_ok=True)
    pin_file.write_bytes(("\n".join(line for _, line in sorted(lines)) + "\n").encode("utf-8"))
    return pin_file


def _command(repository, root, pin_file, protocol, number=1, runs=RUNS, pin_sha256=None, protocol_sha256=None):
    arguments = ["--step", comparisons.ANALYSIS_STEP, "--artifacts-root", str(root), "--comparison-number", str(number),
                 "--reference-run-id", REFERENCE_RUN, "--repository-root", str(repository),
                 "--pin-file-1", str(pin_file), "--pin-file-1-sha256", pin_sha256 or artifacts.file_sha256(pin_file),
                 "--protocol", str(protocol), "--protocol-sha256", protocol_sha256 or artifacts.file_sha256(protocol),
                 "--protocol-version", PROTOCOL_VERSION]
    for configuration, run in runs.items():
        arguments += ["--run", f"{configuration}={run}"]
    return comparisons.main(arguments)


def _directory(root, number=1):
    return root / "phase3" / "step-3-7" / f"comparisons-{number:02d}"


def _results(root):
    return json.loads((_directory(root) / artifacts.COMPARISON_RESULTS_NAME).read_bytes())


def _analyse(tmp_path, **options):
    repository, root, paths, pin_file, protocol = _setup(tmp_path, **options)
    pins = pin_files.read_pin_file(pin_file, artifacts.file_sha256(pin_file))
    return comparisons.run_analysis(comparisons.read_analysis_sides(paths, RUNS, pins, repository))


def _by_id(results, identifier):
    return next(item for item in results["comparisons"] if item["id"] == identifier)


def _ranking(results, configuration):
    return next(entry for entry in results["rankings"] if entry["configuration"] == configuration)


def test_analysis_rows_are_the_tuning_and_cross_model_comparisons():
    rows = comparisons.COMPARISONS[comparisons.ANALYSIS_STEP]
    tuning = [row for row in rows if row[1] == comparisons.TUNE]
    cross = [row for row in rows if row[1] == comparisons.XMOD]
    assert [row[0] for row in tuning] == [f"CMP-{n:02d}" for n in range(1, 6)]
    assert [row[0] for row in cross] == [f"CMP-{n:02d}" for n in range(35, 39)]
    assert [row[2] for row in tuning] == list(artifacts.MODELS) and tuning[0][2] == "lr_woe"
    assert all((row[3], row[4]) == (comparisons.REFERENCE, comparisons.UNTUNED) for row in tuning)
    assert [row[2] for row in cross] == [model for model in artifacts.MODELS if model != "lr_woe"]
    assert all((row[3], row[4]) == (comparisons.REFERENCE, comparisons.REFERENCE) for row in cross)


def test_each_purpose_reads_its_own_word_above_sd_b():
    assert comparisons.reading(comparisons.TUNE, 2, 1) == comparisons.IMPROVEMENT
    assert comparisons.reading(comparisons.IMB, 2, 1) == comparisons.IMPROVEMENT
    assert comparisons.reading(comparisons.XMOD, 2, 1) == comparisons.IMPROVEMENT
    assert comparisons.reading(comparisons.EXT, 2, 1) == comparisons.CONTRIBUTION
    assert comparisons.reading(comparisons.TAB, 2, 1) == comparisons.CONTRIBUTION
    for purpose in (comparisons.TUNE, comparisons.IMB, comparisons.EXT, comparisons.TAB, comparisons.XMOD):
        assert comparisons.reading(purpose, -2, 1) == comparisons.LOWER
        assert comparisons.reading(purpose, 1, 1) == comparisons.NO_DIFFERENCE


def test_tuning_comparison_reads_t_against_u_of_the_same_model(tmp_path):
    results = _analyse(tmp_path, shifts={(comparisons.REFERENCE, "rf"): [3, 4, 3, 4, 3]})
    tuned, other = _by_id(results, "CMP-03"), _by_id(results, "CMP-01")
    assert (tuned["model"], tuned["new"], tuned["reference"]) == ("rf", comparisons.REFERENCE, comparisons.UNTUNED)
    assert tuned["reading"] == comparisons.IMPROVEMENT
    assert other["reading"] == comparisons.NO_DIFFERENCE and "reference_model" not in other


def test_cross_model_comparison_reads_each_model_against_lr_woe_within_t(tmp_path):
    results = _analyse(tmp_path, shifts={(comparisons.REFERENCE, "lr"): [3, 4, 3, 4, 3],
                                         (comparisons.REFERENCE, "rf"): [-3, -4, -3, -4, -3]})
    better, worse = _by_id(results, "CMP-35"), _by_id(results, "CMP-36")
    assert (better["model"], better["reference_model"]) == ("lr", "lr_woe")
    assert better["reading"] == comparisons.IMPROVEMENT and worse["reading"] == comparisons.LOWER
    assert _by_id(results, "CMP-37")["reading"] == comparisons.NO_DIFFERENCE
    beside = _ranking(results, comparisons.REFERENCE)["cross_model_readings"]
    assert [item["id"] for item in beside] == ["CMP-35", "CMP-36", "CMP-37", "CMP-38"]
    assert beside[0]["reading"] == comparisons.IMPROVEMENT


def test_u_scores_file_without_a_status_blocks_the_u_side(tmp_path):
    unrecorded = {(comparisons.UNTUNED, model) for model in artifacts.MODELS}
    results = _analyse(tmp_path, unrecorded=unrecorded)
    assert all(_by_id(results, f"CMP-{n:02d}")["status"] == comparisons.BLOCKED for n in range(1, 6))
    u_ranking = _ranking(results, comparisons.UNTUNED)
    assert u_ranking["ranked"] == []
    assert all(item["status"] == comparisons.BLOCKED and item["reason"] == "status-not-recorded"
               for item in u_ranking["not_ranked"])
    assert all(_by_id(results, f"CMP-{n:02d}")["status"] == comparisons.REPORTED for n in range(35, 39))


def test_held_side_is_neither_compared_nor_ranked(tmp_path):
    results = _analyse(tmp_path, statuses={(comparisons.REFERENCE, "xgboost"): scorer.TRIGGERED})
    assert _by_id(results, "CMP-04")["status"] == comparisons.HELD and "deltas" not in _by_id(results, "CMP-04")
    assert _by_id(results, "CMP-37")["status"] == comparisons.HELD
    t_ranking = _ranking(results, comparisons.REFERENCE)
    assert "xgboost" not in [item["model"] for item in t_ranking["ranked"]]
    assert t_ranking["not_ranked"] == [{"model": "xgboost", "status": scorer.TRIGGERED}]


def test_finding_side_is_held(tmp_path):
    results = _analyse(tmp_path, statuses={("CW", "lr"): "finding"})
    cw_ranking = _ranking(results, "CW")
    assert cw_ranking["not_ranked"] == [{"model": "lr", "status": "finding"}]
    assert len(cw_ranking["ranked"]) == len(artifacts.MODELS) - 1


def test_equal_means_share_the_better_rank():
    assert comparisons.competition_ranks({"a": 1, "b": 2, "c": 2, "d": 0}) == {"a": 3, "b": 1, "c": 1, "d": 4}


def test_rankings_order_by_the_mean_and_give_the_fold_ranks(tmp_path):
    shifts = {("X", "lightgbm"): [5, 5, 5, 5, 5], ("X", "rf"): [2, 2, -1, 2, 2], ("X", "lr"): [2, 2, -1, 2, 2]}
    results = _analyse(tmp_path, shifts=shifts)
    ranked = _ranking(results, "X")["ranked"]
    assert [(item["model"], item["rank"]) for item in ranked] == [
        ("lightgbm", 1), ("lr", 2), ("rf", 2), ("lr_woe", 4), ("xgboost", 4)]
    by_model = {item["model"]: item for item in ranked}
    assert by_model["lightgbm"]["fold_ranks"] == [1, 1, 1, 1, 1]
    assert by_model["rf"]["fold_ranks"] == [2, 2, 4, 2, 2]
    assert by_model["lr_woe"]["fold_ranks"] == [4, 4, 2, 4, 4]
    assert by_model["lr_woe"]["fold_sd"] == pytest.approx(statistics.stdev([b / 100 for b in BASE]))


def test_resampled_configurations_rank_the_boosters_only(tmp_path):
    results = _analyse(tmp_path)
    for configuration in ("OS", "US"):
        assert sorted(item["model"] for item in _ranking(results, configuration)["ranked"]) == ["lightgbm", "xgboost"]
    assert [entry["configuration"] for entry in results["rankings"]] == list(comparisons.CONFIGURATION_STEPS)


def test_command_writes_the_results_once_and_prints_no_value(tmp_path, capsys):
    repository, root, paths, pin_file, protocol = _setup(tmp_path)
    assert _command(repository, root, pin_file, protocol) == 0
    out = capsys.readouterr().out
    results = _results(root)
    assert out.startswith("COMPARISONS 3.7: written; results SHA-256 ") and out.count("\n") == 1
    assert [item["id"] for item in results["comparisons"]] == [row[0] for row in
                                                              comparisons.COMPARISONS[comparisons.ANALYSIS_STEP]]
    assert len(results["per_fold_roc_auc"]) == len(paths)
    assert all(len(item["roc_auc"]) == len(artifacts.FOLDS) for item in results["per_fold_roc_auc"])
    assert results["protocol"] == {"version": PROTOCOL_VERSION, "sha256": artifacts.file_sha256(protocol)}
    assert artifacts.comparison_storage_violations(_directory(root)) == []


def _assert_blocked(root, capsys, reason):
    assert reason in capsys.readouterr().out
    assert (_directory(root) / artifacts.COMPARISON_BLOCKED_NAME).is_file()
    assert not (_directory(root) / artifacts.COMPARISON_RESULTS_NAME).exists()


def test_scores_file_missing_from_the_pin_file_blocks_the_command(tmp_path, capsys):
    repository, root, paths, _, protocol = _setup(tmp_path)
    pin_file = _write_pin_file(tmp_path, repository, paths, skip=("CW", "rf"))
    assert _command(repository, root, pin_file, protocol) == 2
    _assert_blocked(root, capsys, "file-not-pinned")


def test_scores_file_that_differs_from_its_pin_blocks_the_command(tmp_path, capsys):
    repository, root, paths, pin_file, protocol = _setup(tmp_path)
    _write_scores(paths[(comparisons.UNTUNED, "lr")], [a + 1 for a in BASE])
    assert _command(repository, root, pin_file, protocol) == 2
    _assert_blocked(root, capsys, "pinned-file-differs")


def test_pin_file_with_another_digest_blocks_the_command(tmp_path, capsys):
    repository, root, _, pin_file, protocol = _setup(tmp_path)
    assert _command(repository, root, pin_file, protocol, pin_sha256="0" * 64) == 2
    _assert_blocked(root, capsys, "pin-file-differs")


def test_protocol_with_another_digest_blocks_the_command(tmp_path, capsys):
    repository, root, _, pin_file, protocol = _setup(tmp_path)
    assert _command(repository, root, pin_file, protocol, protocol_sha256="0" * 64) == 2
    _assert_blocked(root, capsys, "protocol-differs")


def test_scores_approval_of_another_run_blocks_the_command(tmp_path, capsys):
    repository, root, paths, _, protocol = _setup(tmp_path)
    _write_scores(paths[("CW", "lr")], BASE, approval={"configuration": "CW", "run": "step35-cw-02"})
    pin_file = _write_pin_file(tmp_path, repository, paths)
    assert _command(repository, root, pin_file, protocol) == 2
    _assert_blocked(root, capsys, "run-mapping-differs")


def test_missing_configuration_run_blocks_the_command(tmp_path, capsys):
    repository, root, _, pin_file, protocol = _setup(tmp_path)
    runs = {key: value for key, value in RUNS.items() if key != "B"}
    assert _command(repository, root, pin_file, protocol, runs=runs) == 2
    _assert_blocked(root, capsys, "configuration-run-missing")


def test_earlier_steps_keep_their_rows_and_carry_no_cross_model_field():
    for step in ("3.5", "3.6"):
        assert all(row[1] in (comparisons.IMB, comparisons.EXT, comparisons.TAB) for row in comparisons.COMPARISONS[step])
    sides = {(configuration, "lr"): ([0.7] * 5, scorer.NOT_TRIGGERED) for configuration in ("CW", comparisons.REFERENCE)}
    item = comparisons.compare(comparisons.COMPARISONS["3.5"][1], sides)
    assert "reference_model" not in item and item["reading"] == comparisons.NO_DIFFERENCE
