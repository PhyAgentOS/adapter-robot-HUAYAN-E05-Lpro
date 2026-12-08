## 概要

接入华沿（HUAYAN）E05-Lpro / Elfin-Pro 6 轴单臂作为 PhyAgentOS Forge 机器人适配器。

- 官方型号：`elfin5_l`，6 轴、950 mm、4 kg、单臂（`box_id=0`, `rbt_id=0`）
- 控制：华沿 CPS/HRIF 以太网 SDK，控制器 `10003`
- 末端：按摩工具 + 坤维六维力传感器（**无夹爪**）
- 现场相机：**仅 1 台顶部 Orbbec Femto Bolt**，无腕部相机
- 目标 Forge：Forge 2 / Dora 1.0.1（待平台最终确认）

## 验收结论

`blocked`（详见 `docs/acceptance_report.md`）

| # | 项 | 状态 |
| --- | --- | --- |
| 1 | 厂商资料归档 | ✓ |
| 2 | 关节表 | ○（零位/逐轴方向待现场确认） |
| 3 | SDK 读状态 | ✓ |
| 4 | 单关节动作 | ✓ |
| 5 | 末端执行器 | -（无夹爪） |
| 6 | 仿真模型加载 | ✓ |
| 7 | 仿真扫掠 | ✓（安全范围；全限位 J5 有 7.7 mm 网格重叠，风险已记） |
| 8 | 真机扫掠 | ✓（18/18，单相机 top 视频） |
| 9 | Forge driver | ○（标准节点已实现，fake 通过；真机待控制器恢复后复跑） |
| 10 | Dora 节点测试 | ✓（DSH dora1；平台 forge_runtime 待复跑） |
| 11 | 仿真/真机 workflow | ○（真机 workflow 已通；仿真 workflow 待 forge_runtime） |
| 12 | 同构控制 | -（单臂） |
| 13 | VR | ○（按现场决定留空） |
| 14 | MDH/tee | ✓（MDH 由 URDF 推导，0.000029 mm） |
| 15 | 提交与记录 | ○（本 PR） |

## 证据

- SDK 只读：`examples/01_sdk_tests/validation_output/read_state.jsonl`
- 单关节：`examples/01_sdk_tests/validation_output/move_single_joint.jsonl`
  + `recordings/real/2026-12-07_huayan_e05_lpro_single_joint/top.mp4`
- 真机扫掠：`examples/01_sdk_tests/validation_output/real_sweep.jsonl`
  + `recordings/real/2026-12-07_huayan_e05_lpro_sweep/top.mp4`（679 帧）
- Dora 真机：`examples/02_dora_tests/validation_output/dora1_real_*.log`
- 仿真扫掠：`validation_output/sim_sweep_safe.jsonl`
  + `recordings/sim/2026-12-08_sim_safe_sweep/overview.mp4`（1311 帧）
- URDF FK 对真机：0.2 mm
- MDH FK 对 URDF：0.000029 mm / 0.0024 mdeg

## 风险 / 已知限制

1. 控制器在 2026-12-08 11:16 出现 CPS 读超时（`39503`），真机标准节点复跑被阻断，未下发动作；需现场恢复控制器后复跑第 9 项。
2. URDF 全限位下 J5 ±2.56 rad 有约 7.7 mm 网格重叠；真机只用 ±5° 安全范围。
3. 单相机现场：第 8 项腕部两路记 N/A。
4. 平台 `forge_runtime` 未在本机验证；见 `docs/forge_runtime.md`。
5. VR 按现场决定留空，`rotation/scale` 记 N/A。

## 运行

```bash
pytest -q
python -m robots_huayan_e05_lpro.main --fake read-state
python -m robots_huayan_e05_lpro.main --fake sim-check
DORA_PYTHON=$PWD/.venv/bin/python HUAYAN_FAKE=1 \
  dora1 run examples/02_dora_tests/hardware_minimal/dataflow.yaml --stop-after 8
```
