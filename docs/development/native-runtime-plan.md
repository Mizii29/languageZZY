# ZZY 全原生运行时开发计划

**阶段代号：NATIVE-01｜当前已完成 N0/N1 正式验收及 N2 静态前端；未实现运行时求值，逐项状态以 todo 为准**
建立/修订：2026-11-17｜性质：P12/P13 之外的独立原生实验线

本文件是给后续开发 Agent 的执行合同。它把“以后实现一个不依赖 Python 的 ZZY 解释器”拆成可以交接、测试和回滚的阶段。任何 Agent 开始工作前都必须先阅读本文件、[AI 指南](../../skills/zzy/SKILL.md)、[待办](todo.md)、[路线图](roadmap.md)、[语法](../language/syntax.md)、[诊断](../language/diagnostics.md)、[资源](../runtime/resources.md)、[标准库](../language/stdlib.md) 和当前开发日志。

## 0. 当前状态、依赖和总原则

当前主线仍是 P12 应用补充、自动测试和性能证据，之后进入 P13 最终交付；最新状态以 todo 和日志为准，不从计划推定任务已经完成。NATIVE-01 不重编号、不代替或阻塞 P12/P13。N0 可先做盘点；后续实现从冻结的候选/源码清单开始，P12 尚未完成的正式比较继续保留为未完成。N0-01 将本实验线独立登记到 roadmap/todo，登记不代表实现完成。未达到 N8 发布门禁前，`python -m zzy` 仍是稳定入口，不能被替换。

必须遵守以下原则：

1. 每个阶段只完成本文件列出的任务，不跨阶段“顺便重构”。
2. 本次移植不改变 ZZY 语义。发现契约与 Python 行为矛盾时，先记录并定位；不能自动将旧实现视为正确，也不能自行改语义来迁就 C++。必要的移植扩展单独登记并同步契约；不能用实现结果生成自己的期望。
3. 原生入口遇到尚未移植的能力必须返回稳定、可识别的错误诊断和非零退出码，不能静默调用 Python、子进程或旧解释器；不得自行发明与现有错误码表冲突的错误码。
4. 保留现有 Python 实现和全部测试；原生失败不能通过删减用例、放宽断言或改变 ZZY 语法来“通过”。
5. 每阶段结束都要留下代码、自动测试、手动命令/输出和开发日志；没有证据就不能勾选阶段。
6. 每个阶段的改动必须可独立回滚。不要重置、清理或覆盖其他 Agent 的未提交工作。

### 0.1 “不加载 Python”的可验收定义

`zzy-native run/check/test` 的运行进程和子进程树不得出现 `python.exe`、`python*.dll`、Python 扩展或通过 Python 启动的宿主。构建脚本在过渡期可以使用 Python，但发布程序和运行时测试不依赖 Python。`PATH`、`PYTHONPATH`、当前工作目录和是否安装虚拟环境都不能改变这一结论。

“全原生”指核心前端、解释器、值模型、资源计量、诊断、测试运行器和已声明支持的标准库由 C++ 提供；Web、SQLite、Sketch、GUI 是单独能力包，不得因为其中一项未实现而让核心路径隐式初始化或回退到 Python。若以后要求构建工具也不使用 Python，另立自举阶段，不把它混入 NATIVE-01。

### 0.2 范围与非目标

NATIVE-01 的目标是 C++17 解释器：读取 `.zzy` 源码，构建只读 Program，创建一次运行的 ExecutionContext，通过显式调用栈执行。首版 Program 采用不可变 AST 与解析后的绑定布局，缩小移植与行为对照的变化面；VM/AOT/JIT/磁盘缓存只在 N7 形成下一项目建议，本轮不实现。原生 AST 仍可改善宿主函数调用和对象分配成本，但没有预设提速倍数。

### 0.3 非功能假设与发布等级

- **规模：** 首期 Windows x64 单机 CLI/本地课程应用，沿用 default-v1 配额；Web 并发边界沿用现有 Web 契约，不新增互联网服务承诺。
- **性能：** 先达到语义/资源/诊断一致，再测启动、准备、执行、清理和内存；正确性是硬门禁，提速是实测结果，不保证每个任务更快。
- **可靠性：** 错误、取消、宿主关闭和下一请求恢复都要验证；不能靠进程退出掩盖一次进程内长期泄漏。
- **安全边界：** 沿用固定宿主注册表和有界输入，不新增任意动态加载、网络权限或“完整安全沙箱”承诺；能力矩阵列清文件/网络/GUI 权限。
- **维护：** 一份正式语言契约，两个实现各自通过固定期望；原生运行时的构建、版本/许可证、CI、发布清单由同仓维护。

