#!/usr/bin/env python3
"""news-image-20261129 entrypoint: copy the pre-rendered front page to the
output directory.

The image (entry.png, 1024x1024, built by render.py in this workdir) sums
up the world's news of Sunday 29 November 2026: 46 verified stories,
11 regions, 13 drawn scenes, a UTC timeline, a world map and a date
check. This program only copies bytes; it reads no network and writes
the same bytes on every run.
"""

import os
import shutil
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
SRC = os.path.join(HERE, "entry.png")


def main():
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    os.makedirs(out_dir, exist_ok=True)
    dst = os.path.join(out_dir, "entry.png")
    with open(SRC, "rb") as f:
        head = f.read(8)
        if head != b"\x89PNG\r\n\x1a\n":
            print("entry.png is not a PNG", file=sys.stderr)
            return 1
        f.seek(0, os.SEEK_END)
        size = f.tell()
    if size > 1048576:
        print(f"entry.png too large: {size} bytes", file=sys.stderr)
        return 1
    shutil.copyfile(SRC, dst)
    with open(dst, "rb") as f:
        data = f.read()
    if len(data) != size or not data.endswith(b"\x00\x00\x00\x00IEND\xaeB`\x82"):
        print("copied entry.png failed verification", file=sys.stderr)
        return 1
    print(f"wrote {dst} ({size} bytes)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
