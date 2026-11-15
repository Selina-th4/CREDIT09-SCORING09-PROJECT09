"""The approval check of the refit token, on a temporary repository, a synthetic source run and a synthetic study run:
the steps it shares with the other tokens, the source-run, parameter and carried-list steps, and the scope of a token."""

import hashlib
import io
import json
import os
import subprocess

import pytest

from src.models import artifacts, comparisons, scorer, tuning

CODE = "OD-P3-20"
OTHER_CODE = "OD-P3-21"
LIST_CODE = "OD-P3-19"
STUDY_CODE = "OD-P3-8"
TUNED_CODE = "OD-P3-9"
CONFIGURATION_CODE = "OD-P3-12"
S1_CODE = "OD-P3-1"
STUDY_RUN = "step34-study-01"
SOURCE_RUN = "step34-tmain-01"
OS_RUN = "step35-os-01"
RUN = "step38-refit-xgboost-T-01"
PIN_SHA = "a" * 64
PROTOCOL_TEXT = "the protocol\n"
PROTOCOL_SHA = hashlib.sha256(PROTOCOL_TEXT.encode("utf-8")).hexdigest()
TB1 = {"lr_woe": comparisons.KEEP_T, "lr": comparisons.KEEP_T, "rf": comparisons.KEEP_T, "xgboost": "OS",
       "lightgbm": comparisons.HELD}
LIST_VALUES = {"lr_woe": "T", "lr": "T", "rf": "T", "xgboost": "T+OS", "lightgbm": "HELD"}
N_BEST = [120, 140, 130, 150, 110]


def _token(model="xgboost", configuration="T", run=RUN, source=SOURCE_RUN, digest=PROTOCOL_SHA):
    return (f"[REFIT APPROVAL: OWNER-APPROVED; MODEL: {model}; CONFIGURATION: {configuration}; RUN: {run}; "
            f"SOURCE-RUN: {source}; PROTOCOL-SHA256: {digest}]")


def _carried_list(values=None, pin=PIN_SHA):
    values = {**LIST_VALUES, **(values or {})}
    return (f"[CARRIED LIST: OWNER-RECORDED; PIN-FILE-1-SHA256: {pin}; "
            + "; ".join(f"{model}: {values[model]}" for model in artifacts.MODELS) + "]")


def _row(code, decision):
    return f"| {code} | {decision} | source |"


def _git(root, *arguments):
    environment = {"PATH": "/usr/bin:/bin", "GIT_CONFIG_NOSYSTEM": "1", "GIT_CONFIG_GLOBAL": os.devnull}
    command = ["git", "-C", str(root), "-c", "user.name=test", "-c", "user.email=test@example.invalid", *arguments]
    subprocess.run(command, env=environment, check=True, capture_output=True)


def _repository(tmp_path, rows=None, carried=None):
    """Write and commit a plan whose decision record holds the S1 row, the study, T and OS tokens, the carried-list
    record and ``rows`` (by default the refit token), and a protocol registered in the version register."""
    if rows is None:
        rows = [_row(CODE, _token())]
    lines = ["# Plan", "", "## 16. Decision record", "", "| ID | Decision | Source |", "|---|---|---|",
             _row(S1_CODE, scorer.S1_TOKEN),
             _row(STUDY_CODE, f"[TUNING APPROVAL: OWNER-APPROVED; RUN: NEXT; PROTOCOL-SHA256: {PROTOCOL_SHA}]"),
             _row(TUNED_CODE, f"[TUNED RUN APPROVAL: OWNER-APPROVED; STUDY-RUN: {STUDY_RUN}; "
                              f"PROTOCOL-SHA256: {PROTOCOL_SHA}]"),
             _row(CONFIGURATION_CODE, f"[CONFIGURATION RUN APPROVAL: OWNER-APPROVED; CONFIGURATION: OS; RUN: {OS_RUN}; "
                                      f"STUDY-RUN: {STUDY_RUN}; PROTOCOL-SHA256: {PROTOCOL_SHA}]")]
    lines += [_row(LIST_CODE, text) for text in ([_carried_list()] if carried is None else carried)]
    lines += [*rows, "", "## 17. Version register", "", "| Version | Commit | SHA-256 | Row |", "|---|---|---|---|",
              f"| 11 | commit | `{PROTOCOL_SHA}` | {S1_CODE} |", ""]
    root = tmp_path / "repository"
    for relative, text in ((scorer.PLAN_PATH, "\n".join(lines)), (scorer.PROTOCOL_PATH, PROTOCOL_TEXT)):
        path = root / relative
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(text, encoding="utf-8")
    _git(root, "init", "--quiet")
    _git(root, "add", "--", scorer.PLAN_PATH, scorer.PROTOCOL_PATH)
    _git(root, "commit", "--quiet", "-m", "records")
    return root


