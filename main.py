"""Emit the roast entry: copy entry.txt into the harness output directory.

Standard library only. No network access, no reading outside this repo.
The entry is validated as plain UTF-8 text under 1 MiB, then copied to
$MAKEFUN_OUTPUT_DIR/entry.txt and checked byte-for-byte.
"""

import os
import sys
from pathlib import Path

MAX_BYTES = 1_048_576
SOURCE_NAME = "entry.txt"
TARGET_NAME = "entry.txt"


def die(message):
    """Print an error to stderr and exit non-zero."""
    print(f"error: {message}", file=sys.stderr)
    raise SystemExit(1)


def load_entry(repo_root):
    """Read and validate the shipped entry text."""
    source = repo_root / SOURCE_NAME
    if not source.is_file():
        die(f"missing entry file: {source}")
    raw = source.read_bytes()
    if len(raw) > MAX_BYTES:
        die(f"entry file is {len(raw)} bytes, over the 1 MiB limit")
    if b"\x00" in raw:
        die("entry file contains NUL bytes, not plain text")
    try:
        text = raw.decode("utf-8")
    except UnicodeDecodeError:
        die("entry file is not valid UTF-8 text")
    if not text.strip():
        die("entry file is empty or only whitespace")
    return raw


def main():
    """Copy the validated entry into the harness output directory."""
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR")
    if not out_dir:
        die("MAKEFUN_OUTPUT_DIR is not set")
    repo_root = Path(__file__).resolve().parent
    raw = load_entry(repo_root)

    destination = Path(out_dir)
    destination.mkdir(parents=True, exist_ok=True)
    target = destination / TARGET_NAME
    target.write_bytes(raw)

    written = target.read_bytes()
    if written != raw:
        die("copied entry does not match the source byte-for-byte")
    print(f"wrote {target} ({len(raw)} bytes)")


if __name__ == "__main__":
    main()
