import importlib.util
import math
import os
import sys
from fractions import Fraction
from pathlib import Path

import numpy as np
import pandas as pd
import pyarrow as pa
import pytest

from src.contracts import feature_contract
from src.explain import whatif
from src.features import bureau, installments, pos_card, previous
from src.pipeline import demo_profiles as profiles
from src.pipeline import whatif_runs as runs
from src.pipeline.demo_profiles import ProfileRefused

ROOT = Path(__file__).resolve().parents[1]


def _helper():
    # Loaded by file path: under --import-mode=importlib the package ``tests`` is not importable by name.
    if "api_synthetic" not in sys.modules:
        spec = importlib.util.spec_from_file_location("api_synthetic", Path(__file__).with_name("api_synthetic.py"))
        module = importlib.util.module_from_spec(spec)
        sys.modules["api_synthetic"] = module
        spec.loader.exec_module(module)
    return sys.modules["api_synthetic"]


api = _helper()
ID = api.syn.ID


@pytest.fixture(autouse=True, scope="module")
def isolated():
    # Only inside an isolated copy, recognised by the git ceiling of its run, must data and artifacts be absent.
    ceilings = [Path(item) for item in os.environ.get("GIT_CEILING_DIRECTORIES", "").split(os.pathsep) if item]
    if any(folder in ROOT.parents for folder in ceilings):
        for name in ("data", "artifacts"):
            assert not (ROOT / name).exists(), f"{name} exists beside the tests"


@pytest.fixture(scope="module")
def world(tmp_path_factory):
    built = api.world(tmp_path_factory.mktemp("profiles"))
    built["whatif"] = runs.compare_whatif_cells(built["config"], runs.phase7_tokens(built["root"]), with_ends=True)
    built["preprocessing"] = built["fitted"]["preprocessing"]
    built["roles"] = profiles.roles(built["whatif"], income_field=api.INCOME, goods_field=api.GOODS)
    built["profiles"] = profiles.build_profiles(built["preprocessing"], built["entries"], built["whatif"],
                                                income_field=api.INCOME, goods_field=api.GOODS)
    return built


def value(frame, name):
    return frame[name].iloc[0]


def quarter(ends):
    low, high = (Fraction(end) for end in ends)
    return float((low + (low + high) / 2) / 2)


def test_the_synthetic_cells_pass_their_token_checks_and_the_cell_validation(world):
    cells = whatif.WhatifCells(editable_fields=world["whatif"]["editable"], structural_rules=world["whatif"]["rules"],
                               allowed_levels=world["whatif"]["levels"], hard_ranges=world["whatif"]["hard_ends"],
                               warning_ranges=world["whatif"]["warning_ends"],
                               cross_field_rules=world["whatif"]["cross"])
    whatif.validate_cells(cells, world["preprocessing"])
    assert world["whatif"] == api.whatif_cells()


def test_the_roles_come_from_the_cells(world):
    assert world["roles"] == profiles.Roles(income=api.INCOME, annuity=api.ANNUITY, credit=api.CREDIT,
                                            goods=api.GOODS)


@pytest.mark.parametrize("income, goods", [(api.GOODS, api.GOODS), (api.INCOME, api.INCOME),
                                           (api.INCOME, api.ANNUITY), (api.INCOME, api.CREDIT)])
def test_roles_that_do_not_fit_the_cells_refuse(world, income, goods):
    with pytest.raises(ProfileRefused) as caught:
        profiles.roles(world["whatif"], income_field=income, goods_field=goods)
    assert caught.value.reasons == [profiles.ROLES_MALFORMED]


def test_a_second_cross_field_rule_on_the_annuity_refuses(world):
    cells = {**world["whatif"], "cross": {**world["whatif"]["cross"],
                                          "second": {"edited_field": api.ANNUITY, "base_field": api.GOODS}}}
    with pytest.raises(ProfileRefused, match=profiles.ROLES_MALFORMED):
        profiles.roles(cells, income_field=api.INCOME, goods_field=api.GOODS)


def test_the_three_bases_take_the_forms_of_the_committed_ends(world):
    cells, built = world["whatif"], world["profiles"]
    assert set(built) == set(profiles.BASES) and all(len(frame) == 1 for frame in built.values())
    income, annuity = quarter(cells["warning_ends"][api.INCOME]), quarter(cells["warning_ends"][api.ANNUITY])
    above, below = cells["hard_ends"][api.ANNUITY][1], cells["warning_ends"][api.ANNUITY][0]
    for base, credit in ((profiles.B1, above), (profiles.B2, below), (profiles.B3, above)):
        frame = built[base]
        assert value(frame, api.ANNUITY) == annuity
        assert value(frame, api.CREDIT) == credit and value(frame, api.GOODS) == credit
    assert value(built[profiles.B1], api.INCOME) == income == value(built[profiles.B2], api.INCOME)
    assert math.isnan(value(built[profiles.B3], api.INCOME))


