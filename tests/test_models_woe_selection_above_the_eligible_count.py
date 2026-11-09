"""The selection of WOE predictors when K lies at, below or above the eligible count of the configuration."""

import numpy as np
import pandas as pd
import pytest

from src.models import artifacts
from src.models.pipeline_woe import ALL, WoePreprocessor

NUMERIC = ["num_a", "num_b", "num_c"]
STRING = ["str_a"]
CONFIGURED = [*NUMERIC, *STRING]
ROWS = 300


def _rows():
    generator = np.random.default_rng(7)
    columns = {name: generator.normal(size=ROWS) for name in NUMERIC}
    columns["str_a"] = ["x" if index % 2 else "y" for index in range(ROWS)]
    return pd.DataFrame(columns), (np.arange(ROWS) % 4 == 0).astype(np.int64)


def _checked(top_k, eligible=tuple(CONFIGURED)):
    frame, labels = _rows()
    preprocessor = WoePreprocessor(
        numeric_predictors=NUMERIC, string_predictors=STRING, eligible_predictors=list(eligible), n_bins=5, top_k=top_k
    ).fit(frame, labels)
    table, selection = artifacts.woe_tables(preprocessor)
    column_map = artifacts.column_map_rows(preprocessor.schema_, eligible)
    artifacts.check_woe_tables(table, selection, labels, top_k, column_map, eligible)
    return preprocessor


def test_k_above_the_eligible_count_selects_every_eligible_predictor_and_passes():
    assert sorted(_checked(len(CONFIGURED) + 1).selected_) == sorted(CONFIGURED)


def test_k_above_the_eligible_count_fails_when_the_selection_is_short_of_the_eligible_list():
    eligible = [*CONFIGURED, "num_not_configured", "num_also_not_configured"]
    with pytest.raises(artifacts.ArtifactConstraintError, match="differs from K"):
        _checked(len(eligible) + 1, eligible)


def test_k_equal_to_the_eligible_count_passes():
    assert sorted(_checked(len(CONFIGURED)).selected_) == sorted(CONFIGURED)


def test_k_below_the_eligible_count_selects_k():
    assert len(_checked(2).selected_) == 2


def test_k_all_still_selects_every_eligible_predictor():
    assert sorted(_checked(ALL).selected_) == sorted(CONFIGURED)
