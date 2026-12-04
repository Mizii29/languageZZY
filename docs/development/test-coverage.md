# ZZY 黑盒覆盖与验收计划

更新：2026-10-31｜状态：核心矩阵、校园应用、P08/P10互联和P11已选优化已有实现与自动证据；P11人工M01/M02已补完核验，真实GUI自动检查与人工操作分开记录

本文件将 [syntax.md](../language/syntax.md) 与 [stdlib.md](../language/stdlib.md) 的可观察规则映射到测试类别。它不是测试集或通过报告；实际用例需用 `.zzy` 编写并通过真实 CLI 一键运行。

最终提交候选的执行顺序、自动/人工分工及放行标准见 [最终测试计划](final-test-plan.md)，逐项操作与结果见 [人工测试统一目录](../manual-tests/README.md)。持续回归实现见 [CI设计](ci-design.md)：2026-10-20接通工作流及10项门禁自检，2026-10-22新增 [日志轮转配置](../runtime/logging.md) 及10项日志自检；当前P11累计报告为2072项、独立黑盒仍1738项，真实HTTP/Schema23项、真实Tk自动11项，详见 [P11](../../tests/p11/README.md)。历史P08的2027/14/6项保持原阶段统计；P11人工补测按[当前方案](../manual-tests/p11-20261030/README.md)执行。实际本地结果见最新开发记录，云端及人工通过不由脚本落地推断。

P02 实际映射见 [tests/p02/README.md](../../tests/p02/README.md)：279 个 run/check 期望覆盖 EXPR、BIND/CTRL 的非函数部分、ARRAY、SHAPE、输入及本阶段资源边界。ARRAY-02 的异常/取消清理、版本与配额原子性使用宿主测试补充。库回调、JSON 和模块的 P05 证据见下文，缓存仍是待验证计划，不将整张矩阵视为已通过。

P03 实际映射见 [tests/p03/README.md](../../tests/p03/README.md)：234 个 run/check 期望覆盖 FN-01、BIND-01、CTRL-01 的函数部分及调用顺序、参数/返回注解、名义身份、错误位置、check 零执行和调用/槽位/对象资源边界。10 个运行时宿主测试验证布局、复用隔离、引用环与失败清理；运行器另补 2 项防假成功/notes 测试。Lazy 的 P04 证据见下文；模块/跨文件调用的 P05 证据见下文，完整 RESOURCE-01/02 仍待后续阶段。

P04 实际映射见 [tests/p04/README.md](../../tests/p04/README.md)：317 项独立 run/check 期望、12 项运行时宿主和 12 项 spec/trace/运行器测试。覆盖 RES/LAZY/PIPE、MACHINE/UNIT/QUERY 的核心及 TEST 状态隔离；UNIT-02 的 unit 库/JSON、MACHINE 模块导出和 TEST 模块/文件库隔离依赖 P05，未宣称完成整张矩阵。

P05 实际映射见 [tests/p05/README.md](../../tests/p05/README.md)：369 项独立 run/check 期望与 18 项集成/宿主检查，覆盖完整核心库、Map/严格 JSON、单位库、导出定义与查询封装、文件失败保护、模块与 spec 的状态/源码快照隔离。补 MOD-01、LIB-01、JSON-01/02、QUERY-03 与 TEST/CLI 跨文件部分；完整默认容量矩阵、全部指南和真实终端中断仍留 P06，缓存优化与可选扩展不算本阶段完成。

P06 当前汇总见 [tests/p06/README.md](../../tests/p06/README.md)：33 条核心规则逐项列出实际正常/边界/错误用例，九组变形 spec、15 个指南片段、真实 Ctrl+C/进程树、20 个生效限额的小配置相邻边界及关键默认边界。最大默认容器/对象/槽/载荷压力、其他 OS、缓存优化未验证；历史段落只描述当时范围，现状以此映射及最新日志为准。

## NATIVE-01 N0 原生实验覆盖

N0 的盘点、能力矩阵、固定 `.zzy` golden、堆图和源码外过程验收分别见 [inventory](native-runtime-inventory.md)、[capabilities](native-runtime-capability.md)、`native_runtime/tests/golden/`、[heap evidence](../../native_runtime/tests/heap-evidence.md) 和 [N0 report](../../native_runtime/tests/n0-report.md)。
这组测试不替代 Python 核心黑盒：原生只有 `info`，其余命令按 E402 拒绝；堆实验只证明对象环/配额/清理，不证明语言执行。
固定覆盖包含 Array/Map/Closure 环、别名根、每请求 owner、事务预算、取消/内部错误/恢复、空集合失败、PE/模块无 Python 和源码无副作用。
Debug/Release 直接 GCC 原型 12/12 堆例与 Debug/Release 各32 条过程验收通过；CMake/CTest、MSVC、安装、真实 Ctrl+C、Sanitizer、完整 run/check/test 仍是未验证证据，不能从脚本通过推断。

## 1. 核心覆盖矩阵

