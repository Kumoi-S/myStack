本项目用于维护个人 `~/.agents` 套件

- `sources/` 放上游仓库和原始素材；直接维护的个人技能在 `sources/mine/`，不经过 stage。检出后运行 `git submodule update --init --recursive`
- `stages/<套件>/<职责>/requirements.md` 是该阶段的唯一执行依据。`stages/` 只放可复用的方法（执行与验收文档、参考标准、脚本），不放运行配置、稿件、产物或验收记录。阶段按职责命名，不用目录名表示先后；写清输入、输出和执行步骤。旁边的 `verification.md` 是阶段验收依据，写清检查点、通过条件和证据，由独立 verifier 执行。除非用户要求，不改阶段要求
- `releases/<名称>/orchestration.md` 是 release 的唯一入口。由它明确引用所用的 sources、各套件的阶段要求、输入传递、顺序和交付产物。release 名称不限制来源。需要留档的中间产物、稿件和验收记录放在该 release 的 `processing/`，最终交付目录为该 release 的 `output/`；未通过最终 check 的中间树不得标为交付产物
- 共用前置步骤可由 release 直接引用 `releases/shared/` 下的一层说明；shared 不单独发布，不嵌套
- 运行阶段缺硬依赖、阶段验收未通过或需要人审时，在该阶段停止。已知未实现且不影响前序运行的必需能力列在 release 的已知缺口中。最终 check 只读核对目标、产物和验收证据，有缺口就报告并停止交付；不代做、不代签
- 工具在 `tools/`。从根目录运行 `uv sync --locked` 创建 `.venv`；Python 脚本通过 `uv run` 执行。`prompting-guides/` 是参考资料

## Commit & PR

- 从 `main` 创建工作分支，通过 PR 合并，不直接向 `main` 提交
- Commit liberally.
- 可放弃当前方案，从 `main` 另开分支；废弃分支及失败记录可保留用于复盘和改进文档，不必合并
- 提 PR 前用 rebase 把工作分支整理成小而完整的 commit。每个 commit 聚焦一项可独立审阅的改动，不必按 stage 拆分。本次改动需要同步的产物及验收记录放在同一个 PR 里，不留到合并后补做
- 有上游仓库写权限时在上游仓库开分支，否则 fork；PR 均以原仓库的 `main` 为目标
- 分支名用小写英文和连字符描述工作目标，不要求类型前缀。同一目标的独立尝试可在分支名末尾追加序号

## 文档格式

- 中文段落和列表项末尾不加中文句号
