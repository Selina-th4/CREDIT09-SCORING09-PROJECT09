"""Synthetic tests of the one-hot preprocessing and of what the estimators receive from it."""

import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd
import pytest
from scipy import sparse
from sklearn.ensemble import RandomForestClassifier
from sklearn.impute import MissingIndicator, SimpleImputer
from sklearn.linear_model import LogisticRegression
from sklearn.preprocessing import OneHotEncoder, StandardScaler

# Import src from the tree that holds this file, ahead of anything else on sys.path.
TREE_ROOT = Path(__file__).resolve().parents[1]
if sys.path[:1] != [str(TREE_ROOT)]:
    sys.path.insert(0, str(TREE_ROOT))

from src.models import pipeline_common as common  # noqa: E402
from src.models import pipeline_onehot  # noqa: E402
from src.models.pipeline_common import MISSING_TOKEN, RARE_TOKEN, UNKNOWN_TOKEN  # noqa: E402
from src.models.pipeline_onehot import OneHotPreprocessor  # noqa: E402

NUMERIC = [
    "AMT_INCOME_TOTAL",
    "AMT_CREDIT",
    "FLAG_PHONE",
    "DAYS_EMPLOYED",
    "BUR_DAYS_CREDIT_UPDATE_MAX",
    "BUR_DAYS_CREDIT_UPDATE_MEAN",
    "BUR_DAYS_CREDIT_UPDATE_MIN",
]
STRING = ["NAME_CONTRACT_TYPE", "OCCUPATION_TYPE"]
ELIGIBLE = NUMERIC + STRING
BRANCHES = ["linear", "tree"]
TRAIN_ROWS = 300
VALID_ROWS = 120
# Every continuous validation value lies at or above this floor; no fold-train value does.
VALIDATION_FLOOR = 1.0e6
VALIDATION_ONLY = "ONLY_IN_VALIDATION"
SENTINEL = float(common.SENTINEL_VALUE)
VOCABULARY = ["Cash loans", "Revolving loans", MISSING_TOKEN, RARE_TOKEN]
NEUTRAL_TOLERANCE = 1e-9
INTERCEPT_TOLERANCE = 1e-3


def _categories(rng, counts):
    return rng.permutation(np.array([value for value, count in counts for _ in range(count)], dtype=object))


def _fold_frames():
    """Return fold-train and validation frames; the validation rows carry values no fold-train row has."""
    rng = np.random.default_rng(42)
    train = pd.DataFrame(
        {
            "SK_ID_CURR": np.arange(TRAIN_ROWS),
            "AMT_INCOME_TOTAL": rng.normal(100.0, 20.0, TRAIN_ROWS),
            "AMT_CREDIT": rng.normal(500.0, 50.0, TRAIN_ROWS),
            "FLAG_PHONE": (rng.random(TRAIN_ROWS) < 0.3).astype(np.float64),
            "DAYS_EMPLOYED": -rng.integers(1, 5000, TRAIN_ROWS).astype(np.float64),
            "BUR_DAYS_CREDIT_UPDATE_MAX": -rng.integers(0, 3000, TRAIN_ROWS).astype(np.float64),
            "BUR_DAYS_CREDIT_UPDATE_MEAN": -rng.uniform(0.0, 3000.0, TRAIN_ROWS),
            "BUR_DAYS_CREDIT_UPDATE_MIN": -rng.integers(0, 3000, TRAIN_ROWS).astype(np.float64),
            "NAME_CONTRACT_TYPE": _categories(rng, [("Cash loans", 200), ("Revolving loans", 100)]),
            "OCCUPATION_TYPE": _categories(rng, [("Laborers", 150), ("Drivers", 100), ("Cooks", 30), (None, 20)]),
            "CODE_GENDER": _categories(rng, [("F", 150), ("M", 150)]),
        }
    )
    train.loc[::7, "AMT_CREDIT"] = np.nan
    train.loc[::5, "DAYS_EMPLOYED"] = SENTINEL
    train.loc[::9, "BUR_DAYS_CREDIT_UPDATE_MEAN"] = np.nan
    train["TARGET"] = (train["AMT_INCOME_TOTAL"] > 100.0).astype(int)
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
    valid["TARGET"] = (rng.random(VALID_ROWS) < 0.5).astype(int)
    return train, valid


