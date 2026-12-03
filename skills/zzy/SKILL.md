---
name: zzy
description: 在 ZZY 课程项目中编写或审查 .zzy 程序、实现解释器或标准库、维护语言设计、编写测试及应用时使用。按任务查阅仓库 docs 中的语法、接口、运行时和开发契约，保持自定义语法与实现状态一致；不凭示例推断未实现的能力。
---

# ZZY 仓库内 Agent 工作指南

先读[文档总索引](../../docs/README.md)和[待办](../../docs/development/todo.md)，再核对代码、Git 和[最新开发记录](../../docs/development/development-log.md)。需要脱离仓库把语言交给另一个 Agent 时，使用[单文件完整指南](../ZZY语言完整指南.md)。本文件的相对链接依赖整个仓库布局。

## 按任务查规则和证据

| 任务 | 文件 |
| --- | --- |
| 编写 ZZY 脚本 | [语法速查](../syntax.md) · [语法契约](../../docs/language/syntax.md) · [标准库契约](../../docs/language/stdlib.md) |
| Lexer、Parser、Resolver、执行器 | [实现流程](../../docs/runtime/interpreter.md) · [语法契约](../../docs/language/syntax.md) · [原生路线](../../docs/development/native-runtime-plan.md) |
| 特性 | [查询](../../docs/features/query.md) · [状态机和单位](../../docs/features/machine-units.md) · [Sketch](../../docs/features/sketch.md) |
| Web、SQLite 和 shape 合约 | [正式宿主契约](../../docs/runtime/web.md) · [原生标准库](../../docs/development/native-stdlib-contract.md) |
| 诊断、取消与限额 | [诊断](../../docs/language/diagnostics.md) · [资源](../../docs/runtime/resources.md) · [原生 CLI](../../docs/development/native-cli-contract.md) |
| 校园应用 | [启动与测试](../../apps/zzy-campus/README.md) · [持久化和业务规则](../../docs/development/campus-app.md) |
| 测试、性能和交付 | [覆盖映射](../../docs/development/test-coverage.md) · [测量方法](../../docs/runtime/performance.md) · [交付物索引](../../docs/development/delivery-index.md) |

语法与标准库以各自契约为准，专题契约细化相应功能。使用指南与历史日志用于理解和定位证据。先确认接口真实存在，再按所用后端验证，尤其是可选宿主。Windows 原生构建与运行方式见[原生 README](../../native_runtime/README.md)。

## 编写与验证

1. 明确输入、预期输出、边界、依赖与运行入口。使用 ZZY 的 Token 写法，保留 `zzysay:` 注释和 `[OoO]` 转义。自定义类型注解写裸名，例如 `student: Student`，内建类型写 `(String)` 等。
2. 查标准库命名空间、参数顺序、类型与副作用。外部数据先查类型和业务值域再构造，预期的失败用 Result。固定绑定不冻结容器，浅复制保留嵌套引用，查询只接受契约允许的纯操作。
3. 逐一运行 `check`、`run`、`test`，报告命令、退出码和独立期望。前端检查不求值，负例用独立源码与外部清单。仓库范围回归从根目录执行 `python -X utf8 -m tests`，单跑外部清单用 `python -X utf8 -m tests.blackbox`。按输入、输出、错误和恢复路径核对真实结果，拒绝把空收集或超时当作通过。
4. 修改解释器时按[阶段计划](../../docs/development/roadmap.md)选择范围，保留用户工作。语义和公开接口发生变化时同步契约、覆盖与使用示例。优化使用同等输入和固定答案，分开准备、执行与完整进程时间。
5. 实际结果写入开发日志，达到对应门槛再更新待办。课程约束见[作业原文](../../docs/requirement.md)。业务程序使用 ZZY，Agent 记录来自真实操作。外部 Agent 的首轮产物与修复过程按[实测说明](../../docs/development/agent-evaluation.md)保存。
