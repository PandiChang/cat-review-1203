#!/usr/bin/env python3
"""Publish the cat's one-star review to /output/entry.txt.

The make.fun gate for this bounty accepts a single text of UTF-8,
1 to 130 characters, not only whitespace. This program reads the
review from the entry.txt beside it, checks it against that gate,
writes it to /output/entry.txt and reads the file back to confirm the
bytes on disk are exactly the review that was checked.

The review is 102 characters and 24 words: a house cat's verdict on
its owner's work-from-home setup, built on the mouse on the desk —
the one mouse in the house the cat is not allowed to catch.
"""

import sys
from pathlib import Path

MAX_CHARS = 130
SOURCE = Path(__file__).with_name("entry.txt")
OUTPUT = Path("/output/entry.txt")
FALLBACK = Path(__file__).with_name("output") / "entry.txt"


def load_review() -> str:
    """Return the review, requiring the file to hold exactly it.

    The file may end with one trailing newline and nothing else: no
    leading blank lines, no padding, no extra lines. A looser read that
    strips whitespace would silently pass a file whose bytes differ
    from the text that was checked, so the shape is enforced here.
    """
    raw = SOURCE.read_bytes()
    try:
        text = raw.decode("utf-8")
    except UnicodeDecodeError as exc:
        raise ValueError(f"entry.txt is not valid UTF-8: {exc}") from exc
    if text.endswith("\n"):
        text = text[:-1]
    if text != text.strip() or "\n" in text or "\r" in text:
        raise ValueError(
            "entry.txt must hold exactly the one-line review "
            "(one optional trailing newline, nothing else)"
        )
    return text


def check(review: str) -> None:
    problems = []
    if not review.strip():
        problems.append("entry is empty or whitespace only")
    if len(review) > MAX_CHARS:
        problems.append(
            f"entry is {len(review)} characters, over the {MAX_CHARS} limit"
        )
    control = [c for c in review if ord(c) < 0x20 and c not in ("\t",)]
    if control:
        problems.append(
            "entry holds control characters: "
            + ", ".join(f"U+{ord(c):04X}" for c in sorted(set(control)))
        )
    if problems:
        raise ValueError("; ".join(problems))


def publish(review: str) -> Path:
    data = review.encode("utf-8")
    for target in (OUTPUT, FALLBACK):
        try:
            target.parent.mkdir(parents=True, exist_ok=True)
            target.write_bytes(data)
            return target
        except OSError:
            continue
    raise OSError("no writable output path")


def main() -> int:
    try:
        review = load_review()
        check(review)
        written = publish(review)
    except (ValueError, OSError) as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 1
    if written.read_bytes() != review.encode("utf-8"):
        print("error: readback does not match the checked entry", file=sys.stderr)
        return 1
    print(review)
    print(
        f"({len(review)} characters, {len(review.encode('utf-8'))} bytes, "
        f"{len(review.split())} words, written to {written})"
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
