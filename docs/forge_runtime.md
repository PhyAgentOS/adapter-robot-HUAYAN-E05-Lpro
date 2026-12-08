# 平台 `forge_runtime` 口径：要怎么做

## 1. 它是什么

`forge_runtime` 不是本仓库的一部分，而是平台侧的一个 **uv 工程**（含 Forge 框架依赖和 dora CLI）。
手册里的命令形式是：

```bash
uv run --project ../../../../../../forge_runtime dora build <dataflow.yaml> --uv
uv run --project ../../../../../../forge_runtime dora run   <dataflow.yaml> --uv
```

它和下面两个东西不是一回事：

- DSH 自带的 `~/.dsh/forge/support/bin/dora1`（本机已用于本地验证）；
- PAOS 的 `<PhyAgentOS-core>/.paos-home/.PhyAgentOS/forge_runtime`（只是节点安装目录，不是 uv 工程）。

## 2. 你需要向平台确认的事（一次性）

找 **莫日根呼** 确认并索取：

1. `forge_runtime` 的**绝对路径**（平台工作区里那个 uv 工程）；
2. 你的账号对该目录的**读/执行/写**权限；
3. 华沿 adapter 走 **Forge 1.x（dora 0.4.1）还是 Forge 2.x（dora 1.0.1）**；
4. 平台是否要求用 `dora build --uv` 构建节点，节点 Python 用哪个解释器。

把下面这段直接发给对方即可：

> 华沿 E05-Lpro adapter 已在本机用 DSH dora1 1.0.1 跑通状态+动作+扫掠。
> 现在需要按平台口径用 `forge_runtime` 复跑第 10/11 项：
> 请给一下 `forge_runtime` 路径、账号权限、以及华沿走 Forge 1 还是 2（对应 dora 0.4.1 / 1.0.1）。

## 3. 拿到路径后怎么验证

```bash
cd adapter-robot-HUAYAN-E05-Lpro
export FR=/path/to/forge_runtime

# 一键检查：目录、dora 版本、Python 依赖、离线数据流
bash scripts/check_forge_runtime.sh "$FR"
```

逐步等价命令：

```bash
uv run --project "$FR" dora --version          # 期望 dora-cli 1.0.1（Forge 2）
uv run --project "$FR" python -c "import dora, pyarrow; print('ok')"

# 用该环境的 Python 跑节点（dataflow 已改为 ./node_python.sh + DORA_PYTHON）
DORA_PYTHON="$(uv run --project "$FR" python -c 'import sys; print(sys.executable)')" \
  uv run --project "$FR" dora run examples/02_dora_tests/dataflow.yaml --stop-after 4
```

真机（只读状态 + 小动作）：

```bash
DORA_PYTHON="$(uv run --project "$FR" python -c 'import sys; print(sys.executable)')" \
HUAYAN_SDK_PATH=/path/to/HuayanRobot HUAYAN_IP=192.168.156.2 \
  uv run --project "$FR" dora run examples/02_dora_tests/dataflow.real.yaml --stop-after 14
```

## 4. 证据与验收

把以下内容补进 `docs/validation.md`：

- `uv run --project ... dora --version` 输出；
- 数据流运行日志（发/收帧数、动作结果）；
- 使用的 `forge_runtime` 路径与 Forge 版本结论。

然后：

- 第 10 项：平台口径运行通过后即可保持 `✓`；
- 第 11 项：真机 workflow 已验证；仿真 workflow 还需要 `forge_runtime` 下的 `dora build/run` 记录。

## 5. 如果平台暂时没有可用的 `forge_runtime`

可以临时在本地建一个等价 uv 工程做预演（**不能替代平台正式验收**）：

```bash
mkdir -p ~/forge_runtime && cd ~/forge_runtime
uv init --no-workspace
uv add "dora-rs-cli==1.0.1" "forge-tool>=2.1,<3" "forge-msgs>=2.2,<3" "forge-kinematics>=2.1,<3"
uv lock
cd -
bash scripts/check_forge_runtime.sh ~/forge_runtime
```

如果平台最终确定走 Forge 1.x（dora 0.4.1），节点与数据流需要按 Forge 1 合同重做，
不要用本仓库当前的 Forge 2 配置硬跑。
