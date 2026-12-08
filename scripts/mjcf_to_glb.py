#!/usr/bin/env python3
"""Export the MuJoCo scene meshes (at the home pose) to one GLB for visualization."""

from __future__ import annotations

import math
import sys
from pathlib import Path

import mujoco
import numpy as np
import trimesh

REPO_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO_ROOT / "src"))

from robots_huayan_e05_lpro.constants import HOME_DEG  # noqa: E402

SCENE = REPO_ROOT / "assets/mjcf/scene.xml"
OUT = REPO_ROOT / "assets/glb/huayan_e05_lpro.glb"


def quat_to_matrix(q: np.ndarray) -> np.ndarray:
    w, x, y, z = (float(v) for v in q)
    return trimesh.transformations.quaternion_matrix([w, x, y, z])


def main() -> int:
    if not SCENE.is_file():
        print(f"blocked: scene missing at {SCENE}", file=sys.stderr)
        return 2
    model = mujoco.MjModel.from_xml_path(str(SCENE))
    data = mujoco.MjData(model)
    data.qpos[:] = [math.radians(v) for v in HOME_DEG]
    mujoco.mj_forward(model, data)

    scene = trimesh.Scene()
    added = 0
    for gid in range(model.ngeom):
        if model.geom_type[gid] != mujoco.mjtGeom.mjGEOM_MESH:
            continue
        mid = int(model.geom_dataid[gid])
        vaddr = int(model.mesh_vertadr[mid])
        vnum = int(model.mesh_vertnum[mid])
        faddr = int(model.mesh_faceadr[mid])
        fnum = int(model.mesh_facenum[mid])
        vertices = np.array(model.mesh_vert[vaddr:vaddr + vnum], dtype=np.float64)
        faces = np.array(model.mesh_face[faddr:faddr + fnum], dtype=np.int64)
        transform = np.eye(4)
        transform[:3, :3] = quat_to_matrix(np.array(data.geom_xquat[gid]))[:3, :3]
        transform[:3, 3] = np.array(data.geom_xpos[gid])
        mesh = trimesh.Trimesh(vertices=vertices, faces=faces, process=False)
        mesh.apply_transform(transform)
        scene.add_geometry(mesh, geom_name=f"geom{gid}")
        added += 1

    OUT.parent.mkdir(parents=True, exist_ok=True)
    scene.export(OUT)
    print(f"exported {added} meshes -> {OUT} ({OUT.stat().st_size} bytes)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
