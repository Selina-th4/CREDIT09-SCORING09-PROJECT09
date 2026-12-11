"""Business labels of the source features: one label function over fixed families and the official dictionary.

A source feature is classified by its name into exactly one family. Family F1 quotes the official description of an
application column verbatim and is marked ``official``; families F2 to F6 fill one fixed template with the official
description of the column they are built on and fixed words of their table, and are marked ``derived``. Where an
official description names other columns, the derived label holds the words of ``REPLACED_DESCRIPTIONS`` instead. A name
in no family, or in several, is refused, and so is a label that holds a column name; no free text is written.
"""

from __future__ import annotations

import re
from dataclasses import dataclass

from .locked_model import ExplanationRefused

OFFICIAL, DERIVED = "official", "derived"
TABLES = {"APP": "application_train.csv", "BUR": "bureau.csv", "BB": "bureau_balance.csv",
          "PREV": "previous_application.csv", "INST": "installments_payments.csv", "POS": "POS_CASH_balance.csv",
          "CC": "credit_card_balance.csv"}
RECORD_WORDS = {"BUR": "Credit Bureau credits", "BB": "Credit Bureau monthly balance records",
                "PREV": "previous applications", "INST": "installment payment records",
                "POS": "POS and cash loan monthly balance records", "CC": "credit card monthly balance records"}
GROUP_WORDS = {"BB": "Credit Bureau credits", "INST": "previous credits", "POS": "previous credits",
               "CC": "credit card accounts"}
AGG_WORDS = {"SUM": "total", "MEAN": "average", "MIN": "minimum", "MAX": "maximum"}
UNLISTED = "UNLISTED"
UNLISTED_WORDS = "a value not in the recorded list"
CONTROL_AS_SPACE = chr(0x85)
SHARED_LEVEL_WORDS = {"AVG": "average", "MODE": "most common value", "MEDI": "median"}
SHARED_BUILDING_WORDS = {
    "APARTMENTS": "apartments", "BASEMENTAREA": "basement area", "YEARS_BEGINEXPLUATATION": "year of start of use",
    "YEARS_BUILD": "year built", "COMMONAREA": "common area", "ELEVATORS": "elevators", "ENTRANCES": "entrances",
    "FLOORSMAX": "highest floor", "FLOORSMIN": "lowest floor", "LANDAREA": "land area",
    "LIVINGAPARTMENTS": "living apartments", "LIVINGAREA": "living area",
    "NONLIVINGAPARTMENTS": "non-living apartments", "NONLIVINGAREA": "non-living area", "TOTALAREA": "total area",
    "FONDKAPREMONT": "major repair fund", "HOUSETYPE": "house type", "WALLSMATERIAL": "wall material",
    "EMERGENCYSTATE": "emergency state"}
SHARED_PHONE_WORDS = {"FLAG_WORK_PHONE": "home phone, flag 1", "FLAG_PHONE": "home phone, flag 2"}
REPLACED_DESCRIPTIONS = {
    ("previous_application.csv", "AMT_CREDIT"): "the final amount of credit of the previous application, which may "
                                                "differ from the amount the client first applied for"}
HOLDS_A_COLUMN_NAME = "label-holds-a-column-name"
_OUTSIDE_SOURCE = re.compile(r"^EXT_SOURCE_(\d)$")

_PREFIX = "BUR|BB|PREV|INST|POS|CC"
_AGG = "SUM|MEAN|MIN|MAX"
FAMILIES = (
    ("F1", re.compile(rf"^(?!(?:{_PREFIX})_)(?!.*_(?:RATIO|DIFF)$)[A-Z0-9_]+$")),
    ("F2", re.compile(rf"^(?:BUR_[A-Z0-9_]+?_(?:{_AGG})|PREV_[A-Z0-9_]+_(?:{_AGG})|BB_MONTHS_BALANCE_(?:MIN|MAX))$")),
    ("F3", re.compile(r"^[A-Z0-9_]+_(?:RATIO|DIFF)$")),
    ("F4", re.compile(rf"^(?:(?:{_PREFIX})_ROW_COUNT|(?:BB|INST|POS)_LOAN_COUNT|CC_ACCOUNT_COUNT"
                      r"|(?:BUR|BB|PREV|POS|CC)_(?!ROW_COUNT$|LOAN_COUNT$|ACCOUNT_COUNT$)[A-Z0-9_]+_COUNT)$")),
    ("F5", re.compile(rf"^(?:{_PREFIX})_PRESENT$")),
    ("F6", re.compile(r"^(?:(?:INST|POS)_[A-Z0-9_]+_LOAN_(?:MEAN_MEAN|MIN_MIN|MAX_MAX)"
                      r"|CC_[A-Z0-9_]+_ACCOUNT_(?:MEAN_MEAN|MIN_MIN|MAX_MAX)"
                      r"|(?:BB|INST|POS)_LOAN_(?:MONTH_COUNT|ROW_COUNT)_(?:MIN|MAX|MEAN)"
                      r"|CC_ACCOUNT_ROW_COUNT_(?:MIN|MAX|MEAN))$")),
)
_PER_GROUP_COUNT = re.compile(r"^(BB|INST|POS)_LOAN_(?:MONTH_COUNT|ROW_COUNT)_(MIN|MAX|MEAN)$"
                              r"|^(CC)_ACCOUNT_ROW_COUNT_(MIN|MAX|MEAN)$")