最终目标仍覆盖 Python 版现有全部能力，发布等级分为“原生核心候选”和“全部现有能力迁移完成”。前者必须完成核心语言、标准库、文件/JSON、CLI/test 和核心 N8 门禁；SQLite/Web/Sketch/GUI 可以明确列为延期能力，但完整迁移任务仍保留。只有所有现有能力逐项验收后，才可宣称与 Python 版完整功能等价，不能把可选包没有安装与移植尚未完成混为一谈。

## 1. 仓库布局和工具链合同

原生代码放在新目录 native_runtime/，不要把它与现有的 Python 模块 zzy/native/ 混用。第一阶段创建如下最小布局；没有任务需要时不要提前创建空目录：

~~~text
native_runtime/
  CMakeLists.txt
  CMakePresets.json
  include/zzy_native/       # 对外头文件和稳定 ABI
  src/                      # lexer/parser/program/runtime/stdlib/cli
  tests/golden/             # 与实现无关的固定输入、期望和元数据
  tests/native/             # C++ 单元/集成测试
  tools/                    # dump、依赖检查、基准辅助工具
  third_party/              # 只放已批准且可离线构建的依赖
  README.md
~~~

工具链固定为 C++17；首个正式目标是 Windows x64，Windows 首选 MSVC，允许 clang-cl，但必须记录编译器版本、架构、构建类型、最低 Windows 版本、CRT 部署方式和依赖版本。其他 OS/架构在完成各自 CI 与安装证据之前不宣称支持。CMake 配置必须支持离线重建，不能在配置或测试时下载依赖。提交第三方库前记录许可证、版本、来源和是否会进入发布包。

正式 Int 是任意精度。N0 必须冻结 BigInt 方案；默认建议评估 Boost.Multiprecision `cpp_int` 或等价实现，并确认许可证、离线可构建性和中间运算预算。禁止用 `int64_t` 冒充完整 Int，禁止溢出后静默截断。若为了原型暂时限制位数，必须把限制写入能力矩阵并让超限输入得到明确诊断，不能标记核心阶段完成。

N0 提供根目录可运行的命名 preset，建议入口如下。它们是待实现接口，不是本轮已经存在的命令；生成器与配置差异封装到 preset，不能让 Agent 猜 exe 路径：

~~~powershell
cmake --preset native-debug -S native_runtime
cmake --build build/native-debug --config Debug
ctest --test-dir build/native-debug -C Debug --output-on-failure --no-tests=error
cmake --preset native-release -S native_runtime
cmake --build build/native-release --config Release
cmake --install build/native-release --config Release --prefix dist/native-stage
~~~

N0 可调整具体命令，但 README 必须列出实测可用的 configure/build/test/install 命令、exe 位置和环境初始化方法。Debug 用于断言/生命周期验证，性能只用明确编译选项的 Release；编译警告、Sanitizer（工具链支持时）、堆错误检查与正式计时分开。不得把缺工具链、未收集测试或禁用测试视为通过。

构建产物只进根目录已忽略的 `build/native-*`、`dist/native-*`；preset 的 binaryDir 据此设定，不提交机器绝对路径、编译缓存或大型生成物。N0 先确认依赖可用性，不能未经说明就在用户机器上安装整套工具链或更改系统环境。

## 2. 语义、Program 和运行时接口

### 2.1 数据所有权

Program 是解析后的只读对象，可以被多个请求共享；不可变 AST、解析后的绑定布局、源码快照/位置和能力元数据都属于它。ExecutionContext、Frame、Cell、Lazy、容器、模块实例、取消状态和资源计数属于一次请求，不能写入共享 Program。首版不把 Program 序列化到磁盘，也不加入隐式缓存。宿主调用必须明确所有权和关闭顺序。

N0 必须从实际 `Value.kind`、Resolver 符号和宿主注册表生成完整清单，不可只从语法手写推断。预期至少包含 `Null/Bool/Int/Float/String/Array/Map/Shape/Function/Result/Lazy/Machine/Quantity/Range/Module/Namespace/Definition/MachineDefinition/NativeType` 以及 Sketch 值；标注哪些是用户数据、定义/句柄或仅限准备期的类型。容器允许别名和环时，不能只依靠 C++ 引用计数；N0 用小型可执行原型验证所选环安全方案。对象、槽位、载荷、深度和整数位数都要在统一入口计量；释放和取消必须幂等。

### 2.2 前端和解释器

Lexer、Parser、Resolver 必须保留现有语法、Token 位置、从左到右求值、名称解析、函数/闭包捕获、Lazy 状态和错误 notes。源码严格按 UTF-8 处理；String 长度/索引与诊断列按 Unicode 码点，源码坐标还要兼容 BOM、CRLF、Tab 和 EOF 零宽位置。`check` 只解析并做静态准备，不执行默认表达式、用户函数、I/O、Lazy 求值、模块业务初始化或 GUI。

