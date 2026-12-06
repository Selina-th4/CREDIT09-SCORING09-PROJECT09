"""The response envelope, the JSON writer and the reader of the What-if request body.

Values are written in their shortest round-trip form; a missing or non-finite float is written as null, so no NaN or
infinity token is ever emitted. The body reader accepts the NaN and infinity tokens of the standard library reader.
"""

from __future__ import annotations

import json
import math

import numpy as np
from fastapi.responses import Response

from . import constants

EDIT_KEYS = {"field", "value"}
BODY_KEYS = {"edits"}


class RequestMalformed(Exception):
    """The request body is not a JSON object holding exactly the key ``edits``."""


def record(code, field=None, side=None) -> dict:
    return {"code": code, "field": field, "side": side}


def plain(value):
    """Return ``value`` with numpy values as Python values, tuples as lists and non-finite floats as None."""
    if isinstance(value, dict):
        return {str(key): plain(item) for key, item in value.items()}
    if isinstance(value, (list, tuple)):
        return [plain(item) for item in value]
    if isinstance(value, np.ndarray):
        return plain(value.tolist())
    if isinstance(value, (bool, np.bool_)):
        return bool(value)
    if isinstance(value, (int, np.integer)):
        return int(value)
    if isinstance(value, (float, np.floating)):
        number = float(value)
        return number if math.isfinite(number) else None
    if value is None or isinstance(value, str):
        return value
    raise TypeError("a value of this type is not written")


def dumps(content) -> bytes:
    return json.dumps(plain(content), ensure_ascii=False, allow_nan=False).encode("utf-8")


def body(status, *, refusals=(), warnings=(), result=None, simulated_output=False) -> dict:
    """Return the envelope; ``statement`` is present only in a response that holds a simulated output."""
    content = {"api_version": constants.API_VERSION, "simulated": True}
    if simulated_output:
        from src.explain import whatif

        content["statement"] = whatif.STATEMENT
    content.update({"status": status, "refusals": list(refusals), "warnings": list(warnings), "result": result})
    return content


def response(status_code, content) -> Response:
    return Response(content=dumps(content), status_code=status_code, media_type="application/json")


def error(status_code, code) -> Response:
    return response(status_code, body(constants.ERROR, refusals=[record(code)]))


def read_edits(raw):
    """Return the ``edits`` value of a request body; a body that is not one JSON object with that key refuses.

    A body nested too deeply for the reader refuses the same way.
    """
    try:
        parsed = json.loads(raw.decode("utf-8"))
    except (UnicodeDecodeError, ValueError, RecursionError):
        raise RequestMalformed() from None
    if not isinstance(parsed, dict) or set(parsed) != BODY_KEYS:
        raise RequestMalformed()
    return parsed["edits"]


def edits_malformed(edits) -> bool:
    """Return whether ``edits`` is an array holding an element that is not an object with exactly ``field`` and
    ``value``; such an array is refused before the engine, which would read any two-item array as an edit."""
    return isinstance(edits, list) and not all(isinstance(item, dict) and set(item) == EDIT_KEYS for item in edits)


def pairs(edits):
    """Return the pairs of an array of edit objects, and an ``edits`` value that is not an array unchanged.

    ``edits_malformed`` is checked first, so an array reaches this function only when every element is an object with
    exactly ``field`` and ``value``; the branch that would pass any other element on unchanged is a second guard, kept
    so that the engine still gives its own refusal if that check were bypassed.
    """
    if not isinstance(edits, list):
        return edits
    return [(item["field"], item["value"]) if isinstance(item, dict) and set(item) == EDIT_KEYS else item
            for item in edits]
