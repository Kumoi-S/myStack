# pstack · Codex，无云端 worker

目标：交付一棵在 Codex 本地执行的 pstack agent/skill 树，产物写在本目录的 `output/`。云端 worker 不在目标内；原有需要持续观察的流程不能靠删掉调用来冒充完成。

## 来源和步骤

- 来源：[`sources/cursor-plugins`](../../sources/cursor-plugins/) 在当前仓库提交固定的检出。
- [提取](../../stages/pstack/extract/requirements.md)：读取上述上游，产出原始 agent/skill 树。
- [路径约定](../../stages/pstack/agent-conventions/requirements.md)：读取提取的树，产出统一工作路径的树。
- [本地 PR 回退](../../stages/pstack/local-pr-fallback/requirements.md)：读取路径调整后的树，产出含独立 PR 技能及本地回退的树。
- [Codex 触发元数据](../../stages/pstack/codex-skill-invocation/requirements.md)：读取 PR 调整后的树，产出带 Codex 显式触发元数据的中间树。它不是 release 产物。

## 已知缺口（不作为可执行步骤派发）

- [Codex 命名映射](../../stages/pstack/codex-naming-map/requirements.md)：已迁移起稿、写法审查、完备性审查和人工门要求；尚无这个范围的已审定映射及物化产物。旧的[全量适配稿](reference/cursor-codex.md)仅供取证，不按它执行。
- 云端 worker 的调用点尚未适配为本地执行；需要保留工作隔离与独立验收。不开通云端 Agent 本身不算此 release 的缺口。
- 定时任务、事件唤醒：两项各自尚无可执行、已验证的阶段。

## 最终 check

按 [pstack 交付检查](../../stages/pstack/check/requirements.md) 只读验收。核对上述阶段结论、目标能力和本目录 `output/`。报告每个未实现、未验证或缺产物的必需项及其下一步。存在任一问题就停，不把中间树安装或标成可交付；不改产物，也不替代阶段内检查。
