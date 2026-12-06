"""Render the business labels document from a names record and the dictionary at HEAD, and compare it.

The names record is checked against its SHA-256; the dictionary and the committed labels document are read from the
commit at HEAD through git. The rendered text is written once under the output folder and compared byte for byte
with the committed document; only ``byte-equal`` or ``differs`` is printed, never a name or a label.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import re
import subprocess
import sys
from pathlib import Path

REPOSITORY = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPOSITORY))

from src.explain import business_labels  # noqa: E402
from src.explain.locked_model import ExplanationRefused  # noqa: E402

DICTIONARY_PATH = "docs/tu-dien-du-lieu.md"
LABELS_PATH = "docs/business-labels.md"
OUTPUT_NAME = "business-labels.md"
BYTE_EQUAL, DIFFERS = "byte-equal", "differs"
_SHA256 = re.compile(r"[0-9a-f]{64}")


class RenderRefused(Exception):
    """The render cannot run; only a reason is carried."""


def committed_bytes(path, repository=REPOSITORY, runner=subprocess.run) -> bytes:
    """Return the bytes of ``path`` at HEAD of the repository."""
    result = runner(["git", "-C", str(repository), "show", f"HEAD:{path}"], capture_output=True, check=False)
    if result.returncode != 0:
        raise RenderRefused("a committed file could not be read at HEAD")
    return result.stdout


def source_names(record_bytes, expected_sha256) -> list:
    """Return the source-feature names of a names record whose SHA-256 is ``expected_sha256``."""
    if not _SHA256.fullmatch(expected_sha256 or ""):
        raise RenderRefused("the expected SHA-256 is not 64 lowercase hexadecimal characters")
    if hashlib.sha256(record_bytes).hexdigest() != expected_sha256:
        raise RenderRefused("the names record differs from its SHA-256")
    try:
        record = json.loads(record_bytes.decode("utf-8"))
        names = [item["name"] for item in record["sources"]]
    except (ValueError, KeyError, TypeError):
        raise RenderRefused("the names record is not in the expected form") from None
    if not names or not all(isinstance(name, str) for name in names):
        raise RenderRefused("the names record is not in the expected form")
    return names


def render_text(names, dictionary_text) -> str:
    """Return the labels document of ``names``, checked to read back as the entries it was rendered from."""
    official = business_labels.official_texts(dictionary_text)
    entries = business_labels.dictionary(names, official)
    text = business_labels.render(entries)
    expected = [(name, label.family, label.mark, label.text) for name, label in entries]
    if business_labels.parse_document(text) != expected:
        raise RenderRefused("the rendered document does not read back as its entries")
    return text


def compare(rendered, committed) -> str:
    """Return ``byte-equal`` when the two byte strings are equal, ``differs`` otherwise."""
    return BYTE_EQUAL if rendered == committed else DIFFERS


def checked_output_folder(path) -> Path:
    """Return the output folder when it exists, is absolute and lies outside the repository; refuse it otherwise."""
    folder = Path(path)
    if not folder.is_absolute():
        raise RenderRefused("the output folder must be an absolute path")
    resolved = folder.resolve()
    if resolved == REPOSITORY or REPOSITORY in resolved.parents:
        raise RenderRefused("the output folder must lie outside the repository")
    if not resolved.is_dir():
        raise RenderRefused("the output folder does not exist")
    if (resolved / OUTPUT_NAME).exists():
        raise RenderRefused("the rendered document already exists in the output folder")
    return resolved


def run(names_record, names_record_sha256, out_dir, *, repository=REPOSITORY, runner=subprocess.run) -> str:
    """Render, write the document once under ``out_dir`` and return the comparison word."""
    folder = checked_output_folder(out_dir)
    names = source_names(Path(names_record).read_bytes(), names_record_sha256)
    dictionary_text = committed_bytes(DICTIONARY_PATH, repository, runner).decode("utf-8")
    rendered = render_text(names, dictionary_text).encode("utf-8")
    with open(folder / OUTPUT_NAME, "xb") as handle:
        handle.write(rendered)
    return compare(rendered, committed_bytes(LABELS_PATH, repository, runner))


def main(argv=None) -> int:
    """Print ``byte-equal`` or ``differs`` and return 0 or 1; print a reason and return 2 when refused."""
    parser = argparse.ArgumentParser(prog="render_labels_check",
                                     description="Render the business labels document and compare it at HEAD.")
    parser.add_argument("--names-record", required=True, type=Path)
    parser.add_argument("--names-record-sha256", required=True)
    parser.add_argument("--out-dir", required=True, type=Path)
    arguments = parser.parse_args(argv)
    try:
        word = run(arguments.names_record, arguments.names_record_sha256, arguments.out_dir)
    except (RenderRefused, ExplanationRefused) as refused:
        print(f"REFUSED: {refused}")
        return 2
    except (OSError, UnicodeDecodeError) as error:
        # Only the type is shown: the message could quote a path or a name.
        print(f"ERROR: {type(error).__name__}")
        return 2
    print(word)
    return 0 if word == BYTE_EQUAL else 1


if __name__ == "__main__":
    sys.exit(main())
