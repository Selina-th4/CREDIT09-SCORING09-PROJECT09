import csv
import importlib.util
import io
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]


def _load(name, relative):
    # Loaded by file path: the scripts folder is not a package.
    spec = importlib.util.spec_from_file_location(name, ROOT / relative)
    module = importlib.util.module_from_spec(spec)
    sys.modules[name] = module
    spec.loader.exec_module(module)
    return module


builder = _load("build_evaluation_report", "scripts/build_evaluation_report.py")

KNOWN_HASH, OTHER_HASH = "ab" * 32, "cd" * 32


def _row(row_id, status, note="", evidence="an invented record", kind="boundary", **changes):
    return {"id": row_id, "source": "an invented source", "statement": f"Invented criterion {row_id}.", "type": kind,
            "status": status, "evidence": evidence, "checked_by": "session-read", "checked_at": "2000-01-02",
            "note": note, **changes}


def _rows():
    return [_row("A-1", "met", kind="principle"),
            _row("A-2", "met-relayed", checked_by="owner-relayed"),
            _row("A-3", "not met", "Cause: an invented cause."),
            _row("A-4", "not measured", "No invented artifact exists.", evidence=""),
            _row("A-5", "superseded", "Superseded by an invented decision."),
            _row("A-6", "met", checked_by="script", kind="principle")]


def _register(rows, header=None):
    out = io.StringIO(newline="")
    writer = csv.writer(out, lineterminator="\n")
    writer.writerow(header or builder.HEADER)
    writer.writerows([list(row.values()) for row in rows])
    return out.getvalue().encode("utf-8")


def _markers(part, inside="\n"):
    return f"<!-- generated:{part}:start -->{inside}<!-- generated:{part}:end -->"


def _report(parts=builder.PARTS):
    sections = "".join(f"\n## Part {part}\n\nHand text with trà and a trailing space. \n\n{_markers(part)}\n"
                       for part in parts)
    return f"# Invented report\n{sections}\nLast line without a line end"


@pytest.fixture
def files(tmp_path):
    register, report = tmp_path / "register.csv", tmp_path / "report.md"
    register.write_bytes(_register(_rows()))
    report.write_bytes(_report().encode("utf-8"))
    return register, report


def _main(files, *extra):
    return builder.main(["--register-path", str(files[0]), "--report-path", str(files[1]), *map(str, extra)])


def _reasons(rows, known_hashes=frozenset()):
    with pytest.raises(builder.ReportRefused) as refusal:
        builder.checked_rows(_register(rows), known_hashes)
    return refusal.value.reasons


def test_a_sound_register_is_accepted_in_file_order():
    assert [row["id"] for row in builder.checked_rows(_register(_rows()))] == ["A-1", "A-2", "A-3", "A-4", "A-5", "A-6"]


def test_another_header_is_refused():
    swapped = [builder.HEADER[1], builder.HEADER[0], *builder.HEADER[2:]]
    with pytest.raises(builder.ReportRefused, match="register-header-differs"):
        builder.checked_rows(_register(_rows(), header=swapped))


def test_a_register_without_rows_or_not_readable_is_refused():
    with pytest.raises(builder.ReportRefused, match="register-without-rows"):
        builder.checked_rows(_register([]))
    for data in (b"\xff\xfe", b'id,"open quote\n'):
        with pytest.raises(builder.ReportRefused, match="register-unreadable"):
            builder.checked_rows(data)


def test_a_row_with_another_number_of_cells_is_refused():
    short = _rows()
    del short[2]["note"]
    assert _reasons(short) == ["row 3: cell-count-differs"]


def test_a_repeated_id_is_refused():
    rows = _rows()
    rows[4]["id"] = "A-1"
    assert _reasons(rows) == ["A-1: id-repeated"]


# Each case plants one fault in one sound row: position, column, planted value, expected reason.
PLANTED_FAULTS = [
    (0, "id", " ", "id-empty"),
    (0, "statement", "", "statement-empty"),
    (0, "status", "partly met", "status-unknown"),
    (0, "checked_by", "someone", "checked-by-unknown"),
    (0, "evidence", " ", "evidence-missing"),
    (1, "evidence", "", "evidence-missing"),
    (2, "evidence", "", "evidence-missing"),
    (4, "evidence", "", "evidence-missing"),
    (3, "note", "", "reason-missing"),
    (2, "note", "Not done.", "cause-missing"),
    (4, "note", "Changed later.", "decision-missing"),
    (0, "note", "first line\nsecond line", "line-break-in-cell"),
    (0, "evidence", f"a file with SHA-256 {OTHER_HASH}", "hash-not-in-list"),
]


