"""Pin files on synthetic files: the form of a pin file, its SHA-256 and the files read against it."""

import re

import pytest

from src.models import artifacts, pin_files

MANIFEST_PATH = "artifacts/phase3/step-3-4/step34-tmain-01/run-manifest.json"
SCORES_PATH = "artifacts/phase3/step-3-4/step34-tmain-01/lr/scores.json"


def _repository(tmp_path):
    """Write two synthetic run files under a temporary repository root and return the root and their lines."""
    root = tmp_path / "repository"
    contents = {MANIFEST_PATH: b'{"run_kind":"tuned-main"}\n', SCORES_PATH: b'{"dec060_status":"not-flagged"}\n'}
    lines = []
    for rel, data in contents.items():
        path = root / rel
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(data)
    lines.append((artifacts.sha256_bytes(contents[SCORES_PATH]), pin_files.SCORES, "step34-tmain-01", SCORES_PATH))
    lines.append((artifacts.sha256_bytes(contents[MANIFEST_PATH]), pin_files.RUN_MANIFEST, "step34-tmain-01",
                  MANIFEST_PATH))
    return root, lines


def _text(lines):
    return "".join("\t".join(line) + "\n" for line in sorted(lines, key=lambda line: line[3]))


def _pin_file(tmp_path, text):
    path = tmp_path / "pin-file.txt"
    path.write_bytes(text.encode("utf-8"))
    return path, artifacts.sha256_bytes(text.encode("utf-8"))


def _refusal(call):
    with pytest.raises(pin_files.PinFileRefused) as refused:
        call()
    return refused.value.reason


def test_a_well_formed_pin_file_is_read_by_path(tmp_path):
    _, lines = _repository(tmp_path)
    path, digest = _pin_file(tmp_path, _text(lines))
    pins = pin_files.read_pin_file(path, digest)
    assert set(pins) == {MANIFEST_PATH, SCORES_PATH}
    assert pins[SCORES_PATH] == pin_files.Pin(lines[0][0], pin_files.SCORES, "step34-tmain-01")


def test_a_pin_file_whose_digest_differs_from_its_row_is_refused(tmp_path):
    _, lines = _repository(tmp_path)
    path, digest = _pin_file(tmp_path, _text(lines))
    other = ("0" if digest[0] != "0" else "1") + digest[1:]
    assert _refusal(lambda: pin_files.read_pin_file(path, other)) == "pin-file-differs"


def test_a_malformed_expected_digest_is_refused(tmp_path):
    _, lines = _repository(tmp_path)
    path, digest = _pin_file(tmp_path, _text(lines))
    assert _refusal(lambda: pin_files.read_pin_file(path, digest.upper())) == "pin-file-sha256-malformed"


def test_a_missing_pin_file_is_refused(tmp_path):
    assert _refusal(lambda: pin_files.read_pin_file(tmp_path / "absent.txt", "a" * 64)) == "pin-file-unreadable"


@pytest.mark.parametrize("change", [
    lambda line: line.rsplit("\t", 1)[0],
    lambda line: line.replace("\t", " ", 1),
    lambda line: line + "\textra",
    lambda line: line.upper(),
    lambda line: line.replace("scores", "results"),
    lambda line: line.replace("step34-tmain-01\t", "-run\t"),
    lambda line: line.replace("artifacts/", "/artifacts/"),
    lambda line: line.replace("artifacts/", "../artifacts/"),
])
def test_a_malformed_line_is_refused(tmp_path, change):
    _, lines = _repository(tmp_path)
    text = _text(lines)
    first, rest = text.split("\n", 1)
    path, digest = _pin_file(tmp_path, change(first) + "\n" + rest)
    assert _refusal(lambda: pin_files.read_pin_file(path, digest)) == "pin-line-malformed"


def test_a_blank_line_is_refused(tmp_path):
    _, lines = _repository(tmp_path)
    path, digest = _pin_file(tmp_path, _text(lines).replace("\n", "\n\n", 1))
    assert _refusal(lambda: pin_files.read_pin_file(path, digest)) == "pin-line-malformed"


def test_an_empty_pin_file_is_refused(tmp_path):
    path, digest = _pin_file(tmp_path, "")
    assert _refusal(lambda: pin_files.read_pin_file(path, digest)) == "pin-file-without-final-newline"


