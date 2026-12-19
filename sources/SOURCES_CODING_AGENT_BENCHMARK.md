# 七题端到端验证

在仓库根目录运行 `git submodule update --init --recursive -- sources/coding-agent-benchmark`，检出 [Coding Agent Benchmark 的固定版本](https://github.com/usamadar/coding-agent-benchmark/tree/6f46d7c3712164276caef3102ddc07a1310e6276/tasks)

按 [`releases/codex-noCloud/orchestration.md`](../releases/codex-noCloud/orchestration.md) 的 stage verification 和 final check 执行验收。端到端 benchmark 还需要单独的临时仓库与独立线程，不能由 release final check 代替。单跑 00 只能检查冒烟用例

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

每题都要有新线程的完成记录。验收者保管上游测试，审阅解答后，分别检查原版和候选版。本地通过后，验收者从临时 Draft PR 回读两个提交复测。两轮都要在原版的八组测试中复现已知问题，候选版必须通过全部 65 个测试。最后关闭草稿，核对身份后删除本轮创建的仓库

只有本地和远端回读结果都通过，才报告端到端通过。若只完成本地测试，单独报告本地结果和未验证项。私有仓库地址与原始记录保存在本地

