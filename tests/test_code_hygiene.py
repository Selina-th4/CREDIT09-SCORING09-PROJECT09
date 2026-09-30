import ast
import io
import re
import tokenize
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
SOURCE_DIRS = ("src", "scripts", "tests")

TOOL_DIRECTIVE = re.compile(r"#\s*(noqa|type:|pragma|fmt:|pylint:|isort:|mypy:)\S*(:\s*[\w, ]+)?", re.I)

GOVERNANCE = [
    (re.compile(r"\bOwner\s+(chốt|chot|duyệt|duyet|approved?|approval|decided|decision|confirmed)", re.I),
     "records an Owner decision"),
    (re.compile(r"\b(approved|decided|confirmed)\s+by\s+(the\s+)?Owner\b", re.I), "records an Owner decision"),
    (re.compile(r"\bDEC-\d{3}\b"), "cites a governance decision (DEC)"),
    (re.compile(r"\b(PHASE|STEP)\s*\d+(\.\d+)?\s+(is\s+|was\s+|đã\s+)?"
                r"(completed?|closed|finished|approved|xong|hoàn tất|hoan tat|đóng|dong)\b", re.I),
     "reports project progress"),
    (re.compile(r"\bcheckpoint\s+[A-Z0-9]+\s+(approved|committed|completed|done)\b", re.I), "reports project progress"),
    (re.compile(r"\bplans/[\w./-]+\.md\b"), "cites a plan or contract document"),
    (re.compile(r"\b(contract|plan|hợp đồng|hop dong)\s*(§|section\s+\d|mục\s+\d|muc\s+\d)", re.I),
     "cites a plan or contract section"),
]
OPERATIONAL = [
    (re.compile(r"^\s*(Run|Usage|Chạy|Chay)\s*:", re.I | re.M), "run instructions"),
    (re.compile(r"\.venv/bin/python"), "run instructions"),
    (re.compile(r"\bpython3?\s+scripts/\S+\.py\b"), "run instructions"),
    (re.compile(r"\b(takes?|mất)\s+(about|around|roughly|khoảng)\b[^.\n]*\b(seconds?|minutes?|hours?|giây|phút|giờ)\b",
                re.I), "runtime estimate"),
    (re.compile(r"\bnửa phút\b", re.I), "runtime estimate"),
]


def _docstring_owners(tree):
    for node in ast.walk(tree):
        if isinstance(node, (ast.Module, ast.ClassDef, ast.FunctionDef, ast.AsyncFunctionDef)) and node.body:
            first = node.body[0]
            if isinstance(first, ast.Expr) and isinstance(first.value, ast.Constant) \
                    and isinstance(first.value.value, str):
                yield node, first


def _notes(source):
    tree = ast.parse(source)
    reads_doc = any(isinstance(n, ast.Name) and n.id == "__doc__" for n in ast.walk(tree))
    docstrings = set()
    notes = []
    for node, stmt in _docstring_owners(tree):
        docstrings.add(id(stmt))
        # A module docstring read through __doc__ is runtime text, not a note.
        if isinstance(node, ast.Module) and reads_doc:
            continue
        notes.append((stmt.lineno, "docstring", stmt.value.value))
    for node in ast.walk(tree):
        for field in ("body", "orelse", "finalbody"):
            body = getattr(node, field, None)
            for stmt in body if isinstance(body, list) else []:
                if id(stmt) not in docstrings and isinstance(stmt, ast.Expr) \
                        and isinstance(stmt.value, ast.Constant) and isinstance(stmt.value.value, str):
                    notes.append((stmt.lineno, "bare string", stmt.value.value))
    for tok in tokenize.generate_tokens(io.StringIO(source).readline):
        if tok.type == tokenize.COMMENT:
            text = TOOL_DIRECTIVE.sub("", tok.string).lstrip("# ").strip()
            if text:
                notes.append((tok.start[0], "comment", text))
    return notes


def find_violations(source):
    found = []
    for line, kind, text in _notes(source):
        excerpt = " ".join(text.split())[:100]
        if kind == "bare string":
            found.append((line, "H1", "string statement used as a comment", excerpt))
            continue
        for rule, patterns in (("H2", GOVERNANCE), ("H3", OPERATIONAL)):
            for pattern, reason in patterns:
                if pattern.search(text):
                    found.append((line, rule, f"{kind} {reason}", excerpt))
                    break
    return sorted(found)


def source_files():
    for directory in SOURCE_DIRS:
        for path in sorted((ROOT / directory).rglob("*.py")):
            if "__pycache__" not in path.parts:
                yield path


def test_source_code_has_no_project_narrative():
    problems = []
    for path in source_files():
        for line, rule, reason, excerpt in find_violations(path.read_text(encoding="utf-8")):
            problems.append(f"{path.relative_to(ROOT)}:{line} [{rule}] {reason}: {excerpt}")
    assert not problems, "Project notes belong in docs/ or plans/:\n" + "\n".join(problems)


@pytest.mark.parametrize("source, rule", [
    ('"""Report builder.\n\nContract: plans/260925-roadmap/execution-contract.md\n"""\nx = 1\n', "H2"),
    ("# Owner chốt 2026-09-26\nSEED = 42\n", "H2"),
    ("# Holdout split, see DEC-041.\nHOLDOUT = 0.2\n", "H2"),
    ("# STEP 1.3 completed and closed.\nx = 1\n", "H2"),
    ("# Rows follow the plan section 4 order.\nx = 1\n", "H2"),
    ('"""Checks raw files.\n\nRun:\n    .venv/bin/python scripts/check.py\n"""\n', "H3"),
    ("# Takes about 30 seconds on the full data.\nx = 1\n", "H3"),
    ("x = 1\n'''Old layout kept here for reference.'''\n", "H1"),
])
def test_detects_project_narrative(source, rule):
    assert rule in {v[1] for v in find_violations(source)}


@pytest.mark.parametrize("source", [
    'print("STEP 1.2 - PHASE 1 handoff approved by Owner, DEC-045")\n',
    'assert x == 42, "DEC-045: seed 42. Run: python scripts/x.py"\n',
    "import os  # noqa: E402\n",
    "import os  # noqa: E402  frozen common module\n",
    "# Checks the validator runs on the contract, the plan and the report (layer A).\nx = 1\n",
    "# AVAILABILITY - the temporal statement check, carried from STEP 1.6 when identical.\nx = 1\n",
    'def f():\n    """Texts exempt from wording checks: boundary constants, contract items and verbatim quotes."""\n',
    'def f(x):\n    """Return x unchanged.\n\n    Args:\n        x: any value.\n\n    Returns:\n        The same value.\n    """\n'
    "    return x\n",
    "# Đọc bằng utf-8 sẽ lỗi giải mã.\nx = 1\n",
    "# ------------------------------\n# Validate\n# ------------------------------\nx = 1\n",
    "# One\n# two\n# three\n# four lines of technical explanation.\nx = 1\n",
    '"""Owner approved layout."""\nimport argparse\nargparse.ArgumentParser(description=__doc__)\n',
])
def test_allows_technical_and_runtime_text(source):
    assert find_violations(source) == []
