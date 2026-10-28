"""Synthetic tests of the WOE preprocessing: WOE values, bins, selection and fold isolation."""

import math
import sys
from pathlib import Path

import numpy as np
import pandas as pd
import pytest
from sklearn.preprocessing import KBinsDiscretizer

# Import src from the tree that holds this file, ahead of anything else on sys.path.
TREE_ROOT = Path(__file__).resolve().parents[1]
if sys.path[:1] != [str(TREE_ROOT)]:
    sys.path.insert(0, str(TREE_ROOT))

from src.models import pipeline_common as common  # noqa: E402
from src.models import pipeline_woe  # noqa: E402
from src.models.pipeline_common import MISSING_TOKEN, RARE_TOKEN, UNKNOWN_TOKEN  # noqa: E402
from src.models.pipeline_woe import WoePreprocessor  # noqa: E402

NUMERIC = ["AMT_INCOME_TOTAL", "AMT_CREDIT", "FLAG_PHONE", "DAYS_EMPLOYED", "BUR_DAYS_CREDIT_UPDATE_MAX"]
STRING = ["NAME_CONTRACT_TYPE", "OCCUPATION_TYPE"]
ELIGIBLE = NUMERIC + STRING
TRAIN_ROWS = 400
VALID_ROWS = 120
# Every continuous validation value lies at or above this floor; no fold-train value does.
VALIDATION_FLOOR = 1.0e6
VALIDATION_ONLY = "ONLY_IN_VALIDATION"
SENTINEL = float(common.SENTINEL_VALUE)
EXACT = 1e-12


def _categories(rng, counts):
    return rng.permutation(np.array([value for value, count in counts for _ in range(count)], dtype=object))


def _fold_frames():
    """Return fold-train and validation frames; the validation rows carry values no fold-train row has."""
    rng = np.random.default_rng(42)
    income = rng.normal(100.0, 20.0, TRAIN_ROWS)
    train = pd.DataFrame(
        {
            "SK_ID_CURR": np.arange(TRAIN_ROWS),
            "AMT_INCOME_TOTAL": income,
            "AMT_CREDIT": rng.normal(500.0, 50.0, TRAIN_ROWS),
            "FLAG_PHONE": (rng.random(TRAIN_ROWS) < 0.3).astype(np.float64),
            "DAYS_EMPLOYED": -rng.integers(1, 5000, TRAIN_ROWS).astype(np.float64),
            "BUR_DAYS_CREDIT_UPDATE_MAX": -rng.integers(0, 3000, TRAIN_ROWS).astype(np.float64),
            "NAME_CONTRACT_TYPE": _categories(rng, [("Cash loans", 250), ("Revolving loans", 150)]),
            "OCCUPATION_TYPE": _categories(rng, [("Laborers", 200), ("Drivers", 120), ("Cooks", 40), (None, 40)]),
            "CODE_GENDER": _categories(rng, [("F", 200), ("M", 200)]),
        }
    )
    train.loc[::7, "AMT_CREDIT"] = np.nan
    train.loc[::5, "DAYS_EMPLOYED"] = SENTINEL
    train["TARGET"] = (rng.random(TRAIN_ROWS) < 1.0 / (1.0 + np.exp(-(income - 110.0) / 10.0))).astype(int)
    valid = pd.DataFrame(
        {
            "SK_ID_CURR": np.arange(TRAIN_ROWS, TRAIN_ROWS + VALID_ROWS),
            **{
                name: rng.uniform(VALIDATION_FLOOR, 2 * VALIDATION_FLOOR, VALID_ROWS)
                for name in NUMERIC
                if name != "FLAG_PHONE"
            },
            "FLAG_PHONE": (rng.random(VALID_ROWS) < 0.5).astype(np.float64),
            "NAME_CONTRACT_TYPE": _categories(rng, [("Cash loans", 60), ("Revolving loans", 40), (None, 20)]),
            "OCCUPATION_TYPE": _categories(
                rng, [("Laborers", 40), ("Cooks", 20), (VALIDATION_ONLY, 50), (None, 10)]
            ),
            "CODE_GENDER": _categories(rng, [("F", 60), ("M", 60)]),
        }
    )
    valid.loc[::4, "DAYS_EMPLOYED"] = SENTINEL
    valid.loc[::6, "AMT_CREDIT"] = np.nan
    valid.loc[::8, "AMT_INCOME_TOTAL"] = np.nan
    valid["TARGET"] = (rng.random(VALID_ROWS) < 0.5).astype(int)
    return train, valid


