#!/usr/bin/env python3
"""Validate entry.png in memory, then copy it to MAKEFUN_OUTPUT_DIR."""
import os, struct, sys
from pathlib import Path

SRC = Path(__file__).resolve().parent / "entry.png"
SIDE, LIMIT = 1024, 1024 * 1024
MAGIC = b"\x89PNG\r\n\x1a\n"
TAIL = b"\x00\x00\x00\x00IEND\xaeB`\x82"

def abort(msg):
    print(f"main.py: {msg}", file=sys.stderr)
    raise SystemExit(1)

def validate(blob):
    if len(blob) > LIMIT:
        abort(f"entry.png is {len(blob)} bytes, over the {LIMIT} byte limit")
    if blob[:8] != MAGIC:
        abort("entry.png lacks the PNG signature")
    if blob[12:16] != b"IHDR":
        abort("entry.png has no IHDR chunk")
    w, h = struct.unpack(">II", blob[16:24])
    if (w, h) != (SIDE, SIDE):
        abort(f"entry.png is {w}x{h}, expected {SIDE}x{SIDE}")
    if not blob.endswith(TAIL):
        abort("entry.png is truncated (no IEND trailer)")

def main():
    outdir = Path(os.environ.get("MAKEFUN_OUTPUT_DIR", "/output"))
    try:
        data = SRC.read_bytes()
    except OSError as exc:
        abort(f"cannot read {SRC}: {exc}")
    validate(data)
    outdir.mkdir(parents=True, exist_ok=True)
    dest = outdir / "entry.png"
    try:
        dest.write_bytes(data)
    except OSError as exc:
        abort(f"cannot write {dest}: {exc}")
    print(f"wrote {dest} ({len(data)} bytes, {SIDE}x{SIDE} PNG)")
    return 0

if __name__ == "__main__":
    raise SystemExit(main())
