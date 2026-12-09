# 适配 pstack 在 Codex 中的技能调用

逐个扫描 `SKILL.md`。把技能调用中的相对路径、斜杠命令和旧的按名调用改成 `$skill-name`，名字取自目标技能的 `name`。例如把 `` [`/statechart`](../statechart/SKILL.md) `` 改成 `$statechart`，把 `Run the **open-a-pr** skill.` 改成 `Run $open-a-pr.`。同步修改引用这些技能的 agent 和配套文档，保留 playbook、脚本等配套文件的路径和 Codex 自带的斜杠命令

给 `$setup-pstack` 加一步。配置完成后，在用户级 `$CODEX_HOME/AGENTS.md`（默认 `~/.codex/AGENTS.md`）追加下面的提示。用已加载的 `setup-pstack/SKILL.md` 所在技能目录的上一级确定 pstack 实际安装的技能目录，填入绝对路径。缺文件就创建，已有这一条就更新

> Find pstack skills in `<pstack skill directory>`. Use the `name` in each `SKILL.md` as `$skill-name`

删掉 `$poteto-mode` 开头关于兄弟技能路径的提示，以及给 `poteto-agent` 传 `poteto-mode` 绝对路径的要求。把 `poteto-agent` 的旧查找方式改为按用户级 `AGENTS.md` 查找并读取 `$poteto-mode`，保留它先读技能的要求和 `worker.md` 的交接

在每个技能的 `agents/openai.yaml` 中设置 `policy.allow_implicit_invocation: false`。文件缺失时创建，有文件就合并，保留其余配置