def _preprocessor(numeric=NUMERIC, string=STRING, eligible=ELIGIBLE, **settings):
    return WoePreprocessor(
        numeric_predictors=list(numeric), string_predictors=list(string), eligible_predictors=list(eligible), **settings
    )


def _fitted(numeric=NUMERIC, string=STRING, **settings):
    train, valid = _fold_frames()
    return _preprocessor(numeric, string, **settings).fit(train, train["TARGET"]), train, valid


def _reference_woe(good, bad, alpha=1.0):
    """WOE of each bin and IV of a bin table, written out in plain arithmetic."""
    n_good, n_bad, bins = sum(good), sum(bad), len(good)
    bad_rate = n_bad / (n_good + n_bad)
    good_prior, bad_prior = alpha * (1.0 - bad_rate), alpha * bad_rate
    woe, iv = [], 0.0
    for g, d in zip(good, bad):
        p_good = (g + good_prior) / (n_good + bins * good_prior)
        p_bad = (d + bad_prior) / (n_bad + bins * bad_prior)
        woe.append(math.log(p_good / p_bad))
        iv += (p_good - p_bad) * woe[-1]
    return woe, iv


def _column(preprocessor, name):
    return list(preprocessor.selected_).index(name)


def _bin(preprocessor, name, **match):
    rows = [row for row in preprocessor.bins_[name]["table"] if all(row[key] == value for key, value in match.items())]
    assert len(rows) == 1
    return rows[0]


def _string_fold(column, counts):
    """Return a frame of one string predictor and its labels from (category, good rows, bad rows) triples."""
    values, labels = [], []
    for category, good, bad in counts:
        values += [category] * (good + bad)
        labels += [0] * good + [1] * bad
    return pd.DataFrame({column: np.array(values, dtype=object)}), np.array(labels)


def test_empty_bin_has_zero_woe():
    woe, _ = pipeline_woe.woe_and_iv([30, 0, 20], [5, 0, 10])
    assert abs(woe[1]) <= EXACT


def test_good_only_bin_has_a_finite_positive_reference_woe():
    woe, _ = pipeline_woe.woe_and_iv([40, 10], [0, 10])
    # N_g = 50, N_b = 10, bad rate 1/6, two bins.
    reference = math.log(((40 + 5 / 6) / (50 + 2 * (5 / 6))) / ((0 + 1 / 6) / (10 + 2 * (1 / 6))))
    assert np.isfinite(woe[0]) and woe[0] > 0
    assert abs(woe[0] - reference) <= EXACT


def test_bad_only_bin_has_a_finite_negative_reference_woe():
    woe, _ = pipeline_woe.woe_and_iv([10, 0], [10, 5])
    # N_g = 10, N_b = 15, bad rate 0.6, two bins.
    reference = math.log(((0 + 0.4) / (10 + 2 * 0.4)) / ((5 + 0.6) / (15 + 2 * 0.6)))
    assert np.isfinite(woe[1]) and woe[1] < 0
    assert abs(woe[1] - reference) <= EXACT


