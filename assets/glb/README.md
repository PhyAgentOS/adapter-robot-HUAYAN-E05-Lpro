# assets/glb

`huayan_e05_lpro.glb`：由 `scripts/mjcf_to_glb.py` 从 `assets/mjcf/scene.xml` 在 home 位姿导出
（7 个 mesh，约 4.2 MB），用于可视化与 VR 预览。

生成：

```bash
python scripts/mjcf_to_glb.py
```

验证：

```bash
python - <<'PY'
from pathlib import Path
from pygltflib import GLTF2
p = Path("assets/glb/huayan_e05_lpro.glb")
g = GLTF2().load(str(p))
print(f"size={p.stat().st_size} nodes={len(g.nodes or [])} meshes={len(g.meshes or [])} scenes={len(g.scenes or [])}")
PY
```
