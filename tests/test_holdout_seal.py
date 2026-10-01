import numpy as np
import pandas as pd
import pytest

from src import config
from src.paths import PROJECT_ROOT
from src.pipeline import evidence as ev
from src.pipeline import splits

ID, TARGET = config.ID_COLUMN, config.TARGET_COLUMN
EVENT = {"phase": splits.UNLOCK_PHASE, "authorization": "synthetic test authorization"}


def _frame(n=500, seed=7):
    rng = np.random.default_rng(seed)
    ids = rng.choice(np.arange(100_000, 200_000), size=n, replace=False)
    labels = (rng.random(n) < 0.1).astype(np.int64)
    return pd.DataFrame({ID: ids, TARGET: labels})


def _sealed(root, frame=None):
    split = splits.make_split(_frame() if frame is None else frame)
    splits.write_artifacts(root, split, {"path": "source.parquet", "sha256": "0" * 64})
    ev.write_json(root / splits.SEAL_EVIDENCE_REL, splits.seal_record(root))
    return split


def _stat(path):
    # Metadata only: the real sealed files are never opened by the tests.
    if not path.exists():
        return None
    s = path.stat()
    return s.st_size, s.st_mtime_ns, s.st_ino


@pytest.fixture(autouse=True)
def real_seal_untouched():
    paths = [PROJECT_ROOT / rel for rel in (*splits.artifact_paths(), splits.SEAL_EVIDENCE_REL)]
    before = [_stat(p) for p in paths]
    yield
    assert [_stat(p) for p in paths] == before


def test_valid_split_is_disjoint_and_conserves_ids():
    frame = _frame()
    split = splits.make_split(frame)
    checks = splits.membership_checks(frame[ID], split)
    assert checks == {"overlap": 0, "union_equals_source": True, "missing": 0, "extra": 0,
                      "duplicates_development": 0, "duplicates_holdout": 0}
    assert len(split["holdout"]) == splits.expected_sizes(len(frame))["holdout_rows"] == 100
    assert list(split["development"]) == sorted(split["development"])
    assert list(split["holdout"]) == sorted(split["holdout"])


def test_overlap_is_detected():
    frame = _frame()
    split = splits.make_split(frame)
    split["holdout"] = np.append(split["holdout"], split["development"][0])
    assert splits.membership_checks(frame[ID], split)["overlap"] == 1


def test_missing_and_extra_ids_are_detected():
    frame = _frame()
    split = splits.make_split(frame)
    split["holdout"] = split["holdout"][1:]
    checks = splits.membership_checks(frame[ID], split)
    assert checks["missing"] == 1 and not checks["union_equals_source"]
    split["holdout"] = np.append(split["holdout"], 999_999_999)
    checks = splits.membership_checks(frame[ID], split)
    assert checks["extra"] == 1 and not checks["union_equals_source"]


def test_duplicates_are_detected():
    frame = _frame()
    split = splits.make_split(frame)
    split["development"] = np.append(split["development"], split["development"][0])
    assert splits.membership_checks(frame[ID], split)["duplicates_development"] == 1
    dup = pd.concat([frame, frame.iloc[:1]], ignore_index=True)
    checks = splits.source_checks(dup)
    assert checks["distinct_ids"] == checks["rows"] - 1


def test_abnormal_target_and_null_id_are_reported():
    frame = _frame().astype({TARGET: "float64", ID: "float64"})
    frame.loc[0, TARGET] = 2
    frame.loc[1, TARGET] = np.nan
    frame.loc[2, ID] = np.nan
    frame.loc[3, TARGET] = 0.5
    checks = splits.source_checks(frame)
    assert checks["target_values"] == [0, 0.5, 1, 2]
    assert checks["null_targets"] == 1
    assert checks["null_ids"] == 1


def test_stratification_tolerance():
    frame = _frame()
    split = splits.make_split(frame)
    counts = splits.partition_counts(frame, split)
    source = splits.class_counts(frame[TARGET])
    assert splits.stratification_problems(source, counts["holdout"]["class_counts"], counts["holdout"]["rows"]) == []
    skewed = {"0": counts["holdout"]["class_counts"]["0"] + 3, "1": counts["holdout"]["class_counts"]["1"] - 3}
    assert splits.stratification_problems(source, skewed, counts["holdout"]["rows"])


def test_folds_partition_development_with_class_tolerance():
    frame = _frame()
    split = splits.make_split(frame)
    counts = splits.partition_counts(frame, split)
    dev = counts["development"]
    assert set(split["folds"]) == set(range(config.N_FOLDS))
    assert splits.fold_partition_problems(dev["rows"], counts["folds"]) == []
    assert splits.fold_stratification_problems(dev["class_counts"], counts["folds"]) == []
    assert not set(split["holdout"]) & set(split["development"])