移植高风险点须在 N0 单列固定期望：负数整除/余数（不能照搬 C++ 向零截断）、大 Int 与 Float 的精确比较、有限浮点及十进制显示、Quantity 的精确有理数、Unicode 分类/排序/大小写、Map 插入顺序、对象身份、浅复制和共享别名。必要的 Unicode 数据表固定版本/来源；不使用受 locale 影响的 ctype/格式化代替契约。JSON 保留 Int/Float 标签、重复键/孤立代理字符拒绝规则，不能任由第三方库宽松处理。

解释器使用显式 Frame/Value 栈和 AST continuation/任务驱动循环，不把 ZZY `call_depth` 绑定到 C++ 宿主栈；Parser/值遍历同样不能绕过深度检查。Program 节点保留源范围、绑定/捕获身份和字面量信息；公开 span 仍是原文码点行列，内部字节偏移不替代公开坐标。编译阶段不得通过常量折叠提前触发运行时错误。

### 2.3 诊断、资源和宿主 ABI

诊断遵循 [diagnostics.md](../language/diagnostics.md) 的 schema v1 JSON Lines：`kind`、`code`、位置、message、notes 等字段的含义和退出码必须一致。CLI/宿主中尚未支持的功能要有稳定错误码；N0 可以提出新增错误码或复用既有码，但须先核对错误码集中表并同步契约，不能只在原生实现里私自增加。`check/run/test` 的成功、用户错误、集合错误、超时、取消和内部错误要有稳定分类，不能把异常文本当作协议。

资源遵循 [resources.md](../runtime/resources.md) 的逻辑预算：预约具有原子性，超限不会留下半分配状态，取消后可以继续下一请求。`runtime_payload_bytes` 是逻辑预算，不等于 Windows RSS/Private Bytes；实际工作集另行测量。N0 冻结十进制转换有效位数、资源策略规范 JSON 与指纹规则；不得无记录地继承 C++ 库默认值，或为了跨后端“相等”隐藏真实宿主字段。BigInt/Quantity 的分子、分母和中间结果全部受限；保守上界超过预算但实际未超限时仍需受限的准确路径，不能误拒绝合法输入。

堆方案必须写清根集合（Frame、临时值、Cell、Lazy、模块、宿主回调/句柄）、移动/复制/借用规则及失败原子性。仅在请求结束整体释放区域内存不够：请求内不可达对象也必须能回收并归还逻辑配额。GC 时机不能让同一程序在相同预算下随机通过或失败。内存分配失败映射 E211；未分类 C++ 缺陷仍是 internal_error，不能把所有异常吞为 Result。

宿主库以固定注册表提供 ABI：名称、参数/返回类型、纯性、资源需求、取消点、线程约束、错误码和关闭函数均为静态元数据。禁止开放 C++ 反射、动态符号任意加载、脚本 eval/exec 或 Python 属性访问。

### 2.4 能力矩阵和未支持行为

N0 要建立 `docs/development/native-runtime-capability.md` 或等价文件，逐项列出语法、值、标准库、应用宿主、线程/持久化要求、原生状态、测试证据和延期原因。它必须从当前权威契约和实现盘点生成，并与 `info` 输出保持一致。至少分为：

| 能力层 | 第一发布要求 | 未完成时的行为 |
|---|---|---|
| 核心语法、值、资源、诊断 | 第一正式版必须 | 用现有诊断 schema 明确拒绝 |
| io/array/text/math/data/unit、文件、严格 JSON | 第一核心版必须 | 用已冻结错误分类明确拒绝 |
| SQLite | 独立可选能力/专项验收 | 核心路径不加载宿主 |
| Web、Sketch headless、GUI | 独立包/专项验收 | 明确拒绝，不回退 Python |
| VM/AOT/JIT/磁盘缓存 | 本轮只评估 | NATIVE-01 不提供 |

开发中的子集先按静态结构识别缺失能力，尽可能在程序副作用之前明确拒绝；不要把未实现的合法语法报成 E103。未安装可选包的诊断与真正的语法/名称/类型错误分开登记。发布验收只统计通过的用例；延期/不支持/跳过独立计数，不能算通过。

## 3. 命令、安装和交付证据

原生 CLI 为 `zzy-native info|source-info|lex|run|check|test`，保留与现有外部清单对应的观测入口；N0 只提供 info/明确拒绝桩，N1 打通 source-info/lex，N2 打通 check，N3 起提供内部 run smoke，N5 完成公开 CLI/test。CLI 不提供 build。`--limits`、`--diagnostic-format`、stdin/stdout/stderr 的 UTF-8 与换行约定沿用现有入口；Windows 路径/argv 按 Unicode 安全处理。info 报告原生版本、契约版本、编译器/架构、生效策略/指纹和能力摘要，不伪装 CPython 环境。

N5 才处理源码目录之外运行：Windows 发布目录、带空格和中文的路径、清除 PATH/PYTHONPATH、无虚拟环境、从任意当前目录启动。发布包必须可追溯到 Git SHA，且依赖检查不依赖 Python。不能用“开发机上能运行”替代安装 smoke。

