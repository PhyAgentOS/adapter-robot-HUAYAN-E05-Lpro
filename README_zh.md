# adapter-robot-HUAYAN-E05-Lpro

HUAYAN（华沿 / HUAYAN ROBOTICS）**E05-Lpro**（Elfin-Pro 系列，6 轴，950 mm，单臂）的
PhyAgentOS / Forge 机器人适配器。

> 目标平台：**Forge 2 / Dora 1.0.1**。
>
> 本仓库是**本地骨架**，按《华沿机械臂接入 PhyAgentOS 执行手册》建立，尚未创建 GitHub 仓库、
> 未提 PR。验收结论见 `docs/acceptance_report.md`：**blocked**（缺厂商 URDF、Forge 版本确认、
> 现场动臂授权与平台权限）。

## 1. 型号构型

| 项 | 值 |
| --- | --- |
| 品牌 | HUAYAN（华沿机器人） |
| 型号 | E05-Lpro（Elfin-Pro 系列） |
| 轴数 | 6 |
| 臂展 | 950 mm |
| 额定负载 | 4.0 kg（`HRIF_ReadMaxPayload`） |
| 结构 | 单臂（`box_id=0`, `rbt_id=0`） |
| 控制接口 | 以太网 TCP，CPS/HRIF SDK，控制器 `10003` 端口 |
| 软件版本 | HR6.5.19b（现场） |
| 末端 | 按摩工具 + 坤维六维力传感器（**无夹爪**） |
| 相机 | **仅 1 台顶部 Orbbec Femto Bolt**，无左右腕部相机 |

## 2. 资产说明

- 官方 URDF/mesh 已获取（`elfin_model@84baf18`），FK 对真机误差 0.2 mm；原件不入库，说明见 `assets/README.md`；
- `assets/SHA256SUMS` 记录原件校验和（当前为空）；
- `assets/mjcf/` 与 `assets/glb/` 由脚本从厂商 URDF 生成（当前未生成）；
- 第三方许可与来源见 `THIRD_PARTY_NOTICES.md`。

## 3. 关节表

见 `docs/joint_table.md`：数量/名称/顺序/单位/限位/零位/正方向；当前零位物理姿态与逐关节
正方向标注“待现场确认”，不伪造。

## 4. 末端

- 本台无夹爪；末端为按摩工具 + 坤维六维力传感器；
- 力/力矩经控制器 `HRIF_ReadFTCabData` 读取，单位 N / N·m；
- 验收第 5 项记 `-`（不适用）。

## 5. SDK 安装与连接

```bash
# 厂商 CPS/HRIF SDK 放在任意目录，不入库
export HUAYAN_SDK_PATH=/path/to/HuayanRobot      # 目录下含 CPS.py
export HUAYAN_IP=192.168.156.2 HUAYAN_PORT=10003
```

驱动通过 `HUAYAN_SDK_PATH` / `config/robot.example.yaml` 的 `sdk.path` 定位 `CPS.py`；
`config/robot.local.yaml`（gitignore）或环境变量保存真机地址。

## 6. SDK 测试命令

```bash
PYTHONPATH=src python examples/01_sdk_tests/read_state.py --count 3
PYTHONPATH=src python examples/01_sdk_tests/move_single_joint.py --joint 1 --delta-deg 1 --execute
PYTHONPATH=src python examples/01_sdk_tests/joint_range_sweep.py --half-range 5 --speed 5 --execute
PYTHONPATH=src python examples/01_sdk_tests/move_home.py --speed 10 --execute
```

证据写入 `examples/01_sdk_tests/validation_output/*.jsonl`。

## 7. Dora 命令

本地（DSH 自带 dora1 1.0.1，已跑通）：

```bash
DORA_PYTHON=~/.dsh/forge/support/dora1-venv/bin/python \
PATH=~/.dsh/forge/support/dora1-venv/bin:$PATH \
  dora1 run examples/02_dora_tests/dataflow.real.yaml --stop-after 14
```

平台 `forge_runtime` 口径（拿到路径后）：

```bash
export FR=/path/to/forge_runtime
bash scripts/check_forge_runtime.sh "$FR"
```

详见 `docs/forge_runtime.md`。

## 8. 仿真启动

```bash
python scripts/build_scene.py
python -m robots_huayan_e05_lpro.main sim-check
MUJOCO_GL=egl python scripts/sim_sweep.py --mode safe
MUJOCO_GL=egl python scripts/render_sim_sweep.py
```

已生成 `assets/mjcf/huayan_e05_lpro.xml` / `scene.xml`，安全范围仿真扫掠 18/18 无碰撞；
视频在 `recordings/sim/2026-12-08_sim_safe_sweep/overview.mp4`。

## 9. 真机启动

1. 确认 `HUAYAN_IP`、`HUAYAN_SDK_PATH`，一台臂只允许一个程序连接；
2. `python -m robots_huayan_e05_lpro.main --fake read-state` 先验证链路；
3. 真机只读：`python -m robots_huayan_e05_lpro.main read-state`；
4. 动作前 `enable`，并确认 override = 1.0；
5. 所有动作默认 dry-run，`--execute` 才下发；现场必须有人守急停。

## 10. 同构与 VR 启动

- 同构控制需要主从两台同型号；本现场单臂，第 12 项记 `-`，目录保留；
- VR 未接入，第 13 项记 `○`；`config/vr.example.yaml` 提供 rotation/scale/t_ee/安全边界模板；
- 启动命令待 VR 代码与平台确认后补。

## 11. VR 参数来源

- `t_ee` 已确定：`elfin_end_link` 沿 z 0.1565 m（实测 TCP 与之一致）；
- `rotation` / `scale` 仅 VR 需要，VR 未接入，记 N/A；
- MDH 表已由官方 URDF 推导并验证（`docs/mdh.md`，误差 0.000029 mm）。

## 12. 安全与急停

1. 一台臂同一时间只能有一个程序连接；测前停推理/网页控制台，`ss -tn | grep 10003` 确认；
2. **不要下使能**：无抱闸时下使能会下坠；急停/断电同理；
3. 不改控制器保存的模式与速度设置；
4. 动臂前有人守急停、臂周围清空；
5. 自动动作只用收窄后的现场安全范围（默认 ±5°，现场确认）；
6. override 低于 0.05 时驱动拒绝运动（避免 1% 速度静默爬行）。

## 13. 已知限制

- 缺厂商 URDF/mesh → 第 1、6、7、14 项阻塞；
- Forge 版本与 `forge_runtime` 权限未确认 → 第 10、11 项阻塞；
- 单臂 → 第 12 项 `-`；单顶部相机（无腕部）→ 第 8 项按单相机口径记 `✓`；VR 未接 → 第 13 项 `○`；
- 真机动作项（4、8）待现场授权；
- GitHub 仓库 / PR / 《Robots清单》未创建 → 第 15 项 `○`。
