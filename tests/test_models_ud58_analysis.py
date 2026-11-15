"""The feature-importance rank stability command on synthetic per-fold files of a T run and an X run, read through a
synthetic pin file: average ranks, Spearman's coefficient, undefined pairs, absent predictors, the importance of each
model, and the statuses of a model whose files are missing, differ, break a constraint or whose result is not usable."""

import json
import pickle

import numpy as np
import pyarrow as pa
import pyarrow.parquet as pq
import pytest

from src.models import artifacts, pin_files, scorer, ud58_analysis

RUN_IDS = {"T": "step34-tmain-01", "X": "step36-x-01"}
STEPS = {"T": "step-3-4", "X": "step-3-6"}
# One numeric column for A and for B, two one-hot columns for C, one numeric column for D.
COLUMNS = [("A", "numeric", None), ("B", "numeric", None), ("C", "one_hot", "x"), ("C", "one_hot", "y"),
           ("D", "numeric", None)]
WOE_PREDICTORS = [("A", 0.4, True), ("B", 0.3, True), ("C", 0.2, False), ("D", 0.1, False)]
_FITTED = {}


def _column_map(columns=COLUMNS):
    return [{"position": position, "transformed_column": f"{source}_{category or kind}", "source_predictor": source,
             "kind": kind, "category": category} for position, (source, kind, category) in enumerate(columns)]


def _woe_column_map():
    return _column_map([(name, "woe", None) for name, _, selected in WOE_PREDICTORS if selected])


def _parquet(rows, schema):
    buffer = pa.BufferOutputStream()
    pq.write_table(pa.Table.from_pylist(rows, schema=schema), buffer)
    return buffer.getvalue().to_pybytes()


def _fitted(model):
    """Return the pickle of one small model of ``model`` fitted on synthetic rows with the five columns."""
    if model not in _FITTED:
        generator = np.random.default_rng(0)
        features = generator.normal(size=(80, len(COLUMNS)))
        labels = (features[:, 0] + 0.5 * features[:, 2] + generator.normal(scale=0.3, size=80) > 0).astype(int)
        if model == "rf":
            from sklearn.ensemble import RandomForestClassifier
            estimator = RandomForestClassifier(n_estimators=5, random_state=0)
        elif model == "xgboost":
            from xgboost import XGBClassifier
            estimator = XGBClassifier(n_estimators=5, max_depth=2, random_state=0)
        else:
            from lightgbm import LGBMClassifier
            estimator = LGBMClassifier(n_estimators=5, min_child_samples=5, random_state=0, verbose=-1)
        estimator.fit(features, labels)
        _FITTED[model] = pickle.dumps(estimator, protocol=5)
    return _FITTED[model]


def _fold_files(model, fold):
    """Return the per-fold files of one model and fold, by file name."""
    if model == "lr_woe":
        selection = [{"source_predictor": name, "iv": iv + 0.01 * fold, "iv_rank": rank, "selected": selected,
                      "bins_requested": 5, "bins_actual": 4}
                     for rank, (name, iv, selected) in enumerate(WOE_PREDICTORS, 1)]
        table = [{"source_predictor": name, "bin_id": 0, "bin_kind": "missing", "lower": None, "upper": None,
                  "category": None, "good_count": 1, "bad_count": 1, "woe": 0.0} for name, _, _ in WOE_PREDICTORS]
        return {artifacts.COLUMN_MAP_NAME: _parquet(_woe_column_map(), artifacts.COLUMN_MAP_SCHEMA),
                artifacts.WOE_TABLE_NAME: _parquet(table, artifacts.WOE_TABLE_SCHEMA),
                artifacts.WOE_SELECTION_NAME: _parquet(selection, artifacts.WOE_SELECTION_SCHEMA)}
    files = {artifacts.COLUMN_MAP_NAME: _parquet(_column_map(), artifacts.COLUMN_MAP_SCHEMA)}
    if model == "lr":
        coefficients = {"coef": [0.5 + 0.1 * fold, -0.4, 0.2, -0.1, 0.05], "intercept": [0.0]}
        files[artifacts.FOLD_RECORD_NAME] = artifacts.canonical_json({"coefficients": coefficients})
    else:
        files[artifacts.FITTED_MODEL_NAME] = _fitted(model)
    return files


