# huayan_e05_lpro 验收报告

## 结论

总体状态：**blocked**

说明：无 `✗`；第 10、11 项因平台 `forge_runtime` 未在本机可用记为 `○`，第 13 项 VR 按现场决定留空，第 15 项因 GitHub 仓库/PR 未创建记为 `○`。

> 目标包：`robots/huayan_e05_lpro`。本仓库是 standalone adapter repo（与 `adapter-robot-zerith-h1-pro` 同构），
> 仓库根即该包的根；验收时在工作区建立 `robots/huayan_e05_lpro -> adapter-robot-HUAYAN-E05-Lpro` 映射后检查。

## 路径结构验证

目标路径：`robots/huayan_e05_lpro`

- [✓] `README.md`：存在（13 节）
- [✓] `assets/urdf`：`elfin5_l.urdf` + 原始 xacro（厂商原件本地）
- [✓] `assets/mjcf`：`huayan_e05_lpro.xml`、`scene.xml`
- [✓] `assets/glb`：`huayan_e05_lpro.glb`（4,187,596 B，7 nodes / 7 meshes）
- [✓] `assets/meshes`：`elfin5_l/*.STL`（8 个）
- [✓] `config/robot.example.yaml`：存在（无真实 IP/序列号）
- [✓] `config/vr.example.yaml`：存在
- [✓] `config/calibration`：存在（README）
- [✓] `examples/01_sdk_tests`：存在
- [✓] `examples/02_dora_tests`：存在（含 standard contract、hardware_minimal）
- [✓] `examples/03_workflows/sim_basic_motion`：存在
- [✓] `examples/03_workflows/real_basic_motion`：存在
- [✓] `examples/03_workflows/homomorphic_control`：存在（单臂，`-`）
- [✓] `examples/03_workflows/vr_teleoperation`：存在（未接 VR）
- [✓] `src/robots_huayan_e05_lpro`：存在（driver/ipc/dora_node/mdh/urdf_fk 等）
- [✓] `scripts`：存在（含 `sim_sweep.py`、`render_sim_sweep.py`、`joint_direction_check.py` 等）

结论：**pass**（`robots/huayan_e05_lpro` 映射到本仓库根）

## 逐项验收

