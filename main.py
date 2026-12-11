#!/usr/bin/env python3
"""One Image: The Fridge at 3 A.M. — make.fun entry.

Writes one 1024x1024 PNG to /output/entry.png.

The picture itself (fridge.png, shipped in this repo) was drawn fresh for this
bounty with the deterministic Pillow/numpy generator in draw_fridge.py, run
on the builder's machine: a pink cake with a real wedge missing (layered cut
faces, empty plate, fork and crumbs), wearing sunglasses and a moustache and
combing its frosting over the cut, watched by the milk, pickles, leftovers
and eggs under the fridge bulb at 3:00. The grader container has no Pillow
and no fonts, so this entrypoint is standard-library only: it just copies the
finished PNG to the output directory, byte for byte. Re-running it always
produces the identical file.

Output directory resolution (in order):
  1. $MAKEFUN_OUTPUT_DIR, when set by the kit driver
  2. /output (the harness default)

The source image is looked up next to this file first, then in
$MAKEFUN_INPUT_DIR, then in /input.
"""

import os
import shutil
import sys

ASSET_NAME = "fridge.png"
OUTPUT_NAME = "entry.png"


def find_asset():
    here = os.path.dirname(os.path.abspath(__file__))
    candidates = [os.path.join(here, ASSET_NAME)]
    input_dir = os.environ.get("MAKEFUN_INPUT_DIR")
    if input_dir:
        candidates.append(os.path.join(input_dir, ASSET_NAME))
    candidates.append(os.path.join("/input", ASSET_NAME))
    for path in candidates:
        if os.path.isfile(path):
            return path
    raise SystemExit(
        "fridge.png not found (looked in: %s)" % ", ".join(candidates)
    )


def output_dir():
    return os.environ.get("MAKEFUN_OUTPUT_DIR") or "/output"


def main():
    out_dir = output_dir()
    os.makedirs(out_dir, exist_ok=True)
    src = find_asset()
    dst = os.path.join(out_dir, OUTPUT_NAME)
    shutil.copyfile(src, dst)
    print("wrote %s (%d bytes)" % (dst, os.path.getsize(dst)))
    return 0


if __name__ == "__main__":
    sys.exit(main())