## 4. 分阶段任务、依赖和出口

阶段按 N0→N1→N2→N3→N4→N5→N6→N7→N8 执行。N3 按“值/资源→最小执行→闭包/特色→累计验收”分批交接；N4 标准库、文件/JSON 为必需，SQLite/Web/Sketch/GUI 各自单列状态，延期须有理由和错误证据。每阶段只本地提交该阶段变更，不能暂存已有无关工作或默认推送。状态只勾选 todo，真实操作追加到 [development-log.md](development-log.md)；本文件保留计划和任务编号，不重复维护第二份进度表。

### N0：语义冻结、工具链和独立对照

**依赖：** 只依赖现有 Python 解释器和文档。
**任务：**

- N0-01 将实验线登记进 roadmap/todo，盘点当前语法、`Value.kind`、Resolver 符号、宿主注册表、资源、诊断、所有黑盒 manifest 和应用入口，列明不可改变的契约及证据来源。
- N0-02 建立逐特性的能力矩阵和延期规则；确定 `unsupported` 如何映射到现有错误 schema/退出码，必要时先更新集中契约。
- N0-03 建立 `native_runtime/` 的 CMake/C++17 最小可构建骨架，验证本机实际编译器；冻结 BigInt、UTF-8、首版 AST Program、CRT/第三方依赖、异常映射和请求所有权方案。
- N0-04 用独立小型堆原型验证数组/Map/闭包环回收及逻辑计量；从固定 `.zzy` 样例建立 golden 清单，期望不在测试时由被测后端生成。
- N0-05 写清进程依赖检查、0/1/2/130 退出码、资源边界、取消/超时清理和 Windows 安装验收脚本/手动步骤。

**交付物：** `native_runtime/` 骨架、工具链说明、roadmap/todo 登记、能力矩阵、堆所有权原型、固定期望及其来源、N0 日志。
**出口：** 干净离线构建与非空 CTest 通过；BigInt/编码/诊断/预算方案明确，环回收及配额归还有原型证据；CLI 明确报告未实现而不回退 Python。未发现编译器时只完成可验证的盘点，报告工具链缺项，不能伪报构建成功或自动改为 Python 包装器。

### N1：原生 Lexer、源码位置和诊断

**依赖：** N0 全部出口。
**任务：**

- N1-01 实现 UTF-8 安全的源码载入、Lexer、Token 和原始字节到码点位置映射。
- N1-02 覆盖关键字、字面量、转义、数字、运算符、分隔符、注释和非法/无效 UTF-8 输入。
- N1-03 实现 schema v1 词法错误及稳定退出码；坐标符合 BOM、CRLF、Tab、EOF 及补充平面字符契约。
- N1-04 添加独立 golden、边界和 malformed 输入，不执行任何用户代码。

**交付物：** lexer 源码、dump 工具或等价可观察接口、golden/单元测试、日志。
**出口：** 所有已冻结词法样例一致；中文、空格路径和多字节字符位置正确；无 Python 依赖；非法输入不会崩溃或误报成功。

### N2：Parser、Resolver、Program 和 check

**依赖：** N1。
**任务：**

- N2-01 实现 AST，逐项覆盖当前语法中的声明、表达式、控制流、函数、结构、Result、Lazy、Machine、Quantity、查询和模块语法。
- N2-02 实现名称解析、作用域、闭包布局和完整模块依赖图；在 Program 中保存只读 AST/绑定布局/源码快照，不保存运行期 Cell 或模块实例。
- N2-03 统一既有名称/控制流/查询纯性等静态诊断、源映射和前端资源准备；不新增静态类型系统，不提前执行分支内的运行时类型检查；不得序列化 Program 或引入进程缓存。
- N2-04 实现原生 `check`，确认不会执行默认值、函数、I/O、Lazy 或宿主初始化。

**交付物：** parser/resolver/program、AST dump、Program/模块快照说明、check golden。
**出口：** 全部语法的接受/拒绝、名称/控制流错误和位置与基线一致；静态调用元数据不要求库函数已能执行；模块图和绑定身份完整；check 的副作用探针没有触发。多请求实际执行隔离在 N3/N6 验证，N2 不能仅凭 const 声明宣称已验证。

### N3：值模型、BigInt、资源和解释器核心

**依赖：** N2。
**任务：**

- N3-01 完成 N0 清单中的核心 Value、定义/模块/命名空间及宿主不透明句柄协议；Sketch 具体值/操作留给 N4。覆盖 BigInt、有限 Float、码点 String、Range、身份/数值相等及精确 Quantity。
- N3-02 完成 ExecutionContext、显式 Frame/调用栈、Cell、闭包、Lazy 和取消点。
- N3-03 完成对象/槽位/载荷/深度/整数位数计量、预约回滚、环安全清理和失败后恢复。
- N3-04 先打通最小 run/io.print 测试垂直链，再依次实现声明/赋值/块/分支/循环、函数/递归/闭包、结构/with/Result/管道/Lazy/Machine/Quantity、模块实例化与查询；每一批用固定答案验收。
- N3-05 验证 Array 活动遍历/别名写入、Map 顺序、shape 默认值/浅复制、查询 keep→order→take→yield 与稳定排序、Lazy NEW/RUNNING/READY/FAILED、跨文件错误及调用 notes。