| 编号 | 范围 | 正常与边界 | 必测错误/副作用 |
|---|---|---|---|
| LEX-01 | 固定符号与源码 | 括号分组、五颜文字、长关键字、中文、BOM/CRLF、`0..<5` | 内部空格/全角、非法字符、旧写法、注释与字符串内不识别关键字 |
| LEX-02 | zzysay 注释 | 行首/行尾/EOF 单行、多行/行内结束、CRLF 与空正文、注释两侧词项分开 | 未闭合多行定位起始、旧井号拒绝、紧邻冒号、两个起始串前缀、标识符内不截断、zzyending/my_zzyend/中文边界、裸 zzyend 错误；普通/raw 字符串和单行正文不触发结束词，多行不嵌套 |
| LEX-03 | 状态箭头与单位词项 | `-->`/`--`/`->`/`-`、`<<`/`<` 最长匹配；数字 `::` 单位与限定名字 `::{` 区分 | 注释/字符串内不误识别；`--x` 拒绝双负号；未知单位完整名称；原文数字/span 不丢失 |
| MACHINE-01 | 定义/构造/类型 | 合法图、自环/环、相同事件不同源、独立实例、模块定义导出、名义注解 | 空图、空事件、解码后重复边、嵌套定义、重复名字、错初始状态/参数；check 不构造或发送 |
| MACHINE-02 | 发送/引用 | 成功 Result、失败固定消息且不改状态、别名共享、左/右各一次、合法 Result 函数传播 | `.state` 只读、未知字段、冻结实例/嵌套冻结、连续发送语法拒绝、跨上下文实例隔离、先准备 Result 后修改 |
| UNIT-01 | 字面/运算/类型 | 秒毫秒/米厘米精确换算、负数/零、小数字面、速度、无量纲 Quantity、名义值相等 | 未知单位 E306、跨量纲加减/比较 E213、Bool/数量下标/整数除法拒绝、零除、数量常量模式拒绝 |
| UNIT-02 | 库/显示/资源 | make 的 Int/实际 Float、format 精确有理数、str 规范维度顺序、变量名与单位标签独立 | 错参数/单位/量纲、Float 不偷偷变十进制精确、分子分母/中间值限额、Machine/Quantity 嵌套 JSON 拒绝 |
| STR-01 | 字符串 | 六种转义、raw、URL、反斜杠、字面 `[OoO]n` | 未知/悬空转义、缺引号、物理换行、解码长度不影响源码定位 |
| EXPR-01 | 优先级/数值 | `2+3*4=14`、负整数除法与取余、大 Int、有限 Float | Bool 算术、除零、溢出、比较链、错误注解、JSON 非有限值 |
| EXPR-02 | 逻辑/顺序 | 严格 Bool、短路、从左到右 | 被跳过的打印/输入不执行、错误后不执行后续参数 |
| BIND-01 | 绑定与作用域 | zno/zyes、遮蔽、数组别名、参数重绑定 | 重复/未声明/自引用、zno 重绑定、赋值目标和右侧各求一次 |
| ARRAY-01 | 索引与修改 | 零索引、空数组、copy 浅拷贝、push/pop | 负/Bool/越界、遍历时通过别名增删在修改前拒绝、最后一轮/break 仍拒绝 |
| ARRAY-02 | 生命周期与版本 | 替换允许、后续迭代读新值、嵌套遍历 | 异常退出后可追加、替换也使内容校验缓存失效、宿主不绕过写入口 |
| SHAPE-01 | 构造与默认值 | 字段类型、顺序、新数组默认、外部数组默认共享 | 缺必填/额外/重复、默认值误共享、默认引用其他字段、失败后的副作用 |
| SHAPE-02 | with/字段 | 不重跑默认值、旧值保留、浅层共享 | 错字段/错类型、不同 shape 字段相同仍不兼容、错布局快路 |
| CTRL-01 | 分支/循环 | 全部分支、零次/嵌套、正负 Range、String 码点 | 非 Bool、零步长、非法 break/continue、跨函数跳转 |
| FN-01 | 函数与闭包 | 自递归、高阶/匿名、每调用独立、每轮捕获独立 | 个数/类型/返回错误、未声明互递归、闭包被过早回收 |
| RES-01 | Result/匹配/? | 成功失败、payload 局部、提前返回 | 消息非 String、模式重复/无覆盖、顶层/匿名/Lazy 直接 ?、失败后副作用 |
| LAZY-01 | Lazy | 创建不求值、首次读当前值、两 wake 一次、缓存对象引用 | 非 Lazy、环依赖、缓存原错误不重执行、取消/配额不得成为永久缓存 |
| QUERY-01 | 条目/作用域/封装 | 条目可省略、默认 asc、链式查询、当前项字段/下标、外层参数、函数/模块封装 | 缺/重复/乱序条目、take 含 @、普通表达式 @、条目中嵌套查询/管道/Lazy/匿名/传播、check 零执行 |
| QUERY-02 | 顺序/排序/结果 | 源一次、浅快照、新 Array、筛选/键/投影各一次、稳定 asc/desc、Int/Float 大值、String/Quantity 键、空输入 | keep 非 Bool、负/Bool take、take=0 仍报 keep/order 错、混合/Bool 键、不同量纲、原数组保持不变、错误 span/输入下标与阶段顺序 |
| QUERY-03 | 纯性/别名/库 | 白名单真实原生绑定、核心不依赖库、外部变量读取、选出对象仍共享引用、重复调用读新数据 | I/O/发送/写入/用户或动态调用拒绝、原生名遮蔽拒绝、结构默认/wake 不执行、不可提前隐藏后段除零/错字段、导出调用隔离 |
| PIPE-01 | 管道 | 第一/中间/末尾参数插槽、阶段和实参顺序 | 无/多/嵌套 @、左侧副作用只一次、不自动 unwrap/wake/fuse |
| IO-01 | I/O/转换 | Unicode、空行、EOF、CRLF、空提示、safe_int、write_atomic | 错格式/类型、UTF-8/写入/关闭/替换失败保留旧文件、独占临时文件/并发保存、stdout/stderr 分离 |
| LIB-01 | 批量库 | 整数 sum/stats、空统计、稳定 sorted、map/filter 次数 | Bool/Float 拒绝、源数组不变、filter 非 Bool、回调错误立即停止 |
| JSON-01 | Map/JSON | 嵌套、显式 Null、键序、合法共享引用、标准转义 | 缺键、重复键、循环、非有限/`1e400`、函数/任何 Lazy/Result、深度/容量 |
| JSON-02 | data.kind / 外部数据 | 七种 JSON 类别及 other、Bool/Int/Float 区分、容器只看外层 | 错实参数量；Result/Lazy 不解包/唤醒、循环容器不遍历；查询中不因纯性绕过白名单；应用先判断类别再访问 |
| MOD-01 | 模块/check | 相对路径、导出、同上下文初始化一次 | 循环导入、未导出名字、check 零副作用、依赖更改后缓存失效 |
| TEST-01 | spec/断言/观察 | 每例新上下文、模块/Lazy/文件隔离、观察一次 | 断言 false/非 Bool、坏清单/空收集/超时非成功、断言自身失败的外部对照 |
| CLI-01 | CLI/诊断 | run/check/test、0/1/2、错误 span/JSON schema | 缺文件/参数、无 Python 堆栈、确定性错误码、原文列和编码一致 |
| CLI-02 | 诊断与入口边界 | diagnostics 四例、JSON Lines、BOM/CRLF/Unicode/Tab/EOF、中文/空格路径 | null span、跨文件/调用/Lazy 位置、trace/error 区分、Ctrl+C 130、内部缺陷不伪装用户类型错误、io 与 use 路径基准不同 |
| RESOURCE-01 | 核心容量/清理 | 边界输入、超长 Unicode 名字、多个结束词候选、依赖快照与有界缓存 | 数字/Token/语法/依赖深度/数量、容器/输出上限；前端 E211 退出 2、运行退出 1；淘汰不中止活跃 Program，哈希/解析字节一致 |
| RESOURCE-02 | default-v1 / 配置 | 每项 L-1/L/L+1、在用对象/槽/载荷计量、有效配置哈希 | Bool/0/负/未知键/重复键/版本/坏配置 E401；宽配置缓存不能绕过紧配置；最后诊断预留、别名/回收/引用环、无限循环由测试硬超时回收 |

