import hashlib
import importlib.util
import json
from pathlib import Path
from types import SimpleNamespace

import pytest

ROOT = Path(__file__).resolve().parents[1]
SCRIPT = ROOT / "scripts" / "render_labels_check.py"
_SPEC = importlib.util.spec_from_file_location("render_labels_check", SCRIPT)
labels = importlib.util.module_from_spec(_SPEC)
_SPEC.loader.exec_module(labels)

# A planted dictionary: only rows of section 7 are official descriptions.
DICTIONARY = "\n".join([
    "# Planted dictionary",
    "## 6. Other section",
    "| `application_train.csv` | `AMT_GOODS_PRICE` | Outside section 7 | `planted.csv:9` |",
    "## 7. Official descriptions",
    "| Table | Column | Description | Source |",
    "|---|---|---|---|",
    "| `application_train.csv` | `AMT_CREDIT` | Planted credit amount | `planted.csv:1` |",
    "| `application_train.csv` | `AMT_ANNUITY` | Planted annuity | `planted.csv:2` |",
    "",
])
NAMES = ["AMT_CREDIT", "BUR_PRESENT"]


def names_record(tmp_path, names=NAMES, content=None):
    data = content if content is not None else json.dumps({"sources": [{"name": name} for name in names]}).encode()
    path = tmp_path / "names-record.json"
    path.write_bytes(data)
    return path, hashlib.sha256(data).hexdigest()


def documents(committed_labels):
    return {labels.DICTIONARY_PATH: DICTIONARY.encode("utf-8"), labels.LABELS_PATH: committed_labels}


def fake_runner(by_path, calls=None):
    def runner(argv, **options):
        if calls is not None:
            calls.append(argv)
        return SimpleNamespace(returncode=0, stdout=by_path[argv[-1].split(":", 1)[1]])
    return runner


@pytest.fixture
def rendered():
    return labels.render_text(NAMES, DICTIONARY).encode("utf-8")


@pytest.fixture
def out_dir(tmp_path):
    folder = tmp_path / "out"
    folder.mkdir()
    return folder


def test_render_reads_back_as_its_entries():
    text = labels.render_text(NAMES, DICTIONARY)
    assert labels.business_labels.parse_document(text) == [
        ("AMT_CREDIT", "F1", "official", "Planted credit amount"),
        ("BUR_PRESENT", "F5", "derived", "Client has at least one Credit Bureau credit"),
    ]


@pytest.mark.parametrize("names", [["lowercase_name"], ["AMT_GOODS_PRICE"], ["AMT_CREDIT", "AMT_CREDIT"]])
def test_render_refuses_a_name_without_a_label(names):
    with pytest.raises(labels.ExplanationRefused):
        labels.render_text(names, DICTIONARY)


def test_names_record_is_read_after_its_sha256_is_checked(tmp_path):
    path, sha256 = names_record(tmp_path)
    assert labels.source_names(path.read_bytes(), sha256) == NAMES


@pytest.mark.parametrize("expected, reason", [
    ("", "64 lowercase"),
    ("abc", "64 lowercase"),
    ("0" * 64, "differs from its SHA-256"),
])
def test_names_record_with_a_wrong_sha256_is_refused(tmp_path, expected, reason):
    path, _ = names_record(tmp_path)
    with pytest.raises(labels.RenderRefused, match=reason):
        labels.source_names(path.read_bytes(), expected)


def test_upper_case_sha256_is_refused(tmp_path):
    path, sha256 = names_record(tmp_path)
    with pytest.raises(labels.RenderRefused, match="64 lowercase"):
        labels.source_names(path.read_bytes(), sha256.upper())


@pytest.mark.parametrize("content", [
    b"not json",
    b'{"sources": []}',
    b'{"sources": [{"name": 1}]}',
    b'{"sources": [{"label": "x"}]}',
    b'{"other": []}',
])
def test_names_record_in_another_form_is_refused(tmp_path, content):
    path, sha256 = names_record(tmp_path, content=content)
    with pytest.raises(labels.RenderRefused, match="expected form"):
        labels.source_names(path.read_bytes(), sha256)


def test_committed_bytes_are_read_at_head(tmp_path):
    calls = []
    assert labels.committed_bytes("docs/x.md", tmp_path, fake_runner({"docs/x.md": b"x"}, calls)) == b"x"
    assert calls == [["git", "-C", str(tmp_path), "show", "HEAD:docs/x.md"]]