def test_a_pin_file_without_its_final_newline_is_refused(tmp_path):
    _, lines = _repository(tmp_path)
    path, digest = _pin_file(tmp_path, _text(lines)[:-1])
    assert _refusal(lambda: pin_files.read_pin_file(path, digest)) == "pin-file-without-final-newline"


def test_a_repeated_path_is_refused(tmp_path):
    _, lines = _repository(tmp_path)
    text = _text(lines)
    first = text.split("\n", 1)[0]
    path, digest = _pin_file(tmp_path, first + "\n" + first + "\n")
    assert _refusal(lambda: pin_files.read_pin_file(path, digest)) == "pin-path-repeated"


def test_lines_out_of_path_order_are_refused(tmp_path):
    _, lines = _repository(tmp_path)
    text = "".join("\t".join(line) + "\n" for line in sorted(lines, key=lambda line: line[3], reverse=True))
    path, digest = _pin_file(tmp_path, text)
    assert _refusal(lambda: pin_files.read_pin_file(path, digest)) == "pin-lines-not-sorted"


def test_a_kind_of_the_second_pin_file_is_refused_in_the_first(tmp_path):
    _, lines = _repository(tmp_path)
    line = ("a" * 64, pin_files.UD58_OUTPUT, "step-3-7", "artifacts/phase3/step-3-7/ud58-01/ud58.json")
    path, digest = _pin_file(tmp_path, _text([*lines, line]))
    assert _refusal(lambda: pin_files.read_pin_file(path, digest)) == "pin-line-malformed"
    assert len(pin_files.read_pin_file(path, digest, pin_files.PIN_FILE_2_KINDS + pin_files.PIN_FILE_1_KINDS)) == 3


def test_a_pinned_file_is_returned_with_the_bytes_compared(tmp_path):
    root, lines = _repository(tmp_path)
    path, digest = _pin_file(tmp_path, _text(lines))
    pins = pin_files.read_pin_file(path, digest)
    data = pin_files.read_pinned(pins, root, SCORES_PATH, pin_files.SCORES)
    assert data == (root / SCORES_PATH).read_bytes()


def test_a_pinned_file_whose_bytes_differ_is_refused(tmp_path):
    root, lines = _repository(tmp_path)
    path, digest = _pin_file(tmp_path, _text(lines))
    pins = pin_files.read_pin_file(path, digest)
    (root / SCORES_PATH).write_bytes(b'{"dec060_status":"held"}\n')
    assert _refusal(lambda: pin_files.read_pinned(pins, root, SCORES_PATH, pin_files.SCORES)) == "pinned-file-differs"


def test_a_file_without_a_line_or_of_another_kind_is_refused(tmp_path):
    root, lines = _repository(tmp_path)
    path, digest = _pin_file(tmp_path, _text(lines))
    pins = pin_files.read_pin_file(path, digest)
    other = "artifacts/phase3/step-3-4/step34-tmain-01/rf/scores.json"
    assert _refusal(lambda: pin_files.read_pinned(pins, root, other, pin_files.SCORES)) == "file-not-pinned"
    assert _refusal(lambda: pin_files.read_pinned(pins, root, SCORES_PATH, pin_files.RUN_MANIFEST)) == (
        "pinned-kind-differs"
    )


def test_a_missing_or_linked_pinned_file_is_refused(tmp_path):
    root, lines = _repository(tmp_path)
    path, digest = _pin_file(tmp_path, _text(lines))
    pins = pin_files.read_pin_file(path, digest)
    target = root / SCORES_PATH
    copy = tmp_path / "copy.json"
    copy.write_bytes(target.read_bytes())
    target.unlink()
    assert _refusal(lambda: pin_files.read_pinned(pins, root, SCORES_PATH, pin_files.SCORES)) == "pinned-file-missing"
    target.symlink_to(copy)
    assert _refusal(lambda: pin_files.read_pinned(pins, root, SCORES_PATH, pin_files.SCORES)) == "pinned-file-missing"


def test_no_refusal_carries_a_digest(tmp_path):
    root, lines = _repository(tmp_path)
    path, digest = _pin_file(tmp_path, _text(lines))
    pins = pin_files.read_pin_file(path, digest)
    (root / SCORES_PATH).write_bytes(b"changed\n")
    with pytest.raises(pin_files.PinFileRefused) as refused:
        pin_files.read_pinned(pins, root, SCORES_PATH, pin_files.SCORES)
    assert not re.search(r"[0-9a-f]{64}", str(refused.value))
