# 验证记录（证据索引）

> 本文件是 15 项验收的证据索引：每次测试写清**时间、命令、结果、证据路径**。
> 当前为本地骨架阶段，仅完成 SDK 只读验证；运动/仿真/Dora 项待现场与平台权限。

## 0. 前置条件与版本决定（Step 0）

| 项 | 当前状态 | 说明 |
| --- | --- | --- |
| GitHub 仓库 | 未创建 | 需要在 PhyAgentOS 下建 `adapter-robot-HUAYAN-E05-Lpro`，main 先有初始提交 |
| 协作者 / PR 流程 | 未确认 | 待平台（莫日根呼） |
| Forge 版本 | **Forge 2 已确认**（2026-12-08） | 采用 Forge 2 / Dora 1.0.1；本机用 dora1 1.0.1、forge-msgs 2.2 验证；待平台 `forge_runtime` 复跑 |
| `forge_runtime` 访问 | 未确认 | 影响第 10、11 项 |
| 厂商 SDK | CPS/HRIF V1.1.x（现场 HR6.5.19b） | 通过 `HUAYAN_SDK_PATH` 指向本地，不入库 |
| 厂商 URDF/mesh | **未提供** | 第 1、6、7、11、12、14 项阻塞 |
| 现场设备/急停人手 | 真机在线（192.168.156.2:10003） | 动臂项仍需现场确认 |

## 1. 环境

| 项 | 值 |
| --- | --- |
| 主机 | Linux x86_64（Ubuntu） |
| Python | 3.12 |
| 控制器 | HUAYAN E05-Lpro，HR6.5.19b，TCP 10003 |
| 工具/用户坐标系 | `TCP` / `Base` |

## 2. SDK 只读验证（第 3 项）

```bash
export HUAYAN_SDK_PATH=/home/tuoyuan/chenyongxin/embodied-massage
export HUAYAN_IP=192.168.156.2 HUAYAN_PORT=10003
PYTHONPATH=src python examples/01_sdk_tests/read_state.py --count 3
```

- 结果：`HRIF_Connect=0`；连续 3 帧读取成功，关节/TCP/六维力稳定；
  实测：关节 `[109.470, -42.646, 57.908, -116.480, -94.047, 143.372]°`，
  TCP `[-388.818, 680.583, 397.607, 116.976, 20.704, -50.739]` mm/deg，
  六维力约 `(-1.9, 5.7, -0.6, 0.2, -0.03, 0.0)`，`enabled=true`，`override=1.0`；
- 证据：`examples/01_sdk_tests/validation_output/read_state.jsonl`

## 2.1 单关节动作（第 4 项，2026-12-07）

现场动臂授权后执行（急停可用、override=1.0、使能、无其他程序连接）：

```bash
python examples/01_sdk_tests/move_single_joint.py --joint 1 --delta-deg 1 --speed 5 --execute
python examples/01_sdk_tests/move_home.py --speed 5 --execute
```

- J1：109.470° → 110.408°（+0.938°，5°/s），随后回 `before_s1`，实测回位
  `[109.470, -42.646, 57.908, -116.480, -94.047, 143.372]°`；
- 六维力全程约 5–6 N，无异常；`enabled=true`，`override=1.0`，E-stop=0；
- 证据：`examples/01_sdk_tests/validation_output/move_single_joint.jsonl`；
- 现场录像：`recordings/real/2026-12-07_huayan_e05_lpro_single_joint/top.mp4`（1280×720，84 帧，2.8 s）。

## 2.2 全关节安全扫掠（第 8 项，2026-12-07）

现场单相机（Orbbec Femto Bolt）条件下执行并同步录像：

```bash
python scripts/record_orbbec.py --output recordings/real/2026-12-07_huayan_e05_lpro_sweep/top.mp4 --seconds 120 &
python examples/01_sdk_tests/joint_range_sweep.py --half-range 5 --speed 5 --execute
```

- 6 关节 × 3 点（home−5° / home / home+5°），共 **18/18** 完成，5 °/s；
- 结果：`examples/01_sdk_tests/validation_output/real_sweep.jsonl`；
- 视频：`recordings/real/2026-12-07_huayan_e05_lpro_sweep/top.mp4`（1280×720，679 帧，22.6 s）；
- 结束后已回 `before_s1`，`enabled=true`、`override=1.0`、E-stop=0、无控制器错误；
- **口径**：现场只有 1 台 Femto Bolt，无左右腕部相机；“三路录像”只完成 top 一路，
  左右腕部按“无腕部相机”记 N/A；按单相机现场口径，第 8 项记 `✓`。

## 2.3 Dora 节点测试（第 10 项，DSH dora1，2026-12-07）

用 DSH 自带 `dora1`（dora-cli 1.0.1）运行最小数据流：

