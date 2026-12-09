# pstack Skill 显式调用（Codex）：验收

- 解析候选树中每个 Skill 的 YAML，确认全部关闭自动调用，已有 YAML 只改 `policy.allow_implicit_invocation`。检查套内调用统一使用 `$<name>` 且能解析到预期文件；外部或缺失依赖有记录，涉及必需流程时不得通过
- 在临时 Codex 配置目录中验证 `setup-pstack`。从已有无关文字的 `AGENTS.md` 开始跑两次，确认只有一个 pstack 区块、记录的是这份安装的目录，其他内容未变。验证找不到安装目录时不写入。检查 `poteto-mode` 和 `poteto-agent` 已去掉旧查找规则，子 agent 仍读 `worker.md`
- 用独立 Codex 会话分别验证：自然语言任务不隐式加载 Skill；用户输入 `$skill-name` 可显式加载；调用方正文里的 `$skill-name` 按 setup 记录的目录找到并读取该安装的 Skill，不误用另一套同名 Skill。记录实际加载或读取的文件路径，不能只凭最终回复判断
- 调用 [`check-authority`](../../../.agents/skills/check-authority/SKILL.md) 比对本阶段输入和候选输出的脚本执行位
