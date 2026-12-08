# scripts

| 脚本 | 作用 | 前提 |
| --- | --- | --- |
| `urdf_to_mjcf.py` | 厂商 URDF → `assets/mjcf/huayan_e05_lpro.xml` | 厂商 URDF + mujoco |
| `mjcf_to_glb.py` | MJCF → `assets/glb/huayan_e05_lpro.glb` | MJCF + mujoco/trimesh |
| `build_scene.py` | 生成 `assets/mjcf/scene.xml`（地面/台面/相机位） | 机器人 MJCF |
| `urdf_to_mdh.py` | 从 URDF 导出关节链与 MDH 初值 | 厂商 URDF |
| `huayan_e05_lpro_stability_check.py` | 仿真稳定性检查（30 s，无 NaN/QACC 异常） | MJCF |
| `sim_sweep.py` | 仿真关节扫掠（`--mode safe/full`，碰撞统计） | MJCF |
| `render_sim_sweep.py` | 仿真扫掠视频（EGL 离屏渲染 + ffmpeg） | MJCF |
| `record_orbbec.py` | 单路 Orbbec 相机录像 | pyorbbecsdk |
| `record_cameras.py` | 三路相机录像（骨架） | 相机 + opencv |
| `record_orbbec.py` | 单路 Orbbec 彩色录像（已实测） | `pyorbbecsdk` + opencv |

所有脚本在缺少输入时都会以 **exit 2 + 明确原因** 退出，不会生成假数据。