def test_committed_bytes_refuse_a_failed_read(tmp_path):
    with pytest.raises(labels.RenderRefused, match="could not be read at HEAD"):
        labels.committed_bytes("docs/x.md", tmp_path, lambda argv, **options: SimpleNamespace(returncode=128,
                                                                                             stdout=b""))


def test_compare_is_byte_for_byte():
    assert labels.compare(b"a\n", b"a\n") == "byte-equal"
    assert labels.compare(b"a\n", b"a\r\n") == "differs"
    assert labels.compare(b"a\n", b"a") == "differs"


def test_output_folder_refusals(tmp_path, out_dir):
    with pytest.raises(labels.RenderRefused, match="absolute"):
        labels.checked_output_folder("out")
    with pytest.raises(labels.RenderRefused, match="outside the repository"):
        labels.checked_output_folder(ROOT / "scripts")
    with pytest.raises(labels.RenderRefused, match="does not exist"):
        labels.checked_output_folder(tmp_path / "missing")
    assert labels.checked_output_folder(out_dir) == out_dir.resolve()
    (out_dir / labels.OUTPUT_NAME).write_text("", encoding="utf-8")
    with pytest.raises(labels.RenderRefused, match="already exists"):
        labels.checked_output_folder(out_dir)


def test_run_writes_the_document_once_and_compares_it(tmp_path, out_dir, rendered):
    path, sha256 = names_record(tmp_path)
    runner = fake_runner(documents(rendered))
    assert labels.run(path, sha256, out_dir, repository=tmp_path, runner=runner) == "byte-equal"
    assert (out_dir / labels.OUTPUT_NAME).read_bytes() == rendered
    with pytest.raises(labels.RenderRefused, match="already exists"):
        labels.run(path, sha256, out_dir, repository=tmp_path, runner=runner)


def test_run_reports_a_different_committed_document(tmp_path, out_dir, rendered):
    path, sha256 = names_record(tmp_path)
    runner = fake_runner(documents(rendered + b"\n"))
    assert labels.run(path, sha256, out_dir, repository=tmp_path, runner=runner) == "differs"


@pytest.mark.parametrize("same, word, code", [(True, "byte-equal", 0), (False, "differs", 1)])
def test_main_prints_only_the_comparison_word(tmp_path, out_dir, rendered, monkeypatch, capsys, same, word, code):
    path, sha256 = names_record(tmp_path)
    by_path = documents(rendered if same else b"other\n")
    monkeypatch.setattr(labels, "committed_bytes", lambda name, repository=None, runner=None: by_path[name])
    assert labels.main(["--names-record", str(path), "--names-record-sha256", sha256, "--out-dir", str(out_dir)]) \
        == code
    assert capsys.readouterr().out == f"{word}\n"


def test_main_refuses_a_record_that_differs_from_its_sha256(tmp_path, out_dir, capsys):
    path, _ = names_record(tmp_path)
    assert labels.main(["--names-record", str(path), "--names-record-sha256", "0" * 64, "--out-dir",
                        str(out_dir)]) == 2
    assert capsys.readouterr().out == "REFUSED: the names record differs from its SHA-256\n"
    assert not (out_dir / labels.OUTPUT_NAME).exists()


def test_main_shows_only_the_error_type_of_a_missing_record(tmp_path, out_dir, capsys):
    assert labels.main(["--names-record", str(tmp_path / "missing.json"), "--names-record-sha256", "0" * 64,
                        "--out-dir", str(out_dir)]) == 2
    assert capsys.readouterr().out == "ERROR: FileNotFoundError\n"


def test_main_refusal_of_a_name_does_not_print_the_name(tmp_path, out_dir, monkeypatch, capsys):
    path, sha256 = names_record(tmp_path, names=["planted_lowercase_name"])
    monkeypatch.setattr(labels, "committed_bytes", lambda name, repository=None, runner=None: documents(b"")[name])
    assert labels.main(["--names-record", str(path), "--names-record-sha256", sha256, "--out-dir", str(out_dir)]) == 2
    output = capsys.readouterr().out
    assert output.startswith("REFUSED: ") and "planted_lowercase_name" not in output
