# ZZY 文档总索引

这里按用途列出正式契约、实现与验收资料。快速运行、应用和示例见 [项目 README](../README.md)，所有给使用者和 Agent 的指南从 [skills](../skills/README.md) 进入。

## 开发与交付

| 要找什么 | 入口 |
| --- | --- |
| 作业原文、提交材料 | [作业要求](requirement.md) · [八项交付物索引](development/delivery-index.md) |
| 还有哪些任务、怎么接手续做 | [待办](development/todo.md) · [阶段顺序与完成标准](development/roadmap.md) |
| 已测结果、变更与失败记录 | [开发日志](development/development-log.md) |
| P12 校园应用与跨解释器评估 | [阶段结果、样本及复现](runtime/p12-final-evaluation.md) · [执行方案](development/p12-evaluation-plan.md) |
| P13 人工验收与 Agent 评估 | [最终测试计划](development/final-test-plan.md) · [人工验收归档](manual-tests/README.md) · [Agent 样本和留证方法](development/agent-evaluation.md) |
| 自动测试和门禁 | [测试入口](../tests/README.md) · [覆盖映射](development/test-coverage.md) · [CI 与安装验证](development/ci-design.md) |

## 正式设计与契约

| 范围 | 文件 |
| --- | --- |
| 全局 | [设计详细版](design详细版.md) · [创新范围与取舍](features/innovation.md) |
| 核心语言 | [语法、类型和求值顺序](language/syntax.md) · [标准库签名](language/stdlib.md) · [诊断与退出码](language/diagnostics.md) |
| 特色机制 | [查询](features/query.md) · [状态机与单位](features/machine-units.md) · [Sketch](features/sketch.md) |
| 运行与安全边界 | [解释器流程](runtime/interpreter.md) · [资源和取消](runtime/resources.md) · [日志配置](runtime/logging.md) |
| 宿主与应用 | [Web、嵌入、SQLite 与 shape 合约](runtime/web.md) · [校园应用文件和业务契约](development/campus-app.md) |
| 原生路线 | [构建与运行](../native_runtime/README.md) · [路线与发布标准](development/native-runtime-plan.md) · [能力矩阵](development/native-runtime-capability.md) · [盘点](development/native-runtime-inventory.md) · [实现决策](development/native-runtime-decisions.md) |
| 原生接口细则 | [前端](development/native-frontend-contract.md) · [Program](development/native-program-contract.md) · [标准库](development/native-stdlib-contract.md) · [CLI、VM 选择和 spec](development/native-cli-contract.md) |

规则变动以相应契约为准。设计解释选择，待办维护当前勾选，开发日志保存实际执行和历史证据。使用示例和能力状态分别查指南及对应报告。

## 性能报告

| 对照范围 | 入口 |
| --- | --- |
| 测量方法、复现入口 | [性能设计](runtime/performance.md) · [基准目录](../benchmarks/README.md) |
| Python 版 ZZY | [P07 跨语言基线](runtime/performance-report.md) · [P11 优化前后](runtime/optimization-report.md) · [P12 两方子集](runtime/p12-partial-performance.md) |
| 原生 ZZY | [N7 基线](../native_runtime/tests/n7-report.md) · [混合 VM 设计与实测](../benchmarks/int_vm/README.md) · [与 CPython 扩展对照](../benchmarks/int_vm/expanded-report.md) |
| 宿主及原型 | [Sketch 性能](../benchmarks/sketch/README.md) · [合约测量](../tests/p10/README.md) · [AOT 原型](runtime/aot-pilot-report.md) |

## 原始材料与历史

`docs/manual-tests/` 按轮次保存人工方案和验收原件，`native_runtime/tests/` 保存原生验收报告与固定用例，`benchmarks/results/` 保存性能归档。各轮报告中的“下一项”与“待验”对应记录日期。

课程第 8 章的本地原件为 `docs/final_requirement.pdf`，还有逐页文字与渲染页。交付条目从 [作业要求](requirement.md) 和 [八项交付物索引](development/delivery-index.md) 核对。