所有公开标准库接口至少覆盖正常输入、空/极值/引用边界与错误输入；矩阵按类别组织，实际清单细分到具体函数，不能用一个 sum 用例替代全部 LIB-01。

Lazy 的 FAILED 状态复用需宿主层用例或后续公开嵌入 API 验证：当前语言普通运行时错误会结束 run，没有 try/catch。ZZY 黑盒先覆盖首次错误、循环唤醒与作为普通值的失败 Result 缓存，不伪装可在致命错误后继续执行两次 wake。

ARRAY-02 致命异常后同一上下文的计数清理也由原生层/后续公开嵌入 API 检查，普通 ZZY 不能在致命错误后继续 pop。ZZY 黑盒验证正常结束/break 后可修改，以及错误即停止的外部期望；不把内部清理义务伪装成可运行脚本。

## 2. 运行器与外部期望

当前外部入口为 `python -X utf8 -m tests.blackbox`，整合 lex/run/check 清单、校验、进程捕获与报告，具体字段见 [tests/README.md](../../tests/README.md)。`python -m zzy test examples/features-spec.zzy` 已实现；不要以 test tests/ 混收预期非法程序；下列完整能力按后续阶段补齐。正常 spec、固定输出程序、非法源码分别保存；非法源码不混入会一次性解析的正常 spec 文件。

外部 JSON 清单至少记录：用例 ID、`.zzy` 路径、运行模式、stdin、stdout 期望、stderr 错误码/位置或确定性文字、退出码、超时和工作目录。比较文本只统一 LF/CRLF，不随意 strip 空白或忽略额外输出；JSON 诊断按结构比对，路径采用清单约定的相对定位，避免机器绝对路径影响可移植性。

按路径排序收集；每个外部用例新进程，每个 spec 新执行上下文并隔离导入实例与文件。超时终止用例且记录失败，子进程启动失败也失败；全部失败包括收集错误均计入总数并返回 1。结果报告记录命令、版本、数量和失败详情，禁止把未执行写成通过。

stdout/stderr 并行有界读取，输出超额明确判失败，不只截断后继续比对成功；避免只读一条管道导致另一条写满死锁。超时/取消回收子进程树、句柄和临时目录，确保启动的 GUI/服务不遗留到后续用例。新增收集损坏、持续输出及派生进程场景，不把资源清理与等待遗漏当成功。

运行器默认每例 10 秒、stdout/stderr 各 1 MiB，覆盖值与生效资源配置写入清单。为验证最终 E211 诊断的预留区，相关资源用例显式把外部 stderr 捕获上限设为运行限额加 4 KiB；仍不能因截断而通过。诊断样例以 [diagnostics.md](../language/diagnostics.md) 为依据，容量测试按 [resources.md](../runtime/resources.md)；不得把设计样例当作已采集的真实输出。

## 3. 变形测试：补充固定答案

增加用 ZZY 编写的关系断言，覆盖多个确定性输入：

