#!/usr/bin/env python3
"""Record three camera streams to MP4 (top / wrist_left / wrist_right)."""

from __future__ import annotations

import argparse
import sys
from pathlib import Path


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--seconds", type=float, default=10.0)
    parser.add_argument("--output-dir", default="recordings/real")
    args = parser.parse_args()
    try:
        import cv2  # type: ignore  # noqa: F401
    except ImportError:
        print("opencv-python is not installed: pip install opencv-python", file=sys.stderr)
        return 2
    print("TODO: open the three Orbbec streams from config/cameras.local.yaml and write MP4s to "
          f"{Path(args.output_dir)}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
