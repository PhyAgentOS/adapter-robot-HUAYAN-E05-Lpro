# GitHub fork + PR 交付步骤

## 前置（平台提供）

1. `PhyAgentOS/adapter-robot-HUAYAN-E05-Lpro` 已创建，且 `main` 有一个初始提交；
2. 你的 GitHub 账号有该仓库的 fork/PR 权限；
3. 本机有 GitHub 认证（`GH_TOKEN` 或 SSH key）。

## 命令

```bash
cd adapter-robot-HUAYAN-E05-Lpro

# 1. 先确认上游存在
git ls-remote https://github.com/PhyAgentOS/adapter-robot-HUAYAN-E05-Lpro

# 2. 加 remote 并把本地历史接到上游 main
git remote add upstream https://github.com/PhyAgentOS/adapter-robot-HUAYAN-E05-Lpro.git
git fetch upstream
git rebase upstream/main        # 或 merge --allow-unrelated-histories（仅首次）
git checkout -b feat/huayan-e05-lpro-adapter

# 3. 推到自己的 fork（先在网页 Fork，或 gh repo fork）
git remote add origin git@github.com:<你的账号>/adapter-robot-HUAYAN-E05-Lpro.git
git push -u origin feat/huayan-e05-lpro-adapter

# 4. 开 PR
# 网页：PhyAgentOS/adapter-robot-HUAYAN-E05-Lpro ← <你的账号>:feat/huayan-e05-lpro-adapter
# 标题：[adapter] 华沿 E05-Lpro 接入（15 项验收）
# 描述：docs/pr_body.md 全文
```

## 当前阻塞（本机）

- 上游仓库 404（尚未创建）；
- 无 `gh`、无 `GH_TOKEN`、无可用 GitHub SSH key；
- 因此现在只能准备分支与 PR 描述，**不能真正 fork/push/开 PR**。

## 恢复后检查

```bash
git ls-remote upstream
git status
git log --oneline --max-count=3
```


## 2026-12-08 实测阻塞

上游仓库已创建（`PhyAgentOS/adapter-robot-HUAYAN-E05-Lpro`，public，main 有 README 初始提交），但：

1. **仓库是 SHA-256 object format**：初始提交是 64 位
   `fe8a5c2b5e7459e05bac9f2e5ea26f095c4cdc06242d8a6f4872cc6b955d5fda`。
   本机 `git version 2.34.1` 不支持 fetch sha256 仓库：

   ```text
   fatal: mismatched algorithms: client sha1; server sha256
   fatal: Server does not support this repository's object format
   ```

2. **本机没有 GitHub 认证**：`~/.git-credentials` 只有 `gitlab.ex-ai.cn`；
   无 `GH_TOKEN`/`GITHUB_TOKEN`；无 GitHub SSH key（`Permission denied (publickey)`）。

因此无法 fork/fetch/push/PR。

### 需要平台二选一

- **推荐**：用默认 **SHA-1** 重建仓库（`git init` 不要加 `--object-format=sha256`），
  或让 GitHub 创建默认对象格式的仓库；
- 或者把本机 git 升级到支持 SHA-256 的版本（>= 2.42/2.4x）并确认 fetch 可用。

### 还需要 GitHub 认证

- 设置 `GH_TOKEN=<有 repo 权限的 token>`，或
- 配置可用的 GitHub SSH key，并告知 GitHub 用户名。
