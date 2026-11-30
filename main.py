#!/usr/bin/env python3
"""make.fun entry for news-image-20261129.

The entry program for the one-day world-news image of Sunday
29 November 2026. It places the finished front page, which ships in
this repository as entry.png, into the output directory under the same
name. Behaviour is fixed: the same input bytes produce the same output
bytes on every run, with no network, no clock and no randomness, and
the program uses only the Python standard library.

The front page itself was composed offline by build_image.py (Pillow)
from the day's story data and three flat illustrations in assets/;
this program only carries the finished PNG to the output directory.
"""
import os
import shutil


def _source_path():
    here = os.path.dirname(os.path.abspath(__file__))
    return os.path.join(here, "entry.png")


def _output_dir():
    return os.environ.get("MAKEFUN_OUTPUT_DIR") or "/output"


def main():
    destination = _output_dir()
    os.makedirs(destination, exist_ok=True)
    shutil.copyfile(_source_path(), os.path.join(destination, "entry.png"))


if __name__ == "__main__":
    main()
