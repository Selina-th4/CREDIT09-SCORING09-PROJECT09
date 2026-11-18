"""Assessment of loans whose rows include a missing customer identifier, beside the whole-table loan-to-customer check.

The whole-table check counts the distinct customer identifiers of each loan with ``count_distinct``, which counts
non-missing values only, so a loan whose rows hold one customer and a missing identifier passes it. This module
reproduces that check and reports, for the loans with a missing identifier, how many hold one, none or several
customers among their other rows. It returns counts and booleans only.
"""

from __future__ import annotations

import pyarrow as pa
import pyarrow.compute as pc

from src import config

ID = config.ID_COLUMN


def _columns(rows, loan_key, id_column) -> None:
    if not isinstance(rows, pa.Table):
        raise TypeError("rows must be a pyarrow Table")
    missing = [name for name in (loan_key, id_column) if name not in rows.column_names]
    if missing:
        raise ValueError(f"columns missing: {missing}")


def loan_customer_unique(rows, loan_key, id_column=ID) -> bool:
    """Return the whole-table check: no loan key is missing and no loan maps to more than one distinct customer."""
    _columns(rows, loan_key, id_column)
    owners = rows.group_by(loan_key).aggregate([(id_column, "count_distinct")]).column(f"{id_column}_count_distinct")
    return rows.column(loan_key).null_count == 0 and (len(owners) == 0 or pc.max(owners).as_py() == 1)


def assess_missing_customer_ids(rows, loan_key, id_column=ID) -> dict:
    """Return the outcome of the whole-table check and the counts of loans whose rows include a missing identifier.

    ``loans_missing_id_one_customer`` counts the loans that the whole-table check passes although one of their rows has
    no customer identifier; ``loans_missing_id_no_customer`` those with no identifier on any row; and
    ``loans_missing_id_several_customers`` those that the check already rejects. Rows with a missing loan key are
    counted apart and assigned to no loan.
    """
    _columns(rows, loan_key, id_column)
    keys = rows.column(loan_key)
    missing_id = pc.is_null(rows.column(id_column))
    gap_keys = pc.drop_null(pc.unique(pc.filter(keys, missing_id)))
    in_gap = pc.fill_null(pc.is_in(keys, value_set=gap_keys), False)
    gap_rows = rows.filter(pc.and_(in_gap, pc.invert(missing_id)))
    per_loan = gap_rows.group_by(loan_key).aggregate([(id_column, "count_distinct")])
    customers = dict(zip(per_loan.column(loan_key).to_pylist(),
                         per_loan.column(f"{id_column}_count_distinct").to_pylist()))
    counts = [customers.get(key, 0) for key in gap_keys.to_pylist()]
    return {
        "loan_customer_unique": loan_customer_unique(rows, loan_key, id_column),
        "rows_with_missing_id": int(pc.sum(missing_id).as_py() or 0),
        "rows_with_missing_loan_key": int(keys.null_count),
        "loans_with_missing_id": len(counts),
        "loans_missing_id_one_customer": sum(1 for count in counts if count == 1),
        "loans_missing_id_no_customer": sum(1 for count in counts if count == 0),
        "loans_missing_id_several_customers": sum(1 for count in counts if count > 1),
    }