```bash
PATH=~/.dsh/forge/support/dora1-venv/bin:$PATH \
  dora1 run examples/02_dora_tests/dataflow.yaml --stop-after 4          # fake

PATH=~/.dsh/forge/support/dora1-venv/bin:$PATH \
HUAYAN_SDK_PATH=/path/to/HuayanRobot HUAYAN_IP=192.168.156.2 \
  dora1 run examples/02_dora_tests/dataflow.real.yaml --stop-after 6    # real, read-only
```

- fake：18 帧发 / 18 帧收；
- real（仅状态）：28 帧发 / 28 帧收，无 Traceback / ERROR；
- real（状态 + 动作，14 s）：**68 帧发 / 68 帧收**，6 个动作全部 `ok`
  （J1 ±1°、5 °/s，序列始终回 home）；
- 日志：`examples/02_dora_tests/validation_output/dora1_real_action.log`；
- 日志：`examples/02_dora_tests/validation_output/dora1_real_run.log`；
- 限制：`proprio_state` 与 `action` 两个通道均已实测；平台 `forge_runtime` 口径见
  `docs/forge_runtime.md`（拿到路径后用 `scripts/check_forge_runtime.sh` 复跑）。

## 2.4 Dora 版真机扫掠（第 8/10 项交叉验证，2026-12-07）

用 Dora 1.x 数据流执行与 §2.2 等价的 ±5° 扫掠（动作源 → 状态/动作节点 → 打印），
并同步录制顶部相机：

```bash
PATH=~/.dsh/forge/support/dora1-venv/bin:$PATH \
HUAYAN_SDK_PATH=/path/to/HuayanRobot HUAYAN_IP=192.168.156.2 \
  dora1 run examples/02_dora_tests/dataflow.real_sweep.yaml --stop-after 45
```

- 动作：**19 个计划点**（18 个扫掠点 + 最终回 home），实际执行 **23 个**（停止前按 tick 重复 home），
  **23/23 全部 `ok`**；
- 状态：**223 帧发 / 223 帧收**；
- 视频：`recordings/real/2026-12-07_huayan_e05_lpro_dora_sweep/top.mp4`（1280×720，1406 帧 / 46.9 s）；
- 日志：`examples/02_dora_tests/validation_output/dora1_real_sweep.log`；
- 结束：`before_s1`，`enabled=true`，`override=1.0`，E-stop=0，error=0。

## 2.5 Dora 连续轨迹（真机，2026-12-07）

用 Dora 数据流做一次小范围连续直线轨迹：Base +Z 1 mm × 20 步（上升 20 mm），再 −1 mm × 20 步（回原高），
每步由动作源在收到上一步结果后再发（握手，避免丢步）。

- 结果：**40/40 步全部 `ok`**，0 失败；
- 状态：122 帧发 / 122 帧收；
- 轨迹：起点 z≈397.46 mm，终点 z≈397.93 mm（净 +0.47 mm），X/Y/姿态基本不变；
- 视频：`recordings/real/2026-12-07_huayan_e05_lpro_trajectory/top.mp4`（1280×720，804 帧 / 26.8 s）；
- 日志：`examples/02_dora_tests/validation_output/dora1_real_trajectory.log`；
- 结束：`enabled=true`，`override=1.0`，E-stop=0，error=0。

## 2.6 官方 URDF / MJCF / 仿真（2026-12-08）

获取官方 `elfin_model`（commit `84baf18`）的 `elfin5_l` URDF 与 8 个 STL 后：

- **FK 对真机验证**：home 位 URDF FK `[-388.82, 680.58, 397.60]` mm，实测
  `[-388.80, 680.53, 397.80]` mm，误差约 **0.2 mm**；
- **MJCF**：`assets/mjcf/huayan_e05_lpro.xml`（6 关节 + 6 个 position actuator，2 ms 步长）；
- **场景**：`assets/mjcf/scene.xml`（地面 + 顶光 + overview 相机）；
- **加载自检**：`python -m robots_huayan_e05_lpro.main sim-check` → 6/6 关节齐全；
- **稳定性**：`scripts/huayan_e05_lpro_stability_check.py --seconds 5 --amplitude 0.2` → 无 NaN/Inf；
- **仿真扫掠**：
  - 安全范围 ±5°：`validation_output/sim_sweep_safe.jsonl`，18/18，无自碰撞、无 NaN；
  - URDF 全限位：`validation_output/sim_sweep_full.jsonl`，J5 ±2.56 rad 出现约 7.7 mm 网格重叠
    （已作为风险记录，真机不使用该极限）；
- **仿真视频**：`recordings/sim/2026-12-08_sim_safe_sweep/overview.mp4`
  （640×480，1311 帧 / 43.7 s，安全范围扫掠）。

## 2.7 标准 Forge 机器人节点（第 9 项，2026-12-08）

按已验收的 `adapter-robot-zerith-h1-pro` 合同改造：

- 节点输入：`tick`、`command`（`forge_msgs.JointCommand` Arrow）；
- 节点输出：`joint_state`（`forge_msgs.JointState` Arrow）；
- 平台 `task_robot` 负责 `action → command`、`joint_state → proprio_state`；
- 配置：`config/task_robot.yaml`（6 关节、`actuator_order`、`joint_to_actuator`）；
- 示例：`examples/02_dora_tests/hardware_minimal/dataflow.yaml`。

