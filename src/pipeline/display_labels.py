"""Display labels: the English and Vietnamese label documents and the grade table, checked once at start.

The Vietnamese document is accepted only when its bytes at HEAD have the SHA-256 written in its committed token, its
source features are those of the English document, each feature has one full and one short Vietnamese label, the
short labels are all different and none is longer than the display limit, and its grade table names each grade code
of ``grades.grade_names`` once with distinct ranks. Each failed check refuses with its own code.
"""

from __future__ import annotations

import hashlib
import re
from dataclasses import dataclass

from src.explain import business_labels
from src.explain.locked_model import committed_files, decision_rows
from src.models import opening
from src.scoring import grades

CONTRACT = "plans/260925-roadmap-phase-0-10/execution-contract-phase-8.md"
ENGLISH = "docs/business-labels.md"
VIETNAMESE = "docs/business-labels-vi.md"
TOKEN = ("[P8 LABELS-VI:", re.compile(
    r"\[P8 LABELS-VI: OWNER-APPROVED; DOCUMENT: docs/business-labels-vi\.md; SHA256: ([0-9a-f]{64})\]"))
SHORT_LIMIT = 60
DIFFERS_FROM_TOKEN = "labels-vi-differs-from-the-token"
FEATURES_DIFFER = "labels-vi-features-differ"
GRADES_DIFFER = "grade-table-differs-from-the-grade-names"
LABEL_HEADER = ("| Source feature | Family | Mark of the English label | Vietnamese label | Short Vietnamese label "
                "| Status |")
GRADE_HEADER = "| Grade code | Vietnamese name | Rank |"
_CELL_SPLIT = re.compile(r"(?<!\\)\|")


class LabelsRefused(Exception):
    """A label document or the grade table is refused; only reason codes are carried."""

    def __init__(self, reasons):
        super().__init__(", ".join(reasons))
        self.reasons = list(reasons)


@dataclass(frozen=True)
class LabelTables:
    """The labels by source feature and the grade rows, as read from the committed documents."""

    english: dict
    full: dict
    short: dict
    grades: tuple


def _cells(line) -> list:
    return [cell.strip().replace("\\|", "|") for cell in _CELL_SPLIT.split(line.strip())[1:-1]]


def _table(lines, header, reason) -> list:
    """Return the cells of each row of the one table that starts with ``header``; a missing table refuses."""
    if lines.count(header) != 1:
        raise LabelsRefused([reason])
    start = lines.index(header) + 1
    if start >= len(lines) or not lines[start].startswith("|---"):
        raise LabelsRefused([reason])
    rows = []
    for line in lines[start + 1:]:
        if not line.startswith("|"):
            break
        rows.append(_cells(line))
    return rows


def english_labels(data) -> dict:
    """Return source feature -> (English label, mark) of the English document; a repeated feature refuses."""
    try:
        rows = business_labels.parse_document(data.decode("utf-8"))
    except (UnicodeDecodeError, IndexError):
        raise LabelsRefused([FEATURES_DIFFER]) from None
    found = {}
    for name, _, mark, text in rows:
        if name in found:
            raise LabelsRefused([FEATURES_DIFFER])
        found[name] = (text, mark)
    return found


def vietnamese_rows(data) -> tuple:
    """Return the (feature, full label, short label) rows and the (code, name, rank) grade rows of the document."""
    try:
        lines = data.decode("utf-8").split("\n")
    except UnicodeDecodeError:
        raise LabelsRefused([FEATURES_DIFFER]) from None
    labels = []
    for cells in _table(lines, LABEL_HEADER, FEATURES_DIFFER):
        if len(cells) != 6 or not (cells[0].startswith("`") and cells[0].endswith("`")):
            raise LabelsRefused([FEATURES_DIFFER])
        labels.append((cells[0].strip("`"), cells[3], cells[4]))
    grade_rows = []
    for cells in _table(lines, GRADE_HEADER, GRADES_DIFFER):
        if len(cells) != 3 or not cells[2].isdigit():
            raise LabelsRefused([GRADES_DIFFER])
        grade_rows.append((cells[0], cells[1], int(cells[2])))
    return labels, tuple(grade_rows)


def check_labels(english, rows) -> tuple:
    """Return the full and short labels by feature after the feature-set and short-label checks."""
    names = [name for name, _, _ in rows]
    shorts = [short for _, _, short in rows]
    if len(set(names)) != len(names) or set(names) != set(english):
        raise LabelsRefused([FEATURES_DIFFER])
    if any(not full or not short or len(short) > SHORT_LIMIT for _, full, short in rows):
        raise LabelsRefused([FEATURES_DIFFER])
    if len(set(shorts)) != len(shorts):
        raise LabelsRefused([FEATURES_DIFFER])
    return {name: full for name, full, _ in rows}, {name: short for name, _, short in rows}


def check_documents(repository_root) -> LabelTables:
    """Read the PHASE 8 contract and the two label documents at HEAD and run the token and feature checks."""
    files = committed_files(repository_root, (CONTRACT, ENGLISH, VIETNAMESE))["files"]
    found = opening.unique_token(decision_rows(files[CONTRACT]), TOKEN)
    if found is None or hashlib.sha256(files[VIETNAMESE]).hexdigest() != found[0]:
        raise LabelsRefused([DIFFERS_FROM_TOKEN])
    english = english_labels(files[ENGLISH])
    rows, grade_rows = vietnamese_rows(files[VIETNAMESE])
    full, short = check_labels(english, rows)
    return LabelTables(english=english, full=full, short=short, grades=grade_rows)


def check_grade_table(grade_rows, n_grades) -> tuple:
    """Return the grade rows when each code of ``grades.grade_names`` appears once, with a name and distinct ranks."""
    names = grades.grade_names(n_grades)
    codes = [code for code, _, _ in grade_rows]
    ranks = [rank for _, _, rank in grade_rows]
    if (len(set(codes)) != len(codes) or set(codes) != set(names) or len(set(ranks)) != len(ranks)
            or any(not name for _, name, _ in grade_rows)):
        raise LabelsRefused([GRADES_DIFFER])
    return tuple(grade_rows)


def checked_tables(repository_root, n_grades) -> LabelTables:
    """Run both display checks, the documents first, then the grade table against the grade count."""
    tables = check_documents(repository_root)
    check_grade_table(tables.grades, n_grades)
    return tables


def field_labels(tables, name) -> dict:
    """Return the English label, its mark and the full and short Vietnamese labels of one source feature."""
    if name not in tables.english:
        raise LabelsRefused([FEATURES_DIFFER])
    text, mark = tables.english[name]
    return {"label_en": text, "label_mark": mark, "label_vi": tables.full[name], "label_vi_short": tables.short[name]}


def grade_info(tables, code) -> dict:
    """Return the Vietnamese name and rank of one grade and the number of rows of the grade table."""
    rows = [row for row in tables.grades if row[0] == code]
    if len(rows) != 1:
        raise LabelsRefused([GRADES_DIFFER])
    return {"code": code, "name_vi": rows[0][1], "rank": rows[0][2], "count": len(tables.grades)}