_TWO_LEVEL = re.compile(r"^(INST|POS|CC)_([A-Z0-9_]+)_(?:LOAN|ACCOUNT)_(MEAN|MIN|MAX)_(MEAN|MIN|MAX)$")
_SECTION_7 = "## 7."
_CELL_SPLIT = re.compile(r"(?<!\\)\|")
_WORD = re.compile(r"\w+")


@dataclass(frozen=True)
class Label:
    """The label of one source feature: its text, mark, family and the dictionary source lines it quotes."""

    text: str
    mark: str
    family: str
    sources: tuple


def _unquote(cell) -> str:
    return cell.strip().replace("`", "").replace("\\|", "|")


def official_texts(dictionary_markdown) -> dict:
    """Return (table, column) -> (official description, dictionary source) from section 7 of the dictionary."""
    texts, inside = {}, False
    for line in dictionary_markdown.split("\n"):
        if line.startswith("## "):
            inside = line.startswith(_SECTION_7)
            continue
        if not inside or not line.startswith("| `"):
            continue
        cells = _CELL_SPLIT.split(line.strip())[1:-1]
        if len(cells) < 4:
            continue
        table, column = _unquote(cells[0]), _unquote(cells[1])
        text = cells[2].strip().replace("\\|", "|").replace(CONTROL_AS_SPACE, " ")
        texts[(table, column)] = (text, _unquote(cells[3]))
    return texts


def family_of(name) -> str:
    """Return the one family of ``name``; a name in no family or in several is refused."""
    matched = [family for family, pattern in FAMILIES if pattern.match(name)]
    if len(matched) != 1:
        raise ExplanationRefused(["name-in-no-family" if not matched else "name-in-several-families"])
    return matched[0]


def _singular(words) -> str:
    return words[:-1] if words.endswith("s") else words


def _official(official, prefix, column) -> tuple:
    found = official.get((TABLES[prefix], column))
    if found is None:
        raise ExplanationRefused(["official-column-not-found"])
    return found


def _level_words(token) -> str:
    return UNLISTED_WORDS if token == UNLISTED else token.lower().replace("_", " ")


def _derived(text, family, *found) -> Label:
    return Label(text=text, mark=DERIVED, family=family, sources=tuple(source for _, source in found))


def _f2(name, official) -> Label:
    prefix, rest = name.split("_", 1)
    column, agg = rest.rsplit("_", 1)
    currency = ""
    if prefix == "BUR" and column.endswith("_CUR1"):
        column, currency = column[: -len("_CUR1")], " in currency 1"
    found = _official(official, prefix, column)
    words = AGG_WORDS[agg].capitalize()
    description = REPLACED_DESCRIPTIONS.get((TABLES[prefix], column), found[0])
    return _derived(f"{words} over the client's {RECORD_WORDS[prefix]}{currency} of: {description}", "F2", found)


def _f3(name, official) -> Label:
    body, kind = name.rsplit("_", 1)
    parts = body.split("_")
    splits = []
    for cut in range(1, len(parts)):
        first, second = "_".join(parts[:cut]), "_".join(parts[cut:])
        if (TABLES["APP"], first) in official and (TABLES["APP"], second) in official:
            splits.append((official[(TABLES["APP"], first)], official[(TABLES["APP"], second)]))
    if len(splits) != 1:
        raise ExplanationRefused(["ratio-or-difference-columns-not-found-once"])
    a, b = splits[0]
    text = f"Ratio of {a[0]} to {b[0]}" if kind == "RATIO" else f"Difference between {a[0]} and {b[0]}"
    return _derived(text, "F3", a, b)


def _f4(name, official) -> Label:
    prefix, rest = name.split("_", 1)
    if rest == "ROW_COUNT":
        return _derived(f"Number of {RECORD_WORDS[prefix]} of the client", "F4")
    if rest in ("LOAN_COUNT", "ACCOUNT_COUNT"):
        return _derived(f"Number of {GROUP_WORDS[prefix]} of the client with {RECORD_WORDS[prefix]}", "F4")
    body = rest[: -len("_COUNT")]
    columns = [column for table, column in official if table == TABLES[prefix] and body.startswith(column + "_")]
    if not columns:
        raise ExplanationRefused(["official-column-not-found"])
    # The longest official column that prefixes the name is its column; the rest is the level token.
    column = max(columns, key=len)
    found = official[(TABLES[prefix], column)]
    level = _level_words(body[len(column) + 1:])
    return _derived(f"Number of the client's {RECORD_WORDS[prefix]} where {found[0]} is {level}", "F4", found)


def _f5(name) -> Label:
    prefix = name.split("_", 1)[0]
    return _derived(f"Client has at least one {_singular(RECORD_WORDS[prefix])}", "F5")