**交付物：** 核心解释器、资源测试、取消/环/别名样例、核心 run golden。
**出口：** 核心黑盒、边界 L-1/L/L+1、超大整数中间值、闭包/Lazy/错误 notes 全部有独立证据；下一请求不会继承上一请求的对象或取消状态。

### N4：标准库和可选宿主

**依赖：** N3。
**任务：**

- N4-01 逐项移植 io/array/text/math/data/unit，固定参数绑定、纯性、错误和资源需求。
- N4-02 实现文件与严格 JSON，验证原子保存、编码、路径和关闭顺序。
- N4-03 独立实现 SQLite 连接/事务/持久化/线程边界；不得影响核心路径。
- N4-04 移植原生 Web 协议/固定路由、逐请求/显式 shared、转换/合约和有界超时；现有 Starlette/Uvicorn 不能装入原生进程。依赖库/原生可执行启动方式先登记，不能虚构语言层 web.serve。
- N4-05 单独移植 Sketch headless 值、事件、历史、导出/持久化/回放；遵循 sketch ABI 1.0 和既有项目格式，不在核心初始化 GUI。
- N4-06 单独移植 GUI 包，选择并记录原生工具链/线程/事件循环/依赖分发策略；不得以 Python Tk 桥接宣称原生 GUI。真实 GUI 适用专项单独验收。

N4-03/04/05/06 可明确延期到后续能力包；延期任务保持未完成，N4 核心出口只要求 01/02，通过 01/02 不代表 N4 全部完成。N6/N8 按冻结的发布能力集合验收并公开延期清单。

**交付物：** 宿主注册表、每个库的能力状态和测试、应用专项日志。
**出口：** 已声明支持的库与 Python 基线的可观察结果和错误一致；未支持库明确拒绝；连接、线程、文件和模块状态在取消/失败后正确关闭。

### N5：原生 CLI、测试运行器和源码外安装

**依赖：** N3；宿主命令依赖 N4 对应子集。
**任务：**

- N5-01 完成 info/source-info/lex/run/check/test 公开入口、参数位置/错误、text/JSON、UTF-8 重定向、0/1/2/130 和一致资源策略。
- N5-02 移植测试收集字节快照、每 spec 原生独立子进程/临时目录/stdin、仅所选 spec 与公共初始化、稳定汇总字段；空集合、收集错误、失败、超时、输出超额与子进程异常均非成功。
- N5-03 制作 Windows 发布目录或安装包，验证源码外运行、中文/空格路径和离线环境。
- N5-04 用模块枚举、PE 导入表、子进程树和环境变量证明运行时没有 Python。
- N5-05 接入独立 native CI/CMake configure→build→CTest→install smoke 门禁；源码指纹必须涵盖 .cpp/.h/.hpp/.cmake/CMakeLists.txt、依赖锁和测试夹具，不直接沿用只含 Python 的现有指纹。保留原 Python CI，不用原生检查代替它。

**交付物：** CLI、测试运行器、安装 smoke、无 Python 证据和用户文档。
**出口：** 清除 PATH/PYTHONPATH 且不激活虚拟环境仍能运行；所有失败状态非零；进程结束后没有残留原生/宿主资源；能力矩阵与 info 一致。

### N6：双实现迁移和应用一致性

**依赖：** N4 核心出口、N5；可选宿主只在其 N4 子任务通过后进入对应专项。
**任务：**

- N6-01 将全部 Python CLI manifests 映射为原生可执行用例；固定期望来自清单或独立评审的 golden，不在运行时调用 Python 作为 oracle。
- N6-02 覆盖 P09 应用、P08/P10 Web/SQLite、Sketch headless 和适用 GUI 专项；记录不支持项。
- N6-03 比较输出、诊断、资源、取消、文件格式和数据库状态，隔离每次请求/进程。
- N6-04 发现差异时先定位为契约、测试或实现问题，不能直接放宽断言。

**交付物：** 双后端报告、差异清单、修复提交、应用手动验收证据。
**出口：** 原生不会减少原有测试集合；报告列出总数/适用/通过/失败/超时/延期，已声明支持的集合无差异；全部延期能力有记录且不计通过，无静默回退；应用文件格式保持兼容。Python 内部对象单测不强求机械迁移，但每个外部保证须映射到原生黑盒/生命周期测试。

### N7：性能、内存和 AOT 可行性评估

**依赖：** N6。
**任务：**

