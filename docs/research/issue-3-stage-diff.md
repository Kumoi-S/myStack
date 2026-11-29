# Issue #3 调研：提取 `open-a-pr` 实际改了哪些文件

在提交 `da881e4` 中，pstack Stage 3 从 Stage 2 的底稿提取了独立技能 `open-a-pr`。两个阶段的 `output/` 各有 518 个文件。以 Stage 2 输出为基线，Git 识别出 **1 个文件迁移并修改，12 个文件原地修改**，共新增 20 行、删除 13 行。该提交还重组了多个阶段，直接查看整笔提交会把这些目录变动也算进去。[Issue #3](https://github.com/Kumoi-S/myStack/issues/3) · [历史提交](https://github.com/Kumoi-S/myStack/commit/da881e4913a1536cddfe6ff7f8064b0ee1b3dc41) · [当时的 Stage 3 要求](https://github.com/Kumoi-S/myStack/blob/da881e4913a1536cddfe6ff7f8064b0ee1b3dc41/working/pstack/3_autoPR_local_fallback/requirements.md)

| 涉及位置 | 文件数 | 实际改动 |
| --- | ---: | --- |
| 旧 PR 流程 → 独立技能 | 1 | `poteto-mode/playbooks/opening-a-pr.md` 迁至 `open-a-pr/SKILL.md`，加入技能元数据和无远端时的本地合并步骤。[旧流程](https://github.com/Kumoi-S/myStack/blob/da881e4913a1536cddfe6ff7f8064b0ee1b3dc41/working/pstack/2_.agent_convention/output/skills/poteto-mode/playbooks/opening-a-pr.md) · [新技能](https://github.com/Kumoi-S/myStack/blob/da881e4913a1536cddfe6ff7f8064b0ee1b3dc41/working/pstack/3_autoPR_local_fallback/output/skills/open-a-pr/SKILL.md) |
| `poteto-mode/playbooks/` 中的调用方 | 9 | 调用方原来有的写流程标题，有的引用旧路径。两种写法均改为按技能名调用。[按标题调用的旧例](https://github.com/Kumoi-S/myStack/blob/da881e4913a1536cddfe6ff7f8064b0ee1b3dc41/working/pstack/2_.agent_convention/output/skills/poteto-mode/playbooks/bug-fix.md) · [按路径调用的旧例](https://github.com/Kumoi-S/myStack/blob/da881e4913a1536cddfe6ff7f8064b0ee1b3dc41/working/pstack/2_.agent_convention/output/skills/poteto-mode/playbooks/autopilot-stack.md) |
| 技能索引和帮助 | 3 | 从 `poteto-mode` 的流程清单移除旧入口，在 `poteto-help` 加入新入口，并更新命令示例。[流程清单](https://github.com/Kumoi-S/myStack/blob/da881e4913a1536cddfe6ff7f8064b0ee1b3dc41/working/pstack/3_autoPR_local_fallback/output/skills/poteto-mode/SKILL.md) · [帮助入口](https://github.com/Kumoi-S/myStack/blob/da881e4913a1536cddfe6ff7f8064b0ee1b3dc41/working/pstack/3_autoPR_local_fallback/output/skills/poteto-help/SKILL.md) · [示例](https://github.com/Kumoi-S/myStack/blob/da881e4913a1536cddfe6ff7f8064b0ee1b3dc41/working/pstack/3_autoPR_local_fallback/output/skills/poteto-help/references/recipes.md) |

**对版本对比的启示。** 这个案例可用作验收样例：从迁移的文件出发，按旧路径、流程标题和用户入口查找引用，再用逐文件差异核对候选项。若要回答同一阶段前后两版改了什么，则应固定阶段路径、比较两次提交。例如 `4d142f7 → 0665adc` 的全部差异只有 Stage 5 的 `orchestration.md`，改动集中在主代理如何按稿件状态交接。[Stage 5 提交差异](https://github.com/Kumoi-S/myStack/commit/0665adc6c60c6b1a9342dd2586054c0f274a5698)

在仓库根目录执行以下只读命令，可复核上表的文件清单和迁移判定：

```sh
git diff -M --name-status da881e4:working/pstack/2_.agent_convention/output da881e4:working/pstack/3_autoPR_local_fallback/output
```
