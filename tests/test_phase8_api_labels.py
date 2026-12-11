import importlib.util
import os
import sys
from pathlib import Path

import pytest

from src.explain.locked_model import ExplanationRefused
from src.pipeline import display_labels as labels
from src.pipeline.display_labels import LabelsRefused

ROOT = Path(__file__).resolve().parents[1]


def _helper():
    # Loaded by file path: under --import-mode=importlib the package ``tests`` is not importable by name.
    if "api_synthetic" not in sys.modules:
        spec = importlib.util.spec_from_file_location("api_synthetic", Path(__file__).with_name("api_synthetic.py"))
        module = importlib.util.module_from_spec(spec)
        sys.modules["api_synthetic"] = module
        spec.loader.exec_module(module)
    return sys.modules["api_synthetic"]


api = _helper()


@pytest.fixture(autouse=True, scope="module")
def isolated():
    # Only inside an isolated copy, recognised by the git ceiling of its run, must data and artifacts be absent.
    ceilings = [Path(item) for item in os.environ.get("GIT_CEILING_DIRECTORIES", "").split(os.pathsep) if item]
    if any(folder in ROOT.parents for folder in ceilings):
        for name in ("data", "artifacts"):
            assert not (ROOT / name).exists(), f"{name} exists beside the tests"


@pytest.fixture(scope="module")
def world(tmp_path_factory):
    return api.world(tmp_path_factory.mktemp("labels"))


def refused(callable_, *arguments):
    with pytest.raises(LabelsRefused) as caught:
        callable_(*arguments)
    return caught.value.reasons


def test_the_parsed_tables_are_the_rows_written_into_the_documents(world):
    tables = labels.checked_tables(world["root"], world["n_grades"])
    rows = api.label_rows(world["names"])
    # The English document of the synthetic world writes one label of this form, marked official, per feature.
    english = dict(api.english_rows(world["names"]))
    assert tables.english == {name: (english[name], "official") for name in world["names"]}
    assert tables.full == {name: full for name, full, _ in rows}
    assert tables.short == {name: short for name, _, short in rows}
    assert tables.grades == tuple(api.grade_rows(world["n_grades"]))
    name, full, short = rows[0]
    assert labels.field_labels(tables, name) == {
        "label_en": english[name], "label_mark": "official", "label_vi": full, "label_vi_short": short}
    info = labels.grade_info(tables, "G1")
    assert info["count"] == world["n_grades"] and info["code"] == "G1"
    assert {row[0]: row for row in api.grade_rows(world["n_grades"])}["G1"][1:] == (info["name_vi"], info["rank"])


def test_no_synthetic_label_holds_a_feature_name(world):
    tables = labels.checked_tables(world["root"], world["n_grades"])
    texts = [*(text for text, _ in tables.english.values()), *tables.full.values(), *tables.short.values()]
    assert len(texts) == 3 * len(world["names"])
    assert not [text for text in texts if any(name in text for name in world["names"])]


def test_an_unknown_feature_or_grade_is_refused(world):
    tables = labels.checked_tables(world["root"], world["n_grades"])
    assert refused(labels.field_labels, tables, "NOT_A_FEATURE") == [labels.FEATURES_DIFFER]
    assert refused(labels.grade_info, tables, "G0") == [labels.GRADES_DIFFER]


@pytest.mark.parametrize("rows", [
    lambda digest: [("OD-P8-7", "synthetic labels row without a token")],
    lambda digest: [("OD-P8-7", f"synthetic labels row {api.labels_token('0' * 64)}")],
    lambda digest: [("OD-P8-7", f"synthetic labels row {api.labels_token(digest)}"),
                    ("OD-P8-8", f"synthetic second row {api.labels_token(digest)}")],
    lambda digest: [("OD-P8-7", f"synthetic labels row {api.labels_token(digest)} {api.labels_token(digest)}")],
    lambda digest: [("OD-P8-7", f"synthetic labels row {api.labels_token(digest).replace('OWNER-APPROVED', 'DRAFT')}")],
])
def test_a_document_that_differs_from_its_token_or_a_token_missing_repeated_or_malformed_refuses(tmp_path, rows):
    world = api.world(tmp_path, p8_rows=rows)
    assert refused(labels.check_documents, world["root"]) == [labels.DIFFERS_FROM_TOKEN]


