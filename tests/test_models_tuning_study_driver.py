"""The metric function of a study: the ROC-AUC of a trial in memory, under the study token."""

import numpy as np
import pytest
from sklearn.metrics import brier_score_loss, log_loss, roc_auc_score

from src.models import artifacts, scorer

ROWS_PER_FOLD = 20
FOLDS = np.repeat(np.array(artifacts.FOLDS), ROWS_PER_FOLD)
LABELS = np.arange(FOLDS.size) % 2
SCORES = np.random.default_rng(19).random(FOLDS.size)
APPROVED = {"status": scorer.APPROVED}
CODE = "OD-P3-9"
RUN = "step34-study-01"


def _metric(tmp_path):
    return scorer.TrialMetric(tmp_path, CODE, run_id=RUN, runs_directory=tmp_path / "runs")


def test_registered_metrics_give_the_same_values_after_the_split():
    result = scorer.registered_metrics(FOLDS, LABELS, SCORES)
    for item in result["per_fold"]:
        rows = FOLDS == item["fold"]
        assert item["roc_auc"] == float(roc_auc_score(LABELS[rows], SCORES[rows]))
        assert item["brier_score"] == float(brier_score_loss(LABELS[rows], SCORES[rows]))
        assert item["log_loss"] == float(log_loss(LABELS[rows], SCORES[rows], labels=[0, 1]))
    assert result["mean_roc_auc"] == float(np.mean([item["roc_auc"] for item in result["per_fold"]]))


def test_trial_metric_returns_the_roc_auc_of_each_fold_in_fold_order(tmp_path, monkeypatch):
    monkeypatch.setattr(scorer, "tuning_approval_check", lambda *args, **kwargs: APPROVED)
    values = _metric(tmp_path).per_fold_roc_auc(FOLDS, LABELS, SCORES)
    assert values == [float(roc_auc_score(LABELS[FOLDS == fold], SCORES[FOLDS == fold])) for fold in artifacts.FOLDS]


def test_trial_metric_checks_the_token_before_the_first_roc_auc(tmp_path, monkeypatch):
    order, arguments = [], {}

    def check(*args, **kwargs):
        order.append("check")
        arguments.update(kwargs)
        return APPROVED

    def score(y_true, y_score):
        order.append("score")
        return 0.5

    monkeypatch.setattr(scorer, "tuning_approval_check", check)
    monkeypatch.setattr(scorer, "fold_roc_auc", score)
    _metric(tmp_path).per_fold_roc_auc(FOLDS, LABELS, SCORES)
    assert order == ["check", *["score"] * len(artifacts.FOLDS)]
    assert arguments["token_kind"] == scorer.STUDY_TOKEN
    assert arguments["caller"] == scorer.METRIC
    assert arguments["run_id"] == RUN


def test_trial_metric_checks_once_per_launch(tmp_path, monkeypatch):
    calls = []
    monkeypatch.setattr(scorer, "tuning_approval_check", lambda *args, **kwargs: calls.append(1) or APPROVED)
    metric = _metric(tmp_path)
    metric.per_fold_roc_auc(FOLDS, LABELS, SCORES)
    metric.per_fold_roc_auc(FOLDS, LABELS, SCORES)
    assert len(calls) == 1


def test_trial_metric_scores_nothing_when_the_token_is_blocked(tmp_path, monkeypatch):
    def score(y_true, y_score):
        raise AssertionError("no ROC-AUC is computed without the approval")

    outcome = {"status": scorer.BLOCKED, "reasons": ["approval-missing"]}
    monkeypatch.setattr(scorer, "tuning_approval_check", lambda *args, **kwargs: outcome)
    monkeypatch.setattr(scorer, "fold_roc_auc", score)
    with pytest.raises(scorer.TuningApprovalBlocked) as blocked:
        _metric(tmp_path).per_fold_roc_auc(FOLDS, LABELS, SCORES)
    assert blocked.value.reasons == ["approval-missing"]


def test_trial_metric_records_nothing(tmp_path, monkeypatch):
    monkeypatch.setattr(scorer, "tuning_approval_check", lambda *args, **kwargs: APPROVED)
    (tmp_path / "runs").mkdir()
    before = sorted(tmp_path.rglob("*"))
    _metric(tmp_path).per_fold_roc_auc(FOLDS, LABELS, SCORES)
    assert sorted(tmp_path.rglob("*")) == before


def test_unreadable_earlier_manifest_is_undecidable_and_blocked(tmp_path):
    folder = tmp_path / "runs" / "step34-study-00"
    folder.mkdir(parents=True)
    (folder / artifacts.MANIFEST_NAME).write_text("not json", encoding="utf-8")
    with pytest.raises(scorer.TuningApprovalBlocked) as blocked:
        _metric(tmp_path).per_fold_roc_auc(FOLDS, LABELS, SCORES)
    assert blocked.value.reasons == ["unreadable-input"]