- 整数数组满足 `array.sum(array.copy(a)) == array.sum(a)`；复制结果与源身份不同，源不变。
- `sum(a)` 对整数排列保持一致；Float 不使用该关系，因为顺序会影响舍入。
- `array.stats(a).count == len(a)`、`.sum == array.sum(a)`；非空时 min/max 与独立逐项参考实现一致。
- 连续结构 with 与逐字段更新得到相同字段值，同时原结构保持旧字段值；不直接以结构 `==` 断言内容。
- 支持类型的 JSON 编解码往返保持标量和容器内容；Array/Map 用逐项参考比较，不用身份 `==` 冒充深比较。
- 同量纲数量在单位换算前后相等，`(distance / duration) * duration == distance`（duration 非零）；另保留 `2::s + 500::ms == 2500::ms` 固定答案。
- 状态机非法事件前后 `.state` 相同；已知事件循环回到原状态，同时核对每步固定 Result 和两实例隔离。
- 查询与分阶段参考筛选/键排序/截取/提取得到相同元素序列；空/同键/desc 与 take=0 另配固定答案和错误清单，不用 Array 身份相等冒充内容比较。
- 对声明为无副作用的示例，带唯一插槽管道和普通调用得到同值；另用计数/输出序列验证有副作用时只求一次。

关系测试仍可能让两个有同样 bug 的函数互相印证，因此同时保留人工固定结果、外部输出清单和独立算法。它是补充，不能替代完整黑盒集。

## 4. 优化和可选扩展

每次优化回放同一批 `.zzy`，比较值、输出、错误码/位置、副作用顺序和别名行为；若选 VM 则 AST/VM 也做此对照。变形用例在未优化和优化执行路径中均运行。

常量折叠加入死分支除零/错类型、超预算大数字/文本的 check 零执行用例；候选失败保留原节点，执行到它时才报原诊断。缓存用例包括字节/条目限额、依赖修改、相同 mtime 不同内容及正在执行版本不被淘汰破坏。

数组校验缓存用例先缓存整数数组，再通过第二个别名将元素替换成 String/Bool，下一次 sum 必须报 `E201`；改变长度、宿主写入、清空或重新填充也必须失效。只有“不变数组快”的用例不够。

Web 若实施，补默认大整数拒绝/显式字符串、只读嵌套模块数据、模块级 Lazy/可变闭包拒绝、独立请求、事务失败回滚、重启持久化和服务仍可用。shape 合约若实施，补“缺字段不等于 Null”、常量默认新建、嵌套路径错误、未知字段拒绝、生成 schema 与实际校验一致。

配额若实施，定义独立于 AST/VM 指令数的语义计步点，比较两引擎的中止位置；宿主调用自带超时。当前这些都是验证设计，不是已通过结果。

## 5. 已选 E：sketch 扩展覆盖

完整接口以 [sketch.md](../features/sketch.md) 为准；扩展发布时纳入一键 headless 测试，GUI/线程检查另列平台与真实执行记录。

| 编号 | 范围 | 正常/边界与必测失败 |
|---|---|---|
| SKETCH-01 | 几何/原生类型 | 初态/坐标、抬落笔、负距离/角度、home、正负半径/extent、完整圈闭合、折线/曲线、dot；Bool/非有限/范围拒绝、跨画布/上下文/冻结、输入后改不影响旧路径、批量失败无部分写入 |
| SKETCH-02 | 填充/文字/图层 | 固定填充颜色、evenodd/闭合不动笔、cancel 恢复、字体方向、显示/锁定/顺序/对象擦除；E214 配对/嵌套/未完成导出、未知 ID、无效名称、普通信息快照/查询不加白名单 |
| SKETCH-03 | 历史/回放 | 多笔全局顺序、位置/方向/样式恢复、分组一次撤销、redo 分支、新编辑退出回放；不重跑随机/I/O/回调、历史容量提前拒绝、清历史后不伪称可完整回放 |
| SKETCH-04 | Drawing/文件 | capture 不含背景/句柄、stamp 变换/线宽/顺序且不改 Pen；源修改不变快照、SVG 几何、严格项目往返/版本/引用、PNG 缺依赖、写失败保留旧文件、异常临时文件清理 |
| SKETCH-05 | 图案库导出 | 合法名、[OoO]/引号/Unicode/JSON 指数数据、同前端检查、跨文件导入调用、首次解码/再次 Lazy 命中；非法名/空图案失败、生成错源码不发布、check 不解码/画图、不暴露任意宿主对象 |
| SKETCH-06 | GUI/事件/取消 | headless/check 不 import Tk、缺 Tk Result、单 show/回调签名/顺序/坐标、正时间 Quantity/计时取整、timer 取消；满队列/关窗独立控制、长回调/批量取消、草稿/回调/线程等待清理，无窗口回放与 GUI 结果一致 |

ZZY 黑盒核对状态、解析后的导出几何和项目内容，不能以 Drawing/容器身份相等当内容一致。原生层单独验证线程归属与故障注入，不代替作业要求的 ZZY 完整黑盒。声明 GUI 可用的版本必须真实离线验收窗口，缺环境注明未运行；E1—E4实际映射与最终验收门禁见tests/e4，不沿用旧子阶段计数。

## 6. 应用与基准的补充验收

默认应用按 [campus-app.md](campus-app.md) 实施 APP-01—03：格式/类型/ID 校验、坏文件不覆盖、加载提交原子性、未保存提醒、撤销/重做、ID 耗尽与历史容量。数据错误由 ZZY 校验函数返回业务 Result；宿主故障注入只帮助验证 I/O 失败，不能代写校验逻辑。真实 .zzy 应用及外部磁盘/输出期望都需要存在后才算通过。