def test_every_other_predictor_takes_the_value_of_its_class(world):
    by_name = {entry["name"]: entry for entry in world["entries"]}
    for frame in world["profiles"].values():
        assert list(frame.columns) == runs.opening.predictor_columns(world["preprocessing"])
        for name in frame.columns:
            if name in world["roles"].fixed:
                continue
            got, expected = value(frame, name), profiles.no_history_value(by_name[name])
            if expected is None or (isinstance(expected, float) and math.isnan(expected)):
                assert pd.isna(got), name
            else:
                assert got == expected and frame[name].dtype == np.int64, name
    assert value(world["profiles"][profiles.B1], api.STRING[0]) is None


def test_the_classes_of_the_synthetic_entries(world):
    classes = {entry["name"]: profiles.entry_class(entry) for entry in world["entries"]}
    assert classes[api.HISTORY_FLAG] == profiles.FLAG and classes[api.HISTORY_COUNT] == profiles.COUNT
    assert classes[api.HISTORY_VALUE] == profiles.VALUE and classes[api.INCOME] == profiles.RAW


def test_each_profile_is_accepted_by_the_fitted_preprocessing(world):
    for frame in world["profiles"].values():
        matrix = world["preprocessing"].transform(frame)
        assert matrix.shape[0] == 1


def test_a_predictor_without_a_contract_entry_refuses(world):
    entries = [entry for entry in world["entries"] if entry["name"] != api.HISTORY_COUNT]
    with pytest.raises(ProfileRefused) as caught:
        profiles.build_profiles(world["preprocessing"], entries, world["whatif"], income_field=api.INCOME,
                                goods_field=api.GOODS)
    assert caught.value.reasons == [profiles.ENTRY_MISSING]


@pytest.mark.parametrize("change", [
    {"missing_semantics": "UNRESOLVED"}, {"kind": "label"}, {"is_raw_input": None},
])
def test_an_entry_of_another_class_refuses(world, change):
    entries = [{**entry, **change} if entry["name"] == api.HISTORY_VALUE else entry for entry in world["entries"]]
    with pytest.raises(ProfileRefused) as caught:
        profiles.build_profiles(world["preprocessing"], entries, world["whatif"], income_field=api.INCOME,
                                goods_field=api.GOODS)
    assert caught.value.reasons == [profiles.ENTRY_OTHER_CLASS]


def test_the_edit_values_are_the_forms_of_the_committed_ends(world):
    cells = world["whatif"]
    for field in cells["editable"]:
        forms = profiles.edit_values(cells, field)
        low4, high4 = cells["warning_ends"][field]
        low2, high2 = cells["hard_ends"][field]
        assert (forms["W4 lower"], forms["W4 upper"], forms["W2 lower"], forms["W2 upper"]) == (low4, high4, low2, high2)
        assert forms["W4 mid"] == float((Fraction(low4) + Fraction(high4)) / 2)
        assert forms["below W2"] == float(Fraction(low2) / Fraction(cells["hard_rule"]["lower_factor"]))
        assert forms["above W2"] == float(Fraction(high2) * Fraction(cells["hard_rule"]["upper_factor"]))
        assert forms["negative"] == -low4
        assert forms["low gap mid"] < forms["W4 lower"] < forms["W4 mid"] < forms["W4 upper"] < forms["high gap mid"]


def _changed(world, base, field, new):
    built = {name: frame.copy() for name, frame in world["profiles"].items()}
    built[base][field] = np.asarray([new], dtype=np.float64)
    return built


def _forms(world, field):
    return profiles.edit_values(world["whatif"], field)


@pytest.mark.parametrize("base, field, new", [
    (profiles.B1, api.INCOME, lambda w: _forms(w, api.INCOME)["W4 mid"]),
    (profiles.B1, api.INCOME, lambda w: _forms(w, api.INCOME)["high gap mid"]),
    (profiles.B1, api.INCOME, lambda w: math.nan),
    (profiles.B1, api.ANNUITY, lambda w: _forms(w, api.ANNUITY)["W4 lower"]),
    (profiles.B1, api.ANNUITY, lambda w: _forms(w, api.ANNUITY)["high gap mid"]),
    (profiles.B1, api.ANNUITY, lambda w: math.nan),
    (profiles.B1, api.CREDIT, lambda w: _forms(w, api.ANNUITY)["W4 upper"]),
    (profiles.B2, api.CREDIT, lambda w: _forms(w, api.ANNUITY)["W4 mid"]),
    (profiles.B3, api.INCOME, lambda w: quarter(w["whatif"]["warning_ends"][api.INCOME])),
], ids=["income-an-edit-value", "income-outside-W4", "income-missing", "annuity-an-edit-value", "annuity-outside-W4",
        "annuity-missing", "credit-below-the-W2-upper-end", "b2-credit-not-below-the-W4-midpoint",
        "b3-income-present"])