@pytest.mark.parametrize(("position", "column", "value", "reason"), PLANTED_FAULTS)
def test_a_planted_fault_in_a_row_is_refused(position, column, value, reason):
    rows = _rows()
    rows[position][column] = value
    assert _reasons(rows, {KNOWN_HASH}) == [f"row {position + 1}: {reason}"]


def test_a_quoted_hash_is_accepted_only_from_the_given_list(files, tmp_path, capsys):
    rows = _rows()
    rows[0]["evidence"] = f"a file ({KNOWN_HASH.upper()})"
    files[0].write_bytes(_register(rows))
    hash_list = tmp_path / "hashes.txt"
    hash_list.write_text(f"{KNOWN_HASH}  some-file.json\n\n", encoding="utf-8")
    assert _main(files) == 2
    assert _main(files, "--hash-list", hash_list) == 0
    hash_list.write_text("not a hash  some-file.json\n", encoding="utf-8")
    assert _main(files, "--hash-list", hash_list) == 2
    refusals = [line for line in capsys.readouterr().out.splitlines() if line.startswith("REFUSED")]
    assert refusals == ["REFUSED: row 1: hash-not-in-list", "REFUSED: hash-list-malformed"]


def test_the_parts_hold_the_counts_the_lists_and_every_row():
    parts = builder.generated_parts(builder.checked_rows(_register(_rows())))
    assert tuple(parts) == builder.PARTS
    assert parts["counts"].splitlines()[2:] == ["| met | 2 |", "| met-relayed | 1 |", "| not met | 1 |",
                                                "| not measured | 1 |", "| superseded | 1 |", "| all | 6 |"]
    assert parts["counts-by-type"].splitlines()[2:] == ["| boundary | 0 | 1 | 1 | 1 | 1 | 4 |",
                                                        "| principle | 2 | 0 | 0 | 0 | 0 | 2 |",
                                                        "| all types | 2 | 1 | 1 | 1 | 1 | 6 |"]
    assert parts["not-met"].splitlines()[2:] == ["| A-3 | Invented criterion A-3. | Cause: an invented cause. |"]
    assert parts["not-measured"].splitlines()[2:] == [
        "| A-4 | Invented criterion A-4. | No invented artifact exists. |"]
    table = parts["full-table"].splitlines()[2:]
    assert [line.split(" | ")[0] for line in table] == [f"| A-{number}" for number in range(1, 7)]


def test_the_full_table_prints_who_checked_a_row_in_plain_words():
    table = builder.generated_parts(_rows())["full-table"].splitlines()[2:]
    assert [line.split(" | ")[3] for line in table] == ["evidence read", "owner's word", *["evidence read"] * 3,
                                                        "script"]
    assert "session-read" not in "".join(table) and "owner-relayed" not in "".join(table)


def test_a_status_without_rows_gets_a_sentence_and_not_an_empty_table():
    parts = builder.generated_parts(_rows()[:1])
    assert parts["not-met"] == parts["not-measured"] == "No row has this status."


def test_a_cell_cannot_break_the_table_or_forge_a_marker():
    rows = _rows()
    rows[0]["note"] = "left | right " + _markers("counts", "")
    built = builder.build_report(_report(), rows)
    assert "left \\| right &lt;!-- generated:counts:start" in built
    assert builder.build_report(built, rows) == built


def test_two_builds_give_equal_bytes_and_the_check_accepts_them(files, capsys):
    assert _main(files) == 0
    first = files[1].read_bytes()
    assert _main(files) == 0
    assert files[1].read_bytes() == first
    assert _main(files, "--check") == 0
    out = capsys.readouterr().out.splitlines()
    assert out[-3:] == ["all: 6", f"report lines: {len(first.splitlines())}", "report matches the register"]
    assert out[:5] == ["met: 2", "met-relayed: 1", "not met: 1", "not measured: 1", "superseded: 1"]


