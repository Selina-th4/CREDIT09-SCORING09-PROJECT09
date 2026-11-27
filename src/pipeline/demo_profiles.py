"""Synthetic demo profiles: customers with no history row, built from the What-if cells and the feature contract.

The four fixed fields take forms of the committed W-2 and W-4 ends. Every other predictor of the application block
is missing. Each predictor of a history block takes the value the feature code gives a customer absent from that
block's rows, by the class written in its feature-contract entry: a has-history flag is ``(rows > 0)`` on the row
count, a count column is the row count itself, a value statistic is missing. The values are computed by the feature
code's own aggregation helpers, so no value is written here.
"""

from __future__ import annotations

import math
from dataclasses import dataclass
from fractions import Fraction

import numpy as np
import pandas as pd

from src.contracts import feature_contract
from src.features import aggregation
from src.models.opening import OpeningRefused, predictor_columns

ENTRY_MISSING = "feature-contract-entry-missing"
ENTRY_OTHER_CLASS = "feature-contract-entry-of-another-class"
ROLES_MALFORMED = "profile-roles-malformed"
CONDITION_NOT_MET = "profile-condition-not-met"
RAW, FLAG, COUNT, VALUE = "raw", "flag", "count", "value"
PRESENCE = "aggregate.presence"
B1, B2, B3 = "B-1", "B-2", "B-3"
BASES = (B1, B2, B3)


class ProfileRefused(Exception):
    """The profile store cannot be built; only reason codes are carried."""

    def __init__(self, reasons):
        super().__init__(", ".join(reasons))
        self.reasons = list(reasons)


@dataclass(frozen=True)
class Roles:
    """The column of each fixed field: the editable income and annuity, the credit amount and the goods price."""

    income: str
    annuity: str
    credit: str
    goods: str

    @property
    def fixed(self) -> tuple:
        return (self.income, self.annuity, self.credit, self.goods)


def roles(whatif, *, income_field, goods_field) -> Roles:
    """Return the roles: the annuity is the editable field other than the income, the credit amount the base field
    of the one cross-field rule on the annuity, the goods price the field given."""
    editable = tuple(whatif["editable"])
    others = [name for name in editable if name != income_field]
    if income_field not in editable or len(others) != 1:
        raise ProfileRefused([ROLES_MALFORMED])
    annuity = others[0]
    bases = [rule["base_field"] for rule in whatif["cross"].values() if rule["edited_field"] == annuity]
    if len(bases) != 1 or goods_field in (income_field, annuity, bases[0]):
        raise ProfileRefused([ROLES_MALFORMED])
    return Roles(income=income_field, annuity=annuity, credit=bases[0], goods=goods_field)


def entry_class(entry) -> str:
    """Return the class of a predictor from its feature-contract entry: raw input, flag, count or value."""
    if not isinstance(entry, dict) or entry.get("kind") != "predictor":
        raise ProfileRefused([ENTRY_OTHER_CLASS])
    if entry.get("is_raw_input") is True:
        return RAW
    if entry.get("is_raw_input") is not False:
        raise ProfileRefused([ENTRY_OTHER_CLASS])
    if entry.get("transform_ref") == PRESENCE:
        return FLAG
    semantics = entry.get("missing_semantics")
    if semantics == feature_contract.NOT_APPLICABLE:
        return COUNT
    if semantics == feature_contract.NO_SOURCE_ROWS:
        return VALUE
    raise ProfileRefused([ENTRY_OTHER_CLASS])


def _absent_rows() -> pd.Series:
    # The row count of one customer that no row of a block belongs to, by the helper the blocks count with.
    return aggregation.row_counts(pd.Series([], dtype=bool), pd.Series([], dtype=np.int64), pd.Index([0]))


def _absent_value() -> float:
    grouped = pd.Series([], dtype=np.float64).groupby(pd.Series([], dtype=np.int64), sort=True)
    return float(aggregation.summary(grouped, "mean", pd.Index([0])).iloc[0])


def no_history_value(entry):
    """Return the value of a history-block predictor for a customer with no row; None for a raw input."""
    kind = entry_class(entry)
    if kind == RAW:
        return None
    if kind == COUNT:
        return _absent_rows().iloc[0]
    if kind == FLAG:
        return (_absent_rows() > 0).astype(np.int64).iloc[0]
    return _absent_value()


def edit_values(whatif, field) -> dict:
    """Return the edit values of one editable field, each a form of its committed ends and range-rule factors."""
    low4, high4 = (Fraction(end) for end in whatif["warning_ends"][field])
    low2, high2 = (Fraction(end) for end in whatif["hard_ends"][field])
    rule = whatif["hard_rule"]
    middle = (low4 + high4) / 2
    forms = {"W4 lower": low4, "W4 upper": high4, "W2 lower": low2, "W2 upper": high2, "W4 mid": middle,
             "low gap mid": (low2 + low4) / 2, "high gap mid": (high4 + high2) / 2,
             "below W2": low2 / Fraction(rule["lower_factor"]), "above W2": high2 * Fraction(rule["upper_factor"]),
             "negative": -low4}
    return {name: float(value) for name, value in forms.items()}