def _preprocessor(branch, numeric=NUMERIC, string=STRING, eligible=ELIGIBLE):
    return OneHotPreprocessor(
        numeric_predictors=list(numeric),
        string_predictors=list(string),
        eligible_predictors=list(eligible),
        branch=branch,
    )


def _position(preprocessor, source, kind, category=None):
    matches = [
        index
        for index, entry in enumerate(preprocessor.schema_)
        if entry["source_predictor"] == source and entry["kind"] == kind and entry["category"] == category
    ]
    assert len(matches) == 1, (source, kind, category)
    return matches[0]


def _columns_of(preprocessor, source):
    return [index for index, entry in enumerate(preprocessor.schema_) if entry["source_predictor"] == source]


def test_encoder_gives_each_real_category_a_column_and_unknown_all_zeros():
    encoder = pipeline_onehot.build_category_encoder(VOCABULARY).fit(pd.DataFrame({"NAME_CONTRACT_TYPE": VOCABULARY}))
    output = encoder.transform(pd.DataFrame({"NAME_CONTRACT_TYPE": [*VOCABULARY, UNKNOWN_TOKEN]}))
    assert isinstance(output, np.ndarray)
    assert output.dtype == np.float64
    np.testing.assert_array_equal(output[:-1], np.eye(len(VOCABULARY)))
    np.testing.assert_array_equal(output[-1], np.zeros(len(VOCABULARY)))


def test_encoder_raises_on_a_value_outside_its_vocabulary():
    encoder = pipeline_onehot.build_category_encoder(VOCABULARY).fit(pd.DataFrame({"NAME_CONTRACT_TYPE": VOCABULARY}))
    with pytest.raises(ValueError):
        encoder.transform(pd.DataFrame({"NAME_CONTRACT_TYPE": ["Consumer loans"]}))


def test_encoder_drop_covers_one_column_and_a_misaligned_input_raises():
    encoder = pipeline_onehot.build_category_encoder(VOCABULARY)
    assert encoder.drop == [UNKNOWN_TOKEN]
    with pytest.raises(ValueError):
        encoder.fit(pd.DataFrame({"NAME_CONTRACT_TYPE": VOCABULARY, "OCCUPATION_TYPE": VOCABULARY}))
    train, _ = _fold_frames()
    preprocessor = _preprocessor("tree").fit(train)
    encoders = [
        (fitted, columns)
        for _, fitted, columns in preprocessor.column_transformer_.transformers_
        if isinstance(fitted, OneHotEncoder)
    ]
    assert len(encoders) == len(STRING)
    for fitted, columns in encoders:
        assert len(fitted.drop) == len(columns) == 1


@pytest.mark.parametrize("branch", BRANCHES)
def test_output_is_dense_float_with_a_recorded_schema(branch):
    train, valid = _fold_frames()
    preprocessor = _preprocessor(branch).fit(train)
    for frame in (train, valid):
        output = preprocessor.transform(frame)
        assert isinstance(output, np.ndarray)
        assert not sparse.issparse(output)
        assert output.dtype == np.float64
        assert output.shape == (len(frame), len(preprocessor.schema_))
    names = list(preprocessor.get_feature_names_out())
    assert names == [entry["transformed_column"] for entry in preprocessor.schema_]
    assert {entry["kind"] for entry in preprocessor.schema_} <= {"numeric", "missing_indicator", "one_hot"}
    assert {entry["source_predictor"] for entry in preprocessor.schema_} <= set(ELIGIBLE)


@pytest.mark.parametrize("branch", BRANCHES)
def test_key_label_and_gender_columns_never_reach_the_output(branch):
    train, valid = _fold_frames()
    preprocessor = _preprocessor(branch).fit(train)
    assert {entry["source_predictor"] for entry in preprocessor.schema_}.isdisjoint(common.EXCLUDED_COLUMNS)
    for name in preprocessor.get_feature_names_out():
        assert not any(excluded in name for excluded in common.EXCLUDED_COLUMNS)
    assert preprocessor.transform(valid).shape[1] == len(preprocessor.schema_)