def test_the_text_outside_the_markers_is_kept_byte_for_byte(files):
    before = _report().replace("\n## Part not-met\n", "\r\n## Part not-met\r\n")
    files[1].write_bytes(before.encode("utf-8"))
    assert _main(files) == 0
    after = files[1].read_bytes().decode("utf-8")
    assert after != before
    assert builder.split_report(after) == builder.split_report(before)


def test_the_check_refuses_a_report_that_differs_and_writes_nothing(files, capsys):
    assert _main(files, "--check") == 2
    assert files[1].read_bytes() == _report().encode("utf-8")
    assert _main(files) == 0
    built = files[1].read_bytes()
    edited = built.replace(b"| met | 2 |", b"| met | 3 |")
    assert edited != built
    files[1].write_bytes(edited)
    assert _main(files, "--check") == 2
    assert files[1].read_bytes() == edited
    files[1].write_bytes(built)
    changed = _rows()
    changed[5].update({"status": "not met", "note": "Cause: an invented change."})
    files[0].write_bytes(_register(changed))
    assert _main(files, "--check") == 2
    assert files[1].read_bytes() == built
    refusals = [line for line in capsys.readouterr().out.splitlines() if line.startswith("REFUSED")]
    assert refusals == ["REFUSED: report-differs-from-the-register"] * 3


def _first_marker_gone(text):
    return text.replace("<!-- generated:counts:start -->", "")


def _first_part_twice(text):
    return text + _markers("counts")


def _unknown_part(text):
    return text + _markers("summary")


def _two_parts_swapped(text):
    return _report(("counts-by-type", "counts", *builder.PARTS[2:]))


@pytest.mark.parametrize(("plant", "reason"), [
    (_first_marker_gone, "marker-missing: counts start"),
    (_first_part_twice, "marker-repeated: counts start, marker-repeated: counts end"),
    (_unknown_part, "marker-unknown: summary start, marker-unknown: summary end"),
    (_two_parts_swapped, "marker-order-differs"),
])
def test_a_missing_repeated_unknown_or_misplaced_marker_is_refused(files, capsys, plant, reason):
    planted = plant(_report()).encode("utf-8")
    files[1].write_bytes(planted)
    assert _main(files) == 2 and _main(files, "--check") == 2
    assert capsys.readouterr().out.splitlines() == [f"REFUSED: {reason}"] * 2
    assert files[1].read_bytes() == planted


@pytest.mark.parametrize("sentence", [
    "The register holds 6 rows.", "It has 6 grouped criteria.", "There are six criteria.", "Twenty-one criteria pass.",
    "Here **2** are met.", "Two are not met.", "The result is met: 2.", "not measured = 1", "This holds for 2 of 6.",
    "It holds for 2 out of the 6.", "We count ninety register rows.",
])
def test_a_typed_count_outside_the_markers_is_refused(files, capsys, sentence):
    planted = _report().replace("Hand text", f"{sentence} Hand text", 1).encode("utf-8")
    files[1].write_bytes(planted)
    assert _main(files) == 2 and _main(files, "--check") == 2
    assert capsys.readouterr().out.splitlines() == ["REFUSED: typed-count-outside-the-markers"] * 2
    assert files[1].read_bytes() == planted


@pytest.mark.parametrize("sentence", [
    "See row AB-C4-10 and section 7.1.", "The criteria of PHASE 0 criteria lists.", "The five statuses are explained.",
    "A swap between two rows with the same label.", "Row AB-C4-8 met its gate.", "See section 14 rows AB-1 and AB-2.",
])
def test_a_reference_or_a_row_of_data_is_not_a_typed_count(sentence):
    assert builder.typed_counts(sentence) == 0


def test_a_missing_file_prints_the_error_type_only(files, capsys):
    files[1].unlink()
    assert _main(files) == 2
    assert capsys.readouterr().out.strip() == "ERROR: FileNotFoundError"
    assert not files[1].exists()


def test_the_committed_report_matches_the_committed_register(capsys):
    assert builder.main(["--check"]) == 0
    assert capsys.readouterr().out.splitlines()[-1] == "report matches the register"
