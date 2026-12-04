# ZZY 使用文档与 AI 指南

| 使用场景 | 入口 |
| --- | --- |
| 单独发给一个没有仓库上下文的 Agent | [ZZY 语言完整指南](ZZY语言完整指南.md) |
| Agent 在本仓库内开发、调试或查契约 | [项目 SKILL](zzy/SKILL.md) |
| 开发者临时查写法 | [语法速查](syntax.md) |
| 学习并完成一个小型应用 | [应用开发教程](guide.md) |

单文件指南包含语言写法、语义、标准库、测试与扩展运行方式，可以与任务说明一并提供。仓库 SKILL 集中维护工作流程和契约路由。验证 Agent 的学习效果时，记录实际所给的指南版本，并按 [Agent 评估与证据](../docs/development/agent-evaluation.md) 保存首轮程序和修复过程。

修改语言规则时先核对 [语法契约](../docs/language/syntax.md)、[标准库契约](../docs/language/stdlib.md) 与对应扩展。历史指南示例的执行证据见 [P06 验收](../tests/p06/README.md)，项目入口和当前任务见 [文档总索引](../docs/README.md)。
