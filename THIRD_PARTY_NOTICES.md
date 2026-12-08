# Third-party notices

本仓库**不包含**任何厂商原始文件。以下内容需要使用者从华沿（HUAYAN ROBOTICS）合法获取后自行放置：

| 内容 | 放置位置 | 来源 | 许可 |
| --- | --- | --- | --- |
| E05-Lpro URDF / xacro | `assets/urdf/` | https://github.com/huayan-robotics/elfin_model @ `84baf18` | 仓库未声明 license；仅本地使用，不再分发 |
| STL/OBJ mesh 与贴图 | `assets/meshes/` | 华沿官方 | 以厂商许可为准 |
| 产品手册 / SDK 文档 | 不入库，仅在 `assets/README.md` 记录链接 | 华沿官方 | 以厂商许可为准 |
| HuayanRobot CPS/HRIF Python SDK（`CPS.py`） | 不入库；通过 `HUAYAN_SDK_PATH` 指向本地安装 | 华沿官方（CPS V1.1.x） | 以厂商许可为准 |

`assets/mjcf/` 与 `assets/glb/` 下的文件应由本仓库 `scripts/urdf_to_mjcf.py`、`scripts/mjcf_to_glb.py`
从厂商 URDF 生成后再入库；本版本因尚未拿到厂商 URDF，未生成。

本仓库自身代码以 MIT 许可发布，见 `LICENSE`。
