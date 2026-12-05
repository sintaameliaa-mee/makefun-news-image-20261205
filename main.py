#!/usr/bin/env python3
"""Hand in the 5 December front page.

The finished page sits beside this script as entry.png. This script
checks that the page is a 1024-by-1024 PNG no larger than one mebibyte,
then hands a copy to the output folder: /output/entry.png on the grader,
or $MAKEFUN_OUTPUT_DIR/entry.png when that variable is set, which is how
the hand-in is exercised outside the grader.

The output folder is a mounted volume on the grader. This script never
removes that folder itself; it makes the folder when it is missing and
clears out only whatever is already inside it.
"""

import os
import shutil
import struct
import sys

PAGE_NAME = "entry.png"
SIZE_LIMIT = 1024 * 1024
PAGE_WIDTH = 1024
PAGE_HEIGHT = 1024
DEFAULT_OUT = "/output"


def png_dimensions(path):
    """Read (width, height) out of a PNG file, or None if it is not one."""
    with open(path, "rb") as handle:
        head = handle.read(33)
    if len(head) < 33:
        return None
    if head[:8] != b"\x89PNG\r\n\x1a\n":
        return None
    if head[12:16] != b"IHDR":
        return None
    width, height = struct.unpack(">II", head[16:24])
    return width, height


def has_iend(path):
    """True when the file ends with a proper IEND chunk (not truncated)."""
    with open(path, "rb") as handle:
        handle.seek(-12, os.SEEK_END)
        tail = handle.read(12)
    if len(tail) < 12:
        return False
    if tail[0:4] != b"\x00\x00\x00\x00" or tail[4:8] != b"IEND":
        return False
    return tail[8:12] == struct.pack(">I", 0xAE426082)


def empty_contents(folder):
    """Remove every entry inside folder, leaving folder itself in place."""
    for name in os.listdir(folder):
        target = os.path.join(folder, name)
        if os.path.isdir(target) and not os.path.islink(target):
            shutil.rmtree(target)
        else:
            os.remove(target)


def hand_in():
    """Validate entry.png and place a copy in the output folder."""
    source = os.path.join(os.path.dirname(os.path.abspath(__file__)), PAGE_NAME)
    if not os.path.isfile(source):
        print(f"missing page: {source}", file=sys.stderr)
        return 1
    size = os.path.getsize(source)
    if size > SIZE_LIMIT:
        print(f"page too big: {size} bytes (limit {SIZE_LIMIT})", file=sys.stderr)
        return 1
    dims = png_dimensions(source)
    if dims is None:
        print("page is not a PNG file", file=sys.stderr)
        return 1
    if dims != (PAGE_WIDTH, PAGE_HEIGHT):
        print(
            f"page is {dims[0]}x{dims[1]}, want {PAGE_WIDTH}x{PAGE_HEIGHT}",
            file=sys.stderr,
        )
        return 1
    if not has_iend(source):
        print("page is truncated: no IEND chunk at the end", file=sys.stderr)
        return 1
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR") or DEFAULT_OUT
    os.makedirs(out_dir, exist_ok=True)
    empty_contents(out_dir)
    dest = os.path.join(out_dir, PAGE_NAME)
    shutil.copyfile(source, dest)
    print(f"handed in {PAGE_NAME} ({size} bytes, {dims[0]}x{dims[1]}) -> {dest}")
    return 0


sys.exit(hand_in())
