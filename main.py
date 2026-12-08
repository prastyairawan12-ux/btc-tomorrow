"""BTC Tomorrow: Sharpest Price Call Wins.

Writes the one-sentence BTC call for tomorrow to /output/entry.txt.
The text is fixed: direction, catalyst and an exact invalidation level.

Revision pass: the expected text is pinned by length and sha256, and the
entry is rejected if it contains a newline/carriage return or any
leading/trailing whitespace, so a silent edit can never change the
submitted call. The output file is written directly (no tempfile-then-
rename) with explicit UTF-8, then verified byte-for-byte and checked
with a post-write stat to be exactly mode 0o644.
"""

import hashlib
import os
import stat

ENTRY = (
    "BTC grinds to $48,000 tomorrow as dip buyers defend $46,000 "
    "after the 2% flush; invalid if the daily close breaks below $45,500."
)

# Pinned expectations for the exact submitted text (verified 8 Dec 2026).
EXPECTED_LENGTH = 128
EXPECTED_SHA256 = (
    "5dcc2fb2d2bab85b47ce7e6779b8dca40997eaed5bd4db1979e7510dd64a0dfb"
)

OUTPUT_PATH = "/output/entry.txt"


def validate(text: str) -> bytes:
    """Check the entry text before it is written; return its UTF-8 bytes."""
    if "\n" in text or "\r" in text:
        raise ValueError("entry must not contain a newline or carriage return")
    if text != text.strip():
        raise ValueError("entry must not have leading or trailing whitespace")
    if not text.strip():
        raise ValueError("entry must not be only whitespace")
    if len(text) != EXPECTED_LENGTH:
        raise ValueError(
            f"entry length {len(text)} != pinned {EXPECTED_LENGTH}"
        )
    if not 1 <= len(text) <= 400:
        raise ValueError("entry outside the 1-400 gate")
    data = text.encode("utf-8")
    digest = hashlib.sha256(data).hexdigest()
    if digest != EXPECTED_SHA256:
        raise ValueError(f"entry sha256 {digest} != pinned {EXPECTED_SHA256}")
    return data


def main() -> None:
    data = validate(ENTRY)
    os.makedirs(os.path.dirname(OUTPUT_PATH), exist_ok=True)
    # Write directly (no tempfile-then-rename) with explicit UTF-8.
    with open(OUTPUT_PATH, "w", encoding="utf-8", newline="") as f:
        f.write(ENTRY)
    os.chmod(OUTPUT_PATH, 0o644)
    # Verify after write: exact bytes, then a post-write stat mode check.
    with open(OUTPUT_PATH, "rb") as f:
        written = f.read()
    if written != data:
        raise ValueError("entry.txt bytes differ from expected text")
    if hashlib.sha256(written).hexdigest() != EXPECTED_SHA256:
        raise ValueError("entry.txt sha256 mismatch after write")
    mode = stat.S_IMODE(os.stat(OUTPUT_PATH).st_mode)
    if mode != 0o644:
        raise ValueError(f"entry.txt mode is {oct(mode)}, expected 0o644")
    print(f"wrote {OUTPUT_PATH}: {len(ENTRY)} chars, "
          f"sha256={EXPECTED_SHA256}, mode=0o644")


if __name__ == "__main__":
    main()