def _f6(name, official) -> Label:
    counted = _PER_GROUP_COUNT.match(name)
    if counted:
        prefix = counted.group(1) or counted.group(3)
        agg = counted.group(2) or counted.group(4)
        group = GROUP_WORDS[prefix]
        text = (f"{AGG_WORDS[agg].capitalize()} over the client's {group} of the number of {RECORD_WORDS[prefix]} "
                f"per {_singular(group)}")
        return _derived(text, "F6")
    found_name = _TWO_LEVEL.match(name)
    if found_name is None:
        raise ExplanationRefused(["name-in-no-family"])
    prefix, column, agg1, agg2 = found_name.groups()
    found = _official(official, prefix, column)
    group = GROUP_WORDS[prefix]
    text = (f"{AGG_WORDS[agg2].capitalize()} over the client's {group} of the per-{_singular(group)} "
            f"{AGG_WORDS[agg1]} of: {found[0]}")
    return _derived(text, "F6", found)


def shared_qualifier(name) -> str:
    """Return the fixed words that tell apart a source feature whose official description is shared; no column name."""
    if name in SHARED_PHONE_WORDS:
        return SHARED_PHONE_WORDS[name]
    found = _OUTSIDE_SOURCE.match(name)
    if found:
        return f"outside source no. {found.group(1)}"
    base, _, level = name.rpartition("_")
    if base in SHARED_BUILDING_WORDS and level in SHARED_LEVEL_WORDS:
        return f"{SHARED_BUILDING_WORDS[base]}, {SHARED_LEVEL_WORDS[level]}"
    raise ExplanationRefused(["shared-description-without-qualifier"])


def _refuse_a_column_name(text, names) -> None:
    """Refuse a label text that holds one of ``names`` as a whole word in the same letter case."""
    if not names.isdisjoint(_WORD.findall(text)):
        raise ExplanationRefused([HOLDS_A_COLUMN_NAME])


def label_for(name, official, shared_official=frozenset()) -> Label:
    """Return the label of the source feature ``name``; a label that holds an official column name is refused.

    ``shared_official`` names the F1 source features whose official description another source feature also has;
    their label is the description verbatim followed by the words of ``shared_qualifier`` in parentheses.
    """
    label = _family_label(name, official, shared_official)
    _refuse_a_column_name(label.text, {name, *(column for _, column in official)})
    return label


def _family_label(name, official, shared_official) -> Label:
    family = family_of(name)
    if family == "F1":
        text, source = _official(official, "APP", name)
        if name in shared_official:
            text = f"{text} ({shared_qualifier(name)})"
        return Label(text=text, mark=OFFICIAL, family="F1", sources=(source,))
    if family == "F2":
        return _f2(name, official)
    if family == "F3":
        return _f3(name, official)
    if family == "F4":
        return _f4(name, official)
    if family == "F5":
        return _f5(name)
    return _f6(name, official)


def dictionary(source_features, official) -> list:
    """Return (source feature, label) for each source feature, in the order given; a repeated name is refused, and so
    is a label that holds the name of a source feature."""
    names = list(source_features)
    if len(set(names)) != len(names):
        raise ExplanationRefused(["source-feature-repeated"])
    shared = shared_official_names(names, official)
    entries = [(name, label_for(name, official, shared)) for name in names]
    for _, label in entries:
        _refuse_a_column_name(label.text, set(names))
    return entries


def shared_official_names(names, official) -> frozenset:
    """Return the F1 source features among ``names`` whose official description is shared with another of them."""
    texts = {}
    for name in names:
        if family_of(name) == "F1":
            texts.setdefault(_official(official, "APP", name)[0], []).append(name)
    return frozenset(name for group in texts.values() if len(group) > 1 for name in group)


def _cell(text) -> str:
    return text.replace("|", "\\|")


def render(entries) -> str:
    """Return the Markdown document of the labels, one table row per source feature; a repeated label refuses."""
    texts = [label.text for _, label in entries]
    if len(set(texts)) != len(texts):
        raise ExplanationRefused(["duplicate-label"])
    lines = [
        "# Business labels",
        "",
        "One label per source feature of the locked model, after grouping. `official` labels quote the official "
        "description of section 7 of `docs/tu-dien-du-lieu.md` verbatim; `derived` labels fill the fixed template "
        "of their family with official descriptions and fixed words. Generated by `src/explain/business_labels.py`.",
        "",
        "| Source feature | Family | Mark | Label | Dictionary source |",
        "|---|---|---|---|---|",
    ]
    for name, label in entries:
        sources = "; ".join(_cell(source) for source in label.sources) or "—"
        lines.append(f"| `{name}` | {label.family} | {label.mark} | {_cell(label.text)} | {sources} |")
    return "\n".join(lines) + "\n"


def parse_document(text) -> list:
    """Return (source feature, family, mark, label text) for each row of a rendered labels document."""
    rows = []
    for line in text.split("\n"):
        if not line.startswith("| `"):
            continue
        cells = [cell.strip() for cell in _CELL_SPLIT.split(line.strip())[1:-1]]
        rows.append((_unquote(cells[0]), cells[1], cells[2], cells[3].replace("\\|", "|")))
    return rows
