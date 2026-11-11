"""The predictor-list builder on a synthetic contract committed in a temporary repository."""

import json
import os
import subprocess

import pytest

from src.models import artifacts, predictor_lists

GROUPS = {
    "AMT_A": ["A", "B", "C", "D"],
    "AMT_B": ["B", "D"],
    "AMT_C": ["C", "D"],
    "NAME_A": ["A", "B", "C", "D"],
    "EXT_SOURCE_1": ["C", "D"],
    "EXT_SOURCE_2": ["C", "D"],
    "EXT_SOURCE_3": ["C", "D"],
}
NUMERIC = ["AMT_A", "AMT_B", "AMT_C", "EXT_SOURCE_1", "EXT_SOURCE_2", "EXT_SOURCE_3"]
STRING = ["NAME_A"]
D = {"numeric_predictors": NUMERIC, "string_predictors": STRING, "eligible_predictors": [*NUMERIC, *STRING],
     "excluded_sources": []}


def _contract():
    entries = [{"name": "SK_ID_CURR", "kind": "key", "ablation_groups": ["A", "B", "C", "D"]}]
    entries += [{"name": name, "kind": "predictor", "ablation_groups": groups} for name, groups in GROUPS.items()]
    return {"header": {"blocks": "never read", "threshold": "never read", "eligibility": {}}, "fields": [],
            "entries": entries}


def _git(root, *arguments):
    environment = {"PATH": "/usr/bin:/bin", "GIT_CONFIG_NOSYSTEM": "1", "GIT_CONFIG_GLOBAL": os.devnull}
    command = ["git", "-C", str(root), "-c", "user.name=test", "-c", "user.email=test@example.invalid", *arguments]
    subprocess.run(command, env=environment, check=True, capture_output=True)


def _repository(tmp_path):
    root = tmp_path / "repository"
    path = root / predictor_lists.CONTRACT_PATH
    path.parent.mkdir(parents=True)
    path.write_bytes(artifacts.canonical_json(_contract()))
    _git(root, "init", "--quiet", "--initial-branch=main")
    _git(root, "add", "--", predictor_lists.CONTRACT_PATH)
    _git(root, "commit", "--quiet", "-m", "contract")
    return root, artifacts.file_sha256(path)


def _tags():
    return predictor_lists.predictor_tags(predictor_lists.allowed_view(_contract()))


def _sets(lists):
    return {name: {*value["numeric_predictors"], *value["string_predictors"]} for name, value in lists.items()}


def test_x_is_d_without_the_three_named_predictors():
    lists = predictor_lists.build_lists(D, _tags())
    assert _sets(lists)["X"] == set(GROUPS) - set(predictor_lists.EXT_SOURCES)
    assert lists["X"]["excluded_sources"] == list(predictor_lists.EXT_SOURCES)


def test_a_within_b_and_c():
    sets = _sets(predictor_lists.build_lists(D, _tags()))
    assert sets["A"] == {"AMT_A", "NAME_A"}
    assert sets["A"] <= sets["B"] and sets["A"] <= sets["C"]


def test_b_and_c_within_d():
    sets = _sets(predictor_lists.build_lists(D, _tags()))
    assert sets["B"] <= set(GROUPS) and sets["C"] <= set(GROUPS)


def test_nesting_broken_by_the_tags_is_refused():
    tags = {**_tags(), "AMT_B": {"A", "D"}}
    with pytest.raises(predictor_lists.BuilderRefused, match="nested"):
        predictor_lists.build_lists(D, tags)


def test_column_guard_on_each_list():
    with_key = {**D, "numeric_predictors": [*NUMERIC, "SK_ID_CURR"]}
    tags = {**_tags(), "SK_ID_CURR": {"A", "B", "C", "D"}}
    with pytest.raises(ValueError):
        predictor_lists.build_lists(with_key, tags)


class _RecordingDict(dict):
    def __init__(self, *arguments):
        super().__init__(*arguments)
        self.accessed = []

    def __getitem__(self, key):
        self.accessed.append(key)
        return super().__getitem__(key)


def test_builder_reads_only_the_keys_that_od31_12_allows():
    contract = _RecordingDict(_contract())
    predictor_lists.allowed_view(contract)
    assert contract.accessed == ["entries"]


def test_builder_never_accesses_header_blocks_or_header_threshold():
    contract = _contract()
    header = _RecordingDict(contract["header"])
    contract = _RecordingDict({**contract, "header": header})
    predictor_lists.predictor_tags(predictor_lists.allowed_view(contract))
    assert "header" not in contract.accessed and not header.accessed


def test_builder_refuses_a_source_with_another_sha256_with_a_non_zero_exit(tmp_path, capsys):
    root, _ = _repository(tmp_path)
    configuration = tmp_path / "configuration-d.json"
    configuration.write_bytes(artifacts.canonical_json(D))
    output = tmp_path / "lists"
    output.mkdir()
    code = predictor_lists.main([
        "--repository-root", str(root), "--contract-sha256", "0" * 64, "--configuration-d", str(configuration),
        "--configuration-d-sha256", artifacts.file_sha256(configuration), "--output-directory", str(output),
    ])
    assert code != 0
    assert "differs from the SHA-256" in capsys.readouterr().out
    assert not list(output.iterdir())


def test_builder_prints_no_column_name_and_writes_the_lists_once(tmp_path, capsys):
    root, digest = _repository(tmp_path)
    configuration = tmp_path / "configuration-d.json"
    configuration.write_bytes(artifacts.canonical_json(D))
    output = tmp_path / "lists"
    output.mkdir()
    arguments = ["--repository-root", str(root), "--contract-sha256", digest, "--configuration-d", str(configuration),
                 "--configuration-d-sha256", artifacts.file_sha256(configuration), "--output-directory", str(output)]
    assert predictor_lists.main(arguments) == 0
    out = capsys.readouterr().out
    assert not [name for name in GROUPS if name in out]
    files = sorted(path.name for path in output.iterdir())
    assert files == sorted(predictor_lists.list_file_name(name) for name in predictor_lists.CONFIGURATIONS)
    x = json.loads((output / predictor_lists.list_file_name("X")).read_bytes())
    assert set(x) == {*predictor_lists.LIST_FIELDS, "excluded_sources"}
    assert predictor_lists.main(arguments) == 2


def test_lists_written_once(tmp_path):
    lists = predictor_lists.build_lists(D, _tags())
    predictor_lists.write_lists(tmp_path, lists)
    with pytest.raises(FileExistsError):
        predictor_lists.write_lists(tmp_path, lists)