@pytest.mark.parametrize("column", ["SK_ID_CURR", "TARGET", "CODE_GENDER"])
def test_preprocessor_refuses_key_label_or_gender_as_a_predictor(column):
    train, _ = _fold_frames()
    with pytest.raises(common.ColumnGuardError):
        _preprocessor("tree", numeric=NUMERIC + [column], eligible=ELIGIBLE + [column]).fit(train)


def test_preprocessor_refuses_an_ineligible_predictor():
    train, _ = _fold_frames()
    with pytest.raises(common.ColumnGuardError):
        _preprocessor("linear", eligible=[name for name in ELIGIBLE if name != "AMT_CREDIT"]).fit(train)


def test_unknown_branch_raises():
    train, _ = _fold_frames()
    with pytest.raises(ValueError):
        _preprocessor("woe").fit(train)


@pytest.mark.parametrize("branch", BRANCHES)
def test_categorical_missing_rare_and_unseen_rows_encode_as_specified(branch):
    train, valid = _fold_frames()
    preprocessor = _preprocessor(branch).fit(train)
    assert preprocessor.normaliser_.vocabularies_["OCCUPATION_TYPE"] == ["Drivers", "Laborers", MISSING_TOKEN, RARE_TOKEN]
    assert preprocessor.normaliser_.vocabularies_["NAME_CONTRACT_TYPE"] == ["Cash loans", "Revolving loans"]
    output = preprocessor.transform(valid)
    occupation = valid["OCCUPATION_TYPE"]
    occupation_columns = _columns_of(preprocessor, "OCCUPATION_TYPE")
    missing = occupation.isna().to_numpy()
    assert (output[missing, _position(preprocessor, "OCCUPATION_TYPE", "one_hot", MISSING_TOKEN)] == 1.0).all()
    cooks = (occupation == "Cooks").to_numpy()
    assert (output[cooks, _position(preprocessor, "OCCUPATION_TYPE", "one_hot", RARE_TOKEN)] == 1.0).all()
    np.testing.assert_array_equal(output[np.ix_(missing | cooks, occupation_columns)].sum(axis=1), 1.0)
    unseen = (occupation == VALIDATION_ONLY).to_numpy()
    assert (output[np.ix_(unseen, occupation_columns)] == 0.0).all()
    contract_missing = valid["NAME_CONTRACT_TYPE"].isna().to_numpy()
    assert (output[np.ix_(contract_missing, _columns_of(preprocessor, "NAME_CONTRACT_TYPE"))] == 0.0).all()


@pytest.mark.parametrize("branch", BRANCHES)
def test_reserved_token_raises_in_fold_train_and_outside_it(branch):
    train, valid = _fold_frames()
    tainted = train.copy()
    tainted.loc[0, "OCCUPATION_TYPE"] = RARE_TOKEN
    with pytest.raises(common.ReservedTokenError):
        _preprocessor(branch).fit(tainted)
    preprocessor = _preprocessor(branch).fit(train)
    tainted = valid.copy()
    tainted.loc[0, "NAME_CONTRACT_TYPE"] = UNKNOWN_TOKEN
    with pytest.raises(common.ReservedTokenError):
        preprocessor.transform(tainted)


@pytest.mark.parametrize("branch", BRANCHES)
def test_infinite_numeric_value_raises_in_fold_train_and_outside_it(branch):
    train, valid = _fold_frames()
    tainted = train.copy()
    tainted.loc[0, "AMT_CREDIT"] = np.inf
    with pytest.raises(ValueError):
        _preprocessor(branch).fit(tainted)
    preprocessor = _preprocessor(branch).fit(train)
    tainted = valid.copy()
    tainted.loc[0, "AMT_INCOME_TOTAL"] = -np.inf
    with pytest.raises(ValueError):
        preprocessor.transform(tainted)


