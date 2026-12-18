#!/usr/bin/env python3
"""One Line: The Fridge at Midnight - writes the entry line to entry.txt.

Gate (competition.yaml): /output/entry.txt must be UTF-8 text of
1 to 280 characters, not only white space. The brief also asks for
one sentence about opening the fridge at midnight.
"""
import os
import re
import sys
from pathlib import Path

ENTRY = (
    "Opening the fridge at midnight is just refreshing a group chat "
    "whose only member is a pickle \u2014 and four minutes later I "
    "check again, in case it replied."
)
MAX_CHARS = 280


def validate(text: str) -> None:
    if not text.strip():
        raise ValueError("entry is blank")
    if "\n" in text or "\r" in text:
        raise ValueError("entry must be a single line")
    if not 1 <= len(text) <= MAX_CHARS:
        raise ValueError(f"entry is {len(text)} chars, limit is {MAX_CHARS}")
    # Exactly one sentence-ending punctuation mark, at the end.
    endings = re.findall(r"[.!?]", text)
    if endings != ["."] or not text.endswith("."):
        raise ValueError("entry must be exactly one sentence ending in '.'")
    lowered = text.lower()
    for required in ("fridge", "midnight"):
        if required not in lowered:
            raise ValueError(f"entry must mention {required!r}")
    # Formatting hygiene: a scorer (and a human judge) should see one
    # clean line, not padded or irregularly spaced text. Tabs, double
    # spaces, and leading/trailing whitespace would all render as
    # sloppiness in a one-line entry, so reject them outright.
    if text != text.strip():
        raise ValueError("entry must not have leading/trailing whitespace")
    if "\t" in text:
        raise ValueError("entry must not contain tabs")
    if "  " in text:
        raise ValueError("entry must not contain double spaces")
    # The joke hinges on the em-dash pivot ("... is a pickle — and
    # four minutes later ..."), so guard it explicitly: exactly one
    # em dash, spaced on both sides, keeps the beat readable and
    # prevents an accidental hyphen/en-dash substitution on edit.
    if text.count("\u2014") != 1 or " \u2014 " not in text:
        raise ValueError("entry must contain exactly one spaced em dash")
    if re.search(r"[.!?,;:]{2,}", text):
        raise ValueError("entry must not contain doubled punctuation")
    # Sanity-check word count so a truncated or bloated future edit
    # fails loudly instead of silently changing the entry's shape.
    words = text.split()
    if not 10 <= len(words) <= 40:
        raise ValueError(f"entry has {len(words)} words, expected 10-40")
    text.encode("utf-8")  # must be UTF-8 encodable


def main() -> int:
    validate(ENTRY)
    out_dir = Path(os.environ.get("MAKEFUN_OUTPUT_DIR", "/output"))
    out_dir.mkdir(parents=True, exist_ok=True)
    target = out_dir / "entry.txt"
    payload = (ENTRY + "\n").encode("utf-8")
    target.write_bytes(payload)
    # Read back and re-validate exactly what the scorer will see.
    # Byte-level comparison (not just text equality) catches any
    # newline translation, BOM, or encoding drift between what we
    # intended to write and what actually landed on disk.
    written_bytes = target.read_bytes()
    if written_bytes != payload:
        raise ValueError(
            f"written file is {len(written_bytes)} bytes, "
            f"expected {len(payload)} bytes byte-identical to ENTRY"
        )
    if written_bytes.startswith(b"\xef\xbb\xbf"):
        raise ValueError("entry.txt must be UTF-8 without a BOM")
    written = written_bytes.decode("utf-8")
    if not written.endswith("\n") or written.endswith("\n\n"):
        raise ValueError("entry.txt must end with exactly one newline")
    validate(written.rstrip("\n"))
    if written.rstrip("\n") != ENTRY:
        raise ValueError("read-back entry does not match ENTRY exactly")
    print(f"wrote {target} ({len(ENTRY)} chars)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
