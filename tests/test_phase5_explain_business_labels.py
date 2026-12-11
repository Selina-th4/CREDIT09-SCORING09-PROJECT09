import importlib.util
import re
import sys
from pathlib import Path as _Path

import pytest

from src.explain import business_labels as bl
from src.explain.locked_model import ExplanationRefused


def _helper():
    # Loaded by file path: under --import-mode=importlib the package ``tests`` is not importable by name.
    if "explain_synthetic" not in sys.modules:
        spec = importlib.util.spec_from_file_location("explain_synthetic",
                                                      _Path(__file__).with_name("explain_synthetic.py"))
        module = importlib.util.module_from_spec(spec)
        sys.modules["explain_synthetic"] = module
        spec.loader.exec_module(module)
    return sys.modules["explain_synthetic"]


syn = _helper()
ROOT = _Path(__file__).resolve().parents[1]

DICTIONARY = "\n".join([
    "# Synthetic dictionary",
    "",
    "## 6. Other section",
    "",
    "| `application_train.csv` | `OUTSIDE_SECTION` | Not section 7 | `x` #1 | MATCHED | — |",
    "",
    "## 7. Data dictionary",
    "",
    "### 7.1. `application_train.csv`",
    "",
    "| Table | Column | Official Description | Dictionary Source | Raw Schema Status | Notes |",
    "|---|---|---|---|---|---|",
    "| `application_train.csv` | `AMOUNT_X` | Amount of the synthetic thing | `application_{train\\|test}.csv` #3 "
    "| MATCHED | — |",
    "| `application_train.csv` | `AMOUNT_W` | Second" + chr(0x85) + "amount | `application_{train\\|test}.csv` #4 "
    "| MATCHED | — |",
    "| `application_train.csv` | `FLAG_WORK_PHONE` | Shared synthetic description | `application_{train\\|test}.csv` #8 "
    "| MATCHED | — |",
    "| `application_train.csv` | `FLAG_PHONE` | Shared synthetic description | `application_{train\\|test}.csv` #9 "
    "| MATCHED | — |",
    "| `bureau.csv` | `AMOUNT_Y` | Synthetic bureau amount | `bureau.csv` #5 | MATCHED | — |",
    "| `previous_application.csv` | `STATUS_Z` | Synthetic status of the application | "
    "`previous_application.csv` #6 | MATCHED | — |",
    "| `POS_CASH_balance.csv` | `COUNT_Q` | Synthetic count of the month | `POS_CASH_balance.csv` #7 | MATCHED | — |",
    "",
    "## 8. Notes",
    "",
    "| `bureau.csv` | `AFTER_SECTION` | Not section 7 | `y` #2 | MATCHED | — |",
])

CASES = {
    "AMOUNT_X": ("F1", "official", "Amount of the synthetic thing"),
    "BUR_AMOUNT_Y_CUR1_MAX": ("F2", "derived",
                              "Maximum over the client's Credit Bureau credits in currency 1 of: Synthetic bureau "
                              "amount"),
    "AMOUNT_X_AMOUNT_W_RATIO": ("F3", "derived", "Ratio of Amount of the synthetic thing to Second amount"),
    "PREV_ROW_COUNT": ("F4", "derived", "Number of previous applications of the client"),
    "POS_LOAN_COUNT": ("F4", "derived",
                       "Number of previous credits of the client with POS and cash loan monthly balance records"),
    "PREV_STATUS_Z_CASH_LOANS_COUNT": ("F4", "derived",
                                       "Number of the client's previous applications where Synthetic status of the "
                                       "application is cash loans"),
    "PREV_STATUS_Z_UNLISTED_COUNT": ("F4", "derived",
                                     "Number of the client's previous applications where Synthetic status of the "
                                     "application is a value not in the recorded list"),
    "BUR_PRESENT": ("F5", "derived", "Client has at least one Credit Bureau credit"),
    "POS_COUNT_Q_LOAN_MEAN_MAX": None,
    "POS_COUNT_Q_LOAN_MAX_MAX": ("F6", "derived",
                                 "Maximum over the client's previous credits of the per-previous credit maximum of: "
                                 "Synthetic count of the month"),
    "INST_LOAN_ROW_COUNT_MEAN": ("F6", "derived",
                                 "Average over the client's previous credits of the number of installment payment "
                                 "records per previous credit"),
}


@pytest.fixture(autouse=True, scope="module")
def isolated():
    syn.assert_isolated()


@pytest.fixture
def official():
    return bl.official_texts(DICTIONARY)


