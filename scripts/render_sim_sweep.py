#!/usr/bin/env python3
"""Render a safe per-joint sweep video from the MuJoCo scene (headless EGL).

Frames are written as PPM and encoded with ffmpeg. Run with MUJOCO_GL=egl.
"""

from __future__ import annotations

import math
import shutil
import subprocess
import sys
from pathlib import Path

import mujoco

REPO_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO_ROOT / "src"))

from robots_huayan_e05_lpro.constants import HOME_DEG  # noqa: E402

SCENE = REPO_ROOT / "assets/mjcf/scene.xml"
OUT_DIR = REPO_ROOT / "recordings/sim/2026-12-08_sim_safe_sweep"
FPS = 30
W, H = 640, 480


def write_ppm(path: Path, image) -> None:
    with path.open("wb") as handle:
        handle.write(f"P6\n{W} {H}\n255\n".encode("ascii"))
        handle.write(image.tobytes())


def main() -> int:
    model = mujoco.MjModel.from_xml_path(str(SCENE))
    data = mujoco.MjData(model)
    renderer = mujoco.Renderer(model, H, W)
    home = [math.radians(v) for v in HOME_DEG]

    keyframes = [home]
    for index in range(model.njnt):
        low, high = model.jnt_range[index]
        low = max(low, home[index] - math.radians(5.0))
        high = min(high, home[index] + math.radians(5.0))
        for target in (low, home[index], high):
            pose = list(home)
            pose[index] = float(target)
            keyframes.append(pose)

    frames_dir = OUT_DIR / "frames"
    if frames_dir.exists():
        shutil.rmtree(frames_dir)
    frames_dir.mkdir(parents=True, exist_ok=True)

    frame = 0
    current = list(home)
    for pose in keyframes:
        steps = int(1.5 * FPS)
        for step in range(steps):
            alpha = (step + 1) / steps
            data.qpos[:] = [c + (p - c) * alpha for c, p in zip(current, pose)]
            mujoco.mj_forward(model, data)
            renderer.update_scene(data, camera="overview")
            write_ppm(frames_dir / f"{frame:05d}.ppm", renderer.render())
            frame += 1
        current = list(pose)
        for _ in range(int(0.8 * FPS)):
            data.qpos[:] = current
            mujoco.mj_forward(model, data)
            renderer.update_scene(data, camera="overview")
            write_ppm(frames_dir / f"{frame:05d}.ppm", renderer.render())
            frame += 1

    out = OUT_DIR / "overview.mp4"
    subprocess.run([
        "ffmpeg", "-y", "-loglevel", "error", "-framerate", str(FPS),
        "-i", str(frames_dir / "%05d.ppm"), "-c:v", "libx264", "-pix_fmt", "yuv420p",
        str(out),
    ], check=True)
    for ppm in frames_dir.glob("*.ppm"):
        ppm.unlink()
    frames_dir.rmdir()
    print(f"rendered {frame} frames -> {out}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
