# adapter-robot-HUAYAN-E05-Lpro

PhyAgentOS / Forge robot adapter for the HUAYAN E05-Lpro (Elfin-Pro, 6-axis, 950 mm, single arm).

> Local skeleton built from the "华沿机械臂接入 PhyAgentOS 执行手册". No GitHub repo/PR yet.
> Acceptance: **blocked** — vendor URDF, Forge generation, site authorization and platform
> access are still missing. See `docs/acceptance_report.md`.

## Contents

| Section | Where |
| --- | --- |
| Model / configuration | `README_zh.md` §1, `config/robot.example.yaml` |
| Joint table | `docs/joint_table.md` |
| End effector | `README_zh.md` §4 (no gripper: massage tool + FT sensor) |
| Camera | single top Orbbec Femto Bolt; no wrist cameras |
| SDK install/connect | `README_zh.md` §5 |
| SDK tests | `examples/01_sdk_tests/` |
| Dora tests | `examples/02_dora_tests/` |
| Simulation | `examples/03_workflows/sim_basic_motion/` |
| Real machine | `examples/03_workflows/real_basic_motion/` |
| Homomorphic / VR | `examples/03_workflows/homomorphic_control/`, `vr_teleoperation/` |
| Safety | `README_zh.md` §12 |
| Acceptance | `docs/acceptance_report.md` |

Quick check without hardware:

```bash
python -m robots_huayan_e05_lpro.main --fake read-state
pytest -q
```
