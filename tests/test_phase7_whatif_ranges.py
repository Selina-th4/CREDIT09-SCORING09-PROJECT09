import importlib.util
import os
import sys
import types
from fractions import Fraction
from pathlib import Path

import numpy as np
import pandas as pd
import pyarrow.parquet as pq
import pytest

from src.explain import whatif
from src.explain.whatif import WhatifRefused
from src.models import artifacts
from src.pipeline import whatif_runs as runs

ROOT = Path(__file__).resolve().parents[1]
P7_PROTOCOL_TEXT = b"# synthetic what-if protocol\n"
RULES = {"N1": {"integer": False, "sign": "positive"}, "N2": {"integer": False, "sign": "positive"}}
WARNING_RULE = {"lower_level": 0.1, "upper_level": 0.9, "significant_digits": 2, "quantile_method": "linear"}
HARD_RULE = {"lower_factor": 3, "upper_factor": 3, "significant_digits": 2}
CROSS = {"n1-above-n2": {"edited_field": "N1", "base_field": "N2"}}
CONFIG = {
    "WHATIF_EDITABLE_FIELDS": ("N1", "N2"), "WHATIF_STRUCTURAL_RULES": RULES, "WHATIF_ALLOWED_LEVELS": {},
    "WHATIF_WARNING_RANGE_RULE": WARNING_RULE, "WHATIF_HARD_RANGE_RULE": HARD_RULE, "WHATIF_CROSS_FIELD_RULES": CROSS,
    "WHATIF_REFUSAL_CODES": whatif.REFUSAL_CODES, "WHATIF_WARNING_CODES": whatif.warning_codes(CROSS),
}
TOKENS = (
    "[P7 FIELD CELLS: OWNER-APPROVED; EDITABLE: N1, N2; INTEGER: False, False; SIGN: positive, positive; LEVELS: NONE]",
    "[P7 RANGE RULE CELLS: OWNER-APPROVED; WARNING-LEVELS: 0.1, 0.9; WARNING-DIGITS: 2; QUANTILE-METHOD: linear; "
    "HARD-FACTORS: 3, 3; HARD-DIGITS: 2]",
    "[P7 CROSS-FIELD CELLS: OWNER-APPROVED; RULES: n1-above-n2; N1-ABOVE-N2: N1, N2]",
    f"[P7 CODE CELLS: OWNER-APPROVED; REFUSALS: {', '.join(whatif.REFUSAL_CODES)}; "
    f"WARNINGS: {', '.join(whatif.warning_codes(CROSS))}]",
)


def _helper():
    # Loaded by file path: under --import-mode=importlib the package ``tests`` is not importable by name.
    if "explain_synthetic" not in sys.modules:
        spec = importlib.util.spec_from_file_location("explain_synthetic",
                                                      Path(__file__).with_name("explain_synthetic.py"))
        module = importlib.util.module_from_spec(spec)
        sys.modules["explain_synthetic"] = module
        spec.loader.exec_module(module)
    return sys.modules["explain_synthetic"]


syn = _helper()


@pytest.fixture(autouse=True, scope="module")
def isolated():
    # Only inside an isolated copy, recognised by the git ceiling of its run, must data and artifacts be absent.
    ceilings = [Path(item) for item in os.environ.get("GIT_CEILING_DIRECTORIES", "").split(os.pathsep) if item]
    if any(folder in ROOT.parents for folder in ceilings):
        for name in ("data", "artifacts"):
            assert not (ROOT / name).exists(), f"{name} exists beside the tests"


def config(**changes):
    return types.SimpleNamespace(**{**CONFIG, **changes})


def ranges(values, rules=RULES, warning_rule=WARNING_RULE, hard_rule=HARD_RULE):
    return runs.w4_ranges(values, editable=tuple(values), rules={name: rules[name] for name in values},
                          warning_rule=warning_rule, hard_rule=hard_rule)


@pytest.mark.parametrize("value, digits, direction, expected", [
    (123456, 3, runs.DOWN, Fraction(123000)),
    (123456, 3, runs.UP, Fraction(124000)),
    (123000, 3, runs.DOWN, Fraction(123000)),
    (123000, 3, runs.UP, Fraction(123000)),
    (0.0, 3, runs.DOWN, Fraction(0)),
    (0, 3, runs.UP, Fraction(0)),
    (-123456, 3, runs.DOWN, Fraction(-124000)),
    (-123456, 3, runs.UP, Fraction(-123000)),
    (999.6, 3, runs.UP, Fraction(1000)),
    (999.6, 3, runs.DOWN, Fraction(999)),
    (0.012345, 3, runs.DOWN, Fraction(123, 10000)),
    (0.012345, 3, runs.UP, Fraction(124, 10000)),
    # The binary value of 0.1 lies just above one tenth, so rounding it up to one digit gives two tenths.
    (0.1, 1, runs.DOWN, Fraction(1, 10)),
    (0.1, 1, runs.UP, Fraction(2, 10)),
    (0.5, 1, runs.UP, Fraction(1, 2)),
    (Fraction(10, 3), 2, runs.DOWN, Fraction(33, 10)),
])
def test_rounding_is_outward_and_exact_from_the_binary_value(value, digits, direction, expected):
    assert runs.round_outward(value, digits, direction) == expected


