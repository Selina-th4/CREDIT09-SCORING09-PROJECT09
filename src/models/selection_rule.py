"""Selection of one entry from the cross-fitted calibrated out-of-fold results, by a rule fixed in advance.

An entry is one candidate with one carried configuration. An entry that fails a calibration gate, or whose
calibrator is not selectable, takes no part. Among the others the entry E with the highest unrounded mean per-fold
AUC leads, an exact tie going to the simpler entry. If a simpler selectable entry F has a mean paired difference
of E over F no larger than the sample SD of those five differences, E is replaced by the simplest such F. The gate
thresholds are arguments, not constants.
"""

from __future__ import annotations

from statistics import fmean

from .comparisons import paired_statistics

SIMPLICITY_ORDER = ("lr_woe-T", "lr-T", "rf-T", "rf-CW", "xgboost-T", "lightgbm-T", "lightgbm-CW")
N_FOLDS = 5
ECE_ABOVE_CEILING = "gate-ece-above-ceiling"
SLOPE_OUTSIDE_BAND = "gate-slope-outside-band"
INTERCEPT_OUTSIDE_BAND = "gate-intercept-outside-band"
SELECTED = "selected"
STOP = "stop"


def gate_reasons(pooled, ece_ceiling, slope_band, intercept_band) -> list:
    """Return the gates that the pooled ``ece``, ``slope`` and ``intercept`` of one entry fail; bands are inclusive."""
    reasons = []
    if not pooled["ece"] <= ece_ceiling:
        reasons.append(ECE_ABOVE_CEILING)
    if not slope_band[0] <= pooled["slope"] <= slope_band[1]:
        reasons.append(SLOPE_OUTSIDE_BAND)
    if not intercept_band[0] <= pooled["intercept"] <= intercept_band[1]:
        reasons.append(INTERCEPT_OUTSIDE_BAND)
    return reasons


def select_entry(fold_auc, not_selectable) -> dict:
    """Return the selected entry from the per-fold AUC of each entry, in fold order.

    ``not_selectable`` maps an entry to its reason codes; an entry with no code, or absent from it, is selectable.
    With no selectable entry the status is ``stop`` and no entry is chosen.
    """
    unknown = sorted(set(fold_auc) - set(SIMPLICITY_ORDER))
    if unknown:
        raise ValueError(f"unknown entries: {unknown}")
    for entry, values in fold_auc.items():
        if len(values) != N_FOLDS:
            raise ValueError(f"{entry}: one AUC per outer fold is required")
    excluded = {entry: list(reasons) for entry, reasons in not_selectable.items() if reasons}
    selectable = [entry for entry in SIMPLICITY_ORDER if entry in fold_auc and entry not in excluded]
    if not selectable:
        return {"status": STOP, "entry": None, "excluded": excluded}
    means = {entry: fmean(fold_auc[entry]) for entry in selectable}
    best = max(means.values())
    leader = next(entry for entry in selectable if means[entry] == best)
    comparisons = []
    for simpler in selectable[:selectable.index(leader)]:
        statistics_ = paired_statistics(fold_auc[leader], fold_auc[simpler])
        comparisons.append({"simpler": simpler, "mean_delta": statistics_["mean_delta"], "sd_b": statistics_["sd_b"],
                            "within_sd": statistics_["mean_delta"] <= statistics_["sd_b"]})
    replacement = next((item["simpler"] for item in comparisons if item["within_sd"]), None)
    return {
        "status": SELECTED,
        "entry": replacement or leader,
        "leader": leader,
        "replaced": replacement is not None,
        "means": means,
        "comparisons": comparisons,
        "excluded": excluded,
    }
