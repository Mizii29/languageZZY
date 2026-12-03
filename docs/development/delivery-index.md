# 课程八项交付物索引

根据 [作业要求原文](../requirement.md) 逐项查找现有材料。最终候选、人工放行和提交状态统一在 [待办](todo.md) 核对。这个索引用于组装交付包，证据按各自报告中的版本使用。

| 序号 | 交付物 | 材料入口 |
| --- | --- | --- |
| 1 | ZZY 语法规则 | [语法契约](../language/syntax.md) · [标准库](../language/stdlib.md) · [语法速查](../../skills/syntax.md) |
| 2 | 能执行 ZZY 的解释器源码 | [Python 实现](../../zzy/) · [实现流程](../runtime/interpreter.md) · [C++ 原生实现与构建](../../native_runtime/README.md) |
| 3 | 完整黑盒测试集 | [一键测试与固定期望](../../tests/README.md) · [覆盖映射](test-coverage.md) · [原生兼容报告](../../native_runtime/tests/n6-report.md) |
| 4 | 性能测试报告 | [P07 的 ZZY/Python 对照](../runtime/performance-report.md) · [P11 前后对照](../runtime/optimization-report.md) · [P12 子集](../runtime/p12-partial-performance.md) · [原生混合 VM 对照](../../benchmarks/int_vm/expanded-report.md) |
| 5 | 人用和 AI 开发指南 | [人用教程](../../skills/guide.md) · [单文件完整指南](../../skills/ZZY语言完整指南.md) · [仓库 SKILL](../../skills/zzy/SKILL.md) |
| 6 | Agent 应用源码及真实开发记录 | [校园任务管家源码和启动](../../apps/zzy-campus/README.md) · [应用开发记录](../../apps/zzy-campus/agent-log.md) · [应用测试](../../tests/p09/README.md) · [WorkBuddy 首轮交付证据](../manual-tests/p13-workbuddy-20261201/README.md) · [Agent 实测与复盘](agent-evaluation.md) |
| 7 | Git 历史 | 从仓库执行 `git log --oneline --decorate --all` 查看。最终交付记录应写入候选提交、构建产物 SHA-256 和对应验收证据。 [CI 与交付门禁](ci-design.md) |
| 8 | 系统介绍 PPT | P13-02 待制作与核对。演示材料可引用[设计详细版](../design详细版.md)、[最终测试计划](final-test-plan.md)与本表所列实测。 |

## 组装与复核

1. 按 [P12 评估方案](p12-evaluation-plan.md) 完成候选冻结、回归、正式测量和对比评估。
2. 按 [最终测试计划](final-test-plan.md) 补离线与源码外安装、校园应用、GUI 与合约页面的最终验收。人工材料按轮次保存至[统一归档](../manual-tests/README.md)。
3. 将通过的候选、测试证据、Agent 首轮及修复记录写入最终报告，再制作 PPT，完成演练与提交。
