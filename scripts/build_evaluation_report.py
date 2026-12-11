"""Generated parts of the evaluation report, built from the criteria register.

The register is a CSV file with one row per criterion. It is checked before it is used, and a register that breaks a
rule is refused as a whole. Only the text between the fixed markers of the report is written: the counts per status,
the counts per status and type, the rows not measured, the rows not met and the full table. Every character outside the
markers is kept, and a count of rows typed there is refused, so that each count in the report comes from the register.
The output depends on the register alone and keeps its order.
"""

from __future__ import annotations

import argparse
import csv
import io
import re
import sys
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
REGISTER_PATH = ROOT / "docs" / "evaluation-register.csv"
REPORT_PATH = ROOT / "docs" / "evaluation-report.md"

HEADER = ["id", "source", "statement", "type", "status", "evidence", "checked_by", "checked_at", "note"]
MET, RELAYED, NOT_MET, NOT_MEASURED, SUPERSEDED = "met", "met-relayed", "not met", "not measured", "superseded"
STATUSES = (MET, RELAYED, NOT_MET, NOT_MEASURED, SUPERSEDED)
CHECKED_BY_WORDS = {"session-read": "evidence read", "owner-relayed": "owner's word", "script": "script"}
CAUSE_MARK = "cause:"
SUPERSEDED_MARK = "superseded"
SHA256_LENGTH = 64
HEX_WORD = re.compile(r"(?<![0-9A-Za-z])[0-9A-Fa-f]+(?![0-9A-Za-z])")

# The parts in the order in which their markers stand in the report.
PARTS = ("counts", "counts-by-type", "not-measured", "not-met", "full-table")
MARKER = re.compile(r"<!-- generated:([a-z-]+):(start|end) -->")

_DIGITS = r"(?<!PHASE )(?<!STEP )(?<!section )(?<![\w.,-])\d+"
_WORDS = (r"\b(?:two|three|four|five|six|seven|eight|nine|ten|eleven|twelve|(?:thir|four|fif|six|seven|eigh|nine)teen|"
          r"(?:twen|thir|for|fif|six|seven|eigh|nine)ty(?:-\w+)?|hundred)")
_STATUS = r"(?:met-relayed|not\s+met|not\s+measured|superseded|met)\b"
TYPED_COUNTS = (
    re.compile(rf"{_DIGITS}\s+(?:\w+\s+)?(?:rows?|criteria|criterion)\b", re.IGNORECASE),
    # A number word before plain "rows" is allowed: the report also speaks of rows of data.
    re.compile(rf"{_WORDS}\s+(?:\w+\s+)?(?:criteria|criterion|register\s+rows?)\b", re.IGNORECASE),
    re.compile(rf"(?:{_DIGITS}|{_WORDS})\s+(?:rows?\s+)?(?:are\s+|were\s+|is\s+|was\s+)?{_STATUS}", re.IGNORECASE),
    re.compile(rf"\b{_STATUS}\s*[:=|(]\s*\d+", re.IGNORECASE),
    re.compile(rf"{_DIGITS}\s+(?:out\s+)?of\s+(?:the\s+)?\d+", re.IGNORECASE),
)


class ReportRefused(Exception):
    """The register or the report breaks a rule; the reasons name rows and rules, never the text of a cell."""

    def __init__(self, reasons):
        super().__init__(", ".join(reasons))
        self.reasons = list(reasons)


def _is_sha256(word) -> bool:
    return len(word) == SHA256_LENGTH and HEX_WORD.fullmatch(word) is not None


def read_hash_list(data) -> set:
    """Return the SHA-256 values of a list whose lines start with one value each; another line refuses."""
    words = [line.split()[0] for line in data.decode("utf-8").splitlines() if line.strip()]
    if not all(_is_sha256(word) for word in words):
        raise ReportRefused(["hash-list-malformed"])
    return {word.lower() for word in words}


