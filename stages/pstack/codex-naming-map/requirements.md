# Codex 命名映射要求

本阶段只负责命名和直接调用差异。输入由 release 指定：上游调用资料和待处理的 agent/skill 树。映射稿、裁定与返修记录保存在 release 指定的工作目录；批准后将输入树物化到 release 指定的中间产物目录，不是最终交付。

如输入已提取 Cursor Team Kit 的四个 Skill，`deslop`、`control-ui`、`control-cli` 的现有调用保留原 Skill，用同名 `$deslop`、`$control-ui`、`$control-cli` 引用，不再要求安装 Cursor 插件。至少核对 `poteto-mode`、`open-a-pr`、`autopilot-full`、`shipping` 和 `poteto-help`。保留原调用时机；`verify-this` 可选，不新增调用点。不为这四个 Skill 另设替换阶段

## 编写或接手

首次编写或用户明确要求在本阶段范围重跑时，派新的编写者执行[编写要求](编写与返修.md)，传入上游调用资料、输入树和映射稿路径，由编写者按编写要求中的两份标准起稿。接手已有稿时按 frontmatter 继续。读到 `wait-for-check` 就送检；本阶段稿件为 `Unqualified` 且无可恢复的裁定记录时，保留当前稿，重新送检。

编写者交回候选稿后，按 [验收要求](verification.md) 做同稿双审、返修和复核。未到 `ready-for-human` 不交人工审定。

## 执行

用户审定并将稿件标为 `done` 后，等待明确的执行指令。两者齐备才派新的执行者，交付[执行要求](执行.md)、人工定稿、输入树和中间产物路径。产物按 [验收要求](verification.md) 单独验收；不组装或发布 release。