def test_fold_faults_are_detected():
    frame = _frame()
    split = splits.make_split(frame)
    split["folds"][0] = -1
    counts = splits.partition_counts(frame, split)
    assert splits.fold_partition_problems(counts["development"]["rows"], counts["folds"])
    skewed = dict(counts["folds"])
    skewed["class_counts"] = [{"0": c["0"] + 5, "1": c["1"]} for c in counts["folds"]["class_counts"]]
    assert splits.fold_stratification_problems(counts["development"]["class_counts"], skewed)


def test_membership_is_deterministic_and_order_invariant():
    frame = _frame()
    first = splits.membership_hashes(splits.make_split(frame))
    assert splits.membership_hashes(splits.make_split(frame)) == first
    shuffled = frame.sample(frac=1, random_state=3).reset_index(drop=True)
    assert splits.membership_hashes(splits.make_split(shuffled)) == first


def test_different_membership_writes_nothing(tmp_path):
    split = _sealed(tmp_path)
    before = {rel: (tmp_path / rel).read_bytes() for rel in splits.artifact_paths()}
    other = splits.make_split(_frame(seed=8))
    with pytest.raises(splits.HoldoutAccessError, match="authoritative"):
        splits.seal_split(tmp_path, other, {"path": "source.parquet", "sha256": "0" * 64}, None)
    assert {rel: (tmp_path / rel).read_bytes() for rel in splits.artifact_paths()} == before
    recorded = ev.read_json(tmp_path / splits.SEAL_EVIDENCE_REL)
    recorded["membership"] = {"hashes": splits.membership_hashes(split)}
    assert splits.seal_split(tmp_path, split, {"path": "source.parquet", "sha256": "0" * 64}, recorded)


def test_rebuilt_file_that_differs_from_the_recorded_seal_is_not_placed(tmp_path):
    split = _sealed(tmp_path)
    recorded = ev.read_json(tmp_path / splits.SEAL_EVIDENCE_REL)
    recorded["membership"] = {"hashes": splits.membership_hashes(split)}
    recorded["artifacts"][splits.HOLDOUT_KEY]["file_sha256"] = "f" * 64
    (tmp_path / splits.HOLDOUT_IDS_REL).unlink()
    with pytest.raises(splits.HoldoutAccessError, match="recorded seal"):
        splits.seal_split(tmp_path, split, {"path": "source.parquet", "sha256": "0" * 64}, recorded)
    assert list((tmp_path / splits.HOLDOUT_IDS_REL).parent.iterdir()) == []


def test_missing_unlock_log_with_sealed_artifacts_stops(tmp_path):
    split = _sealed(tmp_path)
    (tmp_path / splits.UNLOCK_LOG_REL).unlink()
    with pytest.raises(splits.HoldoutAccessError, match="missing"):
        splits.write_artifacts(tmp_path, split, {"path": "source.parquet", "sha256": "0" * 64})
    assert not (tmp_path / splits.UNLOCK_LOG_REL).exists()


def test_different_stored_membership_stops_and_equal_leaves_files_untouched(tmp_path):
    split = _sealed(tmp_path)
    hashes = splits.membership_hashes(split)
    holdout_file = tmp_path / splits.HOLDOUT_IDS_REL
    before = holdout_file.read_bytes()
    assert splits.authority_problems(tmp_path, hashes, hashes) == []
    splits.write_artifacts(tmp_path, split, {"path": "source.parquet", "sha256": "0" * 64})
    assert holdout_file.read_bytes() == before
    other = splits.membership_hashes(splits.make_split(_frame(seed=8)))
    assert splits.authority_problems(tmp_path, other, None)
    assert splits.authority_problems(tmp_path, hashes, other)


def test_development_loader_returns_ids_and_folds(tmp_path):
    split = _sealed(tmp_path)
    dev = splits.load_development(tmp_path)
    assert dev[ID].tolist() == split["development"].tolist()
    assert dev["fold"].tolist() == split["folds"].tolist()


def test_holdout_file_holds_only_ids(tmp_path):
    _sealed(tmp_path)
    record = splits.seal_record(tmp_path)
    assert record["artifacts"][splits.HOLDOUT_KEY]["columns"] == [ID]
    assert record[splits.LOG_KEY]["state"] == splits.initial_unlock_log()


def test_loader_refuses_while_sealed(tmp_path):
    _sealed(tmp_path)
    with pytest.raises(splits.HoldoutAccessError, match="no unlock event"):
        splits.open_holdout_ids(tmp_path, tmp_path / splits.UNLOCK_LOG_REL, tmp_path / splits.SEAL_EVIDENCE_REL)
    assert splits.sealed_access_refused(tmp_path)


def test_log_is_checked_before_the_sealed_file(tmp_path):
    _sealed(tmp_path)
    (tmp_path / splits.HOLDOUT_IDS_REL).unlink()
    with pytest.raises(splits.HoldoutAccessError, match="no unlock event"):
        splits.open_holdout_ids(tmp_path, tmp_path / splits.UNLOCK_LOG_REL, tmp_path / splits.SEAL_EVIDENCE_REL)