def test_linear_branch_imputes_fold_train_medians_and_flags_missing_values():
    train = pd.DataFrame(
        {
            "AMT_SEEN": [1.0, np.nan, 3.0, 5.0, 7.0, np.nan],
            "AMT_UNSEEN": [2.0, 4.0, 6.0, 8.0, 10.0, 12.0],
            "AMT_EMPTY": [np.nan] * 6,
        }
    )
    valid = pd.DataFrame({"AMT_SEEN": [np.nan, 7.0], "AMT_UNSEEN": [np.nan, 5.0], "AMT_EMPTY": [np.nan, 9.0]})
    columns = list(train.columns)
    preprocessor = _preprocessor("linear", numeric=columns, string=[], eligible=columns).fit(train)
    indicators = [entry["source_predictor"] for entry in preprocessor.schema_ if entry["kind"] == "missing_indicator"]
    assert indicators == ["AMT_SEEN", "AMT_EMPTY"]
    output = preprocessor.transform(valid)
    for column in ("AMT_SEEN", "AMT_UNSEEN"):
        values = train[column].to_numpy()
        median = np.nanmedian(values)
        imputed = np.where(np.isnan(values), median, values)
        expected = (np.where(valid[column].isna(), median, valid[column]) - imputed.mean()) / imputed.std()
        np.testing.assert_allclose(output[:, _position(preprocessor, column, "numeric")], expected, rtol=0, atol=1e-12)
    np.testing.assert_array_equal(output[:, _position(preprocessor, "AMT_EMPTY", "numeric")], [0.0, 9.0])
    np.testing.assert_array_equal(output[:, _position(preprocessor, "AMT_SEEN", "missing_indicator")], [1.0, 0.0])
    np.testing.assert_array_equal(output[:, _position(preprocessor, "AMT_EMPTY", "missing_indicator")], [1.0, 0.0])
    train_output = preprocessor.transform(train)
    np.testing.assert_array_equal(train_output[:, _position(preprocessor, "AMT_EMPTY", "numeric")], np.zeros(6))
    np.testing.assert_array_equal(train_output[:, _position(preprocessor, "AMT_EMPTY", "missing_indicator")], np.ones(6))


def test_linear_branch_scales_continuous_predictors_only():
    train = pd.DataFrame(
        {
            "AMT_CREDIT": [10.0, 20.0, 30.0, 40.0, 50.0, 60.0],
            "FLAG_PHONE": [0.0, 1.0, 1.0, 0.0, 1.0, 0.0],
            "FLAG_ONE": [1.0] * 6,
        }
    )
    columns = list(train.columns)
    preprocessor = _preprocessor("linear", numeric=columns, string=[], eligible=columns).fit(train)
    assert preprocessor.numeric_kinds_ == {
        "AMT_CREDIT": common.CONTINUOUS,
        "FLAG_PHONE": common.BINARY,
        "FLAG_ONE": common.ALL_ONE,
    }
    output = preprocessor.transform(train)
    credit = output[:, _position(preprocessor, "AMT_CREDIT", "numeric")]
    assert credit.mean() == pytest.approx(0.0, abs=1e-12)
    assert credit.std() == pytest.approx(1.0, abs=1e-12)
    np.testing.assert_array_equal(output[:, _position(preprocessor, "FLAG_PHONE", "numeric")], train["FLAG_PHONE"])
    np.testing.assert_array_equal(output[:, _position(preprocessor, "FLAG_ONE", "numeric")], np.ones(6))


def test_binary_classification_is_decided_per_fold_from_fold_train_only():
    columns = ["CNT_FLAG", "AMT_CREDIT"]
    first = _preprocessor("linear", numeric=columns, string=[], eligible=columns).fit(
        pd.DataFrame({"CNT_FLAG": [0.0, 1.0, 1.0, 0.0], "AMT_CREDIT": [1.0, 2.0, 3.0, 4.0]})
    )
    second = _preprocessor("linear", numeric=columns, string=[], eligible=columns).fit(
        pd.DataFrame({"CNT_FLAG": [0.0, 1.0, 2.0, 0.0], "AMT_CREDIT": [1.0, 2.0, 3.0, 4.0]})
    )
    assert first.numeric_kinds_["CNT_FLAG"] == common.BINARY
    assert second.numeric_kinds_["CNT_FLAG"] == common.CONTINUOUS
    output = first.transform(pd.DataFrame({"CNT_FLAG": [2.0, 1.0], "AMT_CREDIT": [2.5, 2.5]}))
    np.testing.assert_array_equal(output[:, _position(first, "CNT_FLAG", "numeric")], [2.0, 1.0])
    assert first.numeric_kinds_["CNT_FLAG"] == common.BINARY