def _fold(text):
    return re.sub(r"[\s_]+", "", text).lower()


def test_official_text_parsed_from_the_dictionary_document(official):
    assert ("application_train.csv", "OUTSIDE_SECTION") not in official
    assert ("bureau.csv", "AFTER_SECTION") not in official
    assert official[("application_train.csv", "AMOUNT_W")][0] == "Second amount"
    assert official[("application_train.csv", "AMOUNT_X")] == ("Amount of the synthetic thing",
                                                               "application_{train|test}.csv #3")
    assert len(official) == 7


@pytest.mark.parametrize("name", sorted(name for name, case in CASES.items() if case is not None))
def test_each_family_fills_its_template(official, name):
    family, mark, text = CASES[name]
    label = bl.label_for(name, official)
    assert (label.family, label.mark, label.text) == (family, mark, text)


def test_every_label_is_the_output_of_the_label_function(official):
    names = [name for name, case in CASES.items() if case is not None]
    names += ["FLAG_WORK_PHONE", "FLAG_PHONE"]
    entries = bl.dictionary(names, official)
    assert [name for name, _ in entries] == names
    shared = bl.shared_official_names(names, official)
    assert all(label == bl.label_for(name, official, shared) for name, label in entries)


def test_shared_official_description_is_followed_by_fixed_words_not_the_column_name(official):
    entries = dict(bl.dictionary(["FLAG_WORK_PHONE", "FLAG_PHONE", "AMOUNT_X"], official))
    assert entries["FLAG_WORK_PHONE"].text == "Shared synthetic description (home phone, flag 1)"
    assert entries["FLAG_PHONE"].text == "Shared synthetic description (home phone, flag 2)"
    assert entries["AMOUNT_X"].text == "Amount of the synthetic thing"
    assert all(label.mark == bl.OFFICIAL for label in entries.values())
    assert not any(name in label.text for name, label in entries.items())
    assert bl.label_for("FLAG_WORK_PHONE", official).text == "Shared synthetic description"


def test_shared_qualifiers_cover_each_family_of_shared_names_and_refuse_the_rest():
    assert bl.shared_qualifier("EXT_SOURCE_2") == "outside source no. 2"
    assert bl.shared_qualifier("YEARS_BEGINEXPLUATATION_MEDI") == "year of start of use, median"
    with pytest.raises(ExplanationRefused, match="shared-description-without-qualifier"):
        bl.shared_qualifier("AMOUNT_V")


def test_group_counts_of_two_tables_get_different_labels(official):
    assert bl.label_for("INST_LOAN_COUNT", official).text != bl.label_for("POS_LOAN_COUNT", official).text
    assert bl.label_for("BB_LOAN_COUNT", official).text != bl.label_for("BUR_ROW_COUNT", official).text


def test_render_refuses_a_duplicate_label():
    label = bl.Label(text="Same words", mark=bl.DERIVED, family="F2", sources=())
    with pytest.raises(ExplanationRefused, match="duplicate-label"):
        bl.render([("FIRST", label), ("SECOND", label)])


def test_every_label_carries_its_mark_and_source_line(official):
    for name, case in CASES.items():
        if case is None:
            continue
        label = bl.label_for(name, official)
        assert label.mark in (bl.OFFICIAL, bl.DERIVED)
        assert (label.mark == bl.OFFICIAL) == (label.family == "F1")
        uses_a_column = not re.search(r"_(?:ROW_COUNT|LOAN_COUNT|ACCOUNT_COUNT|PRESENT)$", name) and not re.search(
            r"_LOAN_(?:ROW|MONTH)_COUNT_", name)
        assert bool(label.sources) == uses_a_column, name
        assert all("#" in source for source in label.sources)


def test_no_label_equals_or_merely_reformats_its_column_name(official):
    for name, case in CASES.items():
        if case is not None:
            assert _fold(bl.label_for(name, official).text) != _fold(name)


def test_dictionary_is_keyed_by_source_feature_after_grouping(official):
    with pytest.raises(ExplanationRefused, match="source-feature-repeated"):
        bl.dictionary(["AMOUNT_X", "AMOUNT_X"], official)


def test_name_of_no_family_is_refused(official):
    for name in ("amount_x", "POS_COUNT_Q_LOAN_MEAN_MAX"):
        with pytest.raises(ExplanationRefused, match="name-in-no-family"):
            bl.label_for(name, official)


