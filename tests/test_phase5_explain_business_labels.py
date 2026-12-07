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