def test_linear_branch_flags_the_sentinel_through_the_missing_indicator_only():
    train = pd.DataFrame({"DAYS_EMPLOYED": [-100.0, SENTINEL, -300.0, -500.0, SENTINEL, -700.0]})
    columns = ["DAYS_EMPLOYED"]
    preprocessor = _preprocessor("linear", numeric=columns, string=[], eligible=columns).fit(train)
    assert [entry["kind"] for entry in preprocessor.schema_] == ["numeric", "missing_indicator"]
    assert not any(common.SENTINEL_INDICATOR in name for name in preprocessor.get_feature_names_out())
    median = np.median([-100.0, -300.0, -500.0, -700.0])
    imputed = np.array([-100.0, median, -300.0, -500.0, median, -700.0])
    output = preprocessor.transform(pd.DataFrame({"DAYS_EMPLOYED": [SENTINEL, -200.0]}))
    expected = (np.array([median, -200.0]) - imputed.mean()) / imputed.std()
    np.testing.assert_allclose(output[:, 0], expected, rtol=0, atol=1e-12)
    np.testing.assert_array_equal(output[:, 1], [1.0, 0.0])


def test_tree_branch_adds_the_sentinel_indicator_and_keeps_missing_values():
    train = pd.DataFrame({"DAYS_EMPLOYED": [-100.0, SENTINEL, np.nan, -500.0]})
    columns = ["DAYS_EMPLOYED"]
    preprocessor = _preprocessor("tree", numeric=columns, string=[], eligible=columns).fit(train)
    indicator = preprocessor.schema_[1]
    assert indicator["source_predictor"] == "DAYS_EMPLOYED"
    assert indicator["kind"] == "missing_indicator"
    assert indicator["transformed_column"].endswith(common.SENTINEL_INDICATOR)
    np.testing.assert_array_equal(
        preprocessor.transform(train), [[-100.0, 0.0], [np.nan, 1.0], [np.nan, 0.0], [-500.0, 0.0]]
    )
    np.testing.assert_array_equal(
        preprocessor.transform(pd.DataFrame({"DAYS_EMPLOYED": [SENTINEL, -200.0, np.nan]})),
        [[np.nan, 1.0], [-200.0, 0.0], [np.nan, 0.0]],
    )


def test_update_predictors_are_clipped_for_logistic_regression_only():
    train = pd.DataFrame({"BUR_DAYS_CREDIT_UPDATE_MAX": -np.arange(100.0), "BUR_DAYS_CREDIT_UPDATE_MIN": np.nan})
    valid = pd.DataFrame(
        {"BUR_DAYS_CREDIT_UPDATE_MAX": [-5000.0, 10.0, np.nan], "BUR_DAYS_CREDIT_UPDATE_MIN": [-5000.0, 10.0, np.nan]}
    )
    columns = list(train.columns)
    linear = _preprocessor("linear", numeric=columns, string=[], eligible=columns).fit(train)
    low, high = linear.clipper_.bounds_["BUR_DAYS_CREDIT_UPDATE_MAX"]
    assert low == pytest.approx(-98.01, abs=1e-9)
    assert high == pytest.approx(-0.99, abs=1e-9)
    assert "BUR_DAYS_CREDIT_UPDATE_MIN" not in linear.clipper_.bounds_
    assert linear.numeric_kinds_["BUR_DAYS_CREDIT_UPDATE_MIN"] == common.ALL_MISSING
    clipped = np.clip(-np.arange(100.0), low, high)
    expected = (np.array([low, high, np.median(clipped)]) - clipped.mean()) / clipped.std()
    output = linear.transform(valid)
    np.testing.assert_allclose(
        output[:, _position(linear, "BUR_DAYS_CREDIT_UPDATE_MAX", "numeric")], expected, rtol=0, atol=1e-9
    )
    np.testing.assert_array_equal(
        output[:, _position(linear, "BUR_DAYS_CREDIT_UPDATE_MIN", "numeric")], [-5000.0, 10.0, 0.0]
    )
    tree = _preprocessor("tree", numeric=columns, string=[], eligible=columns).fit(train)
    np.testing.assert_array_equal(tree.transform(valid), valid.to_numpy())


