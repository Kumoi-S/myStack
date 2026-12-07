# pstack · Codex，无云端 worker

目标：交付一棵在 Codex 本地执行的 pstack agent/skill 树，产物写在本目录的 `output/`。云端 worker 不在目标内；原有需要持续观察的流程不能靠删掉调用来冒充完成。

## 来源和步骤

下列 `processing/` 和 `output/` 路径以本 release 目录为基准。验收记录写到 `processing/verification/<阶段>/`，不混入中间产物树。

- 来源：[`sources/cursor-plugins`](../../sources/cursor-plugins/) 在当前仓库提交固定的检出。
- [提取](../../stages/pstack/extract/requirements.md)：读取上述上游，提取 pstack agent/skill 和四个选定的 Cursor Team Kit Skill，写到 [`processing/extract/`](processing/extract/)。
- [路径约定](../../stages/pstack/agent-conventions/requirements.md)：读取 `processing/extract/`，写统一工作路径的树到 [`processing/agent-conventions/`](processing/agent-conventions/)。
- [本地 PR 回退](../../stages/pstack/local-pr-fallback/requirements.md)：读取 `processing/agent-conventions/`，写含独立 PR 技能及本地回退的树到 [`processing/local-pr-fallback/`](processing/local-pr-fallback/)。
- [Codex 触发元数据](../../stages/pstack/codex-skill-invocation/requirements.md)：读取 `processing/local-pr-fallback/`，写带 Codex 显式触发元数据的树到 [`processing/codex-skill-invocation/`](processing/codex-skill-invocation/)。它不是 release 产物。
- [云端 worker 改本地](../../stages/pstack/local-worker-fallback/requirements.md)：读取 `processing/codex-skill-invocation/`，将候选树写到 `processing/local-worker-fallback/`，验收证据写到 `processing/verification/local-worker-fallback/`。本阶段尚未运行，不能将输入树或候选树当成交付物

## 已知缺口（不作为可执行步骤派发）

- [Codex 命名映射](../../stages/pstack/codex-naming-map/requirements.md)：尚未完成，不在本次编排执行。启用后，映射稿和审查记录放 `processing/codex-naming-map/`，批准后物化的树写到其中单独的 `tree/`。
- 定时任务、事件唤醒：两项各自尚无可执行、已验证的阶段。

## 最终 check

按 [pstack 交付检查](../../stages/pstack/check/requirements.md) 只读验收。核对上述阶段结论、目标能力和本目录 `output/`。报告每个未实现、未验证或缺产物的必需项及其下一步。存在任一问题就停，不把中间树安装或标成可交付；不改产物，也不替代阶段内检查。