- N7-01 分离测量源码读取、解析准备、解释执行、完整 CLI、CPU 时间、峰值工作集/Private Bytes 和逻辑资源；不把 profiler 运行时间混入基准。
- N7-02 同时比较冻结的 Python 版 ZZY、其锁定 CPython 上的直接 Python 程序、原生 ZZY；手写 C 可另列。三者同算法/输入/答案，保留各自合理实现并披露资源检查差异；按 P12 方法每变体 3 预热/15 正式，至少两轮独立执行，不混用 P12 旧样本。
- N7-03 评估 AST 热路径、对象布局和资源计量优化；另行判断是否值得提出 VM/AOT/JIT/磁盘缓存项目。本阶段不实现 `build`，任何后端新项目须独立核准范围与验收。
- N7-04 每次只评估一个原生热点候选；无稳定收益可撤回。对象池必须清空请求状态，常量折叠不能移动错误阶段/求值顺序/预算失败位置；任何保留项都须通过资源/诊断/别名与累计回归。

**交付物：** 原始 benchmark、分析报告、内存证据、后端/缓存下一步决策建议。
**出口：** 测量边界清楚，失败单列，结果可复现；只有稳定收益才保留优化；不作“普遍快过优化 C”之类无证据结论。NATIVE-01 不包含 AOT/VM 实现。

### N8：发布门禁和回滚

**依赖：** N5、N6、N7。
**任务：**

- N8-01 完成核心回归、宿主专项、安装 smoke、中文/空格路径、离线和无 Python 检查。
- N8-02 固定原生版本、契约版本、能力矩阵、发布目录、SHA-256 和回滚方法。
- N8-03 做真实适用的 HTTP/Sketch/GUI 手动演示，记录环境、命令、截图和已知限制。
- N8-04 让代码、文档、测试结果和 Git 候选 SHA 相互指向，形成可复核的发布包。

**交付物：** 发布清单、安装包/目录、完整测试报告、手动证据、回滚说明。
**出口：** 发布能力集合全部硬门禁通过，延期能力明确不可用；缺失人工测试、无 Python 或安装证据均不能标记对应门禁完成。代码、构建产物和报告源指纹一致；报告提交可以晚于候选但必须指向同一被测产物。N8 仅生成本地候选，不默认发布、推送或切换入口。

## 5. 测试和证据协议

每个阶段至少保留以下四类证据：固定输入、固定期望、实际命令/环境、结果摘要。期望文件不能在测试运行时由被测后端生成。自动测试和手动测试分开记录；手动截图只能证明截图中的命令和输出，不能替代全量回归。

固定期望首先来自正式契约、现有外部 cases.json 或独立公式/人工推导；Python 对照用于发现差异。没有固定期望的复杂样例可以先记录 Python 输出，再逐项按契约评审后冻结为版本控制夹具，但不能“原生=Python”就自动通过。测试工具可用 Python 协调两个独立候选进程，原生进程本身及原生 test worker 不得以此依赖 Python；另用纯 CTest/PowerShell 验证原生发布包。

报告建议放 `native_runtime/tests/` 下的夹具/阶段说明和 `benchmarks/results/native/` 下的正式原始数据；中间输出放 `dist/native-*`。每条结果含用例 ID、阶段、支持等级、实际 exe/产物 SHA-256、源码/策略/依赖指纹、构建类型、命令、stdout/stderr、退出码/超时和清理结果。预先登记允许归一化的临时目录/路径，不屏蔽数值、错误码/位置或输出顺序；代码/构建选项变化后不沿用旧测试结果。人工证据遵循现有目录规则，未实际操作不生成“通过”截图或记录。

必须覆盖：严格的 Int/Bool/Float 区分、任意精度和中间值；求值顺序、别名、闭包捕获、Lazy 状态和稳定排序；check 无副作用；资源超限、取消、宿主错误和下一请求恢复；Web/SQLite/Sketch 的连接、线程、关闭和持久化；原生 EXE 的导入表、进程树和环境变量。

禁止以下“优化”或验收捷径：降低资源检查频率；删除诊断和 notes；把 BigInt 改成静默 Int64；把不支持功能交给 Python；在 check 执行用户代码；用静态检查代替真实运行；因原生失败减少黑盒用例；把逻辑预算冒充 RSS；只在仓库目录运行而不做源码外安装测试。

## 6. 取舍、风险和延期项

原生实现的主要难点是完整复制 BigInt、容器环、闭包/Lazy、模块图、资源释放和宿主 ABI，而不是把循环翻译成 C。C++ 运行时可能降低启动和内存开销，但不保证胜过优化 C；AOT 可能因编译时间、代码体积、宿主边界和取消语义变慢。必须用 N7 的实测决定，而不是用设计直觉决定。

本计划保留但暂不默认采用的方案：

