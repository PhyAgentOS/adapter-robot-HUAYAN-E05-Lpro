# assets — 厂商资料归档说明

## 需要归档的原件

| 文件 | 必需 | 说明 |
| --- | --- | --- |
| `assets/urdf/huayan_e05_lpro.urdf` | 是 | 华沿 E05-Lpro 官方 URDF（含 6 轴运动链与末端法兰） |
| `assets/urdf/huayan_e05_lpro.xacro` | 可选 | 若厂商以 xacro 发布 |
| `assets/meshes/*.STL` | 是 | 与 URDF 配套的 mesh |
| `assets/mjcf/huayan_e05_lpro.xml` | 生成 | 由 `scripts/urdf_to_mjcf.py` 从 URDF 生成 |
| `assets/mjcf/scene.xml` | 生成 | 由 `scripts/build_scene.py` 生成 |
| `assets/glb/huayan_e05_lpro.glb` | 生成 | 由 `scripts/mjcf_to_glb.py` 生成 |

## 放置步骤

1. 从华沿官方渠道获取 E05-Lpro 的 URDF、mesh、产品手册、SDK 文档与通信协议。
2. 把 URDF 放到 `assets/urdf/`，mesh 放到 `assets/meshes/`，保持 URDF 内的相对路径可用。
3. 生成校验和：
   ```bash
   sha256sum assets/urdf/*.urdf assets/meshes/* > assets/SHA256SUMS
   ```
4. 在 `assets/SHA256SUMS` 顶部记录厂商版本号、获取日期、来源链接。
5. **厂商原件本身不入库**（授权与体积原因）；仓库只提交 `assets/README.md`、
   `assets/SHA256SUMS` 和生成脚本产物（MJCF/GLB）。

## 当前状态（2026-12-08）

官方资料已获取并验证：

| 项 | 值 |
| --- | --- |
| 来源 | https://github.com/huayan-robotics/elfin_model |
| commit | `84baf18d37eefa46b6f092c7fa1f105f81f70ecb` |
| 型号 | `elfin5_l`（对应 E05-Lpro） |
| URDF | `assets/urdf/elfin5_l.urdf`（由 xacro 去掉 include 后转换，mesh 路径改为 `../meshes/elfin5_l/`） |
| 原始 xacro | `assets/urdf/elfin5_l.urdf.xacro` |
| mesh | `assets/meshes/elfin5_l/*.STL`（8 个，共约 17 MB） |
| 校验 | `assets/SHA256SUMS` |

厂商原件**不入库**（`.gitignore` 已排除 `assets/urdf/*.urdf*` 与 `assets/meshes/**/*.STL`），
仓库只保留 `assets/README.md`、`assets/SHA256SUMS` 与生成的 `assets/mjcf/*.xml`。

FK 验证：home 关节角下 URDF FK = `[-388.82, 680.58, 397.60]` mm，
真机实测 = `[-388.80, 680.53, 397.80]` mm，误差约 **0.2 mm**。

许可证：该 GitHub 仓库未声明 license；厂商原件仅本地使用，不再分发。
