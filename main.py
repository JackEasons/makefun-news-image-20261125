#!/usr/bin/env python3
"""Deliver the finished front page to the judge.

entry.png is rendered by draw25.py when the entry is built and committed
alongside this file. This script draws nothing, fetches nothing and never
touches the repository directory: it copies entry.png into the output
directory the judge names (MAKEFUN_OUTPUT_DIR, default /output).
"""

import os
import shutil
import sys

BASE = os.path.dirname(os.path.abspath(__file__))
PNG_NAME = "entry.png"


def main():
    src = os.path.join(BASE, PNG_NAME)
    if not os.path.isfile(src):
        sys.stderr.write("missing %s\n" % src)
        return 1
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR") or "/output"
    os.makedirs(out_dir, exist_ok=True)
    dst = os.path.join(out_dir, PNG_NAME)
    shutil.copyfile(src, dst)
    sys.stdout.write("delivered %s -> %s (%d bytes)\n"
                     % (src, dst, os.path.getsize(dst)))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