def test_loader_refuses_altered_log(tmp_path):
    _sealed(tmp_path)
    log = tmp_path / splits.UNLOCK_LOG_REL
    ev.write_json(log, {"unlock_count": 2, "events": [EVENT, EVENT]})
    with pytest.raises(splits.HoldoutAccessError, match="not valid"):
        splits.open_holdout_ids(tmp_path, log, tmp_path / splits.SEAL_EVIDENCE_REL)


def test_valid_unlock_opens_holdout(tmp_path):
    split = _sealed(tmp_path)
    log = tmp_path / splits.UNLOCK_LOG_REL
    splits.record_unlock(log, EVENT)
    assert ev.read_json(log) == {"unlock_count": 1, "events": [EVENT]}
    ids = splits.open_holdout_ids(tmp_path, log, tmp_path / splits.SEAL_EVIDENCE_REL)
    assert ids.tolist() == split["holdout"].tolist()


def test_non_integer_unlock_count_is_refused(tmp_path):
    _sealed(tmp_path)
    log = tmp_path / splits.UNLOCK_LOG_REL
    ev.write_json(log, {"unlock_count": True, "events": [EVENT]})
    with pytest.raises(splits.HoldoutAccessError, match="not valid"):
        splits.open_holdout_ids(tmp_path, log, tmp_path / splits.SEAL_EVIDENCE_REL)


def test_second_unlock_is_refused(tmp_path):
    _sealed(tmp_path)
    log = tmp_path / splits.UNLOCK_LOG_REL
    splits.record_unlock(log, EVENT)
    with pytest.raises(splits.HoldoutAccessError, match="already been unlocked"):
        splits.record_unlock(log, EVENT)


@pytest.mark.parametrize("event", [{"phase": "PHASE 3", "authorization": "x"},
                                   {"phase": splits.UNLOCK_PHASE, "authorization": " "},
                                   {"phase": splits.UNLOCK_PHASE}])
def test_invalid_unlock_event_is_refused(tmp_path, event):
    _sealed(tmp_path)
    log = tmp_path / splits.UNLOCK_LOG_REL
    with pytest.raises(splits.HoldoutAccessError, match="needs phase"):
        splits.record_unlock(log, event)
    assert ev.read_json(log) == splits.initial_unlock_log()


def test_hash_mismatch_is_refused(tmp_path):
    _sealed(tmp_path)
    log = tmp_path / splits.UNLOCK_LOG_REL
    splits.record_unlock(log, EVENT)
    holdout_file = tmp_path / splits.HOLDOUT_IDS_REL
    pd.DataFrame({ID: np.array([1, 2, 3], dtype=np.int64)}).to_parquet(holdout_file, index=False)
    with pytest.raises(splits.HoldoutAccessError, match="file hash"):
        splits.open_holdout_ids(tmp_path, log, tmp_path / splits.SEAL_EVIDENCE_REL)


def test_altered_unlock_log_blocks_a_rebuild(tmp_path):
    split = _sealed(tmp_path)
    splits.record_unlock(tmp_path / splits.UNLOCK_LOG_REL, EVENT)
    with pytest.raises(splits.HoldoutAccessError, match="initial state"):
        splits.write_artifacts(tmp_path, split, {"path": "source.parquet", "sha256": "0" * 64})


@pytest.mark.parametrize("source", [
    'x = "data/sealed/holdout_ids.parquet"\n',
    'x = "holdout_feature_table"\n',
    'x = "docs/evidence/09-holdout-seal/unlock_log.json"\n',
    "open_holdout_ids(a, b, c)\n",
    "splits.record_unlock(a, b)\n",
    "from src.pipeline.splits import open_holdout_ids as o\n",
    "pd.read_parquet(root / splits.HOLDOUT_IDS_REL)\n",
    "splits._holdout_ids_from_file(p)\n",
    "log = root / UNLOCK_LOG_REL\n",
    'x = "data/SEALED/ids.parquet"\n',
    'x = b"data/sealed"\n',
])
def test_access_scan_flags_sealed_access(source):
    assert splits.scan_source("src/features/example.py", source)


def test_access_scan_allows_owners_and_the_existence_guard():
    assert splits.scan_source("src/pipeline/splits.py", 'x = "data/sealed"\n') == []
    assert splits.scan_source("scripts/prepare_inputs.py", 'x = "data/sealed"\n') == []
    assert splits.scan_source("scripts/prepare_inputs.py", 'x = "data/sealed/holdout_ids.parquet"\n')


def test_repository_has_no_sealed_access_outside_the_loader():
    assert splits.access_scan(PROJECT_ROOT)["violations"] == []
