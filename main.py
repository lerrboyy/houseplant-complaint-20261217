#!/usr/bin/env python3
"""Houseplant's One-Line Complaint: Comedy Sprint.

Writes the houseplant's text message to entry.txt in the output
directory ($MAKEFUN_OUTPUT_DIR when set, otherwise /output), then
reads it back and checks it against the gate: UTF-8 text of
1 to 160 characters, not only whitespace.
"""

import os
import shutil
import sys

LINE = (
    "day 7 without water: the watering can is RIGHT THERE. "
    "we've stared at each other so long, i think we're dating now."
)


def output_dir() -> str:
    return os.environ.get("MAKEFUN_OUTPUT_DIR") or "/output"


def clear_contents(directory: str) -> None:
    """Remove everything inside the directory, never the directory itself.

    The grader's /output is a mount point, so removing the directory
    would fail; clearing its contents is always safe.
    """
    for name in os.listdir(directory):
        path = os.path.join(directory, name)
        if os.path.isdir(path) and not os.path.islink(path):
            shutil.rmtree(path)
        else:
            os.remove(path)


def check_gate(text: str) -> None:
    if not 1 <= len(text) <= 160:
        raise SystemExit(f"gate: entry is {len(text)} characters, need 1-160")
    if not text.strip():
        raise SystemExit("gate: entry is only whitespace")
    if "\n" in text or "\r" in text:
        raise SystemExit("gate: entry must be a single line")


def write_entry(directory: str) -> str:
    """Write entry.txt atomically: temp file in the same directory,
    fsync, then os.replace so a reader never sees a partial file."""
    entry_path = os.path.join(directory, "entry.txt")
    temp_path = os.path.join(directory, ".entry.txt.tmp")
    payload = LINE.encode("utf-8")
    with open(temp_path, "wb") as handle:
        handle.write(payload)
        handle.flush()
        os.fsync(handle.fileno())
    os.replace(temp_path, entry_path)
    return entry_path


def verify_entry(entry_path: str) -> str:
    """Read the entry back as bytes and check it byte-for-byte, so an
    encoding surprise cannot slip past a text-mode comparison."""
    with open(entry_path, "rb") as handle:
        raw = handle.read()
    if raw != LINE.encode("utf-8"):
        raise SystemExit("readback bytes do not match the intended line")
    text = raw.decode("utf-8")  # raises if not valid UTF-8
    check_gate(text)
    return text


def main() -> int:
    check_gate(LINE)

    directory = output_dir()
    if os.path.exists(directory) and not os.path.isdir(directory):
        raise SystemExit(f"output path is not a directory: {directory}")
    os.makedirs(directory, exist_ok=True)
    clear_contents(directory)

    entry_path = write_entry(directory)
    written = verify_entry(entry_path)

    print(f"wrote {entry_path} ({len(written)} characters)")
    print(written)
    return 0


if __name__ == "__main__":
    sys.exit(main())
