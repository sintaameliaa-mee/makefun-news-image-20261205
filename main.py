#!/usr/bin/env python3
"""news-image-20261205 entry (Python 3.13, standard library only).

The entry is the front-page image in entry.png beside this file; the program
copies it to /output/entry.png. The image was composed programmatically
(PIL) from the verified news of Saturday 5 December 2026 — see README.md.

Outside the grader's container, MAKEFUN_OUTPUT_DIR stands in for /output:
  mkdir -p out && MAKEFUN_OUTPUT_DIR=out python3 main.py
"""
import os
import shutil
import struct
import sys

MAX_BYTES = 1048576
MAX_W, MAX_H = 1024, 1024


def picture_size(path):
    """A PNG's width and height from its IHDR chunk, or None."""
    with open(path, "rb") as f:
        head = f.read(24)
    if len(head) >= 24 and head[:8] == b"\x89PNG\r\n\x1a\n" \
            and head[12:16] == b"IHDR":
        w, h = struct.unpack(">II", head[16:24])
        return w, h
    return None


def main():
    here = os.path.dirname(os.path.abspath(__file__))
    src = os.path.join(here, "entry.png")
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    # Never remove the output directory itself: on the grader it is a
    # mounted volume, and removing it fails. Only its contents are cleared.
    os.makedirs(out_dir, exist_ok=True)
    for name in os.listdir(out_dir):
        p = os.path.join(out_dir, name)
        if os.path.isdir(p) and not os.path.islink(p):
            shutil.rmtree(p)
        else:
            os.remove(p)
    dst = os.path.join(out_dir, "entry.png")
    shutil.copyfile(src, dst)
    size = os.path.getsize(dst)
    wh = picture_size(dst)
    problems = []
    if size > MAX_BYTES:
        problems.append(
            f"picture cap: entry.png is {size:,} bytes (max {MAX_BYTES:,})")
    if wh is None:
        problems.append(
            "picture: entry.png is neither a PNG nor a JPEG whose size "
            "can be read")
    elif wh[0] > MAX_W or wh[1] > MAX_H:
        problems.append(
            f"picture cap: entry.png is {wh[0]}x{wh[1]} pixels "
            f"(max {MAX_W}x{MAX_H})")
    if problems:
        dims = f", {wh[0]}x{wh[1]} pixels" if wh else ""
        print(f"main.py: copied entry.png ({size:,} bytes{dims}), but the "
              f"gate refuses it:", file=sys.stderr)
        for problem in problems:
            print(f"  {problem}", file=sys.stderr)
        return
    print(f"main.py: copied entry.png ({size:,} bytes, "
          f"{wh[0]}x{wh[1]} pixels)")


if __name__ == "__main__":
    main()