1. [✓] 厂商资料和资产文件已归档。原因/证据：官方 `elfin_model@84baf18` 的 URDF + 8 个 STL 已归档，`assets/README.md`、`assets/SHA256SUMS` 记录来源/commit/校验和；厂商原件按手册不入库；GLB 已生成。
2. [✓] joint 数量、名称、顺序、单位、限位、零位、正方向已记录。原因/证据：`docs/joint_table.md`（6 关节、顺序、限位、零位、正方向 §6）；6 轴 +1° 实测 + 录像 `recordings/real/2026-12-08_huayan_e05_lpro_joint_directions/top.mp4`。
3. [✓] SDK 最小测试可读取状态。原因/证据：`examples/01_sdk_tests/validation_output/read_state.jsonl`（3 帧，2026-12-07）。
4. [✓] SDK 最小测试可安全下发单关节动作。原因/证据：J1 +1° @5°/s 后回 home；`move_single_joint.jsonl` + `recordings/real/2026-12-07_huayan_e05_lpro_single_joint/top.mp4`。
5. [-] 末端执行器可控制。原因/证据：本台无夹爪（按摩工具 + 坤维六维力），`gripper_open_close.py` 明确返回不适用。
6. [✓] 仿真模型可加载，joint 顺序和运动方向正确。原因/证据：`assets/mjcf/scene.xml` MuJoCo 4.1 加载成功，`joint1..6`；URDF FK 对真机 TCP 误差约 0.2 mm。
7. [✓] 仿真中所有 joint 可完成最小角度、最大角度、归零测试。原因/证据：`validation_output/sim_sweep_safe.jsonl`（±5° 18/18，无自碰撞/NaN）+ `sim_sweep_full.jsonl`（全限位；J5 ±2.56 rad 约 7.7 mm 网格重叠，已记风险）；视频 `recordings/sim/2026-12-08_sim_safe_sweep/overview.mp4`（1311 帧）。
8. [✓] 真机中所有 joint 可完成安全范围内的最小角度、最大角度、归零测试。原因/证据：`real_sweep.jsonl`（18/18，±5°、5°/s）+ `recordings/real/2026-12-07_huayan_e05_lpro_sweep/top.mp4`（679 帧）；单相机现场，腕部两路 N/A。
9. [✓] Forge robot driver 可稳定读取状态并下发动作。原因/证据：标准 Forge 节点（`tick`/`command` → `joint_state`）真机复跑 338 帧 / 4 命令，0 失败；日志 `examples/02_dora_tests/validation_output/dora1_forge_contract_real_rerun.log`。
10. [○] Dora 节点测试通过。原因/证据：DSH dora1 1.0.1 本地已跑通（fake 18/18；真机 223/223，23 动作）；但平台 `forge_runtime` 未在本机验证（`uv run --project ...` 未执行），故记阻塞。
11. [○] 仿真 workflow 和真机 workflow 均可运行。原因/证据：本地真机 Forge workflow 1618 帧 / 23 命令（视频 1406 帧）、仿真 Dora workflow 2074 帧 / 21 动作；但平台 `forge_runtime` 口径未复跑，故记阻塞。
12. [-] 同构控制在仿真和真机中姿态一致。原因/证据：单臂，无主从两台；按手册记 `-`。
13. [○] VR 遥操作在仿真和真机中方向、缩放、末端姿态符合预期。原因/证据：现场决定 VR 留空；`config/vr.example.yaml` 保留，`rotation/scale` 记 N/A。
14. [✓] MDH、rotation、scale、tee 已记录来源、标定方法和验证结果。原因/证据：`docs/mdh.md` 记录 modified-DH 表（URDF 推导）、来源 `elfin_model@84baf18`、验证 0.000029 mm / 0.0024 mdeg；`t_ee = 0.1565 m`；rotation/scale 仅 VR 需要，N/A。
15. [○] 所有资产、代码、配置、参数和示例均已提交并记录使用方式。原因/证据：本地 git 已提交（分支 `feat/huayan-e05-lpro-adapter`，17 tests）；GLB 已生成；但 GitHub 上游仓库/PR 尚未创建，故记阻塞。

## 失败 / 阻塞项

- 第 10、11 项：平台 `forge_runtime` 路径/权限未提供，官方口径的 `uv run --project ... dora build/run` 未执行。
- 第 13 项：VR 未接入，按现场决定留空。
- 第 15 项：`PhyAgentOS/adapter-robot-HUAYAN-E05-Lpro` 尚未创建，fork/PR 未完成。

## 已执行验证

- 路径结构验证：`robots/huayan_e05_lpro` 16 项必需路径全部存在。
- MuJoCo load：`MjModel.from_xml_path('assets/mjcf/scene.xml')` 成功（6 关节、6 actuator）。
- GLB check：`huayan_e05_lpro.glb`，4,187,596 B，7 nodes / 7 meshes / 1 scene。
- Stability check：`--seconds 30 --amplitude 0.2`，15000 步，无 NaN/Inf。
- Dora build/run：本地 dora1 1.0.1 已跑通 fake/real/hardware_minimal/sim workflow；平台 `forge_runtime` 未执行。
- SDK / 真机：使能、单关节、全关节 ±5° 扫掠、连续轨迹、标准 Forge 节点、逐轴 +1° 方向均已执行并留证。

## 风险与后续

- 控制器在 2026-12-08 11:16 出现 CPS 读超时（39503），恢复后已复跑成功；建议现场关注控制器会话稳定性。
- URDF 全限位下 J5 ±2.56 rad 有约 7.7 mm 网格重叠；真机仅使用 ±5° 安全范围。
- 仿真 position actuator `kp=300` 跟踪误差较大（J4 约 0.7 rad），仅用于 workflow 验证，高保真需调参。
- 待平台提供 `forge_runtime` 后复跑第 10/11 项，并生成验收截图。