def test_official_column_not_found_is_refused(official):
    with pytest.raises(ExplanationRefused, match="official-column-not-found"):
        bl.label_for("BUR_NOT_A_COLUMN_SUM", official)


def test_singular_record_word_drops_the_final_s(official):
    assert bl.label_for("PREV_PRESENT", official).text == "Client has at least one previous application"
    assert bl.label_for("CC_PRESENT", official).text == "Client has at least one credit card monthly balance record"


def test_rendered_document_parses_back_to_the_labels(official):
    names = [name for name, case in CASES.items() if case is not None]
    entries = bl.dictionary(names, official)
    piped = ("PIPED", bl.Label(text="a | b", mark=bl.DERIVED, family="F2", sources=("t #1",)))
    rows = bl.parse_document(bl.render([*entries, piped]))
    assert rows == [(name, label.family, label.mark, label.text) for name, label in [*entries, piped]]


PREVIOUS_CREDIT_WORDS = ("the final amount of credit of the previous application, which may differ from the amount the "
                         "client first applied for")
PREVIOUS_CREDIT_LABELS = {
    f"PREV_AMT_CREDIT_{agg}": f"{words} over the client's previous applications of: {PREVIOUS_CREDIT_WORDS}"
    for agg, words in (("SUM", "Total"), ("MEAN", "Average"), ("MIN", "Minimum"), ("MAX", "Maximum"))}


@pytest.fixture(scope="module")
def committed():
    """Return the rows and the bytes of the labels document and the official texts of the dictionary beside it."""
    document = (ROOT / "docs" / "business-labels.md").read_bytes()
    dictionary = (ROOT / "docs" / "tu-dien-du-lieu.md").read_text(encoding="utf-8")
    return {"document": document, "rows": bl.parse_document(document.decode("utf-8")),
            "official": bl.official_texts(dictionary)}


def test_no_label_of_the_document_holds_a_column_name(committed):
    names = {column for _, column in committed["official"]} | {row[0] for row in committed["rows"]}
    holding = [name for name, _, _, text in committed["rows"] if names & set(re.findall(r"\w+", text))]
    assert holding == []


def test_the_previous_credit_labels_have_their_fixed_words(committed):
    texts = {name: text for name, _, _, text in committed["rows"]}
    assert {name: texts[name] for name in PREVIOUS_CREDIT_LABELS} == PREVIOUS_CREDIT_LABELS
    for name, text in PREVIOUS_CREDIT_LABELS.items():
        label = bl.label_for(name, committed["official"])
        assert (label.text, label.mark, label.family) == (text, bl.DERIVED, "F2")
        assert label.sources == (committed["official"][("previous_application.csv", "AMT_CREDIT")][1],)


def test_the_document_is_rendered_again_byte_for_byte_from_its_names_and_the_dictionary(committed):
    entries = bl.dictionary([row[0] for row in committed["rows"]], committed["official"])
    # Compared outside the assert so that a failure does not print the whole document.
    equal = bl.render(entries).encode("utf-8") == committed["document"]
    assert equal


def _with_description(official, text):
    return {**official, ("bureau.csv", "AMOUNT_Y"): (text, "bureau.csv #5")}


@pytest.mark.parametrize("text", ["Differs from AMOUNT_X of the client", "Amount - STATUS_Z", "AMOUNT_Y",
                                  "Value (`COUNT_Q`), monthly", "Differs from BUR_AMOUNT_Y_SUM"])
def test_a_label_that_holds_a_column_name_is_refused_without_quoting_it(official, text):
    with pytest.raises(ExplanationRefused) as refused:
        bl.label_for("BUR_AMOUNT_Y_SUM", _with_description(official, text))
    assert refused.value.reasons == ["label-holds-a-column-name"]


def test_a_label_that_holds_the_name_of_another_source_feature_is_refused(official):
    changed = _with_description(official, "Follows PREV_ROW_COUNT of the client")
    assert bl.label_for("BUR_AMOUNT_Y_SUM", changed).family == "F2"
    with pytest.raises(ExplanationRefused, match="^label-holds-a-column-name$"):
        bl.dictionary(["BUR_AMOUNT_Y_SUM", "PREV_ROW_COUNT"], changed)


@pytest.mark.parametrize("text", ["Average (_AVG suffix), median (_MEDI suffix)", "The amount_x in lower case",
                                  "AMOUNT_X1 is no column", "Income and STATUS of the client"])
def test_words_that_are_no_column_name_are_accepted(official, text):
    assert bl.label_for("BUR_AMOUNT_Y_SUM", _with_description(official, text)).text.endswith(text)
