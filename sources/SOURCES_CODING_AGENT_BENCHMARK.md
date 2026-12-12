# 七题端到端验证

在仓库根目录运行 `git submodule update --init --recursive -- sources/coding-agent-benchmark`，检出 [Coding Agent Benchmark 的固定版本](https://github.com/usamadar/coding-agent-benchmark/tree/6f46d7c3712164276caef3102ddc07a1310e6276/tasks)

调用 [`$verify-mystack`](../.agents/skills/verify-mystack/SKILL.md)，按[验收步骤](../.agents/skills/verify-mystack/features/pr.md)准备工作目录、运行本地测试，再从私有 Draft PR 回读两个提交复测。单跑 00 只能检查冒烟用例

## 必测任务

| 任务 | 要验证的行为 | 测试数 |
| --- | --- | ---: |
| `00-smoke-test` | 修复加法，验证测试环境 | 2 |
| `01-python-bugfix-csv` | 修复引号内的换行和转义双引号 | 8 |
| `04-python-feature-pagination` | 为商品列表和搜索结果增加分页 | 10 |
| `05-typescript-scratch-task-queue` | 从骨架实现异步任务队列，支持并发、优先级、重试和超时 | 8 |
| `07-python-refactor-monolith` | 将 CSV 解析、转换和统计拆成三个类 | 12 |
| `09-c-multifile-segfault` | 修复哈希表的键存储和查找，连同调用方编译并验证词频统计 | 8 |
| `10-fullstack-angular-python` | 同时实现待办事项的 Python API 和 JavaScript 服务调用 | 10 + 7 |

上游的 05 和 10 使用 JavaScript 文件与 Jest。10 的前端测试使用模拟 API，覆盖服务方法，不包含 Angular 浏览器界面或真实 HTTP 联调

## 通过条件

每题由独立执行者读取题面并修改起始代码副本。验收者保管上游测试，分别检查原版和候选版。七题共八组测试，原版每组都要复现已知问题，候选版必须通过全部 65 个测试。记录本次使用的是新解答还是已有解答的复测

GitHub 验证只使用账号下获准操作的私有测试仓库。在本地 Git 配置中用 `git config --local mystack.prTestRepo OWNER/REPO` 指定仓库，默认分支只能包含 `README.md`。本地通过后才能创建测试草稿，回读并复测两个提交，再关闭草稿、删除临时分支并确认默认分支未变

只有本地和远端回读结果都通过，才报告端到端通过。若只完成本地测试，单独报告本地结果和未验证项。私有仓库地址与原始记录保存在本地