P07 的 B01—B09 与 [performance.md](../runtime/performance.md) 第 3.4/3.5 节对应。先比对完整正确结果，再计时；检查每样本复位、批内初态、版本/资源策略一致和失败未被删除。基准驱动用核心内部入口，不以 P08 尚未实施为由缺少纯执行测量；Python 样本生成/数学核对只验证期望数据，不证明 ZZY 性能或语义正确。


P07实际证据：配对源码与独立固定答案位于benchmarks/zzy、python、expected-small.json，三档原始样本及失败矩阵见 [性能报告](../runtime/performance-report.md)。tests/test_p07_benchmarks.py的9项测试覆盖18个真实配对CLI、9个不执行代码的check、空/小规模及批内复位、完整排序与输入未变、非法类型/部分和超限、错答案/超时/空清单、原始证据缺失/输入改动、实际运行时快照选择及缺样本不计算比值。tests/test_p07_locations.py的2项测试验证cwd变化后的文件/行列与跨运行器状态隔离和失败释放。优化后完整1744/1744通过（含原1588外部清单），无跳过或expected failure。

性能失败不冒充功能通过：基线12个大规模预检超时、24个配对未测量，正式样本中1个整请求超时均保留；这些规模的未完成结果明确未验证。性能计时与cProfile/tracemalloc及一次性stdin探针分开，不把P08接口、Program缓存或所有默认最大容量压力写成已实现/已测。


P09-01前置证据见 [tests/p09](../../tests/p09/README.md)：23项既有CLI期望在4MiB应用配置重跑，加2项实际info/文件边界检查；联合18项P05集成回归43/43通过。当时业务尚未实现；此后真实应用验收见下文，不将该前置验证算应用通过；详情见 [应用README](../../apps/zzy-campus/README.md)。


P09实际映射：[coverage.json](../../tests/p09/coverage.json)覆盖应用README全部15行APP-01—03/CHECK矩阵并引用22个实际方法，含160组独立格式/字段期望、任务/文件临界、状态/别名/恢复、真实Ctrl+C及原子文件故障。用户交互和磁盘结果由CLI黑盒验证，权限/写入/关闭/替换故障由宿主注入后运行真实ZZY业务，不新增Python业务实现。源码有效行、真实命令和未测范围见[tests/p09](../../tests/p09/README.md)。

P09最终完整门禁：1791/1791，806.968秒，无失败/错误/跳过；[全量报告](../../tests/p09/results/all-tests.json)、[环境/源码/限制与验收](../../tests/p09/results/acceptance.json)。上述应用边界是真实执行证据，不推断其他平台或最坏组合容量。

## E1—E4 实际映射

完整映射见[tests/e4](../../tests/e4/README.md)：E1/E2/E3/E4独立CLI清单加宿主不变量/故障注入，默认一键收集；真实Tk GUI另跑并验证线程、像素、事件、回放、关闭及满队列。项目保存后另进程加载/undo与导出函数库复用均实际执行，check不产生输出文件、不解码Lazy。E4最终回归、真实GUI与离线验收均已通过；实际数字见results/all-tests.json、gui.json、installed.json为准。旧tests/e1报告只证明当时子集，不覆盖后续改动。

## P08-01 HTTP子集

[专项证据](../../tests/p08/README.md)：真实TCP HTTP、网页GET/POST、严格JSON/安全整数、错误恢复、大小边界、慢body/执行超时、断连、独立请求及关闭；核心无可选依赖检查另跑。P08-01历史报告不覆盖共享捕获或Python嵌入；当前后续任务证据见下项，P08-04数据库仍未验证。

P08-02：tests/test_web_shared.py覆盖嵌套冻结、只读闭包捕获、Lazy/Cell/原生句柄拒绝、导入模块默认捕获、原生名义类型身份及失败/关闭资源释放；tests.web_http新增屏障强制交错、只读失败后恢复、忙worker事件循环响应及真实lifespan关闭；启动取消后晚到快照的回收另用受控ASGI生命周期测试。当前完整门禁见tests/p08/README.md，不推断公开嵌入/SQLite。

P08-03：tests/test_embedding.py执行真实ZZY夹具，覆盖严格Python类型、Bool/Int、有限数/Unicode、输入输出别名、64/65层及配额边界、循环与全部不支持值拒绝、load/check不执行、依赖快照、错误定位、初始化失败、取消/IO/资源释放、并发与活动close；tests.web_http新增与Python调用同一greet的真实HTTP正常/错误对照。scripts/ci_installed_probe.py验证核心无可选依赖安装后的公开API。最终计数与未验证范围见tests/p08，不推断SQLite已实现。

P08-04/05本轮新增SQLite事务与独立任务示例；实际db签名、提交/回滚与取消边界以docs/runtime/web.md为准。SQLite专项、真实HTTP重启、安装和完整回归证据见tests/p08；当前验收状态见todo。

## N4-03 原生 SQLite（2026-11-19）

`native_runtime/tests/native/sqlite.cpp` 的 `lifecycle`、`cancellation`、`concurrency`、`resources` 四项必须按名称收集；CTest 空选择门禁拒绝零用例。`native_runtime/tools/test-sqlite.ps1` 保留 50 个独立程序和外部答案，覆盖参数绑定、事务成功/回滚、锁/并发、Unicode/持久化、禁止 SQL、坏结果、资源边界、超时和后续恢复；错误路径检查稳定错误码和无后端堆栈。`test-sqlite-modules.ps1` 独立核对 System32 DLL、签名、空 PATH/无效 PYTHONPATH、进程树及无 Python/Tk。Debug/Release 各 75/75 CTest、50/50 SQLite CLI；OFF 构建 `sqlite-disabled`/`cli-info` 为 2/2。安装副本再次执行通用、文件/JSON 和 SQLite 专项。未验证人工 Ctrl+C、Sanitizer、其他 OS、干净缺 CRT 主机及 Web/Sketch/GUI。


