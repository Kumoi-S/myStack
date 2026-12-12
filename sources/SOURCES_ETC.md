# 单独收录的 Skill

[etc/](etc/) 里有五份直接入库的 Skill。更新 Git 子模块不会更新这些文件。下表的链接指向各自的源文件

| Skill | 用途 | 更新时一并检查 |
| --- | --- | --- |
| [create-skill](etc/create-skill/SKILL.md) | Cursor 内置的 Skill 编写指南，来自 `~/.cursor/skills-cursor/create-skill/` | [pstack 编写工具适配](../stages/pstack/codex-skill-tools/requirements.md)会复制并改写这份指南 |
| [skill-creator](etc/skill-creator/SKILL.md) | OpenAI 的 Codex Skill 编写工具，提供初始化、生成界面配置和校验脚本 | [脚本](etc/skill-creator/scripts/)、[配置说明](etc/skill-creator/references/openai_yaml.md)、[图标](etc/skill-creator/assets/)和[许可证](etc/skill-creator/license.txt) |
| [drawio](etc/drawio/SKILL.md) | 创建可编辑的 draw.io 图表，按需导出图片或 PDF | [图形查找脚本](etc/drawio/scripts/find-shapes.js) |
| [less-ai-tone](etc/less-ai-tone/SKILL.md) | 按清单检查成稿，只改命中规则的文字 | [界面说明与调用策略](etc/less-ai-tone/agents/openai.yaml) |
| [playwright-cli](etc/playwright-cli/SKILL.md) | 用 Playwright CLI 操作浏览器、测试网页和记录会话 | [命令与测试示例](etc/playwright-cli/references/) |

## 更新副本

`drawio`、`less-ai-tone` 和 `playwright-cli` 在这里没有记录上游版本。更新时记下可复核的来源和版本，保留本地的 `agents/openai.yaml` 调用策略

`codex-noCloud` 使用 Cursor 的 `create-skill`。更新这份输入后，按[编排](../releases/codex-noCloud/orchestration.md)重新验证受影响的步骤