def test_very_small_bins_have_the_reference_woe_closer_to_zero_than_unsmoothed():
    woe, _ = pipeline_woe.woe_and_iv([1, 0, 2, 87], [0, 1, 1, 8])
    # N_g = 90, N_b = 10, bad rate 0.1, four bins.
    assert abs(woe[0] - math.log(((1 + 0.9) / (90 + 4 * 0.9)) / ((0 + 0.1) / (10 + 4 * 0.1)))) <= EXACT
    assert abs(woe[1] - math.log(((0 + 0.9) / (90 + 4 * 0.9)) / ((1 + 0.1) / (10 + 4 * 0.1)))) <= EXACT
    unsmoothed = math.log((2 / 90) / (1 / 10))
    assert abs(woe[2]) < abs(unsmoothed)


@pytest.mark.parametrize("rare_good", [30, 1])
def test_rare_bin_without_bad_rows_has_the_reference_woe(rare_good):
    rare = [("Cooks", rare_good, 0)] if rare_good < 20 else [("Cooks", 20, 0), ("Cleaners", rare_good - 20, 0)]
    frame, labels = _string_fold("OCCUPATION_TYPE", [("Laborers", 90, 30), ("Drivers", 60, 20), *rare])
    preprocessor = _preprocessor([], ["OCCUPATION_TYPE"]).fit(frame, labels)
    assert preprocessor.normaliser_.vocabularies_["OCCUPATION_TYPE"] == ["Drivers", "Laborers", RARE_TOKEN]
    row = _bin(preprocessor, "OCCUPATION_TYPE", category=RARE_TOKEN)
    assert (row["good_count"], row["bad_count"]) == (rare_good, 0)
    n_good, n_bad = 150 + rare_good, 50
    good_prior, bad_prior = n_good / (n_good + n_bad), n_bad / (n_good + n_bad)
    reference = math.log(
        ((rare_good + good_prior) / (n_good + 3 * good_prior)) / ((0 + bad_prior) / (n_bad + 3 * bad_prior))
    )
    assert np.isfinite(row["woe"]) and row["woe"] > 0
    assert abs(row["woe"] - reference) <= EXACT


def test_bin_at_the_population_rate_has_zero_woe():
    woe, _ = pipeline_woe.woe_and_iv([40, 30, 10], [10, 2, 8])
    assert abs(woe[0]) <= EXACT


def test_woe_sign_follows_the_bin_bad_rate():
    woe, _ = pipeline_woe.woe_and_iv([40, 30, 10], [10, 2, 8])
    assert woe[1] > 0
    assert woe[2] < 0


@pytest.mark.parametrize(
    "good, bad",
    [([40, 30, 10], [10, 2, 8]), ([30, 0, 20], [5, 0, 10]), ([1, 0, 2, 87], [0, 1, 1, 8])],
)
def test_smoothed_distributions_each_sum_to_one(good, bad):
    p_good, p_bad = pipeline_woe.smoothed_distributions(good, bad)
    assert abs(p_good.sum() - 1.0) <= EXACT
    assert abs(p_bad.sum() - 1.0) <= EXACT


def test_numeric_missing_value_maps_by_its_presence_in_fold_train():
    preprocessor, _, valid = _fitted(["AMT_CREDIT", "AMT_INCOME_TOTAL"], [])
    output = preprocessor.transform(valid)
    seen = valid["AMT_CREDIT"].isna().to_numpy()
    unseen = valid["AMT_INCOME_TOTAL"].isna().to_numpy()
    assert seen.any() and unseen.any()
    missing_bin = _bin(preprocessor, "AMT_CREDIT", bin_kind=pipeline_woe.MISSING)
    assert (output[seen, _column(preprocessor, "AMT_CREDIT")] == missing_bin["woe"]).all()
    assert (output[unseen, _column(preprocessor, "AMT_INCOME_TOTAL")] == 0.0).all()
    counts = preprocessor.count_unsupported(valid)
    assert counts[pipeline_woe.MISSING_WITHOUT_SUPPORT] == int(unseen.sum())


