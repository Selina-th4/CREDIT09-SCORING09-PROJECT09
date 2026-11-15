"""Pin files: lists of the SHA-256 of the files that a program reads.

A pin file holds one line per file, four fields separated by one tab: the SHA-256 of the file, its kind, its run and
its path from the repository root. The lines are sorted by path, no path appears twice, there is no blank line and
the file ends with a newline. A program is given the pin file with the SHA-256 it must have; it
refuses a pin file whose SHA-256 differs or that has any other form, and reads each pinned file only through
``read_pinned``, which compares the bytes it read with their line. A refusal carries a reason code, never a value.
"""

from __future__ import annotations

import re
from dataclasses import dataclass
from pathlib import Path

from . import artifacts

RUN_MANIFEST, SCORES, COMPARISON_RESULTS, UD58_OUTPUT = "run-manifest", "scores", "comparison-results", "ud58-output"
PIN_FILE_1_KINDS = (RUN_MANIFEST, SCORES, COMPARISON_RESULTS)
PIN_FILE_2_KINDS = (COMPARISON_RESULTS, UD58_OUTPUT)
_SHA256 = re.compile(r"[0-9a-f]{64}")
_RUN = re.compile(r"[A-Za-z0-9][A-Za-z0-9._-]*")
_COMPONENT = re.compile(r"[A-Za-z0-9_-][A-Za-z0-9._-]*")


class PinFileRefused(Exception):
    """A pin file, or a file read against it, cannot be used; only a reason code is carried."""

    def __init__(self, reason):
        super().__init__(reason)
        self.reason = reason


@dataclass(frozen=True)
class Pin:
    """The line of one pinned file."""

    sha256: str
    kind: str
    run: str


def _relative_path(path) -> bool:
    components = path.split("/")
    return all(_COMPONENT.fullmatch(component) for component in components)


def parse_pin_file(data, kinds) -> dict:
    """Return the lines of a pin file as a mapping from path to ``Pin``; any other form is refused.

    ``kinds`` are the kinds that this pin file may name.
    """
    try:
        text = data.decode("utf-8")
    except UnicodeDecodeError:
        raise PinFileRefused("pin-file-not-utf8") from None
    if not text.endswith("\n"):
        raise PinFileRefused("pin-file-without-final-newline")
    pins, previous = {}, None
    for line in text[:-1].split("\n"):
        fields = line.split("\t")
        if len(fields) != 4:
            raise PinFileRefused("pin-line-malformed")
        sha256, kind, run, path = fields
        if not _SHA256.fullmatch(sha256) or kind not in kinds or not _RUN.fullmatch(run) or not _relative_path(path):
            raise PinFileRefused("pin-line-malformed")
        if path in pins:
            raise PinFileRefused("pin-path-repeated")
        if previous is not None and path < previous:
            raise PinFileRefused("pin-lines-not-sorted")
        pins[path] = Pin(sha256, kind, run)
        previous = path
    return pins


def read_pin_file(path, expected_sha256, kinds=PIN_FILE_1_KINDS) -> dict:
    """Read the pin file at ``path`` once and return its lines, refused unless its SHA-256 is ``expected_sha256``."""
    if not isinstance(expected_sha256, str) or not _SHA256.fullmatch(expected_sha256):
        raise PinFileRefused("pin-file-sha256-malformed")
    try:
        data = Path(path).read_bytes()
    except OSError:
        raise PinFileRefused("pin-file-unreadable") from None
    if artifacts.sha256_bytes(data) != expected_sha256:
        raise PinFileRefused("pin-file-differs")
    return parse_pin_file(data, kinds)


def read_pinned(pins, repository_root, path, kind) -> bytes:
    """Return the bytes of the pinned file at ``path`` under ``repository_root``, read once.

    The file must have a line of ``kind`` in ``pins``, be a regular file and not a link, and its bytes must have the
    SHA-256 of its line; the bytes compared are the bytes returned.
    """
    pin = pins.get(path)
    if pin is None:
        raise PinFileRefused("file-not-pinned")
    if pin.kind != kind:
        raise PinFileRefused("pinned-kind-differs")
    full = Path(repository_root) / path
    if full.is_symlink() or not full.is_file():
        raise PinFileRefused("pinned-file-missing")
    data = full.read_bytes()
    if artifacts.sha256_bytes(data) != pin.sha256:
        raise PinFileRefused("pinned-file-differs")
    return data
