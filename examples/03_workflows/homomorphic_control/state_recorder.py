#!/usr/bin/env python3
"""Record driver states to JSONL (works with fake or real driver)."""

from __future__ import annotations

import argparse
import json
import sys
import time
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(REPO_ROOT / "src"))
sys.path.insert(0, str(REPO_ROOT / "examples/01_sdk_tests"))

from _sdk_common import make_driver  # noqa: E402


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--seconds", type=float, default=5.0)
    parser.add_argument("--rate-hz", type=float, default=20.0)
    parser.add_argument("--real", action="store_true")
    parser.add_argument("--output", default="validation_output/states.jsonl")
    args = parser.parse_args()
    driver, _ = make_driver(fake=not args.real)
    driver.connect()
    out = Path(args.output)
    out.parent.mkdir(parents=True, exist_ok=True)
    deadline = time.monotonic() + args.seconds
    with out.open("w", encoding="utf-8") as handle:
        while time.monotonic() < deadline:
            handle.write(json.dumps(driver.read_state(), ensure_ascii=False) + "\n")
            time.sleep(1.0 / max(1.0, args.rate_hz))
    print(f"wrote {out}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