def test_string_missing_value_maps_by_its_presence_in_fold_train():
    preprocessor, _, valid = _fitted([], ["OCCUPATION_TYPE", "NAME_CONTRACT_TYPE"])
    output = preprocessor.transform(valid)
    seen = valid["OCCUPATION_TYPE"].isna().to_numpy()
    unseen = valid["NAME_CONTRACT_TYPE"].isna().to_numpy()
    missing_bin = _bin(preprocessor, "OCCUPATION_TYPE", category=MISSING_TOKEN)
    assert missing_bin["bin_kind"] == pipeline_woe.MISSING
    assert (output[seen, _column(preprocessor, "OCCUPATION_TYPE")] == missing_bin["woe"]).all()
    assert (output[unseen, _column(preprocessor, "NAME_CONTRACT_TYPE")] == 0.0).all()
    counts = preprocessor.count_unsupported(valid)
    assert counts[pipeline_woe.MISSING_WITHOUT_SUPPORT] == int(unseen.sum())


def test_category_never_seen_in_fold_train_has_zero_woe_and_is_counted():
    preprocessor, _, valid = _fitted([], ["OCCUPATION_TYPE"])
    output = preprocessor.transform(valid)
    unseen = (valid["OCCUPATION_TYPE"] == VALIDATION_ONLY).to_numpy()
    assert (output[unseen, 0] == 0.0).all()
    counts = preprocessor.count_unsupported(valid)
    assert counts[pipeline_woe.UNSEEN_CATEGORY] == int(unseen.sum())
    assert counts[pipeline_woe.MISSING_WITHOUT_SUPPORT] == 0


def _fitted_state(preprocessor):
    return (
        {name: entry["table"] for name, entry in preprocessor.bins_.items()},
        {name: discretizer.bin_edges_[0].tolist() for name, discretizer in preprocessor.discretizers_.items()},
        preprocessor.selection_,
        list(preprocessor.selected_),
    )


def test_changed_validation_rows_leave_the_mapping_and_the_selection_unchanged():
    train, valid = _fold_frames()
    changed = valid.copy()
    changed["AMT_INCOME_TOTAL"] = changed["AMT_INCOME_TOTAL"] * 3.0
    changed["OCCUPATION_TYPE"] = "Drivers"
    changed["TARGET"] = 1 - changed["TARGET"]
    states = []
    for validation in (valid, changed):
        rows = pd.concat([train, validation], ignore_index=True)
        fold_train = rows.iloc[:TRAIN_ROWS]
        preprocessor = _preprocessor(top_k=3).fit(fold_train, fold_train["TARGET"])
        state = _fitted_state(preprocessor)
        preprocessor.transform(rows.iloc[TRAIN_ROWS:])
        assert _fitted_state(preprocessor) == state
        states.append(state)
    assert states[0] == states[1]


@pytest.mark.parametrize("case", ["infinite", "text_dtype", "not_a_string", "reserved_token", "no_fold_train_value"])
def test_value_outside_every_rule_raises(case):
    train, valid = _fold_frames()
    train["AMT_ALL_MISSING"] = np.nan
    valid["AMT_ALL_MISSING"] = np.nan
    numeric = [*NUMERIC, "AMT_ALL_MISSING"]
    preprocessor = _preprocessor(numeric, STRING, [*ELIGIBLE, "AMT_ALL_MISSING"]).fit(train, train["TARGET"])
    if case == "infinite":
        valid.loc[0, "AMT_CREDIT"] = np.inf
    elif case == "text_dtype":
        valid["AMT_CREDIT"] = valid["AMT_CREDIT"].astype(str)
    elif case == "not_a_string":
        valid["OCCUPATION_TYPE"] = valid["OCCUPATION_TYPE"].astype(object)
        valid.loc[0, "OCCUPATION_TYPE"] = 7
    elif case == "reserved_token":
        valid.loc[0, "OCCUPATION_TYPE"] = UNKNOWN_TOKEN
    else:
        valid.loc[0, "AMT_ALL_MISSING"] = 1.0
    with pytest.raises(ValueError):
        preprocessor.transform(valid)


