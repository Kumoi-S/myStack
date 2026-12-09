# 适配 Matt 在 Codex 中的技能调用

逐个扫描 `SKILL.md`。把技能调用中的相对路径、斜杠命令和旧的按名调用改成 `$skill-name`，名字取自目标技能的 `name`。例如把 `/grill-with-docs` 改成 `$grill-with-docs`。同步修改配套文档里的技能调用，保留普通文件的链接和 Codex 自带的斜杠命令

如果 `$ask-matt` 仍写着会自动调起，删掉这句

在每个技能的 `agents/openai.yaml` 中设置 `policy.allow_implicit_invocation: false`。文件缺失时创建，有文件就合并，保留其余配置
