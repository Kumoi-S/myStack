# Matt 技能 · Codex

目标：交付适合 Codex 的 Matt 技能，产物写在本目录的 `output/`。

## 来源和步骤

下列 `processing/` 和 `output/` 路径以本 release 目录为基准。验收记录写到 `processing/verification/<阶段>/`，不混入中间产物树。

- 来源：[`sources/mattpocock-skills`](../../sources/mattpocock-skills/) 在当前仓库提交固定的检出。
- [提取](../../stages/matt/extract/requirements.md)：按上游清单和明确的额外选择提取技能目录到 [`processing/extract/`](processing/extract/)。
- [路径约定](../../stages/matt/agent-conventions/requirements.md)：读取 `processing/extract/`，写统一工作路径的树到 `processing/agent-conventions/`。若实际检查未通过或没有合格输出，就在此停止。
- [Codex Skill 调用适配](../../stages/matt/codex-skill-invocation/requirements.md)：将 `processing/agent-conventions/` 的验收通过版本复制到 `processing/codex-skill-invocation/`，在副本上执行本阶段

## 已知缺口

- Codex agent 子目录补全：旧树只有预留目录，没有可执行要求或已验收产物。待写成独立阶段，不从目录名推断它已经完成。

## 最终 check

核对阶段验收、Codex 补全结果与本目录的 `output/`；有缺项或未验证就报告并停止交付，不改上游和产物。
