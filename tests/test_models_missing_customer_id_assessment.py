import pyarrow as pa
import pytest

from src.models import missing_customer_id_assessment as fa

LOAN = "SK_ID_PREV"
ID = fa.ID


def _rows(loans, ids):
    return pa.table({LOAN: pa.array(loans, pa.int64()), ID: pa.array(ids, pa.int64())})


def test_no_missing_identifier():
    result = fa.assess_missing_customer_ids(_rows([1, 1, 2], [10, 10, 20]), LOAN)
    assert result == {
        "loan_customer_unique": True,
        "rows_with_missing_id": 0,
        "rows_with_missing_loan_key": 0,
        "loans_with_missing_id": 0,
        "loans_missing_id_one_customer": 0,
        "loans_missing_id_no_customer": 0,
        "loans_missing_id_several_customers": 0,
    }


def test_a_loan_with_one_customer_and_a_missing_identifier_passes_the_check():
    # The gap: the whole-table check counts distinct non-missing identifiers only.
    result = fa.assess_missing_customer_ids(_rows([1, 1, 1, 2], [10, None, 10, 20]), LOAN)
    assert result["loan_customer_unique"] is True
    assert result["rows_with_missing_id"] == 1
    assert result["loans_with_missing_id"] == 1
    assert result["loans_missing_id_one_customer"] == 1


def test_a_loan_with_two_customers_fails_the_check():
    result = fa.assess_missing_customer_ids(_rows([1, 1, 1], [10, 11, None]), LOAN)
    assert result["loan_customer_unique"] is False
    assert result["loans_missing_id_several_customers"] == 1
    assert result["loans_missing_id_one_customer"] == 0


def test_a_loan_with_no_identifier_on_any_row():
    result = fa.assess_missing_customer_ids(_rows([3, 3, 4], [None, None, 40]), LOAN)
    assert result["loan_customer_unique"] is True
    assert result["rows_with_missing_id"] == 2
    assert result["loans_missing_id_no_customer"] == 1
    assert result["loans_with_missing_id"] == 1


def test_a_missing_loan_key_fails_the_check_and_is_counted_apart():
    result = fa.assess_missing_customer_ids(_rows([1, None], [10, None]), LOAN)
    assert result["loan_customer_unique"] is False
    assert result["rows_with_missing_loan_key"] == 1
    assert result["loans_with_missing_id"] == 0


def test_the_assessment_refuses_missing_columns_and_other_inputs():
    with pytest.raises(ValueError):
        fa.assess_missing_customer_ids(pa.table({LOAN: [1]}), LOAN)
    with pytest.raises(TypeError):
        fa.assess_missing_customer_ids({LOAN: [1], ID: [1]}, LOAN)