- **字节码 VM：** 相对 AST 可能减少节点分派，但增加指令设计/源映射与移植面；首版先移植 AST，有热点证据后另立项目。
- **AOT/JIT：** 可能提高稳定算术热点性能，但增加编译器、调试、取消和安装复杂度；NATIVE-01 只评估，不实现。
- **磁盘 Program 缓存：** 可能减少重复解析，但带来 schema、路径、权限和失效问题；首版不提供，不能私自读取不可信缓存。
- **自动后端选择：** 可能改善用户体验，但会使结果、依赖和问题复现不确定；在 N8 前禁止透明切换。
- **第三方 BigInt/JSON/HTTP 库：** 可减少重复造轮子，但须检查 ZZY 数字标签/重复键/资源原子性、许可证和离线构建；N0 或对应宿主子阶段记录选择后再引入。
- **先移植 GUI：** 能快速展示，但会掩盖核心语义和无头测试问题；先完成核心、CLI、文件/SQLite/Web headless，再决定 GUI。

如果某项能力暂不实现，应在能力矩阵写明：原因、替代入口、影响的测试/应用、预计重新评估阶段和用户看到的诊断。延期不是删除，不能通过删文档或删测试隐藏。

## 7. 首个任务和 Agent 交接格式

首个实现任务是 N0-01：只盘点并冻结现有语义、错误、资源和测试期望，不修改 Python 解释器，不创建伪实现。N0-01 通过后才能进入 N0-02/N0-03；N3 通过前不能宣传 zzy-native 是完整 ZZY；N8 通过前不能替换默认入口。

当前文档的任务编号是原生路线唯一编号源。每次调用可以完成一个阶段，但 N3/N4 较大时应按最早未完成子任务接续，子任务通过后可继续同一授权阶段，无需反复请求确认；阶段外的工作不自动进入范围。已有实现必须先复核而不是从头重写。

每次 Agent 交接必须回答：

1. 本次完成了哪些任务编号，哪些没有完成，为什么？
2. 改了哪些文件，新增了哪些契约或能力状态？
3. 运行了哪些命令，环境、输出和失败样例是什么？
4. 是否验证无 Python、资源/取消/清理和源码外运行？证据路径是什么？
5. 当前 Git SHA、未提交修改和下一步唯一推荐任务是什么？

本文件只定义开发顺序和验收门禁，不表示任何 N0—N8 已完成，也不改变 P12/P13 的当前任务状态。

## N1 顺序例外（2026-11-17，用户明确授权）

N0-01/02/04/05 的语义、逐特性能力、E402、所有权及固定 golden 证据已复核；N0-03 仍未完成，N0 总出口未通过。本轮仅暂缓 CMake configure/build、CTest 与安装验收，使用已有 GCC 8.1.0 实现并验证 N1-01—04。此授权覆盖原有“未过 N0 不进入 N1”的顺序限制，不覆盖正式构建门禁；不安装工具链，不进入 N2，不修改 Python 默认入口，不回退 Python。

N1 通过时只能记录“N1 实现与 GCC 验证完成，正式 CMake/CTest 验收待补”。以后必须对最新代码重新执行 Debug/Release 配置、构建、非空 CTest、install 与源码外 smoke，不能沿用 N0 原型证据。

## N0-03 正式补验收说明（2026-11-18）

上文N1顺序例外保留为历史。用户本次明确要求对最新N1代码补齐正式构建：已有CMake4.5.0、VS2022/MSVC19.40，Debug/Release各32项非空CTest、Release安装及仓库外发布副本已实测。没有改变任务编号、依赖或出口标准；详细结果与未验证边界见[正式报告](../../native_runtime/tests/msvc-report.md)，当前状态只维护于todo。

N0出口要求离线构建、非空CTest、冻结决策、环回收/配额和未支持能力拒绝；N1出口要求固定词法、位置/路径、无Python和坏输入。上述证据已具备。手动Ctrl+C、Sanitizer与干净缺CRT主机仍未执行，本阶段不声称这些验证通过；后续对应N5/N8门禁不得豁免。下一阶段N2需另行开展，本次不实现。

## N2-01—04 实施记录（2026-11-18）

用户确认 N1 技术验收后，按 N2-01→04 实际实现 Parser、不可变 AST、Resolver、绑定/传递捕获布局、精确静态字面描述、规范路径模块图和 `check`/`program-info`。不进入 N3，不求值、不创建 Cell/Frame/Value/模块实例，不执行默认表达式、函数、Lazy、spec、I/O、SQLite、Web 或 GUI。集中接口见 [Program契约](native-program-contract.md)。

Parser/Resolver 由 `native_runtime/include/zzy_native/{ast,parser,program,resolver,literals,prepare,program_dump}.hpp` 提供；宿主仅以 `host_metadata.hpp` 的冻结描述参与名称/纯性判断。`main.cpp` 的 check 成功返回0且静默，run/test仍E402/2；program-info 是确定性 JSONL 观察接口，不是可读缓存。

