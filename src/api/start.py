"""The start of the service: the start checks in their fixed order, then the profile store, fail-closed.

Any refusal of a check leaves the service not ready with that check's reason codes; any other exception leaves it not
ready with the one fixed start code, naming no exception type. Nothing is retried.
"""

from __future__ import annotations

from dataclasses import dataclass

from src.explain import locked_model, whatif
from src.explain.locked_model import ExplanationRefused
from src.explain.whatif import WhatifCells, WhatifRefused
from src.models.opening import OpeningRefused
from src.pipeline import demo_profiles, display_labels, scoring_runs
from src.pipeline import whatif_runs
from src.pipeline.demo_profiles import ProfileRefused
from src.pipeline.display_labels import LabelsRefused
from src.scoring.assessment import ScoringRefused

from . import constants, envelope

REFUSALS = (ScoringRefused, ExplanationRefused, WhatifRefused, OpeningRefused, LabelsRefused, ProfileRefused)


@dataclass(frozen=True)
class StartState:
    """What the service holds after its start; only ``ready``, ``reasons`` and ``commit`` when it is not ready."""

    ready: bool
    reasons: tuple
    commit: object = None
    entry: object = None
    cells: object = None
    cut_points: object = None
    tau: object = None
    k: object = None
    whatif: object = None
    whatif_cells: object = None
    order: object = None
    profiles: object = None
    labels: object = None
    comparison_fields: tuple = ()


def _check_served_names(tables, order, cells_w, comparison_fields, *, income_field, goods_field) -> None:
    # Every name a response labels has a label, and the comparison fields are the credit and goods roles.
    for name in (*order, *cells_w["editable"], *comparison_fields):
        display_labels.field_labels(tables, name)
    roles = demo_profiles.roles(cells_w, income_field=income_field, goods_field=goods_field)
    if tuple(comparison_fields) != (roles.credit, roles.goods):
        raise LabelsRefused([display_labels.FEATURES_DIFFER])


def _checks(repository_root, config_source, refit_manifest_path, calibrator_path, goods_field, comparison_fields,
            seen) -> StartState:
    p6 = scoring_runs.phase6_tokens(repository_root)
    cells = scoring_runs.compare_with_tokens(scoring_runs.config_cells(config_source), p6)
    cut_points = scoring_runs.committed_cut_points(config_source, p6)
    if scoring_runs.committed_grade_map(config_source, p6) is not None:
        raise ScoringRefused([constants.MERGED_GRADES_NOT_EXPECTED])
    p5 = locked_model.phase5_tokens(repository_root)
    if p5["tau"] is None:
        raise ExplanationRefused([constants.TAU_TOKEN_MISSING])
    p7 = whatif_runs.phase7_tokens(repository_root)
    seen["commit"] = p7["commit"]
    cells_w = whatif_runs.compare_whatif_cells(config_source, p7, with_ends=True)
    entry = locked_model.load_locked_entry(repository_root, refit_manifest_path, calibrator_path)
    preprocessing = entry.fitted["preprocessing"]
    whatif_cells = WhatifCells(editable_fields=cells_w["editable"], structural_rules=cells_w["rules"],
                               allowed_levels=cells_w["levels"], hard_ranges=cells_w["hard_ends"],
                               warning_ranges=cells_w["warning_ends"], cross_field_rules=cells_w["cross"])
    whatif.validate_cells(whatif_cells, preprocessing)
    entries = whatif_runs.feature_contract_entries(repository_root)
    guard = whatif.editable_guard(entries, cells_w["editable"], application_table=whatif_runs.APPLICATION_TABLE)
    if guard:
        raise WhatifRefused([item["code"] for item in guard])
    tables = display_labels.check_documents(repository_root)
    display_labels.check_grade_table(tables.grades, cells.n_grades)
    bases = demo_profiles.build_profiles(preprocessing, entries, cells_w, income_field=cells.income_field,
                                         goods_field=goods_field)
    options = {"income_field": cells.income_field, "tau": p5["tau"], "k": p5["k"], "cells": cells,
               "cut_points": cut_points}
    compositions = {base: whatif_runs.phase6_composition(entry, row, **options) for base, row in bases.items()}
    order = compositions[demo_profiles.B1]["explanation"]["names"]
    _check_served_names(tables, order, cells_w, comparison_fields, income_field=cells.income_field,
                        goods_field=goods_field)
    profiles = {identifier: bases[base] for identifier, _, base in constants.PROFILES}
    return StartState(ready=True, reasons=(), commit=p7["commit"], entry=entry, cells=cells, cut_points=cut_points,
                      tau=p5["tau"], k=p5["k"], whatif=cells_w, whatif_cells=whatif_cells, order=order,
                      profiles=profiles, labels=tables, comparison_fields=tuple(comparison_fields))


def start(*, repository_root, config_source, refit_manifest_path, calibrator_path, goods_field,
          comparison_fields) -> StartState:
    """Run the start checks once and return the start state."""
    seen = {}
    try:
        return _checks(repository_root, config_source, refit_manifest_path, calibrator_path, goods_field,
                       comparison_fields, seen)
    except REFUSALS as refused:
        reasons = tuple(envelope.record(reason) for reason in refused.reasons)
    except Exception:  # noqa: BLE001
        # Only the fixed code is kept: the message of an unexpected exception could quote a value or a path.
        reasons = (envelope.record(constants.START_CHECK_FAILED),)
    return StartState(ready=False, reasons=reasons, commit=seen.get("commit"))