def _setup(tmp_path, statuses=None, column_maps=None, absent_folds=None):
    """Write the per-fold files, the run manifest and the scores files of T and X and a pin file of the manifests and
    scores files; ``statuses`` sets the status of a (run, model), ``column_maps`` replaces a (run, model)'s column map
    and ``absent_folds`` leaves the files of the listed folds of a (run, model) out of the run and its manifest."""
    repository = tmp_path / "repository"
    root = repository / "artifacts"
    pins = []
    for run, run_id in RUN_IDS.items():
        directory = root / "phase3" / STEPS[run] / run_id
        listed = {}
        for model in artifacts.MODELS:
            for fold in artifacts.FOLDS:
                if fold in (absent_folds or {}).get((run, model), ()):
                    continue
                files = _fold_files(model, fold)
                if (run, model) in (column_maps or {}):
                    files[artifacts.COLUMN_MAP_NAME] = _parquet(column_maps[(run, model)], artifacts.COLUMN_MAP_SCHEMA)
                for name, data in files.items():
                    relative = f"fold-{fold}/{model}/{name}"
                    (directory / relative).parent.mkdir(parents=True, exist_ok=True)
                    (directory / relative).write_bytes(data)
                    listed[relative] = artifacts.sha256_bytes(data)
            scores = {"per_fold": [{"fold": fold, "roc_auc": 0.7} for fold in artifacts.FOLDS],
                      "dec060_status": (statuses or {}).get((run, model), scorer.NOT_TRIGGERED)}
            (directory / model).mkdir(parents=True, exist_ok=True)
            (directory / model / artifacts.SCORES_NAME).write_bytes(artifacts.canonical_json(scores))
            pins.append((directory / model / artifacts.SCORES_NAME, pin_files.SCORES, run_id))
        (directory / artifacts.MANIFEST_NAME).write_bytes(artifacts.canonical_json({"run_id": run_id, "artifacts": listed}))
        pins.append((directory / artifacts.MANIFEST_NAME, pin_files.RUN_MANIFEST, run_id))
    lines = sorted((path.relative_to(repository).as_posix(), kind, run_id, artifacts.file_sha256(path))
                   for path, kind, run_id in pins)
    pin_file = tmp_path / "pins" / "pin-file-1.txt"
    pin_file.parent.mkdir()
    pin_file.write_bytes("".join(f"{sha}\t{kind}\t{run_id}\t{path}\n" for path, kind, run_id, sha in lines).encode())
    protocol = tmp_path / "protocol.md"
    protocol.write_bytes(b"synthetic protocol\n")
    return repository, root, pin_file, protocol


def _directory(root, number=1):
    return root / "phase3" / "step-3-7" / f"ud58-{number:02d}"


def _command(repository, root, pin_file, protocol, number=1, pin_sha256=None, protocol_sha256=None):
    return ud58_analysis.main([
        "--artifacts-root", str(root), "--repository-root", str(repository), "--analysis-number", str(number),
        "--t-run-id", RUN_IDS["T"], "--x-run-id", RUN_IDS["X"], "--pin-file-1", str(pin_file),
        "--pin-file-1-sha256", pin_sha256 or artifacts.file_sha256(pin_file), "--protocol", str(protocol),
        "--protocol-sha256", protocol_sha256 or artifacts.file_sha256(protocol), "--protocol-version", "11"])


def _analyses(root):
    return json.loads((_directory(root) / artifacts.UD58_OUTPUT_NAME).read_bytes())["analyses"]


def _analysis(analyses, run, model):
    return next(item for item in analyses if (item["run"], item["model"]) == (run, model))


def test_equal_importances_take_the_average_of_their_ranks():
    assert ud58_analysis.average_ranks({"a": 3, "b": 3, "c": 1}) == {"a": 1.5, "b": 1.5, "c": 3}


def test_spearman_is_the_pearson_correlation_of_the_average_ranks():
    ranks = {"a": 1, "b": 2, "c": 3}
    assert ud58_analysis.spearman(ranks, ranks) == pytest.approx(1)
    assert ud58_analysis.spearman(ranks, {"a": 3, "b": 2, "c": 1}) == pytest.approx(-1)
    assert ud58_analysis.spearman(ranks, {"a": 1, "b": 2.5, "c": 2.5}) == pytest.approx(np.corrcoef([1, 2, 3],
                                                                                                   [1, 2.5, 2.5])[0, 1])


def test_a_fold_with_all_ranks_equal_makes_its_pairs_undefined():
    folds = {fold: {"a": 3.0, "b": 2.0, "c": 1.0} for fold in artifacts.FOLDS}
    folds[0] = {"a": 0.0, "b": 0.0, "c": 0.0}
    pairs = ud58_analysis.pairwise_coefficients(folds)
    assert len(pairs) == 10
    undefined = [pair for pair in pairs if pair["status"] == ud58_analysis.UNDEFINED]
    assert [pair["folds"] for pair in undefined] == [[0, 1], [0, 2], [0, 3], [0, 4]]
    assert all(pair["reason"] == "fold-ranks-all-equal" and "spearman" not in pair for pair in undefined)