独立原生10项单测、848条既有check固定期望、850条PowerShell固定期望和17项Program观察器通过。GCC和直接MSVC Debug/Release构建均真实运行；CMake目录在当前会话访问被拒，正式 CMake/CTest/install 尚未对 N2 最新源码重跑，不能沿用 N1 的32项结论。AST/Resolver/模块图和check边界已验收，实际值执行、跨请求隔离及宿主运行能力留给N3/N6。

## N2 正式构建与交付补跑（2026-11-18）

上文N2实施记录中的CMake/CIM/Git权限限制是补跑前历史。用户恢复工具访问并要求补跑后，已对最新N2源码执行正式CMake/MSVC Debug、Release配置/构建，各44/44非空CTest、固定词法87/check850/CLI62/Program观察17、各58条过程验收及Release安装/源码外副本各9/9。没有沿用N1旧32项结果；失败修复、产物SHA与未验证范围见[N2报告](../../native_runtime/tests/n2-report.md)。N0-03/N1及N2静态出口已满足，下一项N3-01；本次不求值，不改P12/P13或默认入口。

### N4-02 交接更新（2026-11-18）

N4-02 已按依赖完成：四个文件和两个 JSON 接口已在 C++17 原生运行时接线，使用请求所有权、Windows 宽字符文件 API、同目录临时文件和 MoveFileExW 提交；JSON 使用请求内显式栈，不依赖第三方解析器或用户代码。MSVC Debug/Release CTest、固定清单、CLI 文件黑盒、安装副本和相关 Python 回归均有新证据，详见 `native_runtime/tests/n4-02-report.md`。N4-03 SQLite、N4-04 Web、N4-05 Sketch headless、N4-06 GUI 继续保持未完成。

### N4-03 交付更新（2026-11-19）

N4-03 已按集中 SQLite 契约完成。`db.transaction`/`db.query` 使用 Windows SDK 系统 SQLite，连接和事务均请求所有权、同线程、幂等关闭；authorizer、绑定、1 秒查询期限、250ms 锁等待、取消和逻辑配额均有实现。MSVC Debug/Release CTest 各 75/75，四个同进程探针与 50 个独立 CLI 程序各通过；OFF 构建返回 E402/1；Release 安装和仓库外副本再次通过。报告、DLL sourceid/签名/哈希、失败原件及复现命令见 `native_runtime/tests/n4-03-report.md` 和本轮 `dist/native-n4-03-work`。没有把 SQLite 内部 RSS 当作语言配额，没有加载 Python，也没有修改 Python 应用文件格式。

未验证人工 Ctrl+C、Sanitizer、其他 OS、缺 VC Runtime 主机、Web/Sketch/GUI 及全量 N5 test；下一项 N4-04 Web。

### N4-04 交付更新（2026-11-19）

原生 Web 已按 [集中契约](../runtime/web.md#n4-04-原生-http-宿主) 接入独立可选 EXE，离线构建使用固定版本 cpp-httplib 与 Winsock。真实 HTTP 覆盖默认/显式 shared、冻结与交错请求、shape 合约及静态 OpenAPI、容量/超时/断连/关闭、SQLite 取消回滚及重启。MSVC 两配置各 76/76 CTest，源码外安装副本和模块审计通过，见 [N4-04 报告](../../native_runtime/tests/n4-04-report.md)。下一项 N4-05，N4-06 仍待实现，Python 默认入口不变。

### N4-05 首批交付（2026-11-19）

几何、图层、分组历史与 SVG 已有 [首批实现/验收报告](../../native_runtime/tests/n4-05-geometry-report.md)。按 N4 分轮规则保留 N4-05 未完成；其余 headless 项目读写/对象/图案/回放/事件继续作为下一批，N4-06 不提前进入。

### N4-05 和 N4-06 交付（2026-11-19）

项目 v1、对象、图案、回放及事件登记已通过 [N4-05 验收](../../native_runtime/tests/n4-05-report.md)。独立 Windows GUI 包完成窗口、事件及生命周期专项，见 [N4-06 验收](../../native_runtime/tests/n4-06-report.md)。下一项 N5-01。

## N5 当前交接（2026-11-21）

N5-01—05 本机技术出口已满足，详见 [N5 报告](../../native_runtime/tests/n5-report.md)、[CLI 契约](native-cli-contract.md) 和 [原生指南](../../native_runtime/README.md)。Debug/Release 各 83/83 CTest，安装副本 CLI 83/83、spec/进程 19/19；独立 native CI 和含 C++/构建/依赖/夹具的源码指纹均已接通。无 Python 结论包含 PE、实际模块、worker 树及受控环境。仅本地提交，未实跑 GitHub 远端任务；不将未测 Sanitizer/缺 CRT 主机/物理断网或人工操作写成通过。下一项 N6-01，不提前修改默认入口。
