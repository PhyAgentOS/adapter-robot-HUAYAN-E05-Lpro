"""MuJoCo load / collision pre-check for the E05-Lpro scene."""

from __future__ import annotations

from pathlib import Path
from typing import Any

from .constants import JOINT_NAMES


def check_model(
    model_path: str | Path,
    scene_path: str | Path | None = None,
    expected_joints: tuple[str, ...] = JOINT_NAMES,
) -> dict[str, Any]:
    path = Path(scene_path or model_path)
    if not path.is_file():
        return {
            "ok": False,
            "reason": f"missing model: {path} (vendor URDF must be converted first)",
            "model": str(path),
        }
    try:
        import mujoco  # type: ignore
    except ImportError:
        return {"ok": False, "reason": "mujoco is not installed (pip install mujoco)", "model": str(path)}
    try:
        model = mujoco.MjModel.from_xml_path(str(path))
    except Exception as exc:  # noqa: BLE001
        return {"ok": False, "reason": f"mujoco load failed: {exc}", "model": str(path)}
    names = set()
    for joint_id in range(model.njnt):
        name = mujoco.mj_id2name(model, mujoco.mjtObj.mjOBJ_JOINT, joint_id)
        if name:
            names.add(name)
    missing = [name for name in expected_joints if name not in names]
    return {
        "ok": not missing,
        "model": str(path),
        "njnt": int(model.njnt),
        "nq": int(model.nq),
        "nv": int(model.nv),
        "joints": sorted(names),
        "missing_joints": missing,
        "reason": "" if not missing else f"missing expected joints: {missing}",
    }
