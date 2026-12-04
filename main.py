#!/usr/bin/env python3
"""Entry for news-image-20261204: copy the committed front page out.

The picture (entry.png, 1024x1024) was rendered at build time and is
committed beside this file. The grader runs bare Python 3.13 with no
third-party packages, so this program uses only the standard library:
it validates the PNG header against the gate limits (whole PNG, at
most 1 MiB, at most 1024x1024) and copies the bytes unchanged to
/output/entry.png, or to $MAKEFUN_OUTPUT_DIR/entry.png locally.
Both grader runs therefore write identical bytes.
"""

import os
import shutil
import struct
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
SOURCE = os.path.join(HERE, "entry.png")
MAX_BYTES = 1024 * 1024
MAX_SIDE = 1024
PNG_MAGIC = b"\x89PNG\r\n\x1a\n"


def check_picture(path):
    """Return a list of gate problems with the PNG at path (empty if ok)."""
    problems = []
    size = os.path.getsize(path)
    if size > MAX_BYTES:
        problems.append(f"entry.png is {size} bytes, over the 1 MiB cap")
    with open(path, "rb") as handle:
        head = handle.read(24)
    if len(head) < 24 or not head.startswith(PNG_MAGIC):
        problems.append("entry.png does not start with the PNG signature")
        return problems
    if head[12:16] != b"IHDR":
        problems.append("entry.png has no IHDR chunk after the signature")
        return problems
    width, height = struct.unpack(">II", head[16:24])
    if width > MAX_SIDE or height > MAX_SIDE:
        problems.append(
            f"entry.png is {width}x{height}, over the 1024x1024 cap")
    if width < 1 or height < 1:
        problems.append(f"entry.png is {width}x{height}, under 1x1")
    # A whole PNG ends with the 12-byte IEND chunk; a truncated file
    # would fail the gate even with a good header, so check the tail.
    with open(path, "rb") as handle:
        handle.seek(max(0, size - 12))
        tail = handle.read(12)
    if len(tail) != 12 or tail[4:8] != b"IEND":
        problems.append("entry.png does not end with an IEND chunk")
    return problems


def main():
    problems = check_picture(SOURCE)
    for problem in problems:
        print(f"warning: {problem}", file=sys.stderr)
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    os.makedirs(out_dir, exist_ok=True)
    shutil.copyfile(SOURCE, os.path.join(out_dir, "entry.png"))
    return 0


if __name__ == "__main__":
    sys.exit(main())