@pytest.mark.parametrize("label", [0, 1])
def test_fold_train_with_a_single_class_raises(label):
    train, _ = _fold_frames()
    with pytest.raises(pipeline_woe.DegenerateFoldError):
        _preprocessor().fit(train, np.full(TRAIN_ROWS, label))
    good, bad = ([5, 6], [0, 0]) if label == 0 else ([0, 0], [5, 6])
    with pytest.raises(pipeline_woe.DegenerateFoldError):
        pipeline_woe.woe_and_iv(good, bad)


def test_string_missing_bin_is_counted_once_with_the_reference_woe_and_iv():
    frame, labels = _string_fold(
        "NAME_TYPE_SUITE", [("Unaccompanied", 100, 20), ("Family", 60, 10), (None, 30, 15)]
    )
    preprocessor = _preprocessor([], ["NAME_TYPE_SUITE"], ["NAME_TYPE_SUITE"]).fit(frame, labels)
    vocabulary = preprocessor.normaliser_.vocabularies_["NAME_TYPE_SUITE"]
    table = preprocessor.bins_["NAME_TYPE_SUITE"]["table"]
    assert vocabulary == ["Family", "Unaccompanied", MISSING_TOKEN]
    assert len(table) == len(vocabulary)
    assert [row["bin_kind"] for row in table].count(pipeline_woe.MISSING) == 1
    woe, iv = _reference_woe([60, 100, 30], [10, 20, 15])
    for row, reference in zip(table, woe):
        assert abs(row["woe"] - reference) <= EXACT
    assert abs(preprocessor.selection_[0]["iv"] - iv) <= EXACT


def test_string_mapping_is_the_shared_normaliser_mapping():
    preprocessor, train, valid = _fitted()
    shared = common.CategoryNormaliser(columns=STRING).fit(common.replace_sentinel(train))
    assert preprocessor.normaliser_.vocabularies_ == shared.vocabularies_
    output = preprocessor.transform(valid)
    tokens = shared.transform(valid)
    for name in STRING:
        woe = {row["category"]: row["woe"] for row in preprocessor.bins_[name]["table"]}
        expected = [0.0 if token == UNKNOWN_TOKEN else woe[token] for token in tokens[name]]
        assert output[:, _column(preprocessor, name)].tolist() == expected


def _snapshot(X):
    values = X.to_numpy(dtype=object) if isinstance(X, pd.DataFrame) else np.asarray(X, dtype=object)
    return len(values), values.ravel().tolist()


def _install_spies(monkeypatch):
    records = {"binning": [], "normaliser": [], "mapping": []}
    for name, owner in (("binning", KBinsDiscretizer), ("normaliser", common.CategoryNormaliser)):
        method = owner.fit

        def wrapper(self, X, *args, _method=method, _record=records[name], **kwargs):
            _record.append(_snapshot(X))
            return _method(self, X, *args, **kwargs)

        monkeypatch.setattr(owner, "fit", wrapper)
    woe_and_iv = pipeline_woe.woe_and_iv

    def mapping(good, bad, *args, **kwargs):
        records["mapping"].append((int(np.sum(good)), int(np.sum(bad))))
        return woe_and_iv(good, bad, *args, **kwargs)

    monkeypatch.setattr(pipeline_woe, "woe_and_iv", mapping)
    return records


