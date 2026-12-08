# sim_basic_motion

仿真安全扫掠：每个关节走「最小 / 回零 / 最大」，再回 `HOME`，打开碰撞检查。

当前缺 `assets/mjcf/huayan_e05_lpro.xml`（厂商 URDF 未提供），因此只能离线跑动作计划。

```bash
python examples/03_workflows/sim_basic_motion/offline_sweep.py
```

拿到 URDF 后：

```bash
uv run --with mujoco python scripts/urdf_to_mjcf.py
uv run --project ../../../../../../forge_runtime dora build dataflow.test_action_source.yaml --uv
uv run --project ../../../../../../forge_runtime dora run dataflow.test_action_source.yaml --uv
```
