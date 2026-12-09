本项目用于维护个人 `~/.agents` 套件

- `sources/` 放上游仓库和原始素材；直接维护的个人技能在 `sources/mine/`，不经过 stage。检出后运行 `git submodule update --init --recursive`
- `stages/<套件>/<职责>/requirements.md` 是该阶段的唯一执行依据。`stages/` 只放可复用的方法（执行与验收文档、参考标准、脚本），不放运行配置、稿件、产物或验收记录。阶段按职责命名，不用目录名表示先后；写清输入、输出和执行步骤。旁边的 `verification.md` 是阶段验收依据，写清检查点、通过条件和证据，由独立 verifier 执行。除非用户要求，不改阶段要求
- `releases/<名称>/orchestration.md` 是 release 的唯一入口。由它明确引用所用的 sources、各套件的阶段要求、输入传递、顺序和交付产物。release 名称不限制来源。需要留档的中间产物、稿件和验收记录放在该 release 的 `processing/`，最终交付目录为该 release 的 `output/`；未通过最终 check 的中间树不得标为交付产物
- 共用前置步骤可由 release 直接引用 `releases/shared/` 下的一层说明；shared 不单独发布，不嵌套
- 运行阶段缺硬依赖、阶段验收未通过或需要人审时，在该阶段停止。已知未实现且不影响前序运行的必需能力列在 release 的已知缺口中。最终 check 只读核对目标、产物和验收证据，有缺口就报告并停止交付；不代做、不代签
- 工具在 `tools/`。从根目录运行 `uv sync --locked` 创建 `.venv`；Python 脚本通过 `uv run` 执行。`prompting-guides/` 是参考资料

- 根目录只允许 `.agents/`、`.github/`、`.githooks/`、`docs/`、`prompting-guides/`、`releases/`、`sources/`、`stages/`、`tools/`；目录已有其他受 Git 跟踪的内容时，不保留 `.gitkeep`

## Commit & PR

- 从 `main` 创建工作分支，通过 PR 合入 `main`，不直接向 `main` 提交
- Commit liberally. 每个 commit 聚焦一项逻辑改动
- 可放弃当前方案，从 `main` 另开分支；失败记录可保留用于复盘，不必合并
- 目标功能初步实现后，自动推送并创建 Draft PR；后续开发和 Review 修正追加 commit，默认不 rebase 改写已推送的历史
- 完成改动和自验，将相关产物及验收记录纳入同一 PR，由人决定转为 Ready for review 并请求正式 Review
- 当前版本经人明确同意合并且所需 CI 检查通过后，使用 Rebase and merge 合入 `main`，再删除工作分支
- 分支名用小写英文和连字符描述工作目标，不要求类型前缀。同一目标的独立尝试可追加序号

## 文档格式

- 中文段落和列表项末尾不加中文句号