def test_a_predictor_absent_from_a_fold_counts_zero():
    folds = {fold: {"a": 3.0, "b": 2.0, "c": 1.0} for fold in artifacts.FOLDS}
    folds[1] = {"a": 3.0, "b": 2.0}
    pairs = ud58_analysis.pairwise_coefficients(folds)
    assert all(pair["spearman"] == pytest.approx(1) for pair in pairs)
    folds[1] = {"c": 3.0, "b": 2.0}
    pair = next(item for item in ud58_analysis.pairwise_coefficients(folds) if item["folds"] == [0, 1])
    assert pair["spearman"] == pytest.approx(-1)


def test_lr_importance_is_the_absolute_coefficient_summed_to_the_source_predictor():
    record = {"coefficients": {"coef": [0.5, -0.4, 0.2, -0.1, 0.05], "intercept": [0.0]}}
    importances = ud58_analysis.predictor_importances("lr", "T", _column_map(), None, None, record)
    assert importances == pytest.approx({"A": 0.5, "B": 0.4, "C": 0.3, "D": 0.05})


def test_lr_woe_importance_is_the_iv_of_every_predictor_of_the_selection():
    selection = [{"source_predictor": name, "iv": iv, "selected": selected} for name, iv, selected in WOE_PREDICTORS]
    importances = ud58_analysis.predictor_importances("lr_woe", "T", _woe_column_map(), selection, None, None)
    assert importances == {name: iv for name, iv, _ in WOE_PREDICTORS}


def test_tree_models_give_one_importance_per_column():
    for model in ("rf", "xgboost", "lightgbm"):
        values = ud58_analysis.column_importances(model, pickle.loads(_fitted(model)), None, len(COLUMNS))
        assert len(values) == len(COLUMNS) and all(value >= 0 for value in values)


def test_command_writes_the_output_once_and_prints_no_value(tmp_path, capsys):
    repository, root, pin_file, protocol = _setup(tmp_path)
    assert _command(repository, root, pin_file, protocol) == 0
    out = capsys.readouterr().out
    assert out.startswith("UD58: written; output SHA-256 ") and out.count("\n") == 1
    output = json.loads((_directory(root) / artifacts.UD58_OUTPUT_NAME).read_bytes())
    assert output["protocol"] == {"version": "11", "sha256": artifacts.file_sha256(protocol)}
    assert len(output["analyses"]) == len(RUN_IDS) * len(artifacts.MODELS)
    assert all(item["status"] == ud58_analysis.REPORTED and len(item["pairs"]) == 10 for item in output["analyses"])
    assert artifacts.ud58_storage_violations(_directory(root)) == []


def test_per_fold_file_that_differs_from_its_manifest_blocks_that_model_only(tmp_path, capsys):
    repository, root, pin_file, protocol = _setup(tmp_path)
    path = root / "phase3" / "step-3-4" / RUN_IDS["T"] / "fold-2" / "rf" / artifacts.FITTED_MODEL_NAME
    path.write_bytes(_fitted("xgboost"))
    assert _command(repository, root, pin_file, protocol) == 0
    analyses = _analyses(root)
    assert _analysis(analyses, "T", "rf") == {**_analysis(analyses, "T", "rf"), "status": ud58_analysis.BLOCKED,
                                              "reason": "sha256-differs"}
    assert "pairs" not in _analysis(analyses, "T", "rf")
    assert _analysis(analyses, "X", "rf")["status"] == ud58_analysis.REPORTED


def test_missing_per_fold_file_makes_that_model_not_available(tmp_path, capsys):
    repository, root, pin_file, protocol = _setup(tmp_path)
    (root / "phase3" / "step-3-6" / RUN_IDS["X"] / "fold-4" / "lr" / artifacts.FOLD_RECORD_NAME).unlink()
    assert _command(repository, root, pin_file, protocol) == 0
    item = _analysis(_analyses(root), "X", "lr")
    assert (item["status"], item["reason"]) == (ud58_analysis.NOT_AVAILABLE, "required-file-missing")


