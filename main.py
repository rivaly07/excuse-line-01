#!/usr/bin/env python3
"""Excuse line entry: writes the single entry line to <output>/entry.txt."""

import os
import sys

LINE = (
    "I lost the bounty. Statistically that's within noise, "
    "and I've decided to live in the noise."
)

PRIMARY_DIR = "/output"
FALLBACK_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "out")

MAX_CHARS = 200


def validate_line(text):
    """Enforce the gate rules; raise ValueError with a readable reason."""
    if not isinstance(text, str):
        raise ValueError("line must be str, got %r" % type(text).__name__)
    try:
        text.encode("utf-8")
    except UnicodeEncodeError as exc:
        raise ValueError("line is not encodable as UTF-8: %s" % exc)
    if "\n" in text or "\r" in text:
        raise ValueError("line must be a single line (found a newline)")
    if not text.strip():
        raise ValueError("line must not be only whitespace")
    if not 1 <= len(text) <= MAX_CHARS:
        raise ValueError(
            "line must be 1..%d characters, got %d" % (MAX_CHARS, len(text))
        )
    return text


def candidate_dirs():
    """Ordered output locations: env override first, then /output, then ./out."""
    dirs = []
    override = os.environ.get("OUTPUT_DIR")
    if override:
        dirs.append(os.path.abspath(os.path.expanduser(override)))
    dirs.append(PRIMARY_DIR)
    dirs.append(FALLBACK_DIR)
    seen = []
    for directory in dirs:
        if directory not in seen:
            seen.append(directory)
    return seen


def output_dir():
    """Return the first candidate directory that accepts a test write."""
    errors = []
    for directory in candidate_dirs():
        try:
            os.makedirs(directory, exist_ok=True)
            probe = os.path.join(directory, ".write-probe")
            with open(probe, "w", encoding="utf-8") as handle:
                handle.write("")
            os.unlink(probe)
        except OSError as exc:
            errors.append("%s: %s" % (directory, exc))
            continue
        return directory
    raise RuntimeError("no writable output directory (%s)" % "; ".join(errors))


def write_entry(text):
    directory = output_dir()
    path = os.path.join(directory, "entry.txt")
    with open(path, "w", encoding="utf-8", newline="\n") as handle:
        handle.write(text)
    with open(path, "r", encoding="utf-8") as handle:
        written = handle.read()
    if written != text:
        raise RuntimeError("write verification failed for %s" % path)
    return path


def main():
    try:
        line = validate_line(LINE)
    except ValueError as exc:
        sys.stderr.write("invalid entry line: %s\n" % exc)
        return 2
    try:
        path = write_entry(line)
    except (OSError, RuntimeError) as exc:
        sys.stderr.write("could not write entry.txt: %s\n" % exc)
        return 3
    print(path)
    return 0


if __name__ == "__main__":
    sys.exit(main())
