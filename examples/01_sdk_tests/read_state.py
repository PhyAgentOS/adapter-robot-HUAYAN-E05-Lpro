#!/usr/bin/env python3
"""Connect, read N state frames and append them to validation_output/read_state.jsonl."""

from __future__ import annotations

import argparse
import json
import time

from _sdk_common import VALIDATION_DIR, make_driver


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--count", type=int, default=3)
    parser.add_argument("--interval", type=float, default=0.2)
    parser.add_argument("--fake", action="store_true")
    args = parser.parse_args()

    driver, _ = make_driver(args.fake)
    driver.connect()
    VALIDATION_DIR.mkdir(parents=True, exist_ok=True)
    out = VALIDATION_DIR / "read_state.jsonl"
    with out.open("a", encoding="utf-8") as handle:
        for index in range(args.count):
            frame = driver.read_state()
            record = {"sequence": index, "ts": time.time(), **frame}
            handle.write(json.dumps(record, ensure_ascii=False) + "\n")
            print(json.dumps(record, ensure_ascii=False))
            time.sleep(args.interval)
    print(f"wrote {args.count} frames to {out}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