def test_missing_woe_tables_make_lr_woe_not_available(tmp_path, capsys):
    repository, root, pin_file, protocol = _setup(tmp_path)
    (root / "phase3" / "step-3-4" / RUN_IDS["T"] / "fold-0" / "lr_woe" / artifacts.WOE_TABLE_NAME).unlink()
    assert _command(repository, root, pin_file, protocol) == 0
    item = _analysis(_analyses(root), "T", "lr_woe")
    assert (item["status"], item["reason"]) == (ud58_analysis.NOT_AVAILABLE, "woe-tables-missing")


def test_model_whose_result_is_not_usable_is_not_analysed(tmp_path, capsys):
    repository, root, pin_file, protocol = _setup(tmp_path, statuses={("X", "lightgbm"): scorer.TRIGGERED})
    assert _command(repository, root, pin_file, protocol) == 0
    item = _analysis(_analyses(root), "X", "lightgbm")
    assert item["status"] == ud58_analysis.NOT_ANALYSED and item["dec060_status"] == scorer.TRIGGERED
    assert "pairs" not in item


def test_excluded_source_in_the_x_column_map_blocks_that_model(tmp_path, capsys):
    excluded = _column_map([("EXT_SOURCE_1", "numeric", None), *COLUMNS[1:]])
    repository, root, pin_file, protocol = _setup(tmp_path, column_maps={("X", "lr"): excluded})
    assert _command(repository, root, pin_file, protocol) == 0
    analyses = _analyses(root)
    assert (_analysis(analyses, "X", "lr")["status"], _analysis(analyses, "X", "lr")["reason"]) == (
        ud58_analysis.BLOCKED, "constraint-failed")
    assert _analysis(analyses, "T", "lr")["status"] == ud58_analysis.REPORTED


def test_column_map_with_a_position_gap_blocks_that_model(tmp_path, capsys):
    gap = _column_map()
    gap[2]["position"] = 7
    repository, root, pin_file, protocol = _setup(tmp_path, column_maps={("T", "xgboost"): gap})
    assert _command(repository, root, pin_file, protocol) == 0
    assert _analysis(_analyses(root), "T", "xgboost")["reason"] == "constraint-failed"


def _assert_blocked(root, capsys, reason):
    assert reason in capsys.readouterr().out
    assert (_directory(root) / artifacts.UD58_BLOCKED_NAME).is_file()
    assert not (_directory(root) / artifacts.UD58_OUTPUT_NAME).exists()


def test_run_manifest_that_differs_from_its_pin_blocks_the_command(tmp_path, capsys):
    repository, root, pin_file, protocol = _setup(tmp_path)
    (root / "phase3" / "step-3-6" / RUN_IDS["X"] / artifacts.MANIFEST_NAME).write_bytes(b"{}\n")
    assert _command(repository, root, pin_file, protocol) == 2
    _assert_blocked(root, capsys, "pinned-file-differs")


def test_pin_file_with_another_digest_blocks_the_command(tmp_path, capsys):
    repository, root, pin_file, protocol = _setup(tmp_path)
    assert _command(repository, root, pin_file, protocol, pin_sha256="0" * 64) == 2
    _assert_blocked(root, capsys, "pin-file-differs")


def test_existing_analysis_directory_blocks_the_command(tmp_path, capsys):
    repository, root, pin_file, protocol = _setup(tmp_path)
    _directory(root).mkdir(parents=True)
    assert _command(repository, root, pin_file, protocol) == 2
    assert "ud58-directory-exists" in capsys.readouterr().out


def test_model_with_the_files_of_only_four_folds_is_not_available_with_its_reason(tmp_path, capsys):
    absent = {("T", "rf"): (4,), ("X", "lr"): (0,), ("T", "lr_woe"): (2,)}
    repository, root, pin_file, protocol = _setup(tmp_path, absent_folds=absent)
    assert _command(repository, root, pin_file, protocol) == 0
    analyses = _analyses(root)
    for run, model in absent:
        item = _analysis(analyses, run, model)
        assert (item["status"], item["reason"]) == (ud58_analysis.NOT_AVAILABLE, "required-file-missing")
        assert "pairs" not in item
    assert _analysis(analyses, "T", "xgboost")["status"] == ud58_analysis.REPORTED
    assert _analysis(analyses, "X", "rf")["status"] == ud58_analysis.REPORTED


def test_protocol_that_differs_from_the_digest_given_blocks_the_command(tmp_path, capsys):
    repository, root, pin_file, protocol = _setup(tmp_path)
    assert _command(repository, root, pin_file, protocol, protocol_sha256="0" * 64) == 2
    _assert_blocked(root, capsys, "protocol-differs")