def _row_faults(row, known_hashes) -> list:
    faults = [f"{name}-empty" for name in ("id", "source", "statement", "type", "checked_at") if not row[name].strip()]
    evidence, note, status = row["evidence"].strip(), row["note"].strip(), row["status"]
    if status not in STATUSES:
        faults.append("status-unknown")
    if row["checked_by"] not in CHECKED_BY_WORDS:
        faults.append("checked-by-unknown")
    if status == NOT_MEASURED:
        if not note:
            faults.append("reason-missing")
    elif not evidence:
        faults.append("evidence-missing")
    if status == NOT_MET and CAUSE_MARK not in note.lower():
        faults.append("cause-missing")
    if status == SUPERSEDED and SUPERSEDED_MARK not in note.lower():
        faults.append("decision-missing")
    if any("\n" in cell or "\r" in cell for cell in row.values()):
        faults.append("line-break-in-cell")
    if any(_is_sha256(word) and word.lower() not in known_hashes for word in HEX_WORD.findall(evidence)):
        faults.append("hash-not-in-list")
    return faults


def checked_rows(data, known_hashes=frozenset()) -> list:
    """Return the rows of the register as dictionaries, in file order; a register that breaks a rule is refused."""
    try:
        records = list(csv.reader(io.StringIO(data.decode("utf-8"), newline=""), strict=True))
    except (UnicodeDecodeError, csv.Error):
        raise ReportRefused(["register-unreadable"]) from None
    if not records or records[0] != HEADER:
        raise ReportRefused(["register-header-differs"])
    if len(records) == 1:
        raise ReportRefused(["register-without-rows"])
    reasons, rows = [], []
    for number, cells in enumerate(records[1:], start=1):
        if len(cells) != len(HEADER):
            reasons.append(f"row {number}: cell-count-differs")
            continue
        rows.append(dict(zip(HEADER, cells)))
        reasons += [f"row {number}: {fault}" for fault in _row_faults(rows[-1], known_hashes)]
    repeated = [row_id for row_id, count in Counter(row["id"] for row in rows).items() if count > 1]
    reasons += [f"{row_id}: id-repeated" for row_id in repeated]
    if reasons:
        raise ReportRefused(reasons)
    return rows


def _cell(text) -> str:
    # A raw "<" could open an HTML comment and so hide text or forge a marker.
    return text.replace("&", "&amp;").replace("<", "&lt;").replace("|", "\\|")


def _table(header, rows) -> str:
    lines = ["| " + " | ".join(header) + " |", "|" + "---|" * len(header)]
    lines += ["| " + " | ".join(_cell(cell) for cell in row) + " |" for row in rows]
    return "\n".join(lines)


def status_counts(rows) -> dict:
    """Return the number of rows of each status, in the fixed order of the statuses."""
    counts = Counter(row["status"] for row in rows)
    return {status: counts[status] for status in STATUSES}


def _counts_by_type(rows) -> str:
    counts = Counter((row["type"], row["status"]) for row in rows)
    body = []
    for name in sorted({row["type"] for row in rows}):
        values = [counts[name, status] for status in STATUSES]
        body.append([name, *map(str, values), str(sum(values))])
    totals = list(status_counts(rows).values())
    body.append(["all types", *map(str, totals), str(sum(totals))])
    return _table(["Type", *STATUSES, "all"], body)


def _rows_with_note(rows, status, title) -> str:
    chosen = [[row["id"], row["statement"], row["note"]] for row in rows if row["status"] == status]
    return _table(["id", "Criterion", title], chosen) if chosen else "No row has this status."


def generated_parts(rows) -> dict:
    """Return the generated text of every part, by the name of the part."""
    counts = status_counts(rows)
    full = [[row["id"], row["statement"], row["status"], CHECKED_BY_WORDS[row["checked_by"]], row["checked_at"],
             row["evidence"] or "none", row["note"] or "none", row["type"], row["source"]] for row in rows]
    return {
        "counts": _table(["Status", "Rows"], [*[[name, str(count)] for name, count in counts.items()],
                                              ["all", str(len(rows))]]),
        "counts-by-type": _counts_by_type(rows),
        "not-measured": _rows_with_note(rows, NOT_MEASURED, "Reason"),
        "not-met": _rows_with_note(rows, NOT_MET, "Cause"),
        "full-table": _table(["id", "Criterion", "Status", "Checked by", "Checked on", "Evidence", "Note", "Type",
                              "Source"], full),
    }


