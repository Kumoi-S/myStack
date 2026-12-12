# 编码任务与 PR 端到端验证

从仓库根目录检出固定版本的 [Coding Agent Benchmark](https://github.com/usamadar/coding-agent-benchmark)

```sh
git submodule update --init --recursive -- sources/coding-agent-benchmark
```

在本仓库显式调用 [`$verify-mystack`](../.agents/skills/verify-mystack/SKILL.md) 可以复核 `00-smoke-test`，也可以在私有测试仓库中验证 Draft PR 的创建、回读和关闭。工具用固定的加法修复做对照，结果不能用于评价编码模型

## 编码任务

从 `sources/coding-agent-benchmark/tasks/` 下的 [00-smoke-test](https://github.com/usamadar/coding-agent-benchmark/tree/6f46d7c3712164276caef3102ddc07a1310e6276/tasks/00-smoke-test) 开始。每个任务的 `prompt.md` 描述需求，`repo/` 提供起始文件。在隔离目录中修改副本，保留 `tests/` 供验收使用。上游的[运行说明](https://github.com/usamadar/coding-agent-benchmark/blob/6f46d7c3712164276caef3102ddc07a1310e6276/README.md)列出了依赖和配置

## GitHub PR

编码任务的测试结果只说明代码行为。验证 PR 流程时，在独立的私有测试仓库中操作，记录 PR 地址、提交和实际状态变化

在 myStack 根目录运行 `git config --local --get mystack.prTestRepo` 查看测试仓库。新克隆可用 `git config --local mystack.prTestRepo OWNER/REPO` 设置目标，将 `OWNER/REPO` 换成当前账号拥有的私有测试仓库全名。工具要求默认分支仅含 `README.md`，测试会另建两个临时分支

用 `gh repo view OWNER/REPO --json nameWithOwner,visibility,defaultBranchRef` 核对仓库和目标分支。调用 `gh pr` 时显式传入 `--repo OWNER/REPO`，避免把测试 PR 发到 myStack 或 benchmark 上游