def _document(change):
    def build(names, n_grades):
        return api.vietnamese_document(change(api.label_rows(names)), api.grade_rows(n_grades))
    return build


@pytest.mark.parametrize("change", [
    lambda rows: rows[1:],
    lambda rows: [*rows, ("NOT_A_FEATURE", "Nhãn đầy đủ thêm", "Nhãn ngắn thêm")],
    lambda rows: [*rows, rows[0]],
    lambda rows: [(rows[0][0], "", rows[0][2]), *rows[1:]],
    lambda rows: [(rows[0][0], rows[0][1], ""), *rows[1:]],
    lambda rows: [(rows[0][0], rows[0][1], rows[1][2]), *rows[1:]],
    lambda rows: [(rows[0][0], rows[0][1], "x" * (labels.SHORT_LIMIT + 1)), *rows[1:]],
], ids=["feature-missing", "feature-added", "feature-repeated", "full-empty", "short-empty", "short-repeated",
        "short-too-long"])
def test_each_feature_or_short_label_fault_refuses(tmp_path, change):
    world = api.world(tmp_path, vietnamese=_document(change))
    assert refused(labels.check_documents, world["root"]) == [labels.FEATURES_DIFFER]


def test_a_label_row_without_its_short_label_cell_refuses(tmp_path):
    def build(names, n_grades):
        rows = api.label_rows(names)
        name, full, short = rows[0]
        # The first row loses its short-label cell, so it has five cells instead of six.
        return api.vietnamese_document(rows, api.grade_rows(n_grades)).replace(
            f"| {full} | {short} |".encode("utf-8"), f"| {full} |".encode("utf-8"), 1)

    world = api.world(tmp_path, vietnamese=build)
    assert refused(labels.check_documents, world["root"]) == [labels.FEATURES_DIFFER]


def test_a_short_label_at_the_limit_is_accepted(tmp_path):
    change = lambda rows: [(rows[0][0], rows[0][1], "x" * labels.SHORT_LIMIT), *rows[1:]]  # noqa: E731
    world = api.world(tmp_path, vietnamese=_document(change))
    assert labels.check_documents(world["root"]).short[world["names"][0]] == "x" * labels.SHORT_LIMIT


def test_a_document_without_its_label_table_refuses(tmp_path):
    def build(names, n_grades):
        return api.vietnamese_document(api.label_rows(names), api.grade_rows(n_grades)).replace(
            labels.LABEL_HEADER.encode("utf-8"), b"| Source feature | Vietnamese label |")
    world = api.world(tmp_path, vietnamese=build)
    assert refused(labels.check_documents, world["root"]) == [labels.FEATURES_DIFFER]


@pytest.mark.parametrize("change", [
    lambda rows: rows[1:],
    lambda rows: [*rows, rows[0]],
    lambda rows: [*rows, ("G0", "Bậc thêm", len(rows) + 1)],
    lambda rows: [(rows[0][0], rows[0][1], rows[1][2]), *rows[1:]],
    lambda rows: [(rows[0][0], "", rows[0][2]), *rows[1:]],
], ids=["code-missing", "code-repeated", "code-added", "rank-repeated", "name-empty"])
def test_each_grade_table_fault_refuses(change):
    n_grades = api.SCORE_CONFIG["GRADE_COUNT"]
    assert refused(labels.check_grade_table, tuple(change(api.grade_rows(n_grades))), n_grades) == [
        labels.GRADES_DIFFER]


def test_a_grade_table_for_another_grade_count_refuses():
    n_grades = api.SCORE_CONFIG["GRADE_COUNT"]
    assert refused(labels.check_grade_table, tuple(api.grade_rows(n_grades + 1)), n_grades) == [labels.GRADES_DIFFER]


def test_a_rank_that_is_not_a_number_refuses():
    document = api.vietnamese_document(api.label_rows(["N1"]), [("G1", "Bậc", "một")])
    assert refused(labels.vietnamese_rows, document) == [labels.GRADES_DIFFER]


def test_an_uncommitted_change_of_a_document_refuses(tmp_path):
    world = api.world(tmp_path)
    path = world["root"] / labels.VIETNAMESE
    path.write_bytes(path.read_bytes() + b"\n")
    with pytest.raises(ExplanationRefused, match="uncommitted-change"):
        labels.check_documents(world["root"])
