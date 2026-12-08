# homomorphic_control — 同构控制（第 12 项）

> 本现场 E05-Lpro 为**单臂**，没有主从两台同型号，按手册第 12 项记 **`-`（不适用）**，
> 不伪造 ✓。若以后增加第二台，再启用本目录。

保留的文件：

| 文件 | 作用 |
| --- | --- |
| `dataflow.fake.yaml` / `dataflow.sim.yaml` / `dataflow.real.yaml` | 三份骨架（未验证） |
| `master_trajectory.py` | 生成主臂轨迹 JSONL |
| `safety_clip.py` | 关节限位裁剪（纯函数，单测覆盖） |
| `state_recorder.py` | 记录从臂状态 JSONL |
| `compare_homomorphic.py` | 主从误差比对（纯函数，单测覆盖） |
| `sim_viewer.py` | 仿真查看器占位 |

判定标准（有第二台时）：同一段主臂动作，从臂与仿真**关节角同号、姿态一致**；
记录跟随延迟与稳态误差，输出 `validation_output/homomorphic_{sim,real,fake}_summary.json`。