@pytest.mark.parametrize("value, text", [(Fraction(123000), "123000"), (Fraction(123, 10000), "0.0123"),
                                         (Fraction(0), "0"), (Fraction(-124000), "-124000"), (Fraction(1, 2), "0.5")])
def test_the_decimal_text_of_an_end_is_exact(value, text):
    assert runs.decimal_text(value) == text


def test_each_field_gets_its_rounded_quantiles_and_the_hard_interval_from_them():
    values = {"N1": np.arange(1.0, 101.0), "N2": 2.0 * np.arange(1.0, 101.0)}
    result = ranges(values)
    # Linear quantiles at 0.1 and 0.9 of 1..100 are 10.9 and 90.1; at two digits they round to 10 and 91, and the
    # hard interval is 10 / 3 rounded down to 3.3 and 91 * 3 = 273 rounded up to 280.
    assert result["N1"] == {"warning": (Fraction(10), Fraction(91)), "hard": (Fraction(33, 10), Fraction(280))}
    assert result["N2"] == {"warning": (Fraction(21), Fraction(190)), "hard": (Fraction(7), Fraction(570))}
    for item in result.values():
        assert set(item) == {"warning", "hard"}
        assert item["hard"][0] <= item["warning"][0] < item["warning"][1] <= item["hard"][1]


def test_missing_values_are_left_out_of_the_quantiles():
    plain = ranges({"N1": np.arange(1.0, 101.0)})
    with_missing = ranges({"N1": np.concatenate([np.arange(1.0, 101.0), np.full(17, np.nan)])})
    assert plain == with_missing


def test_tied_values_on_the_grid_give_a_degenerate_interval_and_refuse():
    with pytest.raises(WhatifRefused, match="warning-interval-degenerate: N1"):
        ranges({"N1": np.full(40, 5.0)})


def test_tied_values_off_the_grid_round_outward_to_two_ends():
    assert ranges({"N1": np.full(40, 5.55)})["N1"]["warning"] == (Fraction(55, 10), Fraction(56, 10))


def test_a_field_without_a_value_refuses():
    with pytest.raises(WhatifRefused, match="field-without-value: N2"):
        ranges({"N1": np.arange(1.0, 101.0), "N2": np.full(10, np.nan)})


def test_a_value_that_is_not_finite_refuses():
    with pytest.raises(WhatifRefused, match="value-not-finite: N1"):
        ranges({"N1": np.concatenate([np.arange(1.0, 101.0), [np.inf]])})


def test_a_zero_end_stays_zero_and_is_refused_by_a_positive_sign():
    assert runs.round_outward(0.0, 2, runs.UP) == 0
    with pytest.raises(WhatifRefused, match="end-not-allowed-by-W-3: N1"):
        ranges({"N1": np.concatenate([np.zeros(50), np.arange(1.0, 51.0)])})


def test_an_end_that_breaks_the_integer_rule_refuses():
    integer = {**RULES, "N1": {"integer": True, "sign": "positive"}}
    with pytest.raises(WhatifRefused, match="end-not-allowed-by-W-3: N1"):
        ranges({"N1": np.arange(1.0, 101.0)}, rules=integer)


@pytest.mark.parametrize("warning_rule, hard_rule, reason", [
    ({**WARNING_RULE, "lower_level": 0.0}, HARD_RULE, "warning-rule-malformed"),
    ({**WARNING_RULE, "upper_level": 1.0}, HARD_RULE, "warning-rule-malformed"),
    ({**WARNING_RULE, "lower_level": 0.9}, HARD_RULE, "warning-rule-malformed"),
    ({**WARNING_RULE, "significant_digits": 0}, HARD_RULE, "warning-rule-malformed"),
    ({**WARNING_RULE, "quantile_method": "no-such-method"}, HARD_RULE, "warning-rule-malformed"),
    (WARNING_RULE, {**HARD_RULE, "lower_factor": 0.5}, "hard-rule-malformed"),
    (WARNING_RULE, {**HARD_RULE, "significant_digits": 0}, "hard-rule-malformed"),
])
def test_a_rule_outside_its_validation_refuses(warning_rule, hard_rule, reason):
    with pytest.raises(WhatifRefused, match=reason):
        ranges({"N1": np.arange(1.0, 101.0)}, warning_rule=warning_rule, hard_rule=hard_rule)


