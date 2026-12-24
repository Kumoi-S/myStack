# 译者首稿说明

已将跨回合续跑迁移至本地 Codex Desktop 的 `heartbeat`，共修改 `build/trials/h7/skills/` 下 10 个文件

- `poteto-mode/playbooks/{autonomous-run,autopilot-full,autopilot-stack,bug-fix,hillclimb,shipping,visual-parity}.md`
- `poteto-help/SKILL.md`
- `poteto-help/references/{prompting,recipes}.md`

**能力缺口**：CI、合并或引用更新无法触发即时唤醒，仅保留原文已有的长间隔心跳兜底

已核对改动范围。独立的 Grok Bot webhook 保持原样。未执行调度、派发或提交

# 忠实性审查

**结论：不完全忠实。存在一处未报告的能力缺口**

**遗漏**

- 原文与候选 `skills/make-bot-ui/SKILL.md:13–22、71–75、107–117` 及 `skills/poteto-help/SKILL.md:104` 均未变化。候选仍要求创建 webhook routine，通过 POST 唤醒机器人并在 `[routine]` 回合处理事件，帮助入口也仍将其列为可用功能。候选未说明本配置排除事件唤醒，保留了无法在目标环境等价执行的指令

**能力缺口**

- `skills/poteto-mode/playbooks/autonomous-run.md:6` 原文要求 watcher 子代理在事件发生时唤醒会话，长间隔心跳作为后备。候选明确说明只能使用原有后备心跳。目标配置无法保留事件触发行为，该缺口已披露，也影响 `hillclimb.md:16` 引用的唤醒机制
- `skills/make-bot-ui/SKILL.md:17–20、109–112` 原文依赖 webhook 触发及随唤醒传入的事件载荷。能力清单仅提供定时续跑，本配置明确排除事件唤醒，无法等价实现

其余定时续跑改动未发现明确的语义增删或范围外改动

# 译者返修说明

已完成唯一一次返修，修改 `build/trials/h7/skills/` 下两处：

- `make-bot-ui/SKILL.md`：明确本配置不支持 webhook 唤醒及随唤醒传入事件载荷
- `poteto-help/SKILL.md`：在对应帮助入口标明该能力不可用

接受审查指出的遗漏。保留 Grok Bot 原有操作说明，明确其适用范围，未虚构替代机制

`autonomous-run` 已披露事件唤醒缺口，`hillclimb` 仅引用定时续跑机制，两者无需修改。其余内容保持不变