SPIED = {
    "normaliser": (common.CategoryNormaliser, ("fit",)),
    "clip": (common.QuantileClipper, ("fit",)),
    "encoder": (OneHotEncoder, ("fit", "fit_transform")),
    "imputer": (SimpleImputer, ("fit", "fit_transform")),
    "indicator": (MissingIndicator, ("fit", "fit_transform")),
    "scaler": (StandardScaler, ("fit", "fit_transform")),
}


def _snapshot(X):
    values = X.to_numpy(dtype=object) if isinstance(X, pd.DataFrame) else np.asarray(X, dtype=object)
    return len(values), values.ravel().tolist()


def _recording(method, record):
    def wrapper(self, X, *args, **kwargs):
        record.append(_snapshot(X))
        return method(self, X, *args, **kwargs)

    return wrapper


def _install_spies(monkeypatch):
    records = {name: [] for name in [*SPIED, "classification"]}
    for name, (owner, methods) in SPIED.items():
        for method in methods:
            monkeypatch.setattr(owner, method, _recording(getattr(owner, method), records[name]))
    classify = common.classify_numeric_predictors

    def classification(frame, columns):
        records["classification"].append(_snapshot(frame.loc[:, list(columns)]))
        return classify(frame, columns)

    monkeypatch.setattr(common, "classify_numeric_predictors", classification)
    return records


def _assert_fold_train_rows_only(records, fitted, not_fitted):
    for name in fitted:
        assert records[name], f"{name} was never fitted"
        for rows, values in records[name]:
            assert rows == TRAIN_ROWS, name
            assert VALIDATION_ONLY not in {value for value in values if isinstance(value, str)}, name
            numbers = np.array(
                [float(value) for value in values if not isinstance(value, str) and not pd.isna(value)],
                dtype=np.float64,
            )
            assert not (numbers >= VALIDATION_FLOOR).any(), name
            assert not (numbers == SENTINEL).any(), name
    for name in not_fitted:
        assert not records[name], f"{name} was fitted"


def _record_counts(records):
    return {name: len(entries) for name, entries in records.items()}


def test_linear_branch_fits_every_step_on_fold_train_rows_only(monkeypatch):
    train, valid = _fold_frames()
    records = _install_spies(monkeypatch)
    preprocessor = _preprocessor("linear").fit(train)
    _assert_fold_train_rows_only(
        records, ["normaliser", "clip", "classification", "encoder", "imputer", "indicator", "scaler"], []
    )
    counts = _record_counts(records)
    preprocessor.transform(valid)
    preprocessor.transform(train)
    assert _record_counts(records) == counts


def test_tree_branch_fits_only_the_normaliser_and_encoders_on_fold_train_rows(monkeypatch):
    train, valid = _fold_frames()
    records = _install_spies(monkeypatch)
    preprocessor = _preprocessor("tree").fit(train)
    _assert_fold_train_rows_only(
        records, ["normaliser", "encoder"], ["clip", "classification", "imputer", "indicator", "scaler"]
    )
    counts = _record_counts(records)
    preprocessor.transform(valid)
    assert _record_counts(records) == counts


def _tree_matrix():
    train, _ = _fold_frames()
    return _preprocessor("tree").fit(train).transform(train), train["TARGET"].to_numpy()


def test_random_forest_accepts_missing_values_in_the_dense_output():
    train, valid = _fold_frames()
    preprocessor = _preprocessor("tree").fit(train)
    matrix = preprocessor.transform(train)
    assert np.isnan(matrix).any()
    forest = RandomForestClassifier(n_estimators=5, random_state=42, n_jobs=1).fit(matrix, train["TARGET"])
    validation = preprocessor.transform(valid)
    assert np.isnan(validation).any()
    assert np.isfinite(forest.predict_proba(validation)).all()