def test_binning_and_mapping_are_fitted_on_fold_train_rows_only(monkeypatch):
    train, valid = _fold_frames()
    records = _install_spies(monkeypatch)
    preprocessor = _preprocessor().fit(train, train["TARGET"])
    replaced = common.replace_sentinel(train)
    assert [rows for rows, _ in records["binning"]] == [int(replaced[name].notna().sum()) for name in NUMERIC]
    for _, values in records["binning"]:
        numbers = np.array(values, dtype=np.float64)
        assert not (numbers >= VALIDATION_FLOOR).any()
        assert not (numbers == SENTINEL).any()
    assert [rows for rows, _ in records["normaliser"]] == [TRAIN_ROWS]
    assert VALIDATION_ONLY not in records["normaliser"][0][1]
    n_bad = int(train["TARGET"].sum())
    assert records["mapping"] == [(TRAIN_ROWS - n_bad, n_bad)] * len(ELIGIBLE)
    counts = {name: len(entries) for name, entries in records.items()}
    preprocessor.transform(valid)
    preprocessor.count_unsupported(valid)
    preprocessor.transform(train)
    assert {name: len(entries) for name, entries in records.items()} == counts


def test_numeric_predictors_use_the_registered_quantile_binning():
    preprocessor, _, _ = _fitted(n_bins=5)
    default = KBinsDiscretizer().get_params()["quantile_method"]
    for discretizer in preprocessor.discretizers_.values():
        params = discretizer.get_params()
        assert (params["n_bins"], params["encode"], params["strategy"]) == (5, "ordinal", "quantile")
        assert params["subsample"] is None
        assert params["quantile_method"] == default


def test_repeated_quantile_edges_record_fewer_bins_than_requested():
    preprocessor, _, _ = _fitted(n_bins=10)
    by_name = {entry["source_predictor"]: entry for entry in preprocessor.selection_}
    assert by_name["AMT_INCOME_TOTAL"]["bins_actual"] == 10
    assert by_name["FLAG_PHONE"]["bins_actual"] < 10
    for name in NUMERIC:
        entry = by_name[name]
        assert entry["bins_requested"] == 10
        assert entry["bins_actual"] <= entry["bins_requested"]
        assert entry["bins_actual"] == int(preprocessor.discretizers_[name].n_bins_[0])


def test_bin_tables_reproduce_woe_and_iv_from_their_fold_train_counts():
    preprocessor, train, _ = _fitted()
    n_bad = int(train["TARGET"].sum())
    by_name = {entry["source_predictor"]: entry for entry in preprocessor.selection_}
    for name in ELIGIBLE:
        table = preprocessor.bins_[name]["table"]
        good = [row["good_count"] for row in table]
        bad = [row["bad_count"] for row in table]
        assert (sum(good), sum(bad)) == (TRAIN_ROWS - n_bad, n_bad)
        woe, iv = _reference_woe(good, bad)
        assert max(abs(row["woe"] - reference) for row, reference in zip(table, woe)) <= EXACT
        assert abs(by_name[name]["iv"] - iv) <= EXACT


def _signal_fold(order):
    rng = np.random.default_rng(42)
    signal = rng.normal(size=TRAIN_ROWS)
    labels = (rng.random(TRAIN_ROWS) < 1.0 / (1.0 + np.exp(-2.0 * signal))).astype(int)
    columns = {
        "AMT_STRONG": signal,
        "AMT_TWIN": signal.copy(),
        "AMT_WEAK": signal + rng.normal(scale=3.0, size=TRAIN_ROWS),
        "AMT_NOISE": rng.normal(size=TRAIN_ROWS),
    }
    return pd.DataFrame({name: columns[name] for name in order}), labels


def test_top_k_keeps_the_predictors_with_the_highest_information_values():
    order = ["AMT_NOISE", "AMT_WEAK", "AMT_STRONG", "AMT_TWIN"]
    frame, labels = _signal_fold(order)
    preprocessor = _preprocessor(order, [], order, top_k=2).fit(frame, labels)
    ranked = sorted(preprocessor.selection_, key=lambda entry: entry["iv_rank"])
    assert [entry["iv_rank"] for entry in ranked] == [1, 2, 3, 4]
    assert all(first["iv"] >= second["iv"] for first, second in zip(ranked, ranked[1:]))
    assert preprocessor.selected_ == ["AMT_STRONG", "AMT_TWIN"]
    assert sum(entry["selected"] for entry in preprocessor.selection_) == 2
    assert preprocessor.transform(frame).shape == (TRAIN_ROWS, 2)