def _profile_value(whatif, field) -> float:
    # The midpoint between the lower end of W-4 and the midpoint of W-4.
    low, high = (Fraction(end) for end in whatif["warning_ends"][field])
    return float((low + (low + high) / 2) / 2)


def fixed_values(whatif, profile_roles) -> dict:
    """Return the values of the four fixed fields of B-1, B-2 and B-3."""
    income = _profile_value(whatif, profile_roles.income)
    annuity = _profile_value(whatif, profile_roles.annuity)
    above = float(whatif["hard_ends"][profile_roles.annuity][1])
    below = float(whatif["warning_ends"][profile_roles.annuity][0])
    r = profile_roles
    return {
        B1: {r.income: income, r.annuity: annuity, r.credit: above, r.goods: above},
        B2: {r.income: income, r.annuity: annuity, r.credit: below, r.goods: below},
        B3: {r.income: math.nan, r.annuity: annuity, r.credit: above, r.goods: above},
    }


def _frame(values, columns, numeric) -> pd.DataFrame:
    data = {}
    for name in columns:
        value = values[name]
        if name not in numeric:
            data[name] = np.asarray([value], dtype=object)
        elif isinstance(value, np.integer):
            data[name] = np.asarray([value], dtype=np.int64)
        else:
            data[name] = np.asarray([np.nan if value is None else value], dtype=np.float64)
    return pd.DataFrame(data)


def _value(frame, name) -> float:
    return float(frame[name].iloc[0])


def _inside(value, ends) -> bool:
    return not math.isnan(value) and float(ends[0]) <= value <= float(ends[1])


def _distinct(value, whatif, field) -> bool:
    return all(value != other for other in edit_values(whatif, field).values())


def condition_met(base, frame, whatif, profile_roles) -> bool:
    """Return whether one base profile meets its condition of the demo-fixture spec."""
    r = profile_roles
    income, annuity, credit = _value(frame, r.income), _value(frame, r.annuity), _value(frame, r.credit)
    annuity_ok = _inside(annuity, whatif["warning_ends"][r.annuity]) and _distinct(annuity, whatif, r.annuity)
    if base == B3:
        income_ok = math.isnan(income)
    else:
        income_ok = _inside(income, whatif["warning_ends"][r.income]) and _distinct(income, whatif, r.income)
    if base == B2:
        credit_ok = credit < edit_values(whatif, r.annuity)["W4 mid"]
    else:
        credit_ok = credit >= float(whatif["hard_ends"][r.annuity][1])
    return income_ok and annuity_ok and credit_ok


def check_conditions(profiles, whatif, profile_roles) -> None:
    """Refuse unless every base profile meets its condition."""
    if set(profiles) != set(BASES) or not all(
            len(profiles[base]) == 1 and condition_met(base, profiles[base], whatif, profile_roles) for base in BASES):
        raise ProfileRefused([CONDITION_NOT_MET])


def build_profiles(preprocessing, entries, whatif, *, income_field, goods_field) -> dict:
    """Return B-1, B-2 and B-3, one row each, holding every predictor column and the fixed fields."""
    try:
        columns = predictor_columns(preprocessing)
    except OpeningRefused as refused:
        raise ProfileRefused(refused.reasons) from None
    numeric = set(preprocessing.numeric_predictors)
    profile_roles = roles(whatif, income_field=income_field, goods_field=goods_field)
    if any(name in columns and name not in numeric for name in profile_roles.fixed):
        raise ProfileRefused([ROLES_MALFORMED])
    numeric |= set(profile_roles.fixed)
    columns = columns + [name for name in profile_roles.fixed if name not in columns]
    by_name = {entry.get("name"): entry for entry in entries if isinstance(entry, dict)}
    filler = {}
    for name in columns:
        if name in profile_roles.fixed:
            continue
        if name not in by_name:
            raise ProfileRefused([ENTRY_MISSING])
        filler[name] = no_history_value(by_name[name])
    profiles = {base: _frame({**filler, **values}, columns, numeric)
                for base, values in fixed_values(whatif, profile_roles).items()}
    check_conditions(profiles, whatif, profile_roles)
    return profiles


def without_one_predictor(profile, preprocessing, profile_roles) -> tuple:
    """Return the first predictor column outside the fixed fields and B-1 without it (base B-4)."""
    name = next(column for column in predictor_columns(preprocessing) if column not in profile_roles.fixed)
    return name, profile.drop(columns=[name])


def two_rows(profile) -> pd.DataFrame:
    """Return two copies of one base profile given as one base (base B-5)."""
    return pd.concat([profile, profile], ignore_index=True)
