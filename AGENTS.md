本项目用于维护个人 `~/.agents` 套件。

- `sources/` 放上游仓库和原始素材；直接维护的个人技能在 `sources/mine/`，不经过 stage。检出后运行 `git submodule update --init --recursive`。
- `stages/<套件>/<职责>/requirements.md` 是该阶段的唯一执行依据。阶段按职责命名，不用目录名表示先后；写清输入、输出和执行步骤。旁边的 `verification.md` 是阶段验收依据，写清检查点、通过条件和证据，由独立 verifier 执行。除非用户要求，不改阶段要求。
- `releases/<名称>/orchestration.md` 是 release 的唯一入口。由它明确引用所用的 sources、各套件的阶段要求、输入传递、顺序和交付产物。release 名称不限制来源；交付产物放在该 release 目录内。
- 共用前置步骤可由 release 直接引用 `releases/shared/` 下的一层说明；shared 不单独发布，不嵌套。
- 运行阶段缺硬依赖、阶段验收未通过或需要人审时，在该阶段停止。已知未实现且不影响前序运行的必需能力列在 release 的已知缺口中。最终 check 只读核对目标、产物和验收证据，有缺口就报告并停止交付；不代做、不代签。
- 工具在 `tools/`。从根目录运行 `uv sync --locked` 创建 `.venv`；Python 脚本通过 `uv run` 执行。`prompting-guides/` 是参考资料。