@pytest.mark.parametrize("order", [["AMT_STRONG", "AMT_TWIN"], ["AMT_TWIN", "AMT_STRONG"]])
def test_equal_information_values_keep_the_configured_order(order):
    frame, labels = _signal_fold(order)
    preprocessor = _preprocessor(order, [], order, top_k=1).fit(frame, labels)
    first, second = preprocessor.selection_
    assert first["iv"] == second["iv"]
    assert (first["iv_rank"], second["iv_rank"]) == (1, 2)
    assert preprocessor.selected_ == [order[0]]


def test_top_k_all_keeps_every_predictor():
    preprocessor, _, _ = _fitted(top_k=pipeline_woe.ALL)
    assert preprocessor.selected_ == ELIGIBLE
    assert all(entry["selected"] for entry in preprocessor.selection_)


@pytest.mark.parametrize("top_k", [0, True, "some", 2.5])
def test_top_k_outside_its_values_raises(top_k):
    train, _ = _fold_frames()
    with pytest.raises(ValueError):
        _preprocessor(top_k=top_k).fit(train, train["TARGET"])


def test_output_is_dense_float_with_one_woe_column_per_selected_predictor():
    preprocessor, _, valid = _fitted(top_k=4)
    output = preprocessor.transform(valid)
    assert isinstance(output, np.ndarray) and output.dtype == np.float64
    assert output.shape == (VALID_ROWS, 4)
    assert list(preprocessor.get_feature_names_out()) == [f"woe__{name}" for name in preprocessor.selected_]
    assert [entry["source_predictor"] for entry in preprocessor.schema_] == preprocessor.selected_
    assert {entry["kind"] for entry in preprocessor.schema_} == {"woe"}


def test_sentinel_rows_fill_the_missing_bin_and_add_no_column():
    preprocessor, train, valid = _fitted(["DAYS_EMPLOYED"], [])
    missing_bin = _bin(preprocessor, "DAYS_EMPLOYED", bin_kind=pipeline_woe.MISSING)
    sentinel_rows = int((train["DAYS_EMPLOYED"] == SENTINEL).sum())
    assert missing_bin["good_count"] + missing_bin["bad_count"] == sentinel_rows
    assert list(preprocessor.get_feature_names_out()) == ["woe__DAYS_EMPLOYED"]
    output = preprocessor.transform(valid)
    assert (output[(valid["DAYS_EMPLOYED"] == SENTINEL).to_numpy(), 0] == missing_bin["woe"]).all()


def test_update_day_predictor_is_binned_without_a_clip():
    train, _ = _fold_frames()
    train.loc[0, "BUR_DAYS_CREDIT_UPDATE_MAX"] = -50000.0
    preprocessor = _preprocessor(["BUR_DAYS_CREDIT_UPDATE_MAX"], []).fit(train, train["TARGET"])
    edges = preprocessor.discretizers_["BUR_DAYS_CREDIT_UPDATE_MAX"].bin_edges_[0]
    assert edges[0] == train["BUR_DAYS_CREDIT_UPDATE_MAX"].min()
    assert edges[-1] == train["BUR_DAYS_CREDIT_UPDATE_MAX"].max()


@pytest.mark.parametrize("column", ["SK_ID_CURR", "TARGET", "CODE_GENDER"])
def test_preprocessor_refuses_key_label_or_gender_as_a_predictor(column):
    train, _ = _fold_frames()
    with pytest.raises(common.ColumnGuardError):
        _preprocessor(NUMERIC, [*STRING, column], [*ELIGIBLE, column]).fit(train, train["TARGET"])
