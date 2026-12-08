# assets/mjcf

由官方 `elfin5_l` URDF 生成（`elfin_model@84baf18`）：

- `huayan_e05_lpro.xml`：6 关节 + 6 个 position actuator（2 ms 步长）；
- `scene.xml`：机器人 + 地面 + 顶光 + overview 相机（由 `scripts/build_scene.py` 生成）。

加载自检：

```bash
python -m robots_huayan_e05_lpro.main sim-check
MUJOCO_GL=egl python scripts/sim_sweep.py --mode safe
```

注意：mesh 原件不入库，运行前需按 `assets/README.md` 放置 `assets/meshes/elfin5_l/*.STL`。
