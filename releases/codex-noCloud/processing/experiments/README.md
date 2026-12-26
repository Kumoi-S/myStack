# 暂停用语义 IR 迁移 pstack

把上游指令先整理成语义中间表示（IR），再映射到 Codex，能否减少迁移时的行为偏差？

**暂停把 IR 做成固定 stage。** 现有证据不足以支持每次迁移都增加一轮提取、审查和映射。关闭 [#42](https://github.com/Kumoi-S/myStack/pull/42) 和 [#43](https://github.com/Kumoi-S/myStack/pull/43)，实验材料留在原分支，现有发行内容保持不变

## 判断依据

- [第一轮，跨回合调度](https://github.com/Kumoi-S/myStack/blob/2ccd19953fdededb7f732246c7b33eeacc0939cc/releases/codex-noCloud/processing/experiments/heartbeat-ir/README.md) 中，IR 首稿保留了等待 CI 时的长间隔复查，也多改了三处。协调者知道参考答案并参与修订，无法区分 IR 和额外审查各自的贡献
- [第二轮，调度与本地 Worker 盲评](https://github.com/Kumoi-S/myStack/blob/05f4ced21975987da1ccdd945442dab36ce1d878/releases/codex-noCloud/processing/experiments/blind-translation/README.md) 中，两组都经过独立审查和一次返修。IR 组额外使用四个角色。两个案例的两位终评者都选择了直接翻译组，四份终稿仍各有偏差

每个案例的每条路线只生成一次。评审比较了指令文本，未运行真实调度或 Worker。结论仅适用于当前是否继续投入

## 后续迁移要检查什么

一项组合能力在目标平台上只能部分实现时，逐项核对仍可执行的行为。例如，事件唤醒不可用时，等待 CI 的任务仍可定时复查。切换到 CLI 派发 Worker 时，也要检查指定分支和模型被拒后的处理

如果同类遗漏在独立审查后反复出现，再固定审查预算，对照验证引入 IR 能否减少这些遗漏
