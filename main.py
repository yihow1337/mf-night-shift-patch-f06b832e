#!/usr/bin/env python3
"""make.fun entry: Night Shift Operator retro-futuristic mission patch.

The image is pre-rendered deterministically by tools/render.py (Pillow) and
committed as entry.png. This entrypoint copies those exact bytes to the output
directory so every run produces byte-identical output, using only the Python
3.13 standard library.
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))


def main() -> None:
    here = os.path.dirname(os.path.abspath(__file__))
    src = os.path.join(here, "entry.png")
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR") or "/output"
    os.makedirs(out_dir, exist_ok=True)
    dst = os.path.join(out_dir, "entry.png")
    with open(src, "rb") as f:
        data = f.read()
    with open(dst, "wb") as f:
        f.write(data)


if __name__ == "__main__":
    main()
