"""Reason codes of one row: the top k source features by absolute contribution to the calibrated log-odds.

Only an entry built by the locked loader is accepted, so a reason code can come from the locked model alone. Ties are
broken by the order of the feature-name record.
"""

from __future__ import annotations

import numpy as np

from .locked_model import ExplanationRefused, is_locked

RAISES, LOWERS, NO_EFFECT = "raises risk", "lowers risk", "no effect"


def direction(contribution) -> str:
    """Return the sign word of a contribution to the log-odds of default."""
    if contribution > 0.0:
        return RAISES
    if contribution < 0.0:
        return LOWERS
    return NO_EFFECT


def reason_codes(entry, names, parts_row, order, k) -> list:
    """Return the top ``k`` source features of one row with their contribution and sign word."""
    if not is_locked(entry):
        raise ExplanationRefused(["model-not-loaded-through-the-locked-loader"])
    if isinstance(k, bool) or not isinstance(k, int) or k < 1:
        raise ExplanationRefused(["k-malformed"])
    parts_row = np.asarray(parts_row, dtype=np.float64)
    if parts_row.shape != (len(names),):
        raise ExplanationRefused(["contributions-differ-from-the-names"])
    position = {name: index for index, name in enumerate(order)}
    if any(name not in position for name in names):
        raise ExplanationRefused(["name-not-in-the-feature-name-record"])
    ranked = sorted(range(len(names)), key=lambda i: (-abs(parts_row[i]), position[names[i]]))
    return [{"feature": names[i], "contribution": float(parts_row[i]), "direction": direction(parts_row[i])}
            for i in ranked[:k]]
