# real_basic_motion

真机安全扫掠：与仿真**同一份动作程序、同一个收窄安全范围**，只换设备配置。

现场执行前：

1. 确认 `HUAYAN_IP`、`HUAYAN_SDK_PATH`；
2. 确认现场安全范围（默认 ±5°，由现场负责人签字）；
3. 有人守急停、臂周围清空；
4. 录像三路：顶视 + 左右腕部相机，存
   `recordings/real/<日期>_huayan_e05_lpro_sweep/{top,wrist_left,wrist_right}.mp4`。

```bash
PYTHONPATH=src python examples/01_sdk_tests/joint_range_sweep.py --half-range 5 --speed 5 --execute
```

结果写 `validation_output/real_sweep.jsonl`（由 `joint_range_sweep.py` 生成）。
当前状态：**待现场授权**。