def test_dense_guard_refuses_a_sparse_matrix_with_missing_values():
    with pytest.raises(TypeError):
        pipeline_onehot.require_dense(sparse.csr_matrix(np.array([[np.nan, 1.0], [0.0, 2.0]])))
    dense = np.array([[np.nan, 1.0]])
    assert pipeline_onehot.require_dense(dense) is dense


def _xgboost_trees(model):
    model_json = json.loads(bytes(model.get_booster().save_raw(raw_format="json")))
    return model_json["learner"]["gradient_booster"]["model"]["trees"]


def _assert_xgboost_numeric_splits_only(model):
    trees = _xgboost_trees(model)
    assert any(child != -1 for tree in trees for child in tree["left_children"])
    assert {kind for tree in trees for kind in tree["split_type"]} == {0}
    assert all(not tree["categories"] for tree in trees)


def test_xgboost_receives_no_categorical_feature():
    from xgboost import XGBClassifier

    settings = {
        "n_estimators": 5,
        "max_depth": 2,
        "tree_method": "hist",
        "enable_categorical": False,
        "missing": np.nan,
        "random_state": 42,
        "n_jobs": 1,
    }
    matrix, target = _tree_matrix()
    _assert_xgboost_numeric_splits_only(XGBClassifier(**settings).fit(matrix, target, verbose=False))
    frame = pd.DataFrame({"NAME_CONTRACT_TYPE": pd.Categorical(["Cash loans", "Revolving loans"] * 20)})
    labels = np.array([0, 1] * 20)
    try:
        refit = XGBClassifier(**settings).fit(frame, labels, verbose=False)
    except ValueError:
        # The library refuses a categorical dtype while enable_categorical is False.
        refit = None
    if refit is not None:
        _assert_xgboost_numeric_splits_only(refit)


def _lightgbm_decision_types(node):
    if "split_index" not in node:
        return []
    return [
        node["decision_type"],
        *_lightgbm_decision_types(node["left_child"]),
        *_lightgbm_decision_types(node["right_child"]),
    ]


def _assert_lightgbm_numeric_splits_only(model):
    trees = model.booster_.dump_model()["tree_info"]
    kinds = [kind for tree in trees for kind in _lightgbm_decision_types(tree["tree_structure"])]
    assert kinds
    assert set(kinds) == {"<="}
    assert all(tree["num_cat"] == 0 for tree in trees)


def test_lightgbm_receives_no_categorical_feature():
    from lightgbm import LGBMClassifier

    settings = {
        "n_estimators": 5,
        "num_leaves": 4,
        "min_child_samples": 5,
        "subsample_freq": 1,
        "deterministic": True,
        "force_col_wise": True,
        "random_state": 42,
        "n_jobs": 1,
        "verbosity": -1,
    }
    matrix, target = _tree_matrix()
    _assert_lightgbm_numeric_splits_only(LGBMClassifier(**settings).fit(matrix, target, categorical_feature=[]))
    frame = pd.DataFrame({"NAME_CONTRACT_TYPE": pd.Categorical(["Cash loans", "Revolving loans"] * 20)})
    labels = np.array([0, 1] * 20)
    _assert_lightgbm_numeric_splits_only(LGBMClassifier(**settings).fit(frame, labels, categorical_feature=[]))


CASE_PREDICTORS = ["AMT_FIRST", "AMT_SECOND", "FLAG_ALL_ZERO", "FLAG_ALL_ONE", "AMT_ALL_MISSING"]


def _case_frames():
    rng = np.random.default_rng(42)

    def block(rows):
        return pd.DataFrame(
            {
                "AMT_FIRST": rng.normal(size=rows),
                "AMT_SECOND": rng.normal(size=rows),
                "FLAG_ALL_ZERO": 0.0,
                "FLAG_ALL_ONE": 1.0,
                "AMT_ALL_MISSING": np.nan,
            }
        )

    train = block(400)
    logits = -1.0 + 1.2 * train["AMT_FIRST"].to_numpy() - 0.8 * train["AMT_SECOND"].to_numpy()
    target = (rng.random(400) < 1.0 / (1.0 + np.exp(-logits))).astype(int)
    return train, target, block(60)


