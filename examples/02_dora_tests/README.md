# 02_dora_tests — Dora 节点测试（第 10 项）

本目录现在是**可运行的 Dora 1.x 数据流**，用 DSH 自带的 `dora1`（dora-cli 1.0.1）在本地跑通；
平台 `forge_runtime` 版本仍待确认（两者不冲突，正式验收以平台口径为准）。

## 运行

假设备（无硬件）：

```bash
cd <repo>
PATH=~/.dsh/forge/support/dora1-venv/bin:$PATH \
  dora1 run examples/02_dora_tests/dataflow.yaml --stop-after 4
```

真机（状态 + 小动作）：

```bash
PATH=~/.dsh/forge/support/dora1-venv/bin:$PATH \
HUAYAN_SDK_PATH=/path/to/HuayanRobot HUAYAN_IP=192.168.156.2 \
  dora1 run examples/02_dora_tests/dataflow.real.yaml --stop-after 6
```

节点：`huayan_state`（读 CPS，200 ms tick，发布 `proprio_state`）+ `state_print`（计数打印）。

## 已实测（2026-12-07）

| 流程 | 结果 |
| --- | --- |
| fake | 18 帧发 / 18 帧收，4 s，无报错 |
| real（仅状态，6 s） | 28 帧发 / 28 帧收，无报错 |
| real（状态 + 动作，14 s） | 68 帧发 / 68 帧收；6 个动作全部 `ok`（J1 ±1° @5°/s） |
| real 扫掠（45 s） | 223 帧发 / 223 帧收；23 个动作全部 `ok`（±5° 扫掠 + 回 home）；视频 1406 帧 |
| real 连续轨迹（25 s） | 40/40 步全部 `ok`（+20 mm / −20 mm，1 mm 步长）；122 帧状态；视频 804 帧 |

日志：`validation_output/dora1_real_run.log`、`dora1_real_action.log`、`dora1_real_sweep.log`；
扫掠视频：`recordings/real/2026-12-07_huayan_e05_lpro_dora_sweep/top.mp4`。

## 仍待补

- `action` 通道已纳入并实测（见上表），动作序列为 J1 ±1°、5 °/s，始终回 home；
- 平台 `forge_runtime` + `uv run --project ...` 口径未验证；见 `docs/forge_runtime.md` 与
  `scripts/check_forge_runtime.sh`。当前证据是 DSH 自带 dora1（1.0.1）。
- 节点启动器 `node_python.sh` 读取 `DORA_PYTHON`，可指向 `forge_runtime` 的 Python。