def test_the_label_is_never_requested():
    assert runs.w4_columns(("N1", "N2")) == ["N1", "N2"]
    with pytest.raises(WhatifRefused, match="label-column-requested"):
        runs.w4_columns(("N1", runs.LABEL))


def register_row(text=P7_PROTOCOL_TEXT):
    return ("OD-P7-4", f"synthetic approval, SHA-256 {syn.sha256_bytes(text)} "
                       "[AMENDMENT: OWNER-APPROVED; PROTOCOL: VERSION 2]")


def development(tmp_path):
    rng = np.random.default_rng(42)
    n = 300
    n1, n2 = rng.uniform(1.0, 900.0, size=n), rng.uniform(1.0, 90.0, size=n)
    n1[::13] = np.nan
    rows = pd.DataFrame({syn.ID: np.arange(100, 100 + n, dtype=np.int64), "N1": n1, "N2": n2,
                         "label": (rng.random(n) < 0.2).astype(np.int64)})
    split, sink, committed = syn.development_files(rows[syn.ID].to_numpy(), rows)
    files = {**committed, runs.CONTRACT: syn.contract([register_row(), *[(f"OD-P7-{i}", token) for i, token in
                                                                         enumerate(TOKENS, start=5)]]),
             runs.PROTOCOL: P7_PROTOCOL_TEXT}
    root = syn.repository(tmp_path / "repo", "no lock row", syn.phase5_tokens(), files)
    syn.place_development(root, split, sink)
    return root


def test_the_ranges_run_reads_the_key_and_the_fields_only_and_writes_the_ends_once(tmp_path):
    root, artifacts_root = development(tmp_path), tmp_path / "artifacts"
    requested = []

    def reader(path, columns):
        requested.append(list(columns))
        return pq.read_table(path, columns=columns).to_pandas()

    outcome = runs.w4_run(root, artifacts_root, config_source=config(), reader=reader)
    assert requested == [[syn.ID, "N1", "N2"]] and runs.LABEL not in requested[0]
    assert outcome["manifest"]["columns_read"] == [syn.ID, "N1", "N2"]
    assert sorted(outcome["ends"]) == ["N1", "N2"]
    for item in outcome["ends"].values():
        assert set(item) == {"warning", "hard"} and all(len(pair) == 2 for pair in item.values())
        assert all(isinstance(end, str) for pair in item.values() for end in pair)
    directory = artifacts_root / runs.PHASE_DIRECTORY / runs.STEP / runs.W4_RUN_ID
    assert sorted(path.name for path in directory.iterdir()) == sorted([runs.RANGES_NAME, artifacts.MANIFEST_NAME])
    assert (directory / runs.RANGES_NAME).read_bytes() == artifacts.canonical_json(outcome["ends"])
    assert outcome["manifest_sha256"] == artifacts.file_sha256(directory / artifacts.MANIFEST_NAME)
    with pytest.raises(WhatifRefused, match="run-directory-exists"):
        runs.w4_run(root, artifacts_root, config_source=config(), reader=reader)


def test_the_ranges_run_refuses_a_row_set_holding_the_label(tmp_path):
    root = development(tmp_path)

    def reader(path, columns):
        frame = pq.read_table(path, columns=columns).to_pandas()
        frame[runs.LABEL] = 0
        return frame

    with pytest.raises(WhatifRefused, match="label-column-present"):
        runs.w4_run(root, tmp_path / "artifacts", config_source=config(), reader=reader)
    assert not (tmp_path / "artifacts").exists()


def test_the_ranges_run_refuses_without_its_committed_cells(tmp_path):
    root = development(tmp_path)
    with pytest.raises(WhatifRefused, match="cell-W-2-unset"):
        runs.w4_run(root, tmp_path / "artifacts", config_source=config(WHATIF_HARD_RANGE_RULE=None))
    with pytest.raises(WhatifRefused, match="cell-W-4-differs"):
        runs.w4_run(root, tmp_path / "artifacts", config_source=config(
            WHATIF_WARNING_RANGE_RULE={**WARNING_RULE, "lower_level": 0.2}))


def test_main_prints_only_the_rounded_ends(tmp_path, monkeypatch, capsys):
    root = development(tmp_path)
    monkeypatch.setattr(runs, "config", config())
    code = runs.main(["w4-ranges", "--repository-root", str(root), "--artifacts-root", str(tmp_path / "artifacts")])
    lines = capsys.readouterr().out.strip().splitlines()
    assert code == 0 and len(lines) == 2
    assert lines[0].startswith("N1: W-4 ") and "; W-2 " in lines[0] and lines[1].startswith("N2: W-4 ")
    code = runs.main(["w4-ranges", "--repository-root", str(root), "--artifacts-root", str(tmp_path / "artifacts")])
    lines = capsys.readouterr().out.strip().splitlines()
    assert code == 2 and lines == ["REFUSED: run-directory-exists"]