def test_each_broken_condition_of_the_fixture_spec_refuses(world, base, field, new):
    built = _changed(world, base, field, new(world))
    with pytest.raises(ProfileRefused) as caught:
        profiles.check_conditions(built, world["whatif"], world["roles"])
    assert caught.value.reasons == [profiles.CONDITION_NOT_MET]


def test_bases_four_and_five_give_the_base_row_codes_of_the_engine(world):
    cells = whatif.WhatifCells(editable_fields=world["whatif"]["editable"], structural_rules=world["whatif"]["rules"],
                               allowed_levels=world["whatif"]["levels"], hard_ranges=world["whatif"]["hard_ends"],
                               warning_ranges=world["whatif"]["warning_ends"],
                               cross_field_rules=world["whatif"]["cross"])
    edits = [(api.INCOME, _forms(world, api.INCOME)["W4 mid"])]
    dropped, four = profiles.without_one_predictor(world["profiles"][profiles.B1], world["preprocessing"],
                                                   world["roles"])
    five = profiles.two_rows(world["profiles"][profiles.B1])
    options = {"whatif_cells": cells, "preprocessing": world["preprocessing"], "non_predictors": api.NON_PREDICTORS,
               "income_field": api.INCOME}
    assert whatif.check_scenario(edits, four, **options)["refusals"] == [
        {"code": whatif.PREDICTOR_COLUMN_MISSING, "field": dropped, "side": None}]
    assert whatif.check_scenario(edits, five, **options)["refusals"] == [
        {"code": whatif.BASE_ROW_MALFORMED, "field": None, "side": None}]


def _empty(columns, strings=(), integers=()):
    types = {name: pa.string() if name in strings else pa.int64() if name in integers else pa.float64()
             for name in columns}
    return pa.table({name: pa.array([], types[name]) for name in columns})


BUREAU_VOCAB = {"CREDIT_ACTIVE": ["Closed", "Active"], "CREDIT_CURRENCY": ["currency 1", "currency 2"],
                "CREDIT_TYPE": ["Consumer credit"], "STATUS": ["C", "0", "X"]}
PREVIOUS_VOCAB = {column: ["Alpha", "Beta"] for column in previous.CATEGORY_COLUMNS}
POS_CARD_VOCAB = ["Active", "Completed"]


def _blocks():
    ids = np.asarray([1], dtype=np.int64)
    bureau_rows = _empty(bureau.BUREAU_COLUMNS, bureau.CATEGORY_COLUMNS["bureau"], (ID, bureau.LOAN))
    balance_rows = _empty((ID, *bureau.BALANCE_COLUMNS), (bureau.STATUS,), (ID, bureau.LOAN, bureau.MONTH))
    previous_rows = _empty(previous.COLUMNS, previous.CATEGORY_COLUMNS, (ID, previous.LOAN))
    installment_rows = _empty(installments.COLUMNS, (), (ID, installments.LOAN))
    yield (bureau.build_bureau(bureau_rows, ids, BUREAU_VOCAB),
           bureau.contract_entries("bureau", BUREAU_VOCAB, {}))
    yield (bureau.build_bureau_balance(balance_rows, ids, BUREAU_VOCAB),
           bureau.contract_entries("bureau_balance", BUREAU_VOCAB, {}))
    yield previous.build_previous(previous_rows, ids, PREVIOUS_VOCAB), previous.contract_entries(PREVIOUS_VOCAB, {})
    yield installments.build_installments(installment_rows, ids), installments.contract_entries({})
    for block in pos_card.BLOCKS:
        rows = _empty(pos_card.COLUMNS[block], (pos_card.STATUS,), (ID, pos_card.LOAN, pos_card.MONTH))
        yield (pos_card.build_block(rows, ids, block, POS_CARD_VOCAB),
               pos_card.contract_entries(block, POS_CARD_VOCAB, {}))


def test_the_no_history_values_equal_the_real_block_builders_on_an_empty_table():
    checked = {profiles.FLAG: 0, profiles.COUNT: 0, profiles.VALUE: 0}
    for table, entries in _blocks():
        assert table.num_rows == 1
        for entry in entries:
            if entry["kind"] != "predictor":
                continue
            expected = table.column(entry["name"]).to_pylist()[0]
            got = profiles.no_history_value(entry)
            kind = profiles.entry_class(entry)
            checked[kind] += 1
            if expected is None:
                assert kind == profiles.VALUE and math.isnan(got), entry["name"]
            else:
                assert kind in (profiles.FLAG, profiles.COUNT) and isinstance(got, np.integer), entry["name"]
                assert got == expected and entry["dtype"] == "int64", entry["name"]
    assert all(count > 0 for count in checked.values())


def test_a_changed_class_no_longer_matches_the_block_builder():
    table, entries = next(_blocks())
    flag = next(entry for entry in entries if entry["transform_ref"] == profiles.PRESENCE)
    planted = {**flag, "transform_ref": "aggregate.mean", "missing_semantics": feature_contract.NO_SOURCE_ROWS}
    assert math.isnan(profiles.no_history_value(planted))
    assert table.column(flag["name"]).to_pylist()[0] is not None