## N4-04 原生 Web（2026-11-19）

独立 [HTTP 观察器](../../native_runtime/tools/test-web.py) 接入 CTest `web-http`，实跑 6 组固定期望：原生 GET/POST 与静态页、严格 JSON 及错误恢复、默认/shared 合约与确定性生成、启动拒绝、基于同步点的并发隔离和冻结、收体/执行超时与断连/关闭、SQLite 回滚重启。Debug/Release 各 76/76，源码外副本同样运行 6 组并审计实际加载模块。原 Python Web 23/23 和合约/嵌入/盘点 29/29 通过。未执行人工浏览器、亲手 Ctrl+C、Sanitizer 或 GUI，详细边界见 [N4-04 报告](../../native_runtime/tests/n4-04-report.md)。

## P10-01 / P10-06 实际覆盖

完整映射与命令见[tests/p10](../../tests/p10/README.md)：14项核心方法覆盖固定答案、真实ZZY执行、生成CLI及check零执行、默认/Null/严格数值/拒绝/路径/资源/确定性；新增5项真实HTTP覆盖默认/shared、交错并发、可变容器隔离、输入前置拒绝、业务与响应错误及恢复。另4项独立Draft202012Validator检查标准子集并明确Int/Float差异，显式纳入Web专项。原有14项HTTP和全部核心用例保留；不把本次必要验证勾选成P10-08。

## P11 已选优化覆盖与验收

依[优化实施计划](../runtime/optimization-plan.md)按01→07推进，下表定义验证范围，实际通过/撤回结果逐项映射到tests/p11，不能仅凭此表认定通过。P10-01/06保持完成，核心2041项和HTTP/Schema23项是接手基线，新增用例递增并更新实际CI清单，不能删除/弱化旧期望。P10-03/08的有限关联不等于旧候选整体完成。

| 任务 | 固定答案与外部行为 | 内部不变量/故障与测量 |
|---|---|---|
| P11-01 基线 | 核对真实源码、旧ID与期望；B01—B09适用预检 | 确切版本/差异、环境/策略、独立剖析及原始计时，区分阶段/失败 |
| P11-02 定位 | 文本/JSON、Token与表达式范围、中文/非BMP/BOM/CRLF/EOF、跨模块notes、cwd变化 | 成功不重复定位、失败定位不丢失、共享并发无串数据；有界内存、成功/报错分别测 |
| P11-03 计量 | 原E211键/需求/位置/阶段、L-1/L/L+1与连续调用恢复 | 多项预留原子性、非法参数顺序、取消/MemoryError、析构/with/重复release、环回收、WeakSet和无泄漏 |
| P11-04 小整数 | 零/正负/进借位/抵消/大数、严格标签、紧配额与参考路径一致 | 守卫命中/边界/回退、临时载荷与清理；小整数收益与大整数回退成本单列 |
| P11-05 sum/stats | 空/单项/正负/重复、中途非Int/Bools、部分和先超限后抵消、输入别名未变 | 候选sum不维护min/max但仍逐项检查；无收益已撤回，原循环保留；取消/释放与B04/stats分开测 |
| P11-06 排序 | 重复键升降序、混合Int/Float及大整数精度、String/Quantity、take边界与后部错误 | 完整阶段、稳定性、输入下标notes、临时槽位、排序中取消/恢复；B07与键分布专项 |
| P11-07 累计 | 完整核心、真实HTTP/Schema默认/shared/合约/SQLite、嵌入、隔离安装及适用GUI/人工 | 冻结最终源码、旧ID保留、单项/累计性能、非目标退化、去留/未测范围，交接P12 |

已建立tests/p11/README.md的规则→源码/用例ID→运行结果映射；验证仍以真实ZZY和独立期望为主，宿主层补生命周期/故障注入。参考路径与优化路径可能共享错误，不能仅凭两边相同代替固定答案；随机/变形关系只补充。语义改动后做适用完整回归，最终源码/安装/报告保持一致。人工与真实GUI只记录实际执行，当前P12做自动与性能测试及评估，最终交付归P13。

P11-01/02已落地：`test_p11_benchmarks`的3项驱动/答案验证，`test_p11_locations`的5项定位/并发/CLI验证；完整映射与结果见[阶段证据](../../tests/p11/README.md)。原测试ID保留，核心2049、HTTP23，后续状态看todo。

P11-03计量5项故障/生命周期测试已接入；P11-04保留撤回候选的5项语义实验/发布路径对照，未开启生产快路径。全部执行结果及未完成验收见tests/p11和todo。

P11-05的4项sum/stats真实CLI/部分和/别名/取消回归已接入，候选评估撤回不改变原库；P11-06的7项查询固定答案/通用参考/真实排序取消/配额和共享Program屏障交错已接入。累计notes定位故障与最终验收由07记录，阶段通过不能掩盖未修边界。

P11-07新增2项故障回归（调用span/path/备注分配和查询备注分配），保留原E211及清理；旧2041测试ID与1738外部CLI清单不减，当前2072项。最终报告必须对应同一冻结源码，人工结果另见docs/manual-tests/p11-20261030，原计划要求人工完成后勾选07；2026-10-30用户最新授权允许自动门禁通过后勾选，人工延期补做且继续明确未验证。

