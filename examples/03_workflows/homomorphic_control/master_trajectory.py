#!/usr/bin/env python3
"""Generate a small master trajectory (joint space) as JSONL for homomorphic tests."""

from __future__ import annotations

import argparse
import json
import math
from pathlib import Path

HOME = [109.471, -42.646, 57.908, -116.481, -94.047, 143.372]


def generate(samples: int = 200, amplitude_deg: float = 2.0) -> list[list[float]]:
    frames = []
    for index in range(samples):
        phase = 2.0 * math.pi * index / max(1, samples - 1)
        frames.append([value + amplitude_deg * math.sin(phase) for value in HOME])
    return frames


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--samples", type=int, default=200)
    parser.add_argument("--amplitude", type=float, default=2.0)
    parser.add_argument("--output", default="validation_output/master_trajectory.jsonl")
    args = parser.parse_args()
    out = Path(args.output)
    out.parent.mkdir(parents=True, exist_ok=True)
    with out.open("w", encoding="utf-8") as handle:
        for frame in generate(args.samples, args.amplitude):
            handle.write(json.dumps({"joints_deg": frame}, ensure_ascii=False) + "\n")
    print(f"wrote {out}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