def split_report(text) -> list:
    """Return the pieces of the report outside the markers, one more than there are parts; the markers are kept in
    the pieces. A missing, repeated, unknown or misplaced marker refuses."""
    found = list(MARKER.finditer(text))
    names = [(match.group(1), match.group(2)) for match in found]
    expected = [(part, side) for part in PARTS for side in ("start", "end")]
    reasons = [f"marker-missing: {part} {side}" for part, side in expected if (part, side) not in names]
    reasons += [f"marker-repeated: {part} {side}" for part, side in expected if names.count((part, side)) > 1]
    reasons += [f"marker-unknown: {part} {side}" for part, side in names if (part, side) not in expected]
    if not reasons and names != expected:
        reasons = ["marker-order-differs"]
    if reasons:
        raise ReportRefused(reasons)
    bounds = [0]
    for match in found:
        bounds.append(match.end() if match.group(2) == "start" else match.start())
    bounds.append(len(text))
    return [text[start:end] for start, end in zip(bounds[::2], bounds[1::2])]


def typed_counts(piece) -> int:
    """Return how many counts of rows are typed in a text."""
    plain = piece.replace("*", "")
    return sum(len(pattern.findall(plain)) for pattern in TYPED_COUNTS)


def build_report(text, rows) -> str:
    """Return the report with its generated parts filled from the rows and everything outside the markers kept."""
    pieces = split_report(text)
    if any(typed_counts(piece) for piece in pieces):
        raise ReportRefused(["typed-count-outside-the-markers"])
    parts = generated_parts(rows)
    built = [pieces[0]]
    for part, piece in zip(PARTS, pieces[1:]):
        built += ["\n\n", parts[part], "\n\n", piece]
    return "".join(built)


def run(register_path, report_path, hash_list_path=None, check=False) -> dict:
    """Build the report and write it, or with ``check`` compare it with the report on disk and write nothing."""
    known_hashes = read_hash_list(Path(hash_list_path).read_bytes()) if hash_list_path else frozenset()
    rows = checked_rows(Path(register_path).read_bytes(), known_hashes)
    target = Path(report_path)
    current = target.read_bytes()
    built = build_report(current.decode("utf-8"), rows).encode("utf-8")
    if check and built != current:
        raise ReportRefused(["report-differs-from-the-register"])
    if not check:
        target.write_bytes(built)
    return {"counts": status_counts(rows), "rows": len(rows), "lines": len(built.splitlines())}


def main(argv=None) -> int:
    """Write or check the report; print the counts per status and the number of lines, or the reasons of a refusal."""
    parser = argparse.ArgumentParser(prog="build_evaluation_report",
                                     description="Fill the generated parts of the evaluation report from the register.")
    parser.add_argument("--register-path", type=Path, default=REGISTER_PATH)
    parser.add_argument("--report-path", type=Path, default=REPORT_PATH)
    parser.add_argument("--hash-list", type=Path, help="file whose lines start with a SHA-256 that evidence may quote")
    parser.add_argument("--check", action="store_true", help="write nothing; fail when the report is out of date")
    arguments = parser.parse_args(argv)
    try:
        outcome = run(arguments.register_path, arguments.report_path, arguments.hash_list, arguments.check)
    except ReportRefused as refusal:
        print(f"REFUSED: {refusal}")
        return 2
    except (OSError, UnicodeDecodeError) as error:
        print(f"ERROR: {type(error).__name__}")
        return 2
    for status, count in outcome["counts"].items():
        print(f"{status}: {count}")
    print(f"all: {outcome['rows']}")
    print(f"report lines: {outcome['lines']}")
    print("report matches the register" if arguments.check else "report written")
    return 0


if __name__ == "__main__":
    sys.exit(main())
