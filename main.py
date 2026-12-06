#!/usr/bin/env python3
"""Copy the pre-rendered entry image to the grader output directory.

Standard library only: the artwork is rendered at build time by gen.py
(Pillow), so this entry point needs no third-party packages.
"""
import os
import shutil


def main():
    here = os.path.dirname(os.path.abspath(__file__))
    source = os.path.join(here, "entry.png")
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "out")
    os.makedirs(out_dir, exist_ok=True)
    destination = os.path.join(out_dir, "entry.png")
    shutil.copyfile(source, destination)
    if os.path.getsize(destination) == 0:
        raise SystemExit("entry.png is empty")
    print(destination)


if __name__ == "__main__":
    main()