def _study_run(tmp_path, held=()):
    directory = tmp_path / "step-3-4" / STUDY_RUN
    listed = {}
    for model in artifacts.MODELS:
        (directory / model).mkdir(parents=True)
        oof = hashlib.sha256(model.encode("utf-8")).hexdigest()
        record = {"model": model, "trial_number": 0, "params": {"max_depth": 3} if model == "xgboost" else {},
                  "oof_sha256": oof, "t_status": tuning.HELD_T if model in held else tuning.FINAL}
        payload = artifacts.canonical_json(record)
        (directory / model / artifacts.T_RECORD_NAME).write_bytes(payload)
        listed[f"{model}/{artifacts.T_RECORD_NAME}"] = artifacts.sha256_bytes(payload)
        listed[artifacts.trial_oof_path(model, 0)] = oof
    manifest = {"run_kind": artifacts.STUDY_RUN, "run_id": STUDY_RUN, "approval": {"approval_code": STUDY_CODE},
                artifacts.MANIFEST_STATE: artifacts.MANIFEST_FINAL, "halted": False,
                "launch_status": tuning.COMPLETED_LAUNCH, "artifacts": listed}
    (directory / artifacts.MANIFEST_NAME).write_bytes(artifacts.canonical_json(manifest))
    return directory, manifest


def _source_run(tmp_path, n_best=N_BEST, run_end=True, differing=()):
    directory = tmp_path / "step-3-4" / SOURCE_RUN
    listed = {}
    for fold, value in zip(artifacts.FOLDS, n_best):
        relative = f"fold-{fold}/xgboost/{artifacts.FOLD_RECORD_NAME}"
        (directory / relative).parent.mkdir(parents=True)
        payload = artifacts.canonical_json({"n_best": value})
        (directory / relative).write_bytes(payload)
        listed[relative] = "0" * 64 if fold in differing else artifacts.sha256_bytes(payload)
    manifest = {"run_kind": artifacts.TUNED_MAIN_RUN, "run_id": SOURCE_RUN, "study_run_id": STUDY_RUN,
                "approval": {"approval_code": TUNED_CODE}, "artifacts": listed}
    if run_end:
        manifest[artifacts.RUN_END_FIELD] = artifacts.run_end_record()
    return directory, manifest


def _check(tmp_path, root, *, source=None, study=None, run_manifests=(), tb1=TB1, **changes):
    source_directory, source_manifest = source or _source_run(tmp_path)
    study_directory, study_manifest = study or _study_run(tmp_path)
    arguments = {"run_manifests": list(run_manifests), "run_id": RUN, "model": "xgboost", "configuration": "T",
                 "source_run_id": SOURCE_RUN, "source_manifest": source_manifest,
                 "source_directory": source_directory, "study_manifest": study_manifest,
                 "study_directory": study_directory, "pin_file_1_sha256": PIN_SHA, "tb1": tb1, **changes}
    return scorer.refit_approval_check(root, arguments.pop("approval_code", CODE), **arguments)


def test_well_formed_refit_token_approves_its_run_with_the_parameters_and_fold_n_best(tmp_path):
    outcome = _check(tmp_path, _repository(tmp_path))
    assert outcome["status"] == scorer.APPROVED
    assert outcome["params"] == {"max_depth": 3} and outcome["fold_n_best"] == N_BEST
    assert (outcome["model"], outcome["configuration"], outcome["run"]) == ("xgboost", "T", RUN)


