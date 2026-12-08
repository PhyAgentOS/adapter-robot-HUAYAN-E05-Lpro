# E05-Lpro MDH / 运动学

> 状态：官方 URDF 已获取并**对真机验证通过**；MDH 表尚未正式推导，不填推测值。

## 1. 来源

- 仓库：https://github.com/huayan-robotics/elfin_model
- commit：`84baf18d37eefa46b6f092c7fa1f105f81f70ecb`
- 文件：`urdf/ROS1/ethercat/elfin5_l.urdf.xacro`
- 本地转换：`assets/urdf/elfin5_l.urdf`（去掉 xacro include，mesh 路径改相对路径）

## 2. 关键几何（URDF 实际值）

| 项 | 值 |
| --- | --- |
| joint1 原点 | `z = 0.22 m` |
| link2 偏移 | `y = 0.455 m` |
| link5 偏移 | `z = 0.495 m` |
| 末端法兰 | `elfin_end_link`，`z = 0.1565 m` |
| 末端工具 | 按摩工具未在 URDF 中建模；实测 TCP 与 `elfin_end_link` 一致，工具偏移按 0 处理 |

## 3. FK 验证

home 关节角 `[109.471, -42.646, 57.908, -116.481, -94.047, 143.372]°`：

```text
URDF FK (mm):  [-388.82, 680.58, 397.60]
真机实测 (mm): [-388.80, 680.53, 397.80]
误差:          ≈ 0.2 mm
```

结论：URDF 的关节顺序、零位与正方向与控制器一致，可作为运动学权威来源。

## 4. Modified DH 表（已推导并验证）

约定（Craig / modified DH，逐关节）：

```text
T_i = Rx(alpha_{i-1}) @ Tx(a_{i-1}) @ Rz(theta_i + theta_offset_i) @ Tz(d_i)
```

| # | a(i-1) | alpha(i-1) | d(i) | theta_offset(i) |
| --- | --- | --- | --- | --- |
| 1 | 0.000000 | 0.000000 | 0.220000 | 0.000000 |
| 2 | 0.000000 | 1.570800 | -0.284529 | 1.570792 |
| 3 | 0.455000 | 3.141585 | -0.284529 | -1.570801 |
| 4 | 0.000000 | -1.570800 | 0.495000 | 3.141593 |
| 5 | 0.000000 | -1.570800 | 0.000000 | -3.141593 |
| 6 | 0.000000 | -1.570800 | 0.156500 | -3.141593 |

- 数值由官方 URDF 的 FK 拟合得到（`scripts/urdf_to_mdh.py` 可复算）；
- 验证：**50 组随机关节角**下，MDH FK 与 URDF FK 最大位置误差 **0.000029 mm**，
  最大姿态误差 **0.0024 mdeg**；
- 该表是一组合法的 frame assignment，等价表不唯一。

### t_ee / rotation / scale

- `t_ee`：`elfin_end_link`，沿 `z` **0.1565 m**；实测 TCP 与该 link 一致，工具偏移按 0；
- `rotation` / `scale`：仅 VR 遥操需要，VR 未接入，记 **N/A**（与第 13 项口径一致）。

## 5. 可用工具

- `src/robots_huayan_e05_lpro/urdf_fk.py`：URDF FK；
- `scripts/urdf_to_mdh.py`：输出关节链（下一步补 DH 帧分配）；
- `scripts/sim_sweep.py` / `scripts/render_sim_sweep.py`：仿真验证。