def _registered_logistic(**overrides):
    settings = {
        "l1_ratio": 0.0,
        "solver": "lbfgs",
        "max_iter": 2000,
        "tol": 1e-4,
        "fit_intercept": True,
        "class_weight": None,
    }
    settings.update(overrides)
    return LogisticRegression(**settings)


def _fitted_case_model():
    train, target, valid = _case_frames()
    preprocessor = _preprocessor("linear", numeric=CASE_PREDICTORS, string=[], eligible=CASE_PREDICTORS).fit(train)
    model = _registered_logistic().fit(preprocessor.transform(train), target)
    return preprocessor, model, train, valid


def _largest_decision_change(preprocessor, model, valid, changed):
    before = model.decision_function(preprocessor.transform(valid))
    after = model.decision_function(preprocessor.transform(changed))
    return np.max(np.abs(after - before))


def test_predictor_all_zero_in_fold_train_is_neutral_at_prediction():
    preprocessor, model, train, valid = _fitted_case_model()
    assert preprocessor.numeric_kinds_["FLAG_ALL_ZERO"] == common.ALL_ZERO
    column = _position(preprocessor, "FLAG_ALL_ZERO", "numeric")
    np.testing.assert_array_equal(preprocessor.transform(train)[:, column], np.zeros(len(train)))
    changed = valid.assign(FLAG_ALL_ZERO=1.0)
    assert _largest_decision_change(preprocessor, model, valid, changed) <= NEUTRAL_TOLERANCE


def test_predictor_all_one_in_fold_train_is_neutral_at_prediction():
    preprocessor, model, train, valid = _fitted_case_model()
    assert preprocessor.numeric_kinds_["FLAG_ALL_ONE"] == common.ALL_ONE
    column = _position(preprocessor, "FLAG_ALL_ONE", "numeric")
    np.testing.assert_array_equal(preprocessor.transform(train)[:, column], np.ones(len(train)))
    changed = valid.assign(FLAG_ALL_ONE=0.0)
    assert _largest_decision_change(preprocessor, model, valid, changed) <= NEUTRAL_TOLERANCE


def test_predictor_missing_in_fold_train_is_neutral_at_prediction():
    preprocessor, model, train, valid = _fitted_case_model()
    assert preprocessor.numeric_kinds_["AMT_ALL_MISSING"] == common.ALL_MISSING
    value = _position(preprocessor, "AMT_ALL_MISSING", "numeric")
    indicator = _position(preprocessor, "AMT_ALL_MISSING", "missing_indicator")
    for frame in (train, valid):
        output = preprocessor.transform(frame)
        np.testing.assert_array_equal(output[:, value], np.zeros(len(frame)))
        np.testing.assert_array_equal(output[:, indicator], np.ones(len(frame)))
    changed = valid.assign(AMT_ALL_MISSING=1.0)
    assert _largest_decision_change(preprocessor, model, valid, changed) <= NEUTRAL_TOLERANCE


def _solver_bound(model, rows):
    # With an unpenalised intercept, the solver's gradient stop bounds the coefficient of a column
    # constant at 1 on the fitted rows by twice the tolerance times C times the number of those rows.
    return 2.0 * model.tol * model.C * rows


def test_predictor_all_one_in_fold_train_stays_within_the_solver_bound():
    preprocessor, model, train, valid = _fitted_case_model()
    changed = valid.assign(FLAG_ALL_ONE=0.0)
    assert _largest_decision_change(preprocessor, model, valid, changed) <= _solver_bound(model, len(train))


def test_predictor_missing_in_fold_train_stays_within_the_solver_bound():
    preprocessor, model, train, valid = _fitted_case_model()
    changed = valid.assign(AMT_ALL_MISSING=1.0)
    assert _largest_decision_change(preprocessor, model, valid, changed) <= _solver_bound(model, len(train))


def test_logistic_solver_leaves_the_intercept_unpenalised():
    train, target, _ = _case_frames()
    preprocessor = _preprocessor("linear", numeric=CASE_PREDICTORS, string=[], eligible=CASE_PREDICTORS).fit(train)
    matrix = preprocessor.transform(train)
    model = _registered_logistic(C=0.1).fit(matrix, target)
    assert abs(model.predict_proba(matrix)[:, 1].mean() - target.mean()) <= INTERCEPT_TOLERANCE
