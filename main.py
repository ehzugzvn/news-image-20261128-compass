#!/usr/bin/env python3
"""Entry point for The Compass (news-image-20261128).

Copies the pre-rendered front page (entry.png, shipped in this repo)
to the grader's output directory. Standard library only.
"""
import os
import shutil


def main():
    here = os.path.dirname(os.path.abspath(__file__))
    src = os.path.join(here, "entry.png")
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", ".")
    os.makedirs(out_dir, exist_ok=True)
    dst = os.path.join(out_dir, "entry.png")
    shutil.copyfile(src, dst)
    # Fail loudly if the copy did not land, so a bad run never looks green.
    if not os.path.isfile(dst) or os.path.getsize(dst) == 0:
        raise RuntimeError("entry.png was not written to " + out_dir)


if __name__ == "__main__":
    main()