2026-10-31人工补测已完成并核验：M01退出130及恢复2/0、M02绘图/保存/导出/新进程重开通过；撤销/重做按操作者确认，保存项目有两条历史但未独立截图变化过程。详见[结果与边界](../manual-tests/p11-20261030/result.md)。仅关闭P11两项待补，不将P10合约网页六项或P13最终验收一起标为通过。

## P12 应用与跨解释器预检

[P12 映射](../../tests/p12/README.md)的四项真实 CLI 测试覆盖批量预览、确认、取消/EOF、无变化、一次历史、整批撤销/重做、ID 高水位和重启恢复；P09 原 22 项保留。跨解释器 X00—X03 的独立答案、运行时探针与样本见 `benchmarks/p12` 及 `dist/p12-*`；当前只有同机 ZZY/CPython 子集，标准 Lua 缺测时不得标为完整 P12-04。

后续新增 `tests.test_p12_benchmarks` 三项，验证 CLI/分段固定答案、批内重置、错答案拒绝及父进程墙钟兜底；匹配源码的两轮各286条原始记录与独立审计归档于`benchmarks/results/p12`。X00短调用计时分辨率不足不报可信倍率；P12-04其余矩阵、CPU/内存和应用压力仍未验收。

## N1 原生前端（顺序例外，2026-11-18）

[集中契约](native-frontend-contract.md)与[阶段证据](../../native_runtime/tests/n1-report.md)对应：原 tests/lex/cases.json 的62项不改期望，加25条固定十六进制/坐标/摘要夹具；同一87项分别用纯PowerShell与Python开发协调器直接启动原生EXE验证，不调用Python ZZY生成答案。test-cli.py 的62项覆盖配置64KiB/数字/重复键/Bool、输出半行禁止/最终诊断保留、源码容量、CLI/help/--和失败恢复；12项C++前端测试覆盖映射/默认预算/所有权/实际线程取消；N0堆/生命周期保留。

新增入口已在原生CMake登记32项非空CTest（含纯PowerShell固定清单），但工具缺失未运行；现有GCC Debug/Release独立验证，详见原始结果。Python原前端及盘点105项已回归，本轮不宣称全核心/GUI/Web/正式安装全量重跑。原Python CI/测试清单不减少；原生独立云CI正式接入仍归N5-05，不能用Python源指纹代替原生源码指纹。

## N0-03 / N1 MSVC正式覆盖补充（2026-11-18）

原N0/GCC证据保持不变。CMake实际收集清单Debug/Release各32项，包含frontend-fixed（87条独立固定期望）、前端12、协议1、CLI2、堆12和生命周期4；collection-*.json与CTest日志均保留，--no-tests=error且BUILD_TESTING=ON。

每个配置另以实际EXE验证固定87/87（PowerShell与Python协调器各一次，同一清单不相加）、CLI/配置/资源/输出62/62、过程47条（46正常+1预期强杀）；各5个PE导入和CLI实际模块/进程树检查。Release安装和源码外发布副本各9条smoke，含check/run/test副作用探针；空PATH/坏PYTHONPATH。相关Python源码/词法/CLI/资源/诊断/盘点回归105项通过。

[正式报告](../../native_runtime/tests/msvc-report.md)与[证据审计](../../benchmarks/results/native/msvc-20261118/audit.json)对应42个原生文件、每配置5个EXE及安装/发布副本SHA。未重跑完整Python/Web/GUI或性能测试；人工Ctrl+C、Sanitizer和缺CRT主机未验证。没有新增原生云CI，独立native CI仍属N5-05。

## N2 原生静态 Program（2026-11-18）

N2 的固定答案继续来自现有 `tests/*/cases.json`，`native_runtime/tests/program/manifests.json` 对清单路径做独立冻结；848 个 `mode=check` 用例全部由原生子进程核对，另有 `all-syntax.zzy`、`no-execute.zzy` 两个独立成功/副作用夹具。`test-program.py` 明确拒绝空集合，PATH 为空且 PYTHONPATH 为无效值，不从 Python 后端生成答案。

原生 `native-program-tests.exe` 的10项固定选择覆盖 AST 后序索引/坐标、函数参数与 Result 注解、局部/跨层捕获和可变 Cell 标记、名称/控制流/query 纯性、精确 BigInt/Quantity/Machine、AST/语法/取消预算、规范路径模块图/别名/快照、只读 Program 并发观察、103 项宿主静态元数据和失败清理。空选择通过独立门禁失败，不能把零用例当成功。

`test-program-observer.py` 的17项固定期望独立核对 program-info JSONL：56 种 AST kind、完整模块/导入、连续确定 NodeId、子节点后序顺序、字面量、BOM/CRLF/Tab/补充字符坐标、依赖错误文件、首错、AST/输出预算以及失败后恢复。副作用探针包含默认值、函数、Lazy、spec、I/O、SQLite 和 GUI 名称；check 全部成功且临时目录没有副作用文件。该结果只证明静态准备，不替代 N3 求值或 N3/N6 请求隔离。

实际直接 MSVC Debug/Release 均执行 Program 10/10、固定 check 848/848、PowerShell fixed 850/850、CLI62/62；GCC Debug 原生 check 848/848。CMake/CTest 当前会话因 CMake 安装目录访问权限不可用，未把直接 MSVC 证据写成正式 CMake/CTest 通过；须在下一次可访问 CMake 的会话用当前源码重跑。未验证真实手动 Ctrl+C、Sanitizer、其他平台、完整 Python/Web/GUI 回归。

