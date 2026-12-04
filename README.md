# ZZY 语言

ZZY 是赵梓伊在程序设计实践课程中设计的通用脚本语言。项目提供 Python 实现和 Windows x64 C++ 原生实现。核心语法为 v0.6，标准库契约为 v0.6.1，绘图扩展为 Sketch 1.0。项目的语言测试、性能程序和校园任务管家的业务均使用 ZZY 编写。

## 从哪里开始

| 我想做什么 | 入口 |
| --- | --- |
| 学习语法或编写程序 | [语法速查](skills/syntax.md) · [开发教程](skills/guide.md) |
| 把 ZZY 交给一个新的 Agent | [单文件完整指南](skills/ZZY语言完整指南.md) |
| 让 Agent 在仓库内维护 ZZY | [项目 SKILL](skills/zzy/SKILL.md) |
| 查看剩余任务或准备验收 | [开发待办](docs/development/todo.md) · [八项交付物索引](docs/development/delivery-index.md) |
| 核对设计、接口和实验结果 | [文档总索引](docs/README.md) · [设计详细版](docs/design详细版.md) |

## 门槛最低的运行方式

在仓库根目录用 CPython 3.12.14 运行。核心 CLI 依赖 Python 标准库，源码运行可直接使用 `python -m zzy`。

```powershell
python -m zzy run examples/hello.zzy
python -m zzy check examples/features.zzy
python -m zzy test examples/features-spec.zzy
python -X utf8 -m tests
```

`hello.zzy` 输出 `5`。 `check` 只准备程序，`test` 逐个隔离执行 spec。外部黑盒单独运行 `python -X utf8 -m tests.blackbox`，包含故意非法源码及独立预期。 [测试入口与报告](tests/README.md)

原生版提供 `run`、`check` 和隔离 `test`。核心 `run` 默认将符合条件的整数循环交给 ZZY 字节码 VM，`--engine ast` 可做纯 AST 对照。原生可执行文件无需加载 Python。 [原生构建与使用](native_runtime/README.md)

## 示例和应用

| 内容 | 入口 |
| --- | --- |
| 控制流、函数和闭包 | [成绩菜单](examples/grades.zzy) · [函数示例](examples/functions.zzy) |
| Result、Lazy、管道、查询、状态机、单位 | [语言特色示例](examples/features.zzy) · [对应 spec](examples/features-spec.zzy) |
| 模块、标准库、文件与 JSON | [库示例](examples/library/main.zzy) · [库契约](docs/language/stdlib.md) |
| 校园任务管家 | [应用指南和启动命令](apps/zzy-campus/README.md) |
| 画笔、项目保存与窗口 | [Sketch 指南](docs/features/sketch-guide.md) |
| Web、SQLite、shape 合约 | [Web 演示](examples/web/README.md) · [SQLite 演示](examples/sqlite/README.md) · [合约演示](examples/contracts/README.md) |

## 仓库结构

| 目录 | 内容 |
| --- | --- |
| `zzy/`、`native_runtime/` | Python 解释器、C++ 原生解释器与对应门禁 |
| `examples/`、`apps/` | 小型示例、正式校园应用及应用开发记录 |
| `tests/` | 语言与应用测试、固定预期、专项证据 |
| `benchmarks/`、`experiments/` | 配对基准、实测与实验原型 |
| `docs/`、`skills/` | 正式契约、交付与历史证据、使用指南 |
| `scripts/`、`.github/` | 本地与 GitHub Actions 门禁 |

构建输出通常在 `build/`，本地安装与采样输出通常在 `dist/`。用于交付的资料从文档索引进入。 [作业要求原文](docs/requirement.md)