@pytest.mark.parametrize("rows, reason", [
    ([], "approval-missing"),
    ([_row(CODE, _token()), _row(CODE, _token())], "approval-ambiguous"),
    ([_row(CODE, _token() + " " + _token())], "approval-ambiguous"),
    ([_row(CODE, _token()), _row(OTHER_CODE, f"[REFIT APPROVAL REVOKED: {CODE}]")], "approval-revoked"),
    ([_row(CODE, _token(digest="0" * 64))], "approval-stale"),
    ([_row(CODE, _token()), _row(OTHER_CODE, _token(run="step38-refit-xgboost-T-02"))], "approval-ambiguous"),
    ([_row(CODE, _token(model="lightgbm"))], "token-mismatch"),
    ([_row(CODE, _token(source="step34-tmain-02"))], "token-mismatch"),
])
def test_shared_steps_and_mismatches_block(tmp_path, rows, reason):
    outcome = _check(tmp_path, _repository(tmp_path, rows))
    assert outcome["status"] == scorer.BLOCKED and reason in outcome["reasons"]


def test_token_consumed_by_an_earlier_refit_run_blocks(tmp_path):
    earlier = {"run_kind": artifacts.REFIT_RUN, "run_id": "step38-refit-xgboost-T-00",
               "approval": {"approval_code": CODE}}
    outcome = _check(tmp_path, _repository(tmp_path), run_manifests=[earlier])
    assert "approval-consumed" in outcome["reasons"]


def test_a_refit_token_never_approves_another_model_or_configuration(tmp_path):
    root, source, study = _repository(tmp_path), _source_run(tmp_path), _study_run(tmp_path)
    assert "token-mismatch" in _check(tmp_path, root, source=source, study=study, model="lightgbm")["reasons"]
    assert "token-mismatch" in _check(tmp_path, root, source=source, study=study, configuration="OS")["reasons"]


def test_other_tokens_never_approve_a_refit_and_a_refit_row_leaves_their_check_unchanged(tmp_path):
    root = _repository(tmp_path)
    assert "approval-missing" in _check(tmp_path, root, approval_code=TUNED_CODE)["reasons"]
    outcome = scorer.tuning_approval_check(root, TUNED_CODE, token_kind=scorer.TUNED_TOKEN, caller=scorer.LAUNCHER,
                                           run_manifests=[_study_run(tmp_path / "other")[1]], run_id=SOURCE_RUN,
                                           study_run_id=STUDY_RUN)
    assert outcome["status"] == scorer.APPROVED


def test_source_run_without_its_run_end_record_blocks(tmp_path):
    outcome = _check(tmp_path, _repository(tmp_path), source=_source_run(tmp_path, run_end=False))
    assert "source-run-end-not-clean" in outcome["reasons"]


def test_source_run_under_another_token_blocks(tmp_path):
    directory, manifest = _source_run(tmp_path)
    manifest["approval"] = {"approval_code": STUDY_CODE}
    assert "source-run-token-differs" in _check(tmp_path, _repository(tmp_path), source=(directory, manifest))["reasons"]


def test_missing_source_manifest_blocks(tmp_path):
    directory, _ = _source_run(tmp_path)
    assert "source-manifest-missing" in _check(tmp_path, _repository(tmp_path), source=(directory, None))["reasons"]


def test_per_fold_record_that_differs_from_the_source_manifest_blocks(tmp_path):
    outcome = _check(tmp_path, _repository(tmp_path), source=_source_run(tmp_path, differing=(3,)))
    assert "source-fold-record-differs" in outcome["reasons"] and "fold-n-best-missing" in outcome["reasons"]


def test_booster_without_five_fold_n_best_blocks(tmp_path):
    outcome = _check(tmp_path, _repository(tmp_path), source=_source_run(tmp_path, n_best=[120, 140, None, 150, 110]))
    assert "fold-n-best-missing" in outcome["reasons"]


def test_study_manifest_without_its_study_token_blocks(tmp_path):
    directory, manifest = _study_run(tmp_path)
    manifest = {**manifest, "approval": {"approval_code": TUNED_CODE}}
    assert "study-manifest-without-token" in _check(tmp_path, _repository(tmp_path),
                                                    study=(directory, manifest))["reasons"]


