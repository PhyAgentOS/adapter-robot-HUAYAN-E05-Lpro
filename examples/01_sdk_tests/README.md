# 01_sdk_tests — SDK 最小测试（不依赖 Dora）

先安装厂商 CPS/HRIF SDK 并设置 `HUAYAN_SDK_PATH`，再按顺序执行：

```bash
export HUAYAN_SDK_PATH=/path/to/HuayanRobot        # 含 CPS.py
export HUAYAN_IP=192.168.156.2 HUAYAN_PORT=10003   # 真机地址
PYTHONPATH=src python examples/01_sdk_tests/read_state.py --count 3
PYTHONPATH=src python examples/01_sdk_tests/move_single_joint.py --joint 1 --delta-deg 1 --execute
PYTHONPATH=src python examples/01_sdk_tests/joint_range_sweep.py --half-range 5 --speed 5 --execute
PYTHONPATH=src python examples/01_sdk_tests/move_home.py --speed 10 --execute
```

安全要求：

1. 一台臂同一时间只有一个程序连接（先停推理/网页控制台，`ss -tn | grep 10003` 确认）；
2. 动臂前有人守急停、臂周围清空；
3. 只使用收窄后的安全范围（`--half-range`，默认 ±5°，现场确认后再改）；
4. 本台无夹爪，`gripper_open_close.py` 只输出不适用（第 5 项记 `-`）。

证据写入 `validation_output/*.jsonl`。
