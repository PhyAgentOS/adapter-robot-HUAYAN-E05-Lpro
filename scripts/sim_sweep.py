#!/usr/bin/env python3
"""Simulated per-joint min / home / max sweep with collision reporting."""

from __future__ import annotations

import json
import math
import sys
from pathlib import Path

import mujoco

REPO_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO_ROOT / "src"))

from robots_huayan_e05_lpro.constants import HOME_DEG  # noqa: E402

SCENE = REPO_ROOT / "assets/mjcf/scene.xml"
OUT = REPO_ROOT / "validation_output" / "sim_sweep_safe.jsonl"


def main() -> int:
    import argparse
    parser = argparse.ArgumentParser()
    parser.add_argument("--mode", choices=("safe", "full"), default="safe")
    parser.add_argument("--half-range-deg", type=float, default=5.0)
    args = parser.parse_args()

    model = mujoco.MjModel.from_xml_path(str(SCENE))
    data = mujoco.MjData(model)
    home = [math.radians(v) for v in HOME_DEG]
    records = []
    for index in range(model.njnt):
        name = mujoco.mj_id2name(model, mujoco.mjtObj.mjOBJ_JOINT, index)
        low, high = model.jnt_range[index]
        if args.mode == "safe":
            low = max(low, home[index] - math.radians(args.half_range_deg))
            high = min(high, home[index] + math.radians(args.half_range_deg))
        for label, target in (("min", low), ("home", home[index]), ("max", high)):
            qpos = list(home)
            qpos[index] = float(target)
            data.qpos[:] = qpos
            mujoco.mj_forward(model, data)
            finite = all(math.isfinite(float(v)) for v in data.qpos) and all(
                math.isfinite(float(v)) for v in data.qacc
            )
            self_dists = []
            env_dists = []
            for contact in data.contact[: data.ncon]:
                dist = float(contact.dist)
                n1 = mujoco.mj_id2name(model, mujoco.mjtObj.mjOBJ_GEOM, contact.geom1) or ""
                n2 = mujoco.mj_id2name(model, mujoco.mjtObj.mjOBJ_GEOM, contact.geom2) or ""
                if n1 in ("floor", "table") or n2 in ("floor", "table"):
                    env_dists.append(dist)
                else:
                    self_dists.append(dist)
            record = {
                "joint": name,
                "case": label,
                "mode": args.mode,
                "target_rad": float(target),
                "ncon": int(data.ncon),
                "self_contacts": len(self_dists),
                "min_self_dist_m": min(self_dists, default=1.0),
                "env_contacts": len(env_dists),
                "min_env_dist_m": min(env_dists, default=1.0),
                "finite": finite,
            }
            records.append(record)
            print(json.dumps(record, ensure_ascii=False))
    OUT = REPO_ROOT / "validation_output" / f"sim_sweep_{args.mode}.jsonl"
    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text("\n".join(json.dumps(r, ensure_ascii=False) for r in records) + "\n", encoding="utf-8")
    bad = [r for r in records if not r["finite"] or r["min_self_dist_m"] < -0.001]
    print(f"wrote {OUT}; records={len(records)}; penetration/NaN={len(bad)}")
    return 0 if not bad else 1


if __name__ == "__main__":
    raise SystemExit(main())
