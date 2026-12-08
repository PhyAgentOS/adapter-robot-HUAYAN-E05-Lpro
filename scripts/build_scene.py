#!/usr/bin/env python3
"""Build ``assets/mjcf/scene.xml``: robot MJCF + floor + table + overview camera."""

from __future__ import annotations

import sys
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[1]
ROBOT = REPO_ROOT / "assets/mjcf/huayan_e05_lpro.xml"
SCENE = REPO_ROOT / "assets/mjcf/scene.xml"

INSERT = """    <light name="key" pos="1.0 -1.0 1.5" dir="-0.5 0.6 -1" diffuse="0.8 0.8 0.8"/>
    <geom name="floor" type="plane" pos="0 0 -0.02" size="2 2 0.02" rgba="0.85 0.85 0.85 1"/>
    <camera name="overview" pos="1.3 -1.1 1.0" xyaxes="0.7 0.7 0 -0.35 0.35 0.87"/>
"""


def main() -> int:
    if not ROBOT.is_file():
        print(f"blocked: robot MJCF missing at {ROBOT}", file=sys.stderr)
        return 2
    text = ROBOT.read_text(encoding="utf-8")
    if "</worldbody>" not in text:
        print("blocked: robot MJCF has no worldbody", file=sys.stderr)
        return 2
    text = text.replace("</worldbody>", INSERT + "  </worldbody>", 1)
    text = text.replace('model="huayan_e05_lpro"', 'model="huayan_e05_lpro_scene"', 1)
    SCENE.write_text(text, encoding="utf-8")
    print(f"wrote {SCENE}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