### N2 最新正式构建覆盖（2026-11-18补跑）

原始直接构建与权限失败不覆盖。最新CMake/MSVC Debug、Release各44/44：旧32项+Program固定清单1+原生Program10+空选择失败门禁1。各固定词法87/87、check850/850、CLI62/62、独立Program观察17/17，58条过程（57正常+1预期强杀超时独列）。Release正式安装和仓库外中文空格目录副本各9/9；各6个EXE的PE导入、CLI实际模块/进程树无Python，空PATH/无效PYTHONPATH，无用户副作用。

补跑修复测试协调器相对路径按用例cwd解析；Debug完整4Mi码点边界实测72.218秒，仅等待上限60→180秒，不改配额、输入和断言。Python相关回归108/108、无跳过、42.061秒。源码/EXE/加载CRT审计见[报告](../../native_runtime/tests/n2-report.md)及benchmarks/results/native/n2-msvc-20261118/audit.json。未运行全Python/Web/GUI/wheel/性能、手动Ctrl+C或Sanitizer；原生云CI仍归N5-05。

## N4-02 原生文件与严格 JSON（2026-11-18）

`native_runtime/tests/native/library.cpp` 的三个独立探针覆盖真实 Win32 文件句柄、UTF-8/BOM/CRLF、原子提交失败/取消/同目录并发、幂等关闭、资源预留和同进程下一请求；严格 JSON 覆盖 Int/Float/带符号下溢/次正规数、重复键、代理对、深度、循环/共享、显式栈和读写取消。固定库清单保持独立答案，新增 `tools/test-files.ps1` 从真实 CLI 检查相对工作目录、中文路径、坏文件、错误参数、check 无副作用、L-1/L/L+1 配额和恢复；收集为 33 条且拒绝空集合。

MSVC Debug/Release CTest 各收集 69 项且 69/69 通过；固定库各 126/126，核心既有清单各 550/550，CLI 各 72/72，相关 Python 回归 391/391。Release 安装及仓库外中文/空格发布副本的 smoke 各执行 9 条通用命令和 33/33 文件/JSON 例；PE 导入、实际模块/进程树、空 PATH 和无效 PYTHONPATH 证据未见 Python。文件探针测试 EXE 额外使用经 dumpbin 审核的 `api-ms-win-crt-filesystem-l1-1-0.dll`，CLI 发布程序仍使用原白名单。

文件与 JSON 的负面固定答案由独立 `.zzy` 程序和外部期望给出；check 不执行 I/O、默认值或 Lazy。尚未验证真实手动 Ctrl+C、Sanitizer、其他平台、缺 CRT 主机、SQLite/Web/Sketch/GUI 和真实性能。

## N4-05 首批原生 Sketch（2026-11-19）

独立固定答案复用 E1/E2/E3 已实现子集，原生 CLI 实收 71 条且断言非空/完整计数；另以系统 XML 核对 SVG 坐标、顺序、填充、描边和转义。check 无副作用，错类型/范围/锁定/跨画布/冻结/未配对错误、资源失败保留文件和无临时残留均实际执行。原生同进程探针覆盖线程归属 E203、失败原子性、撤销取消、ID 高水位、clear_history 退款和幂等清理后的下一请求。

Debug/Release CTest 各 78/78，后补线程探针后的库回归各 11/11；Python 画笔及能力清单 17/17。安装发布副本 71/71，无 Python/Tcl/Tk 的实际绘图进程模块证据见 [报告](../../native_runtime/tests/n4-05-geometry-report.md)。N4-05 项目/对象/Drawing/回放/事件及全配额边界未覆盖，GUI/人工/全 Python 回归未运行，不据此勾选 N4-05。

## N4-05 和 N4-06 累计覆盖（2026-11-19）

扩展固定清单至 101 项，包含对象操作、图案、事件注册、定时器和错误诊断。项目互读 8 项覆盖跨运行时往返、非法历史、ID 高水位、额外字段和 check 无副作用。回放探针验证分组位置、实时 Canvas 独立、取消及配额归还。[Headless 验收](../../native_runtime/tests/n4-05-report.md)

Windows 桌面用独立 HWND 测试覆盖输入顺序、定时器、实际绘制像素、回放、撤销重做、文件对话框保存和重开、取消、拥塞和关窗。应用模块清单来自运行中的进程。[窗口验收](../../native_runtime/tests/n4-06-report.md)

## N5 原生 CLI、进程与发布覆盖（2026-11-21）

- `native_runtime/tools/test-cli.py`：83 个独立固定期望，参数、limits 边界、text/JSON、无副作用和错误恢复。
- `native_runtime/tools/test-spec.py`：19 个场景，空/坏收集、失败、超时、超额、stdin、模块隔离、字节快照、UTF-8 管道、Ctrl+C/130、worker 异常退出、强杀父进程的树清理和恢复；Python 只编排原生 EXE。
- CTest 接入 `spec-process`、`cli-boundaries`、`native-ci-fingerprint`，默认 83 项，两配置均实跑；install smoke 9 条加文件/JSON 33 与 SQLite 50，实际 PE/模块/worker 树共同核对无 Python。
- `native_ci.py` 用开始/结束源码指纹核对 C++/构建/依赖/固定夹具，独立 Windows workflow 保留 Python CI。原始记录、复现命令与未测边界见 [N5 报告](../../native_runtime/tests/n5-report.md)。