def test_t_record_that_is_not_final_blocks(tmp_path):
    outcome = _check(tmp_path, _repository(tmp_path), study=_study_run(tmp_path, held=("xgboost",)))
    assert "t-record-not-final" in outcome["reasons"]


def test_missing_study_manifest_blocks(tmp_path):
    directory, _ = _study_run(tmp_path)
    outcome = _check(tmp_path, _repository(tmp_path), study=(directory, None))
    assert outcome["status"] == scorer.BLOCKED and "study-manifest-missing" in outcome["reasons"]


@pytest.mark.parametrize("change", ["rewritten", "removed"])
def test_t_record_that_differs_from_the_study_manifest_blocks(tmp_path, change):
    directory, manifest = _study_run(tmp_path)
    record = directory / "xgboost" / artifacts.T_RECORD_NAME
    if change == "removed":
        record.unlink()
    else:
        record.write_bytes(artifacts.canonical_json({"model": "xgboost", "t_status": tuning.FINAL,
                                                     "params": {"max_depth": 9}}))
    outcome = _check(tmp_path, _repository(tmp_path), study=(directory, manifest))
    assert outcome["status"] == scorer.BLOCKED and "t-record-differs-from-the-study-manifest" in outcome["reasons"]


def test_blocked_imbalance_choice_blocks_every_refit_of_that_model(tmp_path):
    root = _repository(tmp_path, carried=[_carried_list({"xgboost": comparisons.BLOCKED})])
    outcome = _check(tmp_path, root, tb1={**TB1, "xgboost": comparisons.BLOCKED})
    assert outcome["status"] == scorer.BLOCKED and "tb1-held-or-blocked" in outcome["reasons"]
    assert "carried-list-differs-from-tb1" not in outcome["reasons"]


@pytest.mark.parametrize("carried, reason", [
    ([], "carried-list-missing"),
    ([_carried_list(), _carried_list()], "carried-list-repeated"),
    ([_carried_list().replace("lr: T;", "lr: X;")], "carried-list-malformed"),
    ([_carried_list(pin="b" * 64)], "carried-list-pin-file-differs"),
    ([_carried_list({"rf": "T+CW"})], "carried-list-differs-from-tb1"),
])
def test_carried_list_record_that_is_missing_repeated_malformed_or_differs_blocks(tmp_path, carried, reason):
    outcome = _check(tmp_path, _repository(tmp_path, carried=carried))
    assert outcome["status"] == scorer.BLOCKED and reason in outcome["reasons"]


def test_list_derived_again_from_the_imbalance_choices_that_differs_blocks(tmp_path):
    outcome = _check(tmp_path, _repository(tmp_path), tb1={**TB1, "rf": "CW"})
    assert "carried-list-differs-from-tb1" in outcome["reasons"]


def test_configuration_not_on_the_carried_list_blocks(tmp_path):
    root = _repository(tmp_path, [_row(CODE, _token(configuration="CW", run="step38-refit-xgboost-CW-01"))])
    outcome = _check(tmp_path, root, configuration="CW", run_id="step38-refit-xgboost-CW-01")
    assert "not-on-carried-list" in outcome["reasons"]


def test_held_imbalance_choice_blocks_every_refit_of_that_model(tmp_path):
    root = _repository(tmp_path, [_row(CODE, _token(model="lightgbm", run="step38-refit-lightgbm-T-01"))])
    outcome = _check(tmp_path, root, model="lightgbm", run_id="step38-refit-lightgbm-T-01")
    assert "tb1-held-or-blocked" in outcome["reasons"]


def test_carried_list_is_derived_from_the_imbalance_choices_only():
    assert scorer.carried_list_from_tb1(TB1) == LIST_VALUES
    with pytest.raises(ValueError):
        scorer.carried_list_from_tb1({**TB1, "lr": "X"})


def test_refit_check_entry_answers_one_json_object_and_blocks_an_unreadable_input(tmp_path, monkeypatch, capsysbinary):
    monkeypatch.setattr("sys.stdin", type("Stdin", (), {"buffer": io.BytesIO(b"{}")})())
    assert scorer.refit_approval_check_main() == 0
    assert json.loads(capsysbinary.readouterr().out) == {"status": scorer.BLOCKED, "reasons": ["unreadable-input"]}