结果：

| 模式 | 结果 |
| --- | --- |
| fake | **265 帧 `joint_state` / 3 个命令**，节点正常退出 |
| real（11:22 复跑） | ✓ **338 帧 `joint_state` / 4 个命令**，无失败；日志 `dora1_forge_contract_real_rerun.log` |

首次真机尝试（2026-12-08 11:16）失败，现场状态：

- TCP `192.168.156.2:10003` 可连接；
- ICMP ping 100% 丢包（ICMP 可能被策略阻断，仅作参考）；
- CPS 读状态超时，`[Errno 9] Bad file descriptor`；
- 无其他进程占用 10003。

判断：控制器侧会话/服务异常。控制器恢复后（11:22）重新使能、override 设为 1.0，
复跑标准节点成功：338 帧 / 4 个命令，结束后回 `home`，无失败。复跑命令：

```bash
DORA_PYTHON=$PWD/.venv/bin/python \
HUAYAN_SDK_PATH=/path/to/HuayanRobot HUAYAN_IP=192.168.156.2 \
  dora1 run examples/02_dora_tests/hardware_minimal/dataflow.yaml --stop-after 8
```

## 2.8 逐轴正方向（第 2 项，2026-12-08）

逐轴 +1°、回 home，并同步录制顶部相机：

```bash
python scripts/joint_direction_check.py --delta-deg 1 --speed 5
```

- 6/6 关节完成，结束回 `home`，`enabled=true`、`override=1.0`、E-stop=0；
- 证据：`examples/01_sdk_tests/validation_output/joint_directions.jsonl`、
  `joint_directions.log`；
- 视频：`recordings/real/2026-12-08_huayan_e05_lpro_joint_directions/top.mp4`
  （1280×720，305 帧 / 10.2 s）；
- 各轴 TCP 变化见 `docs/joint_table.md` §6；J6 为纯姿态旋转（位置不变）。

## 2.9 真机 Forge workflow（第 11 项，2026-12-08）

标准 Forge 节点 + 18 点 ±5° 扫掠命令源 + 顶部录像：

```bash
DORA_PYTHON=$PWD/.venv/bin/python \
HUAYAN_SDK_PATH=/path/to/HuayanRobot HUAYAN_IP=192.168.156.2 \
  dora1 run examples/03_workflows/real_basic_motion/dataflow.real.yaml --stop-after 45
```

- **1618 帧 `joint_state` / 23 个命令**，0 失败；
- 结束回 `home`，`enabled=true`、`override=1.0`、E-stop=0；
- 日志：`examples/03_workflows/real_basic_motion/validation_output/forge_sweep.log`；
- 视频：`recordings/real/2026-12-08_huayan_e05_lpro_forge_sweep/top.mp4`
  （1280×720，1406 帧 / 46.9 s）。

## 2.10 仿真 Dora workflow（第 11 项，2026-12-08）

```bash
DORA_PYTHON=$PWD/.venv/bin/python \
  dora1 run examples/03_workflows/sim_basic_motion/dataflow.sim.yaml --stop-after 42
```

- `test_action_source → mujoco → state_print`；
- **2075 个物理 tick / 2074 帧状态 / 21 个动作**，无 Traceback；
- 日志：`examples/03_workflows/sim_basic_motion/validation_output/sim_workflow_dora.log`；
- 限制：position actuator `kp=300` 在重力下跟踪误差较大（J4 约 0.7 rad），
  只证明 workflow 可运行；高保真跟踪需要调 kp/kv 或加补偿。

## 3. 尚未执行（需现场确认后补）

| 项 | 命令（确认后执行） | 证据路径 |
| --- | --- | --- |
| 第 4 项 单关节动作 | 已执行（见 §2.1） | `examples/01_sdk_tests/validation_output/move_single_joint.jsonl` |
| 第 5 项 末端 | 不适用（无夹爪） | `gripper_open_close.py` 输出 `-` |
| 第 8 项 真机扫掠 | 已执行（见 §2.2） | `real_sweep.jsonl` + top 视频；腕部两路缺失 |
| 第 9 项 driver | `pytest -q` | 单元测试报告 |
| 第 10 项 Dora | 见 `examples/02_dora_tests/README.md` | 收发帧日志 |
| 第 11 项 workflow | 见 `examples/03_workflows/` | workflow 日志 |
| 第 12 项 同构 | 单臂，记 `-` | 报告说明 |
| 第 13/14 项 VR/MDH | 未接 VR；MDH 缺 URDF | 报告说明 |

## 4. 安全记录

- 2026-12-07：真机使能、Base −Z 50 mm、复位 `before_s1`；均在 5–30 mm/s 低速、有人值守下完成，
  六维力全程稳定（约 4.9 N），无接触异常。
- 所有自动动作只使用收窄后的现场安全范围；未下发 URDF 硬极限。
