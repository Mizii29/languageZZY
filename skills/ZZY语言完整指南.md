# ZZY 语言完整开发指南

编写日期：2026-11-29，修订日期：2026-12-01。本次修订补足括号与 Result 成功载荷的核对。版本：ZZY 语言 v0.6，标准库 v0.6.1，Sketch 扩展 ABI 1.0。
用途：这是给开发 Agent 的单文件语言指南。阅读本文件后，Agent 应能理解 ZZY 的基本语法、运行语义、标准库、测试方式和开发边界，并能直接编写可运行的 ZZY 程序。本文故意不依赖其他文档、网页或链接；所有必须遵守的规则都写在本文中。

## 一轮交付要求

收到任务后，在同一次会话轮次内完成实现、自检、修订和复验，再交付一份完整结果。发现错误就当轮修正并重跑受影响的检查。用户无需接收草稿、提供测试输出或发第二条消息来推动修复。第 29 章给出操作顺序，第 30 章给出交付检查表。

1. 开写前把任务中的每个要求对应到具体入口、输入和预期结果。先按第 5 章核对变量、参数和字段名，再按第 7、11、12、18、19 章核对使用到的类型、函数、模块和库接口。
2. 在任务授权的工作区内完成产物。可以运行解释器时，从最终交付的文件分别执行 `check`、`run` 和 `test`。遇到失败，按诊断位置定位原因，修订后复验，再汇报结果。自测数据和写盘场景使用工作区内的独立测试目录。
3. 验证用户实际会用的入口以及 README 中可复制的命令和样例。核对输出、返回状态及写盘内容，特别是失败后原数据是否保留。测试数以汇总中的 `tests` 和 `passed` 为准。
4. 只允许读写文件或没有可用解释器时，按第 29 章复读每一个交付的源码文件，尤其是被多个文件导入的业务模块。逐句核对括号，逐层跟踪有效输入经 Result 传递后的实际载荷。发现一处错误就检查同类语句，再读一遍实际修订的内容。准确列出未运行的检查。
5. 分发命令前核对命令名和参数个数。若帮助定义 `save` 无参数，拆分后必须恰有一个词。`save force` 和 `save junk` 应提示用法并保留未保存修改。用已成功载入的有效存档，先制造未保存修改，再执行无效命令并逐字节核对文件。另测输入正常 `save` 后可以保存，最后用新进程核对恢复的数据。坏档的保护要单独检验，详见第 26 章。

先核对以下易错规则，再读详细章节。

- `(return)` 的括号已经闭合。返回拼接表达式时，把较长的内容拆成短的局部绑定，最后写 `(return) message;`。例如 `(return) "可借 " + str(available);` 中，分号前的右括号只关闭 `str(`。若拼接表达式以字符串结尾，例如 `(return) str(days) + " 天";`，字符串引号后直接写分号。
- Result 的成功标签和成功载荷是两项独立约定。`(^_^)((null))` 表示操作成功且没有载荷。如果读取或解码的调用者需要结构，先执行只返回校验状态的函数并用 `?` 传播错误，再显式返回 `(^_^)(既有结构变量)`。自检时从有效输入追到最终拆包后的字段访问，详见第 12.2 节。
- `raw` 是裸保留字。参数写 `entry: (Map)` 或 `record: (Map)`，不能写 `raw: (Map)`。`(raw)"..."` 是原始字符串语法，`"raw"` 作为 JSON 或 Map 的字符串键合法。所有保留拼写见第 5 章。
- 内建类型使用固定关键字，例如 (Int)、(String)、(Quantity)；自定义结构使用裸名称，例如 Book、Library、Summary，导入类型使用 app.Book。Book 不写成 (Book)，Quantity 也不是尚未实现的结构类型。
- 自定义结构可用于字段、变量、参数和返回值的类型注解；Quantity 返回值可直接写 -> (Quantity)。不写注解合法，但不能解释成“解释器不支持注解”。对能力有疑问时，先运行下面的精确示例，再保存自己遇到的错误和最小复现。
- io.input 返回 String 或 Null；EOF 不等于空行，==/!= 可以比较不同类别的合法值。不能把接收变量注解为只接受 String 后再赋入 EOF。
- 原子写入只保证替换过程，不判断写入的是用户数据还是演示数据。持久化应用应先明确载入已有存档、创建新存档和重置演示数据的入口，不能在普通启动时无条件用样例覆盖现有存档。
- 自带 spec 全通过只证明这些期望通过。仍应独立验证跨字段业务关系、用户入口、既有数据再次启动，以及失败后的实际文件与状态。

下面是独立完整的类型核对程序。可以保存为 type-check.zzy，先 check 再 run；两个命令应成功，run 无输出。它证明结构类型与 Quantity 返回注解的正确写法，不要与后面同名结构示例直接拼接。

~~~zzy
(shape) Book {
    title: (String);
}
(addnew) identity_book(value: Book) -> Book {
    (return) value;
}
(addnew) guide_fee(days: (Int)) -> (Quantity) {
    (zif?:) days <= 14 {
        (return) 0::one;
    }
    (return) 0.5::one * (days - 14);
}
(zno) book: Book := Book::{title: "类型核对"};
(o_o) identity_book(book) == book;
(o_o) guide_fee(21) == 3.5::one;
~~~

开发阶段归属。语法、语义、运行和测试说明属于 P06 文档维护，外部 Agent 使用指南的观察归入 P13-02。图书借阅样本实测发现两类独立问题。命令分发只看首词时，`save force` 会写入有效存档。另一次首轮交付实现了保存参数校验，却在业务模块的两条长文本返回语句中各多写了一个右括号，导致入口和测试都无法准备。本指南为这两类问题分别给出核对方法。

| 本指南范围 | 对应开发阶段 | 阶段含义 |
|---|---|---|
| 第 3—19 章的核心语法、特色与标准库 | P01—P06；原生 N1—N4 | 语言能力实现、黑盒测试和指南维护 |
| 第 20、34 章的 Sketch | E1—E4；原生 N4-05、N4-06 | 绘图与 GUI 扩展，分别验证 |
| 第 32、33、36 章的 SQLite、Web、嵌入与合约 | P08、P10-01/06；原生相关 N4 项 | 宿主互联；Python 嵌入没有原生等价 API |
| 第 21—24、31 章的诊断、CLI 与双后端行为 | P06；原生 N5、N6 | 测试隔离、安装和行为一致性 |
| 第 27 章的性能方法 | P07、P11、P12；原生 N7 | 测量与优化评估 |
| 第 26、29、30 章的应用交接与 Agent 使用效果 | P09、P12；P13-02 | 应用开发与外部 Agent 实测；按实际证据验收 |

这些阶段号用于项目追踪，不是语言版本、语法限制或完成勾选。学习语言时按章节阅读即可。

---

## 1. ZZY 是什么

阶段：P00 语言契约与 P06 指南验收；原生对应 N0 盘点与能力冻结。

ZZY 是赵梓伊设计的解释型通用脚本语言，源文件使用 .zzy 扩展名。项目提供 Python 版解释器和 Windows x64 C++ 原生解释器。两者运行同一种语言；实现解释器所用的 Python/C++ 不会变成 ZZY 的语法。编写 ZZY 程序时，不能把 Python、JavaScript、C 或其他语言的习惯直接搬过来。

读者需要拥有解释器及其运行环境，本指南提供学习和编程所需的全部说明，无需额外语言文档。下文的 FILE、MODULE、FILE_OR_DIRECTORY 是命令参数占位符，实际使用时替换成文件名。函数说明中的 Result<String>、Array<Array> 和 Int 或 Null 是自然语言类型记法，不是可以照抄进 ZZY 注解的泛型或联合类型。

建议先读第 2—19 章掌握核心语言，再读第 21—25 章写出第一个有测试的程序。需要图形时读第 20、34 章，需要原生、数据库或 Web 时读第 31—33 章。每个代码块默认是独立文件；明确标为“续接片段”“语法形式”或给出多文件关系的除外。普通代码块不能任意拼接，因为不同示例可能重复声明同名结构或函数。

ZZY 的课程目标包括五类基本能力：

1. 整数、浮点数、字符串、布尔值和空值等基本数据；
2. Array、Map 和固定字段的结构类型；
3. 输入、输出、文件和严格 JSON；
4. 分支、循环、函数、递归和闭包；
5. 自动化测试、性能比较和一个功能完整的 ZZY 应用。

ZZY 还提供自己的特色机制：

- Result 成功/失败值和问号传播；
- 结构定义与浅层更新；
- Lazy 延迟求值；
- 管道调用；
- 状态机和精确 Quantity 数量；
- 有副作用限制的集合查询；
- Sketch 绘图扩展；
- spec 测试块、断言和观察语句。

语言的核心原则是：语义明确、求值顺序稳定、类型边界严格、失败可观察、资源有上限。程序应先写出正确的最小流程，再补边界和失败处理。不能为了让程序“看起来能跑”而猜测不存在的函数、隐式转换或未登记的宿主接口。

---

## 2. 运行 ZZY 程序

阶段：P01 CLI 链路与 P06 黑盒入口；原生对应 N5 CLI、测试运行器和源码外运行。

在项目根目录中，常用命令如下。使用虚拟环境时，将 python 替换为 .venv/Scripts/python.exe。

~~~text
python -X utf8 -m zzy info
python -X utf8 -m zzy source-info examples/hello.zzy
python -X utf8 -m zzy lex examples/hello.zzy
python -X utf8 -m zzy check examples/hello.zzy
python -X utf8 -m zzy run examples/hello.zzy
python -X utf8 -m zzy test examples/features-spec.zzy
~~~

命令含义：

- info：显示解释器版本、Python 宿主、Unicode 版本和资源策略；
- source-info：只读取源码，显示字节数、码点数、行数和哈希，不做语法检查；
- lex：只进行词法扫描并输出 Token，不解析和执行；
- check：读取、词法分析、解析、名称解析和静态准备，不执行用户表达式；
- run：执行普通 ZZY 程序，跳过 spec 测试体；
- test：收集并隔离执行 spec，每个测试用例使用独立执行上下文。

常用选项：

~~~text
--diagnostic-format text
--diagnostic-format json
--limits limits.json
~~~

文本诊断适合人阅读，JSON 诊断适合测试清单匹配。JSON 模式每行输出一个完整 JSON 对象，不能把普通说明文字混入诊断流。正常程序输出写 stdout，诊断、观察和错误写 stderr。

本指南以 Python 命令作为通用教学入口。当前原生版已提供核心执行、标准库、文件/JSON、SQLite、独立 Web 和 Sketch/GUI，具体命令也在本指南中完整说明。Python 嵌入 API 只属于 Python 版；PNG 成功导出没有后端，不能据函数名推断可用。原生后端不会悄悄回退 Python。

例如，把 io.print(5); 保存为 hello.zzy，即可执行 python -X utf8 -m zzy run hello.zzy，得到一行 5。Windows 的 Python 版需要 CPython 3.12.14；核心只使用 Python 标准库。原生 Release 包需要 Windows x64 和适用的微软 VC Runtime，运行 .zzy 时不需要 Python。源码构建需要 CMake 和 MSVC，编写 ZZY 应用本身不需要修改解释器。

---

## 3. 源文件、空白和注释

阶段：P01 词法和源码位置；原生对应 N1 Lexer、源码位置与诊断。

### 3.1 编码和位置

ZZY 文件必须使用严格 UTF-8，可以有一个文件开头的 UTF-8 BOM，可以使用 LF 或 CRLF 换行。名字区分大小写。标识符使用 Unicode 标识符规则，保留源码中的原始拼写，不做 Unicode 归一化。数字字面量只使用 ASCII 数字。

诊断中的行号和列号从 1 开始。列按 Unicode 码点计算：

- 一个制表符算一个码点；
- 一个补充平面字符也算一个码点；
- 不能用 UTF-8 字节数代替列号；
- 不能用终端显示宽度代替列号；
- EOF 错误可以使用起点和终点相同的零宽位置；
- BOM 不计入第一列；
- CRLF 作为一次换行处理。

空白不会自动结束语句。换行本身没有 Python 缩进的含义，代码块必须使用大括号。

### 3.2 单行注释

单行注释使用裸的 zzysay:，冒号必须紧跟在词后面：

~~~zzy
zzysay: 这是一行注释
(zno) total := 10; zzysay: 行尾注释
~~~

注释从完整的词项边界开始，到行尾或文件末尾结束。myzzysay: 不是注释，因为它不是独立的起始词。# 不是 ZZY 注释符号，在普通源码中使用 # 会产生词法错误。// 是整数除法运算符，不是注释。

### 3.3 多行注释

多行注释使用 zzysayalot: 开始，使用独立的 zzyend 结束：

~~~zzy
zzysayalot:
这里可以写多行说明。
引号、括号和 ZZY 关键字在这里都只是普通文字。
zzyend
~~~

多行注释不嵌套。注释中的引号不会开启字符串，注释中的 zzysay: 不会开启单行注释。zzyend 只有在两侧不是标识符延续字符时才结束注释，因此 zzyending、my_zzyend、zzyend中文都不会结束注释。普通源码中单独出现的 zzyend 是错误。到文件末尾仍未出现结束词时，产生词法错误。

---

## 4. 字符串和转义

阶段：P01 词法与源码读取；原生对应 N1。

普通字符串使用双引号，不能跨物理行：

~~~zzy
(zno) greeting := "你好，ZZY！";
(zno) line := "第一行[OoO]n第二行";
io.print(greeting);
io.print(line);
~~~

ZZY 不使用反斜杠转义。反斜杠本身是普通字符。ZZY 专用转义如下：

| 源码写法 | 结果 |
|---|---|
| [OoO]n | 换行 |
| [OoO]t | 制表 |
| [OoO]r | 回车 |
| [OoO]q | 双引号 |
| [OoO]b | 反斜杠 |
| [OoO][OoO] | 字面量 [OoO] |

转义只在源码加载时解码一次。例如：

~~~zzy
(zno) a := "[OoO][OoO]n";
~~~

a 的值是六个字符组成的 [OoO]n，而不是换行。完整的 [OoO] 后接未知后缀，或缺少后续转义项时，报 E102；像 [Oo 这样未形成完整起始标记的文字是普通文本，不自动报转义错。输入文件和 JSON 中的字符串是数据，不会再次执行 ZZY 转义。

如果路径或文本中不希望处理 [OoO]，使用 raw：

~~~zzy
(zno) path := (raw)"C:\tmp\notes.txt";
~~~

(raw) 后下一个非空白、非注释词项必须是双引号字符串。raw 字符串跳过 ZZY 转义，但双引号仍然结束字符串；不能嵌入双引号或跨物理行。字符串可以为空，单引号不是字符串定界符，源码没有字符串插值。

---

## 5. 固定关键字和标记

阶段：P00/P01 语法冻结；原生对应 N1/N2。

ZZY 的关键字有固定拼写，必须使用半角括号和正确的标点。关键字内部不能插入空格，不能用旧版本的缩写替代。

### 5.1 声明、函数、流程

~~~text
(zno)     不允许重新绑定的声明
(zyes)    允许重新绑定的声明
(addnew)  函数或匿名函数
(return)  返回
(zif?:)   第一个条件分支
(zzif?:)  后续条件分支
(zzyf:)   else 分支
(for)     循环
(in)      for 的集合连接词
(while)   while 循环
(break)   结束当前循环
(continue)跳过当前循环本轮
~~~

### 5.2 类型和特色语法

~~~text
(shape)   结构定义
(machine) 状态机定义
(with)    结构浅更新
(spec)    测试用例
(use)     导入模块
(as)      导入别名
(zzz)     创建 Lazy
(^_^)     Result 成功
(T_T)     Result 失败
(?_?)     标量常量或 Result 匹配
(o_o)     断言
(@_@)     观察
(keep)    查询筛选
(order)   查询排序键
(take)    查询截取数量
(yield)   查询投影
(asc)     升序
(desc)    降序
(and)     布尔与
(or)      布尔或
(not)     布尔非
(true)    布尔真
(false)   布尔假
(null)    空值
(raw)     原始字符串
~~~

### 5.3 预置类型名称

预置类型名称只能在类型注解等类型位置出现：

~~~text
(Int) (Float) (String) (Bool) (Null) (Array) (Map)
(Function) (Result) (Lazy) (Range) (Machine) (Quantity)
~~~

### 5.4 保留名称与可用标识符

以下裸拼写全部保留。命名变量、函数、参数、结构与字段、状态机与状态标签、模块别名、循环变量和匹配载荷时，使用其他标识符。

~~~text
zno zyes addnew return zif zzif zzyf for in while break continue
shape machine with and or not true false null raw zzz spec use as
keep order take yield asc desc
Int Float String Bool Null Array Map Function Result Lazy Range Machine Quantity
zzysay zzysayalot zzyend _
~~~

按完整拼写区分大小写。`raw`、`return` 和 `_` 不能用作参数名，`raw_book`、`return_book` 和 `ignored` 可以。裸 `zzyend` 只能结束多行注释，`_` 只用于匹配通配。字符串的内容不受标识符限制。例如 `"return"` 可以作命令文本，`"raw"` 可以作 JSON 或 Map 的字符串键。若要将此类 JSON 键转换为结构字段，给字段另取 `raw_value` 等合法名字。

下面是独立的合法例子。注意参数 `entry` 与字符串键 `"raw"` 的区别。

~~~zzy
(addnew) read_label(entry: (Map)) -> (String) {
    (return) data.get(entry, "raw");
}
(zno) record := data.map();
data.set(record, "raw", "示例");
(o_o) read_label(record) == "示例";
~~~

若在参数位置写成 `raw: (Map)`，`check` 会报 E103，通常提示需要参数名称。修复时同时改声明和其引用，例如统一改成 `entry`，再对使用该模块的入口和 spec 执行 `check`。

len、str、range、wake、io.print 等是只读预置绑定。同一顶层不能重声明，内层可以遮蔽 len 等绑定。函数名或模块别名与变量共享声明空间，不能在同一作用域重复命名。

---

## 6. 程序结构和分号

阶段：P01 Parser 与基础程序结构；原生对应 N2 Parser、Resolver 和 check。

ZZY 使用大括号表示代码块。普通语句以分号结束。函数、结构、状态机、分支、循环、匹配、spec 和独立块关闭大括号后不加分号。

~~~zzy
(zno) value := 3;

(zif?:) value > 0 {
    io.print("positive");
}

(addnew) square(number: (Int)) -> (Int) {
    (return) number * number;
}
~~~

以下声明只能出现在文件顶层：

- (shape) 结构定义；
- (machine) 状态机定义；
- (use) 模块导入；
- (spec) 测试块。

具名函数可以嵌套。函数体、分支体和循环体可以包含声明、赋值、函数调用以及嵌套块。换行不代替分号；不能依靠换行结束普通表达式。

---

## 7. 值、类型和注解

阶段：P02 数据模型、P03 注解与作用域；原生对应 N3 值模型和类型检查。

### 7.1 基本值

ZZY 的核心运行时值包括：

- Null：空值，写作 (null)；
- Bool：布尔值，写作 (true) 或 (false)；
- Int：任意精度整数；
- Float：有限双精度浮点数；
- String：Unicode 字符串；
- Array：有序、可变数组；
- Map：String 键到任意值的有序映射；
- Function：函数或匿名函数；
- Result：成功或失败的显式结果；
- Lazy：延迟求值对象；
- Range：区间对象；
- Machine：状态机实例；
- Quantity：带精确量纲的数量；
- 结构实例：由 shape 定义产生的固定字段对象。

运行时还可能存在模块、命名空间、函数定义、状态机定义和 Sketch 原生句柄。这些不是普通 JSON 数据，不能随意构造或序列化。

### 7.2 类型注解

注解写在名称或参数后：

~~~zzy
(zno) count: (Int) := 0;
(zyes) name: (String) := "ZZY";

(addnew) add(left: (Int), right: (Int)) -> (Int) {
    (return) left + right;
}
~~~

注解会在以下位置检查：

- 声明初始化；
- (zyes) 重新赋值；
- 函数实参；
- 函数返回值；
- 结构字段初始化和更新；
- 自定义结构/状态机的名义类型身份。

Array、Result、Lazy 的注解只检查外层类别，不是泛型。例如 (Array) 不表示“整数数组”。ZZY 没有泛型语法。

Bool 不是 Int。Int 不自动满足 Float 注解。不能依赖 Python 的隐式转换。

内建类型的括号属于固定关键字本身，例如 (Int)、(String)、(Array)。自定义结构和状态机使用已经声明的裸名称，例如 Student、ReviewFlow；模块导出的类型使用 mod.Student。不能把自定义名称照搬成 (Student)，也不能据这种错误写法被拒绝就认定解释器不支持结构注解。

下面是一个独立的完整示例，演示结构字段、变量、参数和返回值的自定义类型注解：

~~~zzy
(shape) Student {
    name: (String);
}
(shape) Summary {
    student: Student;
}
(addnew) identity_student(value: Student) -> Student {
    (return) value;
}
(zno) student: Student := Student::{name: "小明"};
(zno) summary := Summary::{student: identity_student(student)};
(o_o) summary.student == student;
(o_o) summary.student.name == "小明";
~~~

注解检查的是定义身份；另一个字段完全相同的结构也不会自动成为 Student。不写注解是合法选择，但不能用“当前实现不支持结构名”解释主动省略注解。判断能力前，应先用本节的确切写法做最小 check 和 run 验证。

### 7.3 数值规则

Int 是任意精度，但受资源限制。Float 必须是有限值，NaN 和 Infinity 都被拒绝。浮点字面量必须含小数点，例如 3.0；第一版不接受指数、十六进制或数字分隔符。

普通数值运算允许 Int 和 Float 混合：

- +、-、* 可以返回 Int 或 Float；
- 普通 / 始终返回 Float；
- // 和 % 只接受两个 Int；
- 整数除法向下取整；
- 除法和取余除数为零时报 E205；
- 需要转换或结果非有限时报 E208；
- 不能静默把大整数截断成 64 位。

整数除法必须满足：

~~~text
a == (a // b) * b + a % b
~~~

例如负数也按向下取整，而不是照搬 C++ 的向零截断。

常见计算例子是 -7 // 3 得到 -3，-7 % 3 得到 2，7 // -3 得到 -3，7 % -3 得到 -2。String 不能直接拼 Int，可写 "总数：" + str(3)。Float 与 Int 混合算术需要 Float 结果时才提升，比较大 Int 与 Float 不允许先把 Int 粗暴压成 Float。

### 7.4 相等和身份

相等规则分为数值相等和对象身份：

- Int 与 Float 比较实际数学值，因此 1 == 1.0 为真；
- Bool 与 Int 不相等，因此 (true) == 1 为假；
- String 按字符串内容比较；
- Null 只与 Null 相等；
- Array、Map、结构、Function、Lazy、Machine、模块和定义按对象身份比较；
- Range 按起点、终点和步长比较；
- Quantity 按量纲和精确值比较；
- Result 按标签和载荷比较；
- Sketch 的 Color 按 RGB 值，Canvas、Pen、Layer、Drawing 按身份。

任意两个合法值都可以使用 == 或 !=，比较本身不会因为类别不同而报类型错；不同非数值类别通常不相等，Int/Float 按上面的数值规则处理。这不意味着自动转换类型。例如 "quit" == (null) 得到 (false)，可直接用来区分 io.input 的字符串与 EOF。大小排序的 <、<=、>、>= 另有类型限制，不能由相等比较推断它们也允许任意类别混用。字符串不能和数字自动拼接，数组不能直接相加或重复。

### 7.5 引用和冻结

(zno) 禁止重新绑定名字，但不冻结对象内部：

~~~zzy
(zno) values := [1, 2];
(zno) alias := values;
alias[0] <- 9;
(o_o) values[0] == 9;
~~~

values 和 alias 指向同一个 Array。结构、Map、Machine 和数组默认共享引用。Quantity 本身不可变。需要独立数据时，必须显式创建新对象或使用浅复制接口。

---

## 8. 表达式和运算优先级

阶段：P01—P03 求值顺序与控制流基础；原生对应 N3。

表达式优先级从高到低如下：

1. 函数调用、下标、字段访问、Result 问号；
2. 一元 + 和 -；
3. *、/、//、%；
4. +、-；
5. 半开区间 ..<
6. <、<=、>、>=；
7. ==、!=；
8. (not)；
9. (and)；
10. (or)；
11. 集合查询 ?>；
12. 结构更新 (with)；
13. 状态发送 <<；
14. 管道 ~>。

括号可以改变结合方式。ZZY 不允许比较链：

~~~text
a < b == c
~~~

必须明确分组：

~~~text
(a < b) == (true)
~~~

不允许连续状态发送：

~~~text
progress << "start" << "finish"
~~~

应拆成两个语句，且每次发送结果都要按 Result 规则处理。

普通求值从左到右：

1. 先求被调用对象；
2. 再从左到右求函数实参；
3. 然后检查可调用性、参数数量和类型；
4. 最后进入函数。

前一个子表达式出错后，后面的表达式不再求值。短路逻辑、Lazy 和 Result 问号是明确例外。

---

## 9. 声明、赋值和作用域

阶段：P03 Resolver、Cell 和闭包捕获；原生对应 N3。

### 9.1 两种声明

(zno) 声明创建一个不能重新绑定的名字：

~~~zzy
(zno) title := "任务";
~~~

(zyes) 声明创建一个可以重新绑定的名字：

~~~zzy
(zyes) count := 0;
count <- count + 1;
~~~

初始化使用 :=，修改使用 <-。不能用 := 修改已经存在的名字，也不能用 <- 创建新名字。

同一作用域内重复声明报 E301。内部块可以遮蔽外层名字：

~~~zzy
(zno) value := 1;
{
    (zno) value := 2;
    io.print(value);
}
io.print(value);
~~~

输出依次是 2 和 1。初始化表达式中不能读取正在声明的同名变量，也不能通过同名外层绑定绕过这一限制。

### 9.2 赋值目标

赋值目标可以是名字、字段或数组下标：

~~~zzy
(zyes) total := 0;
total <- total + 1;

(zno) values := [1, 2, 3];
values[1] <- 8;
~~~

赋值先定位目标并检查可写性，再求右侧，最后在提交前再次检查下标和类型。下标表达式只求值一次。右侧如果改变了容器长度，不能使用已经过期的下标写入。

赋值不会回滚已经发生的输出、文件写入或其他副作用。

Array 和 String 的下标从 0 开始，只允许非 Bool 的 Int，范围为 0 到 len(value)-1。负下标、切片和字符串原地写入均不支持。String 下标返回一个码点构成的新 String；组合字符可能占多个码点，不能假设一个屏幕字形总是长度 1。Map 不使用 map["key"] 或 map.key，必须调用 data.get/data.set。

一维或嵌套 Array 字面量可混合合法值，例如 [1, "a", (null)]；访问时仍要检查实际类别。Array 索引越界不会自动扩容，追加必须用 array.push。列表、函数参数、调用参数和结构初始化可以带一个末尾逗号，但空列表不能只写逗号。逻辑运算只有 (and)/(or)/(not)，没有 &&、||、!；没有 +=、++、** 或按位移位，<< 专用于状态发送，-> 专用于返回类型。

### 9.3 作用域和闭包

每次函数调用、代码块和 for 循环轮次都有独立绑定。具名函数在解析函数体前登记自己，因此支持自递归：

~~~zzy
(addnew) factorial(n: (Int)) -> (Int) {
    (zif?:) n <= 1 {
        (return) 1;
    }
    (return) n * factorial(n - 1);
}
~~~

未提前声明的两个函数不能相互递归。

闭包捕获变量时：

- 可变绑定通过共享 Cell 保存；
- 不可变绑定可以直接保存，但其中的容器对象仍可能共享；
- Cell 在外层栈帧离开后仍有效；
- for 每轮创建新的循环变量绑定，闭包不会全部看到最后一轮的值；
- Lazy 的捕获也遵循同一捕获分析。

---

## 10. 分支、循环和控制流

阶段：P02 数据与控制流；原生对应 N3。

### 10.1 分支

~~~zzy
(zno) score := 85;

(zif?:) score >= 90 {
    io.print("优秀");
}
(zzif?:) score >= 60 {
    io.print("通过");
}
(zzyf:) {
    io.print("需要继续练习");
}
~~~

条件表达式必须是 Bool。不能使用 Python 式的“非空对象为真”。

(zif?:)、(zzif?:) 和 (zzyf:) 后接代码块，不加分号。条件从上到下求值，第一个为真的分支执行，其他分支不执行。

### 10.2 while

~~~zzy
(zyes) count := 0;
(while) count < 3 {
    io.print(count);
    count <- count + 1;
}
~~~

while 条件每轮重新求值，必须是 Bool。无限循环只能通过用户取消、测试超时或资源/宿主边界停止，内存限额不能自动阻止一个完全不分配对象的无限循环。

### 10.3 for

~~~zzy
(for) number (in) 0..<5 {
    io.print(number);
}
~~~

for 只能遍历 Array、String 或 Range。集合表达式只求值一次。String 按 Unicode 码点遍历，Range 不提前展开成数组。

for 循环变量是每一轮的新绑定，默认不可重新绑定。break 和 continue 只能作用于当前函数的最内层循环：

~~~zzy
(zno) values := [1, 0, 2, -1, 3];
(for) item (in) values {
    (zif?:) item == 0 {
        (continue);
    }
    (zif?:) item < 0 {
        (break);
    }
}
~~~

遍历 Array 时允许替换已经存在的元素，但禁止通过任意别名增删元素或原地重排。违反规则报 E206，并且禁止动作不应改变原数组。

### 10.4 Range

a..<b 是步长为 1 的半开区间，包含 a，不包含 b：

~~~zzy
(zno) r := 0..<5;
~~~

当 a >= b 时区间为空。range(start, stop, step) 支持正负步长，但 step 不能为零。Range 只保存边界，不提前建立数组。len(Range) 返回逻辑长度。

---

## 11. 函数、返回值和匿名函数

阶段：P03 函数、递归、匿名函数和闭包；原生对应 N3。

### 11.1 具名函数

~~~zzy
(addnew) add(left: (Int), right: (Int)) -> (Int) {
    (return) left + right;
}

io.print(add(2, 3));
~~~

函数参数是固定位置参数。ZZY 不支持：

- 默认参数；
- 关键字参数；
- 可变参数；
- 参数重载；
- 自动类型转换。

参数可以在函数体内重新绑定。没有显式 return 的普通函数返回 Null。声明返回类型时，实际返回值必须符合注解。

return 可以带表达式，也可以在无返回注解的函数中写裸 return：

~~~zzy
(addnew) log_and_stop() {
    io.print("stop");
    (return);
}
~~~

### 11.2 匿名函数

匿名函数使用 (addnew) 和 =>，只能有一个表达式：

~~~zzy
(zno) double := (addnew)(value: (Int)) => value * 2;
io.print(double(4));
~~~

匿名函数不能使用语句块，不能写多个语句，也不能直接使用 Result 问号传播。

### 11.3 函数调用顺序

调用 f(a(), b()) 时：

1. 先求 f；
2. 再求 a()；
3. 再求 b()；
4. 检查 f 是否可调用；
5. 检查参数数量、类型和注解；
6. 进入函数。

如果 a() 出错，b() 不执行。不要依靠参数求值的副作用顺序以外的实现细节。

---

匿名函数写法中的 => 不等于 return 语句。要写多条语句、分支或 Result 传播，改为具名函数。闭包示例是完整独立程序：

~~~zzy
(addnew) make_counter() -> (Function) {
    (zyes) count := 0;
    (addnew) next() -> (Int) {
        count <- count + 1;
        (return) count;
    }
    (return) next;
}
(zno) counter := make_counter();
(o_o) counter() == 1;
(o_o) counter() == 2;
io.print(counter());
~~~

这里 count 在 make_counter 返回后仍存活，同一个 counter 的后续调用看到递增后的共享绑定。再次调用 make_counter 会创建另一个独立计数器。

## 12. Result、匹配和失败传播

阶段：P04-01 Result、match 和问号传播；原生对应 N3/N5 错误出口。

### 12.1 Result 构造

Result 有两个标签：

~~~text
(^_^)(value)
(T_T)("失败原因")
~~~

(^_^) 表示成功，(T_T) 表示失败。失败原因必须是 String。Result 只是一个普通语言值，不会自动抛出异常。

适合 Result 的情况：

- 用户输入格式错误；
- 文件不存在或读取失败；
- JSON 格式错误；
- 数据缺少业务字段；
- 数据不满足应用业务条件；
- 状态机没有可用转换；
- Sketch 文件格式错误。

未声明名字、类型错误、下标越界、除零、资源超限和遍历修改错误仍是解释器诊断，不会自动变成 Result。

### 12.2 问号传播

后缀 ? 只能出现在显式返回 Result 的具名函数中：

~~~zzy
(addnew) parse_nonnegative(input: (String)) -> (Result) {
    (zno) value := text.safe_int(input)?;
    (zif?:) value < 0 {
        (return) (T_T)("必须是非负整数");
    }
    (return) (^_^)(value);
}
~~~

对成功 Result 使用 ? 会取出成功载荷。对失败 Result 使用 ? 会立即从当前函数返回同一个失败 Result。成功路径仍需要显式包装 (^_^)(value)。

函数签名 `-> (Result)` 只约束外层类型。定义公开函数时同时确定成功载荷，例如解析返回结构、序列化返回 String、只验证或只写入可返回 Null。若上层承诺返回结构，下层验证成功后仍要返回这个结构。直接写 `(return) validate(record);` 会原样返回下层 Result，包括其 Null 载荷。用问号传播错误时，可将 `validate(record)?;` 单独写成一句，随后包装上层需要的对象。下面的完整示例同时检验成功载荷和失败传播。

~~~zzy
(shape) Entry {
    copies: (Int);
}
(addnew) validate_entry(entry: Entry) -> (Result) {
    (zif?:) entry.copies < 0 {
        (return) (T_T)("册数不能为负");
    }
    (return) (^_^)((null));
}
(addnew) checked_entry(copies: (Int)) -> (Result) {
    (zno) entry: Entry := Entry::{copies: copies};
    validate_entry(entry)?;
    (return) (^_^)(entry);
}
(?_?) checked_entry(2) {
    (^_^)(entry) => { (o_o) entry.copies == 2; }
    (T_T)(reason) => { (o_o) (false); }
}
(?_?) checked_entry(-1) {
    (^_^)(entry) => { (o_o) (false); }
    (T_T)(reason) => { (o_o) reason == "册数不能为负"; }
}
~~~

顶层表达式、匿名函数、Lazy 直接表达式不能使用 ?。不能使用 try/catch，语言没有通用异常捕获语法。

### 12.3 匹配

匹配使用 (?_?)。下面是续接前面 parse_nonnegative 函数定义的片段，不能单独保存后直接运行：

~~~text
(?_?) parse_nonnegative("12") {
    (^_^)(value) => {
        io.print(value);
    }
    (T_T)(reason) => {
        io.print(reason);
    }
}
~~~

匹配目标只求值一次，然后从上到下检查分支。支持：

- Int 或 Float 常量；
- String 常量；
- (true)、(false)、(null)；
- (^_^)(name)；
- (T_T)(name)；
- 最后的 _ 通配符。

下面是完整的标量匹配示例；(?_?) 不是只能匹配 Result 的特殊 if：

~~~zzy
(zno) command := "save";
(?_?) command {
    "save" => { io.print("准备保存"); }
    "quit" => { io.print("准备退出"); }
    _ => { io.print("未知命令"); }
}
~~~

捕获名字是该分支内部的不可重新绑定名字。_ 只能出现一次并且必须放在最后。重复常量模式或重复 Result 标签在检查阶段报错。没有分支匹配时报 E207。

---

## 13. Lazy 和 wake

阶段：P04-02 Lazy 捕获、缓存和失败状态；原生对应 N3。

(zzz)(expr) 创建 Lazy，不会马上求 expr：

~~~zzy
(zno) values := [1, 2, 3];
(zno) pending := (zzz)(array.sum(values));

io.print(wake(pending));
io.print(wake(pending));
~~~

Lazy 的状态：

- NEW：尚未求值；
- RUNNING：正在求值；
- READY：已经成功并缓存载荷；
- FAILED：普通运行错误已经缓存。

第一次 wake：

1. 读取捕获变量当前值；
2. 将状态变为 RUNNING；
3. 执行表达式；
4. 成功则缓存值并变为 READY；
5. 普通运行错误则缓存诊断并变为 FAILED。

READY 再次 wake 直接返回缓存，不重新执行副作用，也不复制数组或 Map。Lazy 不会自动跟踪依赖变化。

如果表达式在 RUNNING 状态中再次 wake 自己，报 E209。资源中止、取消和宿主级强制中止不能当作普通用户错误永久缓存；清理后应该让当前执行结束。

wake 只接受 Lazy，不会自动解包 Result。Result 需要使用匹配或问号传播处理。

---

## 14. 管道

阶段：P04-03 管道和插槽；原生对应 N3。

管道使用 ~>：

~~~zzy
(zno) total := [1, 2, 3] ~> array.sum(@);
~~~

source ~> function(@, other) 的执行顺序：

1. 求 source 一次；
2. 求右侧函数对象；
3. 求其他参数；
4. 将 source 放入 @ 所在的参数位置；
5. 调用函数。

同一管道可有多个阶段并左结合。例如 [1, 2, 3] ~> array.sum(@) ~> str(@) 先得到 Int 6，再得到 String "6"。如果阶段函数来自另一个调用的返回值，需要括号，如 x ~> (factory())(@)，不能改变被调用对象先于实参求值的规则。

每个阶段必须是调用，并且恰好有一个直接参数 @。@ 不能藏在嵌套表达式、查询或另一个参数中。管道不会自动解包 Result、wake Lazy 或吞掉回调错误。

需要复杂流程时，先绑定中间值：

~~~zzy
(zno) values := [-2, 1, 3];
(zno) filtered := values ?> {
    (keep): @ > 0;
    (yield): @;
};
(zno) total := filtered ~> array.sum(@);
~~~

---

## 15. 结构和浅层更新

阶段：P02 shape 基础与 P10-01 结构合约；原生对应 N3/N6。

### 15.1 定义结构

结构使用 (shape)，只能在文件顶层：

~~~zzy
(shape) Task {
    title: (String);
    priority: (Int) := 1;
    done: (Bool) := (false);
}
~~~

字段集合和顺序在定义时固定。字段可以是必填字段或带默认值字段。结构构造：

~~~text
(zno) task := Task::{
    title: "阅读 ZZY 指南",
    priority: 2,
};
~~~

构造规则：

1. 先检查字段名；
2. 拒绝未知字段、重复字段和缺少必填字段；
3. 按源码顺序求显式字段；
4. 按结构声明顺序求缺省字段；
5. 检查每个字段类型；
6. 创建结构实例。

默认表达式在结构定义时的词法环境中求值，不能引用当前正在构造的其他字段。默认数组字面量每次构造都会创建新数组，但默认引用外部数组时仍然共享外部对象。

### 15.2 with 更新

with 创建同结构的新实例：

~~~text
(zno) finished := task (with) {
    done: (true),
};
~~~

with 不重跑默认表达式，不深拷贝未修改字段。未替换字段仍共享引用。原 task 不变，finished 是新结构。with 的字段必须存在并满足类型约束。

字段访问使用点号，字段写入使用 <-：

~~~text
task.done <- (true);
io.print(task.title);
~~~

结构是否允许字段写入取决于当前冻结状态和字段规则。结构定义身份不同，即使字段看起来相同，也不自动兼容。

---

## 16. 集合查询

阶段：P04-08 查询语义与 P11-06 查询排序优化；原生对应 N3/N7 相关测量。

集合查询使用 ?>，输入必须是 Array：

~~~zzy
(shape) Item {
    title: (String);
    priority: (Int);
    done: (Bool);
}

(zno) items := [
    Item::{title: "写测试", priority: 3, done: (false)},
    Item::{title: "读文档", priority: 1, done: (true)},
];

(zno) titles := items ?> {
    (keep): (not) @.done;
    (order): @.priority (desc);
    (take): 2;
    (yield): @.title;
};
~~~

查询块包含四类条目：

- (keep)：筛选条件，结果必须 Bool；
- (order)：排序键，可以带 (asc) 或 (desc)；
- (take)：截取数量，必须是非负且不是 Bool 的 Int；
- (yield)：必须存在，产生输出元素。

每类最多出现一次，(yield) 必须存在。缺少 keep 表示全部保留，缺少 order 表示保留原顺序，缺少 take 表示不截取，方向默认 asc。

@ 只在查询条目内部表示当前项：

~~~text
(keep): @.priority > 1;
(order): text.trim(@.title);
(yield): @.title;
~~~

take 中禁止使用 @。普通表达式中使用 @ 是 E307。查询条目不能使用：

- 用户函数；
- I/O；
- 赋值；
- 状态机发送；
- Lazy 或 wake；
- 匿名函数；
- 后缀 ?；
- 结构构造和 with；
- 嵌套查询和管道；
- 动态函数调用；
- 未登记的库函数。

允许读取普通变量、字段、下标、字面量、算术和少量无副作用宿主函数。纯调用名单是 len、str、math.abs、text.trim、text.contains、unit.make、unit.format，并且必须确认实际绑定确实是这些原生函数，用户自己声明的同名函数不能绕过限制。

查询执行严格按以下顺序：

1. 输入表达式只求值一次；
2. 创建有界浅快照；
3. 求 take 一次；
4. 对每项按原顺序求 keep；
5. 全部 keep 成功后，对保留项各求 order 键一次；
6. 校验键类别并稳定排序；
7. 截取前 take 项；
8. 按最终顺序求 yield；
9. 返回新 Array。

take 为 0 时仍必须完成全部筛选、排序键检查和排序，不能用 take 提前隐藏错误。任何错误都终止查询，不返回部分结果。

order 键必须统一为以下类别之一：

- 普通数值：Int 和有限 Float 可以混合；
- String；
- 同量纲 Quantity。

Bool、Null、Array、Map、Result、Lazy、Machine 等不能作排序键。大 Int 不得先强制转 Float。desc 也必须稳定，相等键保持输入顺序。

---

## 17. 状态机和 Quantity

阶段：P04-06/P04-07 状态机与精确数量；原生对应 N3。

### 17.1 状态机

状态机定义：

~~~zzy
(machine) Progress {
    todo -- "start" --> doing;
    doing -- "finish" --> done;
    done -- "reopen" --> todo;
}
~~~

实例化时必须提供一个已定义的初始状态：

~~~text
(zno) progress := Progress("todo");
~~~

发送事件使用 <<：

~~~text
(zno) result := progress << "start";
io.print(progress.state);
~~~

状态机规则：

- 至少有一条边；
- 同一源状态和事件不能重复；
- 初始状态未知时报 E212；
- state 只读，不能直接赋值；
- 成功发送先准备成功 Result，再修改状态；
- 成功返回 (^_^)(新状态字符串)；
- 没有可用边返回失败 Result，状态保持不变；
- 冻结实例发送时报 E203；
- 别名共享同一个实例状态；
- 没有动作回调、事件队列或隐式并发。

不要写 p << a << b；连续发送必须拆开，并处理第一次发送结果。

### 17.2 Quantity

数量字面量使用数字、双冒号和固定单位名：

~~~zzy
(zno) seconds := 2::s;
(zno) distance := 3.5::m;
~~~

固定单位：

- 时间：ms、s、min、h；
- 长度：mm、cm、m、km；
- 无量纲：one。

单位名称区分大小写。未知单位报 E306。Quantity 保存精确有理数和量纲，不先转换成普通 Float。

规则：

- 同量纲 Quantity 才能加减和比较；
- 不同量纲加减或大小排序报 E213；相等判断不会报量纲错，不同量纲就是不相等；
- Quantity 乘除会组合量纲；
- 标量乘除只接受 Int 或有限 Float；
- Quantity 除法即使结果无量纲，仍返回 Quantity；
- 零除数报 E205；
- Quantity 不能用于下标、Range、//、%；
- Quantity 与普通 Int/Float 不自动相等；
- JSON 默认拒绝 Quantity；
- unit.format 只做精确换算，不舍入。

示例：

~~~zzy
(zno) duration := 2::s + 500::ms;
io.print(unit.format(duration, "ms"));
~~~

---

固定单位与基础单位倍率如下。one 表示量纲指数全为零，其他单位只属于时间或长度，不是任意字符串单位系统。

| 单位 | 基础单位中的精确倍率 |
|---|---|
| ms | 1/1000 秒 |
| s | 1 秒 |
| min | 60 秒 |
| h | 3600 秒 |
| mm | 1/1000 米 |
| cm | 1/100 米 |
| m | 1 米 |
| km | 1000 米 |
| one | 无量纲 1 |

负数量写 -2::s；变量不能写 amount::s，改为 unit.make(amount, "s")。unit.make(0.1, "s") 从 Float 的实际二进制值构造，不保证等于精确字面量 0.1::s。str(2::m / 1::s) 的基础显示是 2::m*s^-1；这种显示只供人阅读，复合单位字符串不能再直接传给 unit.make。unit.format(1::s / 3, "ms") 返回 1000/3::ms，保留分数而非擅自舍入。

## 18. 模块和文件

阶段：P05 模块与文件库；原生对应 N4-01/N4-02。

### 18.1 模块导入

下面给出两个文件的完整内容；必须保存到同一目录。首先保存 helpers.zzy：

~~~zzy
(addnew) twice(value: (Int)) -> (Int) {
    (return) value * 2;
}
~~~

再保存 main.zzy。模块导入使用 (use) 和 (as)：

~~~zzy
(use) "helpers.zzy" (as) helpers;
io.print(helpers.twice(3));
~~~

模块路径相对于导入文件所在目录解析，目标必须是 .zzy 文件。普通文件 I/O 路径则相对于启动进程的工作目录解析，这两者不能混淆。

模块导出：

- 顶层具名函数；
- 顶层结构定义；
- 顶层状态机定义。

普通变量不导出。模块别名和导出表只读。一个执行上下文中，模块只初始化一次。循环导入报 E303。

check 会读取和准备模块依赖，但不会执行模块初始化、I/O、结构默认表达式、Lazy、状态机实例、Web 注册或 Sketch 窗口。

### 18.2 文件路径和保存

ZZY 程序中的普通路径是 String：

~~~zzy
(zno) result := io.read_text("data/input.txt");
~~~

路径相对启动进程的工作目录。模块路径相对导入文件。

文件操作的预期失败返回 Result：

- read_text：严格 UTF-8 读取；
- write_text：普通覆盖写入；
- write_atomic：同目录临时文件写完并关闭后替换目标；
- replace_file：替换已有文件。

write_atomic 替换前失败时保留旧文件，不自动创建父目录，也不承诺断电持久化。保存流程应先生成完整字符串并成功，再调用原子写入。保存失败不能清除应用的“未保存”状态。

---

## 19. 标准库

阶段：P05 标准库；SQLite 子集延伸到 P08-04/05 和原生 N4-03。

标准库函数只能使用正式登记的名字、参数数量和参数类型。不要因为其他语言有同名函数，就自行添加裸 print、push、int、dict 或 json 函数。

### 19.1 基础函数

len(value)：

- 接受 Array、String、Map、Range；
- String 按 Unicode 码点计数；
- Range 返回逻辑长度；
- 不展开 Range；
- 其他类型报 E201。

str(value)：

- 接受 Int、Float、String、Bool、Null、Quantity；
- Bool 输出 true 或 false；
- Null 输出 null；
- Quantity 使用确定性基础单位表示；
- 不接受 Array、Map、结构、Result、Lazy 等复合值，传入时为 E201；需要调试显示时使用 io.print，需要 JSON 时使用 data.stringify 并处理其 Result；
- 不输出对象地址。

range(start, stop, step)：

- 三个参数都必须是非 Bool Int；
- 产生半开 Range；
- step 不能为零；
- 支持负步长；
- 没有默认参数。

wake(value)：

- 参数必须是 Lazy；
- 返回缓存载荷；
- 不会自动解包 Result；
- 普通错误遵循 Lazy 状态规则。

### 19.2 io

io.print(value)：

- 恰好一个参数；
- 输出到 stdout 并换行；
- 标量使用 str；
- 容器使用稳定格式；
- 循环引用显示为 <cycle>；
- 不输出对象地址；
- 返回 Null。

io.input(prompt)：

- prompt 必须是 String；
- 输出提示并刷新 stdout；
- 读取一行；
- 去掉一组结尾 LF 或 CRLF；
- EOF 返回 Null；
- 空行返回空 String。

读取结果既可能是 String，也可能是 Null。接收变量不要写死为 (String)，应先判断 EOF，再调用 text.trim 等只接受 String 的接口。使用 data.kind 判断是合法选择，也可以直接与 (null) 相等比较。下面是独立完整的输入例子：

~~~zzy
(zno) entered := io.input("command> ");
(zif?:) entered == (null) {
    io.print("EOF");
}
(zzif?:) entered == "" {
    io.print("EMPTY");
}
(zzyf:) {
    io.print(text.trim(entered));
}
~~~

空输入流时输出 command> EOF；只输入一行空行时输出 command> EMPTY；输入空格包围的 quit 时输出 command> quit。空行与 EOF 是两种情况，交互程序应分别测试。

io.read_text(path)：

- path 必须 String；
- 严格 UTF-8 读取；
- 不执行 [OoO] 转义；
- 成功返回 (^_^)(String)；
- 路径、编码、读取失败返回 (T_T)(String)。

io.write_text(path, content)：

- 两个参数都是 String；
- UTF-8 写入并覆盖；
- 成功返回 (^_^)((null))；
- 不自动创建父目录；
- 写入失败返回失败 Result；
- 不承诺原子性。

io.write_atomic(path, content)：

- 完整字符串生成成功后再写；
- 使用同目录临时文件；
- 写入并关闭后替换目标；
- 替换前失败保留旧文件；
- 不自动创建父目录；
- 不承诺断电持久化。

io.replace_file(source, target)：

- 两个参数都是 String；
- 成功替换并返回成功 Result；
- 失败返回失败 Result；
- 调用前必须确保源文件已关闭。

### 19.3 array

array.copy(values)：

- 返回新的外层 Array；
- 元素引用浅复制；
- 空数组返回新的空数组。

array.push(values, value)：

- 原地追加；
- 返回 Null；
- 遍历活动期间报 E206；
- 失败时不修改数组。

array.pop(values)：

- 删除并返回最后一个元素；
- 空数组报 E204；
- 遍历活动期间报 E206。

array.sum(values)：

- 所有元素必须是 Int；
- 返回任意精度 Int；
- 空数组返回 0；
- Bool、Float、混合元素报 E201；
- 不修改源数组。

array.stats(values)：

- 所有元素必须是 Int；
- 返回固定结构 array.Stats；
- count 和 sum 是 Int；
- min 和 max 是 Int 或 Null；
- 空数组返回 count=0、sum=0、min=null、max=null；
- 每次调用产生新结构，不缓存。

array.sorted(values)：

- 返回新 Array；
- 稳定升序；
- 非空输入必须全是 Int 或全是 String；
- Bool、Float、混合类别暂不接受；
- 不修改源数组。

array.map(values, callback)：

- 按下标顺序逐项调用；
- callback 恰好一个参数；
- 返回新数组；
- 回调错误立即停止；
- 不返回部分结果；
- 遍历结束或错误时释放活动遍历状态。

array.filter(values, callback)：

- 按顺序逐项调用；
- callback 必须返回 Bool；
- 返回保留原元素引用的新数组；
- 空数组不调用回调；
- 回调错误立即停止；
- 活动遍历期间禁止通过别名增删或重排输入。

例如 array.Stats 可用作名义类型注解，字段为 count、sum、min、max；结构的相等仍按身份，不能用两个 stats 实例直接相等代替逐字段检查。可按普通结构规则构造 array.Stats 或 with 更新，count/sum 必须 Int，min/max 没有联合类型注解。

需要对结构对象排序时，使用查询的 order 读取指定字段，不能把结构数组传给只接受统一 Int/String 的 array.sorted。当前库没有 insert、remove、reverse、reduce 或支持 key 参数的 sorted；需要这类操作时用 Array 和具名函数明确实现，不创造同名宿主接口。

### 19.4 text

text.trim(value)：

- String 去掉两端 Unicode 空白；
- 不修改内部空白；
- 返回新 String。

text.join(values, separator)：

- values 必须是全 String 的 Array；
- separator 必须 String；
- 空数组返回空字符串；
- 返回一个新 String。

text.split(value, separator)：

- 两个参数都是 String；
- separator 不能为空；
- 保留空片段；
- 空 separator 报 E208。

text.contains(value, needle)：

- 两个参数都是 String；
- needle 为空时返回 true；
- 返回 Bool。

text.replace(old, new, value)：

- 三个参数都是 String；
- 替换所有非重叠匹配；
- old 为空报 E208；
- 返回新 String。

text.safe_int(value)：

- value 必须 String；
- 去掉两端 ASCII 空格、制表、CR、LF；
- 接受可选 + 或 -；
- 后面必须是至少一个 ASCII 十进制数字；
- 成功返回 Result<Int>；
- 拒绝小数、指数、下划线、全角数字和空字符串；
- 格式错误返回失败 Result；
- 过长转换触发 E211。

### 19.5 math

math.abs(value)：

- 接受 Int 或 Float；
- 不接受 Bool；
- 不改变类型；
- Float 结果必须有限；
- 返回绝对值。

### 19.6 data 和 Map

ZZY 没有 Map 字面量。创建 Map：

~~~zzy
(zno) record := data.map();
data.set(record, "name", "ZZY");
data.set(record, "count", 3);
~~~

data.map()：

- 返回新的空 Map；
- 键必须 String；
- 保持插入顺序。

data.kind(value)：

- 返回类别 String；
- 不解包 Result；
- 不唤醒 Lazy；
- 不执行用户回调；
- 不递归遍历容器。

返回值只有：

~~~text
null
bool
int
float
string
array
map
other
~~~

Function、结构、Result、Lazy、Machine、Quantity、Range、模块、定义和 Sketch 原生值都返回 other。

data.has(map, key)：

- key 必须 String；
- 返回 Bool；
- 区分缺失键和显式 Null。

data.get(map, key)：

- key 必须 String；
- 返回已有键的值；
- 缺少键报 E204；
- 不把缺失键伪装成 Null。

data.set(map, key, value)：

- key 必须 String；
- 设置或覆盖；
- 新键追加到插入顺序；
- 返回 Null；
- 受冻结状态限制。

data.keys(map)：

- 返回新 Array；
- 按插入顺序返回键；
- 不返回可写宿主视图。

### 19.7 JSON

data.parse(text)：

- text 必须 String；
- 使用严格标准 JSON；
- 对象变为 Map；
- 数组变为 Array；
- 无小数点和指数的数字变为 Int；
- 其他数字变为有限 Float；
- 保留 Bool、Null、String；
- 拒绝重复键、NaN、Infinity、浮点溢出和孤立代理字符；
- 成功返回 Result；
- 格式或数据不支持返回失败 Result。

data.stringify(value)：

- 成功返回 Result<String>；
- Map 只能使用 String 键；
- 按字段声明顺序或 Map 插入顺序输出；
- 使用标准 JSON 转义；
- 不解包 Result；
- 不唤醒 Lazy；
- 拒绝 Function、Result、Lazy、Range、Machine、Quantity、模块、定义和原生值；
- 循环引用返回失败 Result；
- 受字符串、深度、容器和输出资源限制。

JSON 文件可以保存 Int 大数，但其他语言可能无法精确读取大整数。HTTP 或外部接口若需要 JavaScript 兼容整数，应主动使用十进制 String，不能让同一字段根据数值大小改变类型。

以下完整程序演示解析外部 JSON 后先验证、再构造内部结构。保存为 validate-note.zzy，不能省略 Map 和字段类型检查：

~~~zzy
(shape) Note {
    title: (String);
    count: (Int);
}

(addnew) decode_note(content: (String)) -> (Result) {
    (zno) root := data.parse(content)?;
    (zif?:) data.kind(root) != "map" {
        (return) (T_T)("根值必须是对象");
    }
    (zif?:) (not) data.has(root, "title") {
        (return) (T_T)("缺少title");
    }
    (zif?:) (not) data.has(root, "count") {
        (return) (T_T)("缺少count");
    }
    (zno) title := data.get(root, "title");
    (zno) count := data.get(root, "count");
    (zif?:) data.kind(title) != "string" {
        (return) (T_T)("title必须是字符串");
    }
    (zif?:) data.kind(count) != "int" {
        (return) (T_T)("count必须是整数");
    }
    (zif?:) len(text.trim(title)) == 0 (or) count < 0 {
        (return) (T_T)("标题不能为空，数量不能为负");
    }
    (return) (^_^)(Note::{title: text.trim(title), count: count});
}

(addnew) save_note(path: (String), note: Note) -> (Result) {
    (zno) content := data.stringify(note)?;
    io.write_atomic(path, content)?;
    (return) (^_^)((null));
}

(addnew) load_note(path: (String)) -> (Result) {
    (zno) content := io.read_text(path)?;
    (return) decode_note(content);
}

(?_?) decode_note("{[OoO]qtitle[OoO]q:[OoO]q学习[OoO]q,[OoO]qcount[OoO]q:3}") {
    (^_^)(note) => { io.print(note.title); }
    (T_T)(reason) => { io.print(reason); }
}

(spec) "合法数据" {
    (zno) parsed := decode_note("{[OoO]qtitle[OoO]q:[OoO]q A [OoO]q,[OoO]qcount[OoO]q:3}");
    (?_?) parsed {
        (^_^)(note) => {
            (o_o) note.title == "A";
            (o_o) note.count == 3;
        }
        (T_T)(reason) => { (o_o) (false); }
    }
}

(spec) "拒绝错误根类别" {
    (o_o) decode_note("[]") == (T_T)("根值必须是对象");
}

(spec) "拒绝缺失字段" {
    (o_o) decode_note("{}") == (T_T)("缺少title");
}
~~~

run 的固定输出为一行 学习；test 应通过三例，并且每例会重复执行顶层打印。这里只定义 save_note/load_note，没有在顶层自动读写文件。要验证文件往返，可以在临时目录追加 save_note("note.json", note) 和 load_note("note.json")，分别处理 Result。不得把 Result 值直接传给 data.stringify 来代替解包。

### 19.8 unit

unit.make(value, unit_name)：

- value 必须是 Int 或有限 Float；
- unit_name 必须 String；
- 创建新的 Quantity；
- Float 按实际二进制值转换成精确有理数；
- 未知单位报 E306；
- Bool 和其他类型报 E201。

unit.format(quantity, unit_name)：

- quantity 必须 Quantity；
- unit_name 必须 String；
- 必须是兼容量纲；
- 精确换算，不舍入；
- 未知单位报 E306；
- 不兼容量纲报 E213；
- 返回带单位的 String。

---

## 20. Sketch 绘图扩展

阶段：E1—E4 Sketch 扩展；原生对应 N4-05 headless 与 N4-06 GUI。

Sketch 是独立扩展，不改变核心 ZZY 语法。普通 run/check/test 不初始化 GUI。只有显式使用 GUI 运行方式时才会创建窗口。headless 模式可以执行几何、历史、项目和 SVG 操作。

主要受控值：

- Canvas：画布；
- Pen：画笔；
- Layer：图层；
- Color：颜色；
- Drawing：可复用图案；
- Position、LayerInfo：冻结的普通结构快照。

不能直接构造原生 Sketch 值，不能访问 Python 属性。Canvas、Pen、Layer、Drawing 按身份相等，Color 按 RGB 值相等。

常用能力包括：

~~~text
sketch.canvas
sketch.pen
sketch.rgb
sketch.background
sketch.clear
sketch.color
sketch.fill_color
sketch.width
sketch.pen_up
sketch.pen_down
sketch.show_cursor
sketch.hide_cursor
sketch.position
sketch.heading
sketch.forward
sketch.backward
sketch.left
sketch.right
sketch.set_heading
sketch.move_to
sketch.jump_to
sketch.home
sketch.circle
sketch.polyline
sketch.bezier_to
sketch.dot
sketch.begin_fill
sketch.end_fill
sketch.cancel_fill
sketch.font
sketch.text_align
sketch.text
sketch.add_layer
sketch.set_layer
sketch.layer_visible
sketch.lock_layer
sketch.rename_layer
sketch.move_layer
sketch.layer_info
sketch.pick
sketch.translate_object
sketch.copy_object
sketch.delete_object
sketch.begin_group
sketch.end_group
sketch.undo
sketch.redo
sketch.clear_history
sketch.frame_interval
sketch.capture
sketch.stamp
sketch.drawing_text
sketch.drawing_from_json
sketch.save_function
sketch.svg_text
sketch.save_svg
sketch.save_project
sketch.load_project
sketch.on_click
sketch.on_drag
sketch.on_release
sketch.on_key
sketch.every
sketch.cancel_timer
~~~

绘图坐标原点在中心，X 向右，Y 向上，逆时针为正。方向规范化到 [0,360)。默认黑色、线宽 1、白背景和 default 图层。文本不移动画笔。

Sketch 文件保存使用严格格式和原子替换。项目、图案和函数文件均有固定版本字段、类型字段、重复键拒绝、未知字段拒绝、有限数检查和引用检查。load_project 完整验证成功后才创建新 Canvas，坏文件不能覆盖已有文档。

save_png 当前没有独立后端，返回明确失败 Result，不创建文件。Python GUI 使用 Tk，原生 GUI 使用独立 Win32 窗口程序；两者都需要真实可交互桌面及显式 --gui。单纯调用 show 不会让 headless 程序自动变成窗口程序，缺少环境或未启用 GUI 时 show 返回失败。

Sketch 的绘图、历史、事件、项目和回放都受核心资源限制与扩展配额限制。不能为了绕过配额自动丢弃历史、降低几何精度或截断输入。

---

## 21. 诊断、退出码和错误处理

阶段：P06 诊断和黑盒验收；原生对应 N1/N2/N5。

### 21.1 诊断类别

机器可读诊断包含：

~~~text
schema_version
kind
code
file
span
message
notes
~~~

kind 常见值：

- error：用户程序或 CLI 错误；
- trace：观察信息；
- cancelled：用户取消；
- internal_error：解释器内部缺陷。

code 对非 error 记录通常为 null。位置 span 使用半开区间，行列从 1 开始，列按 Unicode 码点计算。

### 21.2 重要错误码

~~~text
E101 词法错误
E102 字符串转义错误
E103 语法错误
E201 类型错误
E202 调用错误
E203 写入、冻结或不可写目标
E204 下标越界、空数组 pop、Map 缺失键以及契约规定的句柄/ID访问错误
E205 除零
E206 遍历期间修改容器
E207 匹配没有命中
E208 数值范围、零步长或非有限数
E209 Lazy 循环唤醒
E210 断言失败
E211 资源超限
E212 状态机初始状态错误
E213 Quantity 量纲不兼容
E214 Sketch 操作状态错误
E301 重复声明
E302 名称未声明、未知结构字段或命名空间成员
E303 模块错误或循环导入
E304 控制流位置错误
E305 状态机定义错误
E306 未知单位
E307 查询作用域或纯性错误
E401 CLI、源码读取或宿主 I/O 错误
E402 当前后端尚未实现该能力
~~~

错误码是稳定接口，消息文字可以改进，但测试应优先匹配错误码、位置、退出码和 notes。不能把所有错误都转换成 Result，也不能把 Python traceback 直接输出给 ZZY 用户。

示例诊断是一行完整 JSON。error 之外的 kind 不硬造错误码，notes 是字符串数组：

~~~json
{"schema_version":1,"kind":"error","code":"E302","file":"bad.zzy","span":{"start":{"line":1,"column":10},"end":{"line":1,"column":15}},"message":"名称 total 尚未声明","notes":["请先声明该名称，再使用它。"]}
~~~

对应 bad.zzy 的内容是 io.print(total);。total 的起止列为 10 和 15，终点不包含。缺文件时 file 可以有路径但 span 为 null，不能伪造第 1 行位置。同一层级采用首错停止：先完成词法/解析/名字等前端检查再执行，未执行分支中的运行时类型错误不会被 check 提前触发。跨函数和 Lazy 错误保持最内层主位置，并在 notes 补调用或 wake 位置。

### 21.3 退出码

~~~text
0    run/check 成功，或 test 全部通过
1    运行时错误、断言失败、测试失败、超时、收集失败、资源执行阶段错误
2    词法/语法/名称/CLI/源码读取错误，或前端阶段资源错误
130  用户 Ctrl+C 取消
~~~

取消不是 E211。测试超时由运行器终止隔离进程并记为失败，不能当作语言程序正常完成。

---

## 22. 资源限制和取消

阶段：P04/P06 资源、取消和隔离；原生对应 N0 原型、N3/N5/N6。

ZZY 使用逻辑资源预算。逻辑预算用于决定程序是否允许继续，不能直接当作 Windows 工作集或 RSS。

主要预算包括：

- 单文件和依赖源码字节数；
- 模块数量和导入深度；
- Token 数、AST 节点数和语法深度；
- 数字位数、Int 位数和 Quantity 指数；
- 调用深度；
- 值遍历深度；
- Array 元素数和 Map 项数；
- String Unicode 码点数；
- 文件/JSON I/O 字节数；
- 运行时对象数、槽位数和逻辑载荷字节；
- stdout 和 stderr 字节数；
- Sketch 路径、对象、历史、队列和回放检查点。

默认策略是 default-v1。下面列出配置键和默认值，容量允许等于上限，尝试超过才报错；多个限制同时生效。MiB 为 1048576 字节，KiB 为 1024 字节。

| 配置键 | 默认值 | 含义 |
|---|---:|---|
| source_file_bytes | 2097152 | 单个源码原始字节，包含 BOM |
| source_total_bytes | 16777216 | 完整依赖图按规范路径去重后的源码总字节 |
| module_count | 128 | 唯一模块数，入口计 1 |
| import_depth | 32 | 活动导入深度 |
| tokens_per_file | 250000 | 非 EOF Token 数 |
| ast_nodes_total | 500000 | 准备节点总量 |
| syntax_depth | 64 | 源码嵌套及 AST 深度 |
| numeric_digits | 4096 | 数字转换输入的数字总数，前导零也计 |
| integer_bits | 65536 | Int 位数及 Quantity 分子/分母/中间整数位数 |
| quantity_exponent_abs | 64 | 每个量纲指数的绝对值 |
| call_depth | 64 | 活动 ZZY 函数与首次 Lazy 唤醒深度之和 |
| value_depth | 64 | JSON、显示、冻结等遍历的容器深度，根容器计 1 |
| container_items | 1000000 | 单个 Array 元素或 Map 项数 |
| text_codepoints | 4194304 | 单个运行时 String 码点数 |
| io_payload_bytes | 16777216 | 单次文件/JSON 等 UTF-8 字节数 |
| runtime_objects | 200000 | 在用复合对象数 |
| runtime_slots | 2000000 | 在用容器/帧/Cell/查询缓冲等引用槽 |
| runtime_payload_bytes | 134217728 | 在用逻辑标量载荷和宿主工作缓冲 |
| stdout_bytes | 1048576 | 本次 stdout UTF-8 字节数 |
| stderr_bytes | 1048576 | 本次 stderr UTF-8 字节数 |
| program_cache_entries | 32 | 准备缓存策略条目上限，键存在不表示当前已启用缓存 |
| program_cache_bytes | 67108864 | 准备缓存估算容量上限，不等于堆/RSS |

资源配置保存为 UTF-8、无 BOM、无重复键的 JSON，最多 64 KiB，顶层恰好使用 policy_version 和 limits。下面的完整 limits.json 只覆盖两个键，其余保持默认：

~~~json
{"policy_version":1,"limits":{"call_depth":32,"stdout_bytes":262144}}
~~~

通过 python -X utf8 -m zzy run main.zzy --limits limits.json 使用。覆盖值必须是正整数，Bool、0、负数、未知字段/键或版本会导致 E401/2。数值使用基本单位，不接受 "2 MiB" 这种字符串。程序自身不能改限额，也不隐式读取环境变量。

String 逻辑载荷按 4×码点数计，Int 按 ceil(bit_length/8)，Float 按 8 字节计。共享对象的载荷计一次，每个引用槽仍计费。运行中不断制造并丢弃对象也要能回收，不能只等程序结束清堆。整数“能计算”与“能转文字”是两回事：十进制转换还受 numeric_digits 与宿主有效转换上限约束，info 会报告实际策略和指纹。

资源分配必须先预约，涉及多个限制时要原子检查。预约失败不能留下半分配状态。对象释放、取消和异常退出都必须归还对象、槽位和载荷计数。

资源超限：

- 前端准备阶段：E211，退出 2；
- 执行阶段：E211，退出 1；
- 测试用例预期发生资源错误时，单例可以通过，但测试汇总仍必须符合清单；
- stderr 超限时要保留一条完整诊断，不能输出半个 JSON。

取消在普通运算、循环、函数调用和分块宿主操作的安全点检查。阻塞输入或一次阻塞宿主调用不能假设能被解释器计数器强行打断。硬超时使用隔离进程。取消后必须清理活动遍历、Lazy RUNNING 状态、临时文件、句柄和会话。

---

## 23. check、run 和 test 的区别

阶段：P06 测试运行器与退出契约；原生对应 N5/N6。

### check

check 只做：

- 读取源码；
- 词法分析；
- 解析；
- 名称解析；
- 控制流静态检查；
- 模块依赖准备；
- 结构、状态机、单位名称和查询纯性检查；
- 前端资源计量。

check 不做：

- 用户函数调用；
- 结构默认表达式求值；
- Lazy wake；
- 查询输入、筛选、排序或投影；
- 文件和 JSON I/O；
- GUI 初始化；
- Sketch 绘图；
- Web 服务启动；
- 状态机实例状态转换。

### run

run 执行普通程序，跳过 spec 测试体，但会检查 spec 的语法和名字。普通顶层打印、文件操作和模块初始化会执行。运行错误终止当前执行，不会自动跳到下一个语句。

### test

test 收集源文件或目录中的 spec；外部固定期望清单由另一个黑盒协调器运行，二者不能混为一个命令：

- 每个 spec 使用独立执行上下文；
- 重新执行公共初始化；
- 模块、全局容器、Lazy、临时目录和 stdin 隔离；
- 只执行所选测试体；
- 汇总通过、失败、超时和收集错误；
- 空集合、清单损坏、超时和子进程异常都不是成功。

非法源码必须单独保存，由外部清单检查诊断和退出码。不要把故意非法代码放进正常 spec，再期待它可以被 Result 捕获。

---

test FILE_OR_DIRECTORY --timeout 10 可设置每个 spec 的墙钟期限，必须是有限正数。每例会执行公共顶层初始化，因此顶层 io.print 会在每个用例再次打印；测试输入通常是 EOF，不应要求测试人员交互。普通完成时 stdout 最后一行是汇总 JSON，例如：

~~~json
{"schema_version":1,"tests":2,"passed":2,"failed":0,"timed_out":0,"collection_errors":0}
~~~

这表示两例全部通过。tests 是收集数，passed 是通过数；failed、timed_out、collection_errors 必须分别检查。空集合不会产生“0/0成功”。用户 Ctrl+C 取消与成功汇总分开，不能把取消/超时当通过。

把演示调用放进一个具名 main 或 demo 函数并不能自动消除副作用：只要文件顶层仍调用它，test 就会为每例再次执行。同一个模块被导入时，其顶层调用也会执行。ZZY 没有 Python 的 __name__ 或自动识别“仅作为主程序运行”的分支。需要安静测试、可复用模块或独立启动入口时，应拆成只包含定义和必要纯初始化的业务模块、调用业务模块的应用入口，以及导入业务模块的 spec 文件。用 (use) 和 (as) 连接这些文件，不要虚构入口检测变量。单文件提交必须保留顶层演示时，应接受它在 test 中重复输出，并把输出大小和初始化时间纳入测试预算。

## 24. 编写测试

阶段：P06 完整黑盒测试；原生对应 N5/N6 的双实现对照。

ZZY 的黑盒测试只看语言行为，不看解释器内部类名、函数名或数据结构。测试输入用 ZZY 编写，期望应独立确定。

正常 spec：

~~~zzy
(spec) "整数与数组求和" {
    (zno) values := [1, 2, 3];
    (o_o) array.sum(values) == 6;
}
~~~

测试应覆盖：

- 正常输入；
- 空数组、空字符串和空 Map；
- 边界下标、零步长和负步长；
- 大 Int 和中间运算；
- Int、Float、Bool 严格区分；
- 函数递归和闭包；
- 结构默认值和 with；
- Result 成功、失败和问号传播；
- Lazy 首次求值、缓存和循环；
- 查询稳定排序、take=0 和错误顺序；
- 状态机成功转换和失败保持；
- Quantity 同量纲、异量纲和精确转换；
- 模块导入和循环导入；
- 文件失败、JSON 失败和原子保存；
- 资源超限、取消、超时和下一请求恢复；
- Sketch headless 的几何、历史、保存和重开。

正常结果检查 stdout，错误用独立文件检查 stderr、错误码、span 和退出码。不要用随机值、对象地址或宿主堆栈作为期望。

测试名称必须与实际触发的行为一致。例如“非法初始状态被拒绝”必须真的使用未定义状态构造 Machine，并通过外部错误清单检查 E212；构造合法状态后发送非法事件，只验证了转换失败及状态保持，不能代替初始状态错误测试。交互命令也不能只依靠 test 中 EOF 自动退出证明可用，需要单独提供命令输入并核对输出、退出状态和适用文件内容。

---

## 25. 一个完整的小程序

阶段：P06 示例验收和 P09 应用入口；原生对应 N6 应用一致性。

下面程序演示声明、函数、循环、数组、Result、文件输出和测试。它使用的是 ZZY 的固定语法：

~~~zzy
(addnew) sum_positive(values: (Array)) -> (Result) {
    (zyes) total := 0;

    (for) value (in) values {
        (zif?:) data.kind(value) != "int" {
            (return) (T_T)("数组中存在非整数");
        }
        (zif?:) value < 0 {
            (return) (T_T)("数组中存在负数");
        }
        total <- total + value;
    }

    (return) (^_^)(total);
}

(addnew) save_sum(path: (String), values: (Array)) -> (Result) {
    (zno) result := sum_positive(values)?;
    (zno) output := data.stringify(result)?;
    io.write_atomic(path, output)?;
    (return) (^_^)((null));
}

(zno) values := [1, 2, 3, 4];
(?_?) sum_positive(values) {
    (^_^)(total) => {
        io.print(total);
    }
    (T_T)(reason) => {
        io.print(reason);
    }
}

(spec) "正数求和" {
    (zno) answer := sum_positive([1, 2, 3]);
    (?_?) answer {
        (^_^)(value) => {
            (o_o) value == 6;
        }
        (T_T)(reason) => {
            (o_o) (false);
        }
    }
}
~~~

开发时先执行 check，再执行 run，最后执行 test。程序中的函数定义和测试可以复用，但正式应用应将定义、入口和测试组织清楚，避免顶层初始化产生不必要的输出或文件副作用。

---

## 26. 应用开发方法

阶段：P09 应用功能、P12 应用补充；最终 Agent 交接属于 P13-02。

写一个完整应用时，按以下顺序推进：

1. 先写输入、输出、失败情况和保存格式；
2. 为外部数据设计版本字段、必需字段、类型检查和范围检查；
3. 用 data.kind 逐层验证 JSON，确认是 Map 后再使用 data.has 和 data.get；
4. 用结构表示通过校验后的业务对象；
5. 用具名函数拆分业务，每个函数明确参数和返回类型；
6. 将 I/O 放在入口或明确的边界函数；
7. 可恢复的用户输入错误返回 Result；
8. 程序错误让解释器报告诊断；
9. 保存时先 stringify，再 write_atomic；
10. 加入正常、边界、失败、恢复和重启测试；
11. 最后再做性能测量。

应用状态不要用一个大型 Map 随意传播。推荐使用结构、Array 和少量 Map 的组合。Map 适合外部 JSON 和动态 String 键，结构适合已经通过校验的内部业务对象。

撤销功能不能依靠 zno、array.copy 或 with 自动完成深复制。它们只提供不可重新绑定或浅复制。需要撤销时，设计明确的快照策略；嵌套 Array、Map 和结构是否复制必须由应用决定。

文件加载失败不能静默清空当前状态。保存失败不能清除 dirty 状态。坏文件必须在验证完成后才允许替换当前应用数据。

普通启动、首次创建和显式重置必须区分。应用应先读取并校验已有存档；演示种子只用于明确的演示或创建流程，不能先构造种子再覆盖用户的同名存档。重启验收应提前放入一份内容不同的合法存档，启动新进程后核对它是否被读取、保留，并验证修改后的保存和再次载入；“写完同一份演示数据后立刻读回”不能代替这项验证。

需要保留坏档时，只有读取、解析和业务校验全部成功，应用才可以通过正常保存写回该存档。任一步失败，最简单的做法是提示并结束当前操作。若需要继续提供查看或帮助功能，保持只读，直到成功载入一份有效存档。`save force`、重置、另一个拼写或参数分支不能绕过这条规则。任务未授权重置时，不添加这些入口。`io.write_atomic` 可能成功替换旧文件，必须在调用前判断业务上是否允许写入。验收时给每种失败输入保留一份原始字节，逐个尝试所有可能写盘的命令及参数，并核对字节；对缺失文件核对它没有被意外创建。静态自检时，从每一个写入调用反向检查能到达它的命令及条件。

在合法存档上也要拒绝无效命令。先去掉约定允许的空白，按文档约定分词，再检查词数。对于 `save` 这类无参数命令，分词结果只有命令名时才进入处理分支。若参数错误，显示用法并返回输入循环，保留内存状态和未保存标记。对于需要两个参数的借书命令，确认分词结果恰有三项后再读取参数。测试可分三次运行：先载入有效存档、修改数据、输入 `save force` 后退出，核对文件字节未变；再执行同样操作，拒绝 `save force` 后继续输入 `save`，核对文件包含原先的待保存修改并能重新载入；最后对无效存档执行两种命令，核对原文件字节。同样核对 `list`、`report`、`quit` 等无参数命令的多余参数。

当多个字段记录同一个事实时，要指定谁是权威来源并校验它们一致。例如借阅列表表示全部在借记录时，每本书的 lent 应等于相应记录数，且不能超过 total；仅检查每条记录的字段类型和图书编号存在还不够。如果设计允许借阅列表只含部分记录，必须明确另有多少未列明借阅，不能把部分列表当作完整总量统计。类型注解与 JSON 解析不会自动执行这些业务规则。

README 中标为可直接复制的 JSON 必须也能作为应用输入。图书的 `lent` 为 2 时，示例需要列出该图书的两条借阅明细。将 README 中的 JSON 代码块单独复制到测试目录，走实际载入入口，核对结果。初始化提示应明确只有确认工作存档不存在时才能复制样例。已有文件读取失败或内容无效时，提示用户保留并检查原文件。`io.read_text` 的失败还可能来自权限、路径或编码问题，不能把所有读取失败都解释为文件不存在。

把 README、内置帮助、错误提示和实际命令输出放在一起核对。若还书命令需要在借编号，至少有一个已说明的命令实际显示该编号。README 说 `list` 和 `report` 都能查编号时，两条命令都要验证。若只有 `report` 显示编号，README、帮助和用法错误提示都应指向 `report`。

“函数已经定义”和“用户能够使用功能”要分别检查。若声明支持导入 JSON、导出报告或保存数据，必须有明确的应用入口让用户提供输入和获得结果，并实际调用这些函数。只有硬编码示例和未调用的 save/load 函数，能证明演示流程可运行，不能证明用户数据的完整处理流程已验收。

类型注解只表达语言类型，不能替代业务约束。Array 注解不保证其中都是有效 Student，Int 注解不保证分数非负或人数上限为正。需要明确每个公共业务入口是否接受未经验证的数据；若只接受已校验对象，应记录这个前提，并防止可变数组后来破坏它。上限为 0、空数据、单元素、并列、无匹配、全部匹配、非法字段和文件失败都应有独立期望。不能只运行 Agent 为自己的实现编写的测试，再宣称业务没有遗漏。

报告的文字、计算口径和筛选条件必须一致。例如“前 3 名”与“均分达到 75 的前 3 名”是不同需求；科目满分不同时，原始均分 sum(scores)/len(scores)、总得分率 sum(scores)/sum(full) 和逐科百分比的平均也不同。应先定义采用哪一种，再让等级阈值、筛选条件、显示标签和测试使用同一口径。语言指南不替应用决定这些业务规则。

按周、月或其他时间范围统计时，还应定义输入是否已经限定在同一时间窗口，以及日期格式如何校验。把任意历史记录总和直接显示为“本周完成度”需要明确的前提。使用整数除法截断百分比时，各项目显示占比之和也可能小于 100%，应说明舍入规则或设计分配余数的算法；这属于应用策略，不是 Quantity 或 Int 自动补齐的语言行为。

---

## 27. 性能开发方法

阶段：P07 性能基线、P11 优化评估、P12 跨解释器对比；原生对应 N7。

性能比较必须使用功能完全相同的 ZZY 和 Python 程序，在同一台机器、同一输入、同一资源策略下测量。

至少区分：

- 进程启动和模块导入；
- 源码读取；
- 词法和解析准备；
- 初始化；
- 业务函数执行；
- 输出和清理；
- 完整 CLI 时间。

短程序容易被启动开销主导，长循环更适合观察执行路径。每个变体应先预热，再进行多次正式采样，保存原始样本、失败和超时。每次都检查答案完全一致，不能只比较时间。

不要把 cProfile 或其他分析器的时间放入正式性能表。分析器用于定位热点，正式测量使用没有分析器的进程。

性能优化不能改变：

- 求值顺序；
- Int、Float、Bool 类型区分；
- 大整数精度；
- 查询稳定排序；
- 资源检查；
- 取消安全点；
- 错误位置；
- Lazy 缓存；
- 别名和容器引用；
- 文件和数据库提交边界。

没有稳定实测收益的优化应撤回并记录“评估未保留”，不能把一次小样本变化写成普遍加速。

---

## 28. 与其他语言最容易混淆的地方

阶段：P06 防止 Agent 误用其他语言语法；对应 P13-02 的误用分类。

### 28.1 ZZY 不是 Python 缩进语法

ZZY 使用大括号，不使用缩进决定代码块。for 使用 (in)，但固定关键字必须带括号：

~~~zzy
(zno) values := [1, 2];
(for) item (in) values {
    io.print(item);
}
~~~

### 28.2 ZZY 没有普通 Python 字典字面量

不要写：

~~~text
{"name": "ZZY"}
~~~

使用：

~~~zzy
(zno) value := data.map();
data.set(value, "name", "ZZY");
~~~

### 28.3 ZZY 没有裸 print、int、str 之外的隐式函数

输出使用 io.print。字符串转整数使用 text.safe_int，结果是 Result。不要虚构 int()、float()、dict()、json.loads() 或异常捕获。

### 28.4 ZZY 的字符串转义不是反斜杠

换行写 [OoO]n，不写 \n。raw 字符串使用 (raw)。

### 28.5 zno 不是深冻结

(zno) 只禁止重新绑定名字。它不阻止通过别名修改数组、Map、结构或 Machine。

### 28.6 Result 不是异常

Result 失败必须显式匹配或使用合法的 ? 传播。类型错误、资源错误和下标错误仍是解释器诊断。

### 28.7 查询不是任意回调

查询条目必须是静态可确认的纯表达式。不能在查询里打印、写文件、调用用户函数、wake Lazy 或修改容器。

### 28.8 check 不运行程序

check 成功只说明前端准备和静态规则通过，不代表用户函数、文件、GUI 或 JSON 运行成功。

### 28.9 Quantity 不是 Float

Quantity 有精确量纲和有理数。不要把 2::s 当成普通 2.0，也不要用 Float 代替 Quantity。

### 28.10 运行错误不会自动恢复

一个 run 发生普通运行错误后会结束。需要可恢复业务失败时，提前把它表示为 Result。

---

## 29. Agent 编写 ZZY 时的工作顺序

阶段：P06 Agent 练习与交接；正式干净会话对照属于 P13-02。

1. **动手前确定验收结果。** 逐项写清输入、可达入口、期望输出和副作用。先为每条关键路径确定固定答案，再写实现与测试。对失败路径也要写出应当保持的状态。只使用本指南确认过的语法与接口，并核对目标运行环境支持的扩展。
2. **写文件后做静态核对。** 重新读实际写入的文件，逐个核对变量、参数、字段和别名是否属于第 5 章保留名称。检查函数参数数目、类型注解、声明可见性、括号与分号、模块顺序和导出、Result 解包及失败分支。交互入口与业务模块分开，导入和测试业务模块时不能启动交互或写用户存档。
3. **在同一轮执行可用的验证。** 对每个交付的 `.zzy` 文件执行 `check`。例如 `python -X utf8 -m zzy check app.zzy --diagnostic-format json`。再从真正的启动入口 `run`，用固定输入核对输出、退出码与副作用。对交付的 spec 文件执行 `test`，核对拟交付的用例都被收集和通过。若任务要求支持两个后端且环境具备两者，就分别实测。已处理的业务失败可能随 `run` 退出 0，需另查失败提示和保存前后的数据。
4. **用独立数据验证交付。** 应用有保存功能时，另外准备一份与演示数据不同的有效存档。验证普通启动保留已有数据、有未保存修改时拒绝多余的保存参数、拒绝后常规保存仍可成功，以及新进程能恢复修改。分别验证缺失文件、损坏数据和业务约束冲突。按照 README 从头走一遍正常流程，核对文件名、命令参数格式和 JSON 示例。测试写入放在授权目录内创建的独立测试位置。
5. **发现失败当轮修正，再验证最终文件。** 从第一条诊断、固定答案差异或文件变化定位原因，修正源头，复跑受影响的检查。保留断言和原始预期。未运行命令时，在同一轮对正常、边界、失败路径逐步推演，并将 README 的数据逐字段与解码器、业务规则对照。记录静态核对的内容、实际未运行的命令及原因。

只做静态核对时，从被导入的业务模块开始，在交付前逐文件完成以下步骤。

1. 重新读取已保存的文件。函数体与调用要查实际落盘内容，尤其是字符串拼接、Result 包装、嵌套调用和多次改写的区域。
2. 对每条 `(return) 表达式;`，从关键字后开始逐层匹配括号。忽略字符串和注释里的括号。遇到右括号时，指出左侧对应的调用或分组起点。一个完整语句读到分号时，表达式括号应全部闭合。关键字 `(return)` 的右括号已在关键字内，不能拿来解释表达式末尾的右括号。
3. 对以 `));` 或 `");` 结尾的语句，逐个核对末尾的右括号。嵌套调用 `(return) str(len(items));` 需要两个右括号。单一调用 `(return) str(count);` 需要一个。若语句较长，把嵌套调用和文本片段分别写成短绑定，将最后一行改成返回绑定名。每改一处，搜索并核对同一文件中相同形状的语句。
4. 固定数据按业务约束对账。任务要求全为虚构数据时，自拟书名和作者，并从随附样例逐项推导 README 的编号、库存和借阅条数。
5. 分别沿有效和无效输入推演 Result。追踪有效存档经过读取、解析、业务校验后，入口实际拆包拿到的值。若后续要访问 `entry.field`，上游成功分支必须包装对应结构。为一次有效解码验证至少一个确定字段值，单独验证非法输入得到预期失败。

首轮交付说明包含可用入口与运行方法、实际提交的文件、每条已运行命令的结果、测试实际收集与通过数，以及仍待验证的边界。任务限制为静态验收时，按实际完成的静态检查汇报。发现指南与运行结果有差异时，记录准确写法、最小复现和诊断，按已验证的语言行为完成应用。

---

## 30. 最终开发检查表

阶段：P06 交付前检查；应用交付复核延伸到 P13-01/P13-03。

首轮交付前对照最终文件逐项核验。与任务无关的功能项可以跳过。

- **源码。** UTF-8、固定关键字、分号和成对的括号正确。已复读所有最终源码，特别是被导入的模块及长 `(return)` 语句。所有自定义名称避开第 5.4 节的保留拼写，尤其是参数 `raw`、`return` 和 `_`。函数、导入和库接口均已核对。
- **类型和求值。** 自定义类型使用裸名称或限定名，内建类型按固定写法。Bool 与 Int、Int 与 Float 注解区分明确。结构字段完整，容器引用和浅层更新符合预期。分别核对 Result 失败处理与成功载荷的类型和字段，`?` 处于合法位置。按需唤醒 Lazy，查询保持纯性，Quantity 量纲兼容，状态机初始状态有效。
- **用户流程。** 真实入口可达，交互区分空行和 EOF，失败提示与实际原因和状态一致。README、帮助和错误提示给出的命令、参数与输出和实现一致，所有可复制的样例都符合输入规则。
- **文件和数据。** 外部 JSON 逐层检查，关联字段的业务约束有明确期望。核对所有可达的写入分支及附加参数。启动、读取失败和未保存退出遵守存档约定，坏档保留不受其他入口影响。验证适用的原子保存、读取已有存档以及新进程恢复。
- **验证。** 正常、边界和失败路径有固定答案。执行授权范围内可用的 `check`、`run`、`test`。核对 stdout、stderr、退出码、诊断及适用文件内容，按实际收集数和通过数报告。无法运行时，报告完成的静态审查和未运行项。
- **首次交付。** 本轮发现的问题已修正和复验。交付物与报告一致，证据可以对应到最终源码和使用说明。

---

## 31. 当前原生后端和扩展运行方式

阶段：N0—N7 原生路线；本章按当前已实现能力和未验证边界说明，不替代原生阶段勾选。

ZZY 程序可以由 Python 解释器运行，也可以由已经完成原生迁移的 C++ 运行时运行。两者都应遵守同一套 ZZY 语言语义、错误分类、标准输出和资源边界。

Python 入口：

~~~text
python -X utf8 -m zzy run file.zzy
python -X utf8 -m zzy check file.zzy
python -X utf8 -m zzy test file_or_directory
~~~

当前 Windows 原生 Release 入口通常位于：

~~~text
build/native-release/Release/zzy-native.exe
~~~

原生入口的命令：

~~~text
zzy-native info
zzy-native source-info FILE
zzy-native lex FILE
zzy-native program-info FILE
zzy-native check FILE
zzy-native run FILE
zzy-native test FILE_OR_DIRECTORY
~~~

原生 run 支持：

~~~text
zzy-native run FILE --engine auto
zzy-native run FILE --engine ast
~~~

auto 会对已经支持的纯整数循环选择原生整数循环执行路径，其他程序使用完整 AST 路径。ast 强制使用 AST，适合复现语义和进行性能对照。VM、AOT、JIT 和磁盘缓存不是 ZZY 源码层的语法，不能在程序中调用，也不能据此设计新的语言接口。

原生运行时不通过 Python 回退。某个宿主或能力没有在当前原生构建中启用时，程序会得到明确的 E402 或对应宿主错误。原生 check 仍只做静态准备，不会因为配置了 Web、SQLite 或 GUI 就自动初始化这些宿主。

zzy-native 的 test 会先收集完整源码和模块依赖快照，再为每个 spec 使用隔离 worker、独立临时目录和独立资源上下文。收集阶段发现错误、目录为空、用例失败、超时、输出超额或 worker 异常时，整体都不是成功。原生 test 不能将外部 Python 进程输出当作语言答案；Python 只能作为测试协调器。

---

## 32. SQLite 数据库扩展

阶段：P08-04/P08-05；原生对应 N4-03 和 N6。

SQLite 是宿主扩展，不增加裸 SQL 关键字，也不允许随意打开 Python 或 C++ 数据库对象。只有正式登记的两个函数可以使用：

~~~text
db.transaction(path, callback)
db.query(sql, params)
~~~

db.transaction 的规则：

- path 必须是 String；
- callback 必须是零参数 Function；
- callback 必须返回 Result；
- 每次 transaction 使用同线程独立连接；
- 开始时建立事务；
- callback 返回成功 Result 时提交，并把同一个成功 Result 返回；
- callback 返回失败 Result 时回滚并返回该失败 Result；
- SQL 或 I/O 错误是 E401，事务回滚；
- 取消或资源错误保留原错误类别，并回滚；
- 不允许嵌套事务；
- 事务不跨请求共享；
- 所有退出路径都必须关闭游标、回滚未提交事务并关闭连接。

db.query 只能在 transaction 的 callback 中调用。它的参数是 SQL String 和 Array 参数：

- 参数允许 Null、Int、有限 Float、String；
- Bool、Array、Map、Function、结构、句柄等不能直接绑定；
- Int 必须能表示为有符号 64 位；
- 参数必须使用绑定，不能通过字符串拼接 SQL；
- 一次只执行一条 SQL；
- 查询返回按列顺序排列的 Array<Array>；
- 非查询语句返回空 Array；
- Blob 不自动转换成 ZZY 值；
- SQL 结果只支持 Null、Int、Float、String；
- 每条 SQL 有执行时间和资源限制；
- 不允许手工 BEGIN、COMMIT、SAVEPOINT、ATTACH、DETACH、PRAGMA 或加载扩展。

数据库错误不能用 (T_T) 隐藏。业务条件失败使用 Result，数据库连接、锁、语法和 I/O 失败使用诊断。

~~~zzy
(shape) Response {
    status: (Int);
    body;
}

(addnew) list_tasks(request: (Map)) {
    (addnew) work() -> (Result) {
        (zno) rows := db.query(
            "SELECT id, title FROM tasks ORDER BY id",
            []
        );
        (return) (^_^)(rows);
    }

    (?_?) db.transaction("tasks.sqlite3", work) {
        (^_^)(rows) => {
            (return) Response::{status: 200, body: rows};
        }
        (T_T)(reason) => {
            (return) Response::{status: 409, body: reason};
        }
    }
}
~~~

下面的独立 sqlite-demo.zzy 在当前工作目录创建 sample.sqlite3，每次 run 插入一行。这是有明确磁盘副作用的完整示例，应在临时目录运行：

~~~zzy
(addnew) work() -> (Result) {
    db.query("CREATE TABLE IF NOT EXISTS notes (id INTEGER PRIMARY KEY, title TEXT NOT NULL)", []);
    db.query("INSERT INTO notes(title) VALUES (?)", ["ZZY"]);
    (return) (^_^)(db.query("SELECT id, title FROM notes ORDER BY id", []));
}
(?_?) db.transaction("sample.sqlite3", work) {
    (^_^)(rows) => { io.print(len(rows)); }
    (T_T)(reason) => { io.print(reason); }
}
~~~

新目录第一次 run 输出 1，重启后第二次输出 2，证明持久化。SQL 里使用 ? 参数位，而不是把用户输入插入引号。事务 callback 返回失败 Result 时，已经执行的 SQL 也不会提交。连接失败是诊断，不一定进入匹配的失败分支。嵌套事务是禁止的程序行为。

原生 MSVC 默认通过 Windows 系统 SQLite 组件工作，不依赖 Python sqlite3；构建关闭 SQLite 时执行 db 报 E402。Python 版使用其自带 sqlite3。每条 SQL 期限为 1 秒，锁等待最多 250ms，progress 检查每 1000 条 SQLite 指令，逐行转换结果也检查取消和配额。SQLite 内部页缓存不等于 ZZY 逻辑载荷，阻塞文件系统不能保证立即打断。

事务内应完成全部需要原子提交的业务校验。transaction 返回后发生的 JSON 编码、HTTP 输出或普通打印错误不能撤销已经提交的数据库事务。

---

## 33. HTTP Web 宿主

阶段：P08-01/P08-02/P08-05 与 P10-01/P10-06；原生对应 N4-04 和 N6。

Web 是固定路由宿主，不是 ZZY 内置的 web.get、web.post、web.serve 函数。ZZY 业务函数只接收普通 Request Map，并返回普通 Response Map 或结构。

原生 Windows Web 入口示例：

~~~text
zzy-native-web.exe MODULE.zzy --route GET /api/hello hello --page index.html --port 8000
zzy-native-web.exe MODULE.zzy --route POST /api/tasks submit --port 8000
zzy-native-web.exe MODULE.zzy --route POST /api/tasks submit --contracts routes.json
zzy-native-web.exe MODULE.zzy --route POST /api/tasks submit --shared --port 8000
~~~

Python Web 入口的概念相同，依赖可选的 Web 宿主和 ASGI 适配器。业务仍必须写成 ZZY 函数，不能在 ZZY 中访问 Python 对象或动态路由表。

### 33.1 路由和函数

路由由启动命令显式提供：

~~~text
METHOD PATH FUNCTION
~~~

例如：

~~~text
GET /api/hello hello
POST /api/greet greet
~~~

限制：

- 路径必须是固定路径；
- 只使用显式登记的路由；
- 不能让 ZZY 程序在启动时动态注册任意路由；
- 路由冲突、空函数名、缺少入口和参数数量错误在启动时拒绝；
- Web check 不执行模块初始化；
- 修改源码或路由配置后必须重启，没有热更新承诺。

路由只支持 GET/POST，路径以 /api/ 开头，不支持模板参数、查询串或片段写进路由定义，业务函数必须是导出的顶层单参数具名函数。可选的 page 是单个静态 HTML 文件，只服务根路径，不公开目录。API 的未知路径为 404，不支持的方法为 405，不自动增加 CORS 或重定向尾斜杠。本项目面向本机演示，默认监听 127.0.0.1，不提供认证、TLS 或公网部署保证。

Python 版启动：

~~~text
python -X utf8 -m zzy.web app.zzy --route GET /api/hello hello --route POST /api/greet greet --port 8000
~~~

需要 Python Web 可选依赖时，在已经准备好的项目环境安装本项目的 web extra：

~~~text
python -m pip install ".[web]"
~~~

原生版使用独立 zzy-native-web.exe，不加载 Starlette/Uvicorn 或 Python。执行文件可在 build/native-release/Release 中找到，安装包中一般位于 bin。原生固定监听 IPv4 回环 127.0.0.1，启动选项只有 MODULE、--route、--port、--workers、--timeout-ms、--page、--shared、--contracts、--openapi，不接受核心 CLI 的 --limits/--diagnostic-format 或 Python Web 的 --host。端口 0 由系统分配，启动行显示实际端口；workers 为 1—16（默认 4），timeout-ms 为 1—60000（默认 5000）。不要把 Web 的 --workers 当成同一个 ExecutionContext 可并行执行。

### 33.2 Request Map

业务函数接收一个 Map，固定包含五个键：

~~~text
method   String
path     String
query    Array
headers  Array
body     JSON值
~~~

query 和 headers 是按宿主顺序保存的键值对数组，可以保留重复项。header 名称按协议规则归一化。GET 的 body 是 Null。POST 需要严格 JSON 内容类型，不能自动解压非 identity 内容编码。

请求 JSON 只能转换成 Null、Bool、Int、Float、String、Array 和 Map。函数、结构、Result、Lazy、Machine、Quantity、Range、原生句柄和定义都不能从 HTTP JSON 直接构造。JSON 字符串不会执行 ZZY 的 [OoO] 转义。

HTTP Int 双向限制为安全整数范围。大整数接口必须显式使用十进制 String，不能按数值大小自动改变同一字段的类型。

### 33.3 Response

业务函数必须返回 Map 或普通结构，字段恰好是 status 和 body：

~~~zzy
(shape) Response {
    status: (Int);
    body;
}

(addnew) hello(request: (Map)) {
    (zno) body := data.map();
    data.set(body, "message", "你好，ZZY！");
    (return) Response::{status: 200, body: body};
}
~~~

status 必须是 Int，不能是 Bool，范围为 200 到 599，但无正文状态 204、205、304 不作为普通业务响应。body 必须是严格 JSON 支持的值。Content-Type 由适配器固定为 application/json，业务不能任意注入响应头。Result 不会自动转换成 HTTP 响应，业务必须显式匹配 Result。

常见 HTTP 错误：

~~~text
400  非法 JSON 或 GET 带 body
404  路径不存在
405  方法不允许
408  请求读取超时
413  请求体或资源超限
415  媒体类型不支持
422  业务输入不满足 shape 或应用规则
431  请求元数据过大
500  无效 Response、ZZY 错误或内部错误
503  资源限制
504  执行超时
~~~

错误响应不会泄漏 Python traceback、源码路径、SQL 内容或堆栈对象地址。

以下完整 app.zzy 可直接用于上面的 GET/POST 路由命令。把源码保存成 app.zzy 后启动宿主；普通 run 只定义函数，不会启动服务。

~~~zzy
(shape) Response { status: (Int); body; }

(addnew) hello(request: (Map)) {
    (zno) body := data.map();
    data.set(body, "message", "你好，ZZY！");
    (return) Response::{status: 200, body: body};
}

(addnew) greet(request: (Map)) {
    (zno) body := data.get(request, "body");
    (zif?:) data.kind(body) != "map" {
        (return) Response::{status: 422, body: "需要JSON对象"};
    }
    (zif?:) (not) data.has(body, "name") {
        (return) Response::{status: 422, body: "缺少name"};
    }
    (zno) name := data.get(body, "name");
    (zif?:) data.kind(name) != "string" {
        (return) Response::{status: 422, body: "name必须是字符串"};
    }
    (zif?:) len(text.trim(name)) == 0 (or) len(name) > 80 {
        (return) Response::{status: 422, body: "name长度应为1至80"};
    }
    (zno) result := data.map();
    data.set(result, "message", "你好，" + text.trim(name));
    (return) Response::{status: 200, body: result};
}

(spec) "业务函数单独测试" {
    (zno) body := data.map();
    data.set(body, "name", "Agent");
    (zno) request := data.map();
    data.set(request, "body", body);
    (zno) response := greet(request);
    (o_o) response.status == 200;
    (o_o) data.get(response.body, "message") == "你好，Agent";
}
~~~

服务启动后，可用 Python 标准库的独立客户端验证协议。这里明确是宿主测试代码，不是 ZZY：

~~~python
import http.client
import json

connection = http.client.HTTPConnection("127.0.0.1", 8000, timeout=10)
try:
    payload = json.dumps({"name": "Agent"}, ensure_ascii=False).encode("utf-8")
    connection.request("POST", "/api/greet", body=payload,
                       headers={"Content-Type": "application/json"})
    response = connection.getresponse()
    result = json.loads(response.read().decode("utf-8"))
    assert response.status == 200
    assert result == {"message": "你好，Agent"}
finally:
    connection.close()
~~~

默认 body/响应/静态页各最多 65536 字节，headers 原始键值与 query_string 合计 16384 字节；HTTP 整数范围是 -9007199254740991 到 9007199254740991。默认执行超时 5 秒、工作槽 4；超时协作取消，不保证任意阻塞宿主能被硬抢占。每请求 io_payload_bytes 收紧到 65536，执行 stdout/stderr 各 1MiB 私有缓冲，不混入 HTTP body。槽未释放前不能假装已经结束请求，客户端断开和服务关闭都须清理。

### 33.4 请求隔离和 shared

默认模式是逐请求模式：

- 每个请求重新建立模块实例和捕获环境；
- 每个请求拥有独立 Frame、Cell、Lazy、容器、资源计数和标准流；
- 请求结束后关闭所有宿主句柄和事务；
- 一个请求不能污染另一个请求。

shared 是显式共享模式：

- 模块初始化只执行一次；
- 可共享的只能是冻结的只读图和 Program 描述；
- 可达的可变模块绑定、Lazy、Cell 捕获、宿主句柄和命名空间别名会被拒绝；
- 请求仍使用独立的临时值和资源上下文；
- 共享对象的写入报 E203；
- shared 不是默认行为，不能自动切换。

### 33.5 shape 合约

shape 合约配置是独立 JSON 文件，不是 ZZY 新语法。它可以为路由声明 request shape 和按状态码声明 response shape：

~~~json
{
  "POST /api/tasks": {
    "request": "Input",
    "responses": {
      "200": "Accepted",
      "409": "Rejected"
    }
  }
}
~~~

合约规则：

- 路由必须已经在启动命令中登记；
- shape 必须是可静态确认的顶层结构或静态导入别名；
- 支持 Int、Float、String、Bool、Null、Array、Map 和嵌套 shape；
- 拒绝 Function、Result、Lazy、Range、Machine、Quantity 和原生句柄；
- 递归 shape、动态默认表达式和动态工厂拒绝；
- 未知字段、缺少必填字段和字段类型错误在业务调用前拒绝；
- 请求错误一般返回 HTTP 422；
- 响应错误一般返回 HTTP 500；
- shape 合约不替代应用自己的非空、长度和业务范围检查；
- Int 和 Float 的严格标签不能只靠通用 JSON Schema 工具完成；
- 业务内部仍可使用 Map 和 data.get；
- check 生成合约描述时不执行用户初始化。

合约的完整教学源码如下，保存为 contracts-app.zzy；与上文 routes.json 配对。普通 App 的 Response 不自动具有特殊地位，是一个正常 shape。

~~~zzy
(shape) Task { title: (String); priority: (Int) := 1; }
(shape) Input { task: Task; }
(shape) Accepted { title: (String); priority: (Int); accepted: (Bool); }
(shape) Rejected { message: (String); }
(shape) Response { status: (Int); body; }

(addnew) submit(request: (Map)) {
    (zno) task := data.get(data.get(request, "body"), "task");
    (zno) title := text.trim(data.get(task, "title"));
    (zif?:) len(title) == 0 (or) len(title) > 80 {
        (return) Response::{status: 409, body: Rejected::{message: "标题长度必须为1至80"}};
    }
    (zno) priority := data.get(task, "priority");
    (zif?:) priority < 1 (or) priority > 5 {
        (return) Response::{status: 409, body: Rejected::{message: "优先级必须为1至5"}};
    }
    (return) Response::{status: 200, body: Accepted::{title: title, priority: priority, accepted: (true)}};
}
~~~

启用合约时，缺失 priority 会按默认值填 1；显式 Null 只满足 Null 注解，不能替代缺省值。请求转换得到 Map，不调用 Task 构造器，也不执行 shape 的默认表达式。未启用合约时，本函数没有完整手动校验，因此应始终配套 --contracts，不能拿静态 shape 定义当成自动输入检查。

合约字段默认值仅允许标量字面、括号分组和单个数值正负号；未注解字段、动态默认值、递归 shape 都拒绝。Array/Map 只保证外层类别，不检查元素业务类型。request 只支持 POST body；responses 按配置的精确状态码检查，未绑定的状态不会自动套用其他响应 shape。响应验证在业务执行后发生，不能撤销已提交的数据库操作。

配置至少包含 request 或非空 responses，拒绝重复 JSON 键和未知配置字段，最大 64KiB。shape 描述最多 64 层、4096 字段、256 路由，OpenAPI JSON 最多 1MiB。请求字段错误响应包含 code=contract_input、path、reason（type/missing/unknown）；响应不符合声明为 contract_response/500。外层 HTTP JSON 无效仍按协议错误处理，不伪装成字段错误。

Python 静态生成命令：

~~~text
python -X utf8 -m zzy.contracts contracts-app.zzy --route POST /api/tasks submit --contracts routes.json --output openapi.json
~~~

原生静态生成命令：

~~~text
zzy-native-web.exe contracts-app.zzy --route POST /api/tasks submit --contracts routes.json --openapi
~~~

原生 --openapi 只准备描述并将完整 JSON 输出 stdout 后退出，不启动监听器。服务启用 --contracts 后提供 GET /openapi.json。OpenAPI 描述使用 3.1.1，并用 x-zzy-type/x-zzy-rules 说明严格 Int/Float 和资源规则；通用 JSON Schema 把 1.0 当整数之类的判断不能取代 ZZY 的真实标签检查。没有 Swagger UI、热更新或自动依赖刷新。

---

## 34. Sketch 接口的精确签名

阶段：E1—E4 ABI 冻结与专项验收；原生对应 N4-05/N4-06。

以下函数是 Sketch 1.0 的主要固定接口。所有参数先按普通 ZZY 从左到右求值，再检查数量、类型、归属、冻结状态和操作状态。

### 34.1 创建、颜色和画笔

~~~text
sketch.canvas(width, height, title) -> Canvas
sketch.pen(canvas, name) -> Pen
sketch.rgb(r, g, b) -> Color
sketch.background(canvas, color) -> Null
sketch.color(pen, color) -> Null
sketch.fill_color(pen, color) -> Null
sketch.width(pen, width) -> Null
sketch.pen_up(pen) -> Null
sketch.pen_down(pen) -> Null
sketch.show_cursor(pen) -> Null
sketch.hide_cursor(pen) -> Null
sketch.position(pen) -> sketch.Position
sketch.heading(pen) -> Float
sketch.clear(canvas) -> Null
~~~

width 和 height 必须是正 Int。rgb 的三个分量必须是 0 到 255 的 Int。画布默认中心为原点，向右为 X 正方向，向上为 Y 正方向，朝向 0 度，逆时针为正。

### 34.2 几何

~~~text
sketch.forward(pen, distance) -> Null
sketch.backward(pen, distance) -> Null
sketch.left(pen, angle) -> Null
sketch.right(pen, angle) -> Null
sketch.set_heading(pen, angle) -> Null
sketch.move_to(pen, x, y) -> Null
sketch.jump_to(pen, x, y) -> Null
sketch.home(pen) -> Null
sketch.circle(pen, radius, extent) -> Null
sketch.polyline(pen, points) -> Null
sketch.bezier_to(pen, c1x, c1y, c2x, c2y, x, y) -> Null
sketch.dot(pen, diameter) -> Null
~~~

落笔移动会绘制，抬笔移动不会绘制。jump_to 保持原抬落笔状态和朝向。polyline 的 points 是形如 [[x, y], [x, y]] 的 Array，调用时会复制和检查，之后修改原数组不会改变已提交路径。半径为零非法；extent 为零不产生几何。

### 34.3 填充、文字和图层

~~~text
sketch.begin_fill(pen) -> Null
sketch.end_fill(pen) -> Null
sketch.cancel_fill(pen) -> Null
sketch.font(pen, family) -> Null
sketch.text_align(pen, alignment) -> Null
sketch.text(pen, content, size) -> Null

sketch.add_layer(canvas, name) -> Layer
sketch.set_layer(pen, layer) -> Null
sketch.layer_visible(layer, visible) -> Null
sketch.lock_layer(layer, locked) -> Null
sketch.rename_layer(layer, name) -> Null
sketch.move_layer(layer, index) -> Null
sketch.layer_info(canvas) -> Array
~~~

alignment 只能是 left、center 或 right。填充必须由同一画笔连续完成，必须 end_fill 或 cancel_fill，不能在草稿中切换图层、文字、点、其他文档或嵌套填充。layer_info 返回冻结普通结构数组，不返回可写的原生图层视图。

### 34.4 对象、历史和回放

~~~text
sketch.pick(canvas, x, y) -> Int 或 Null
sketch.translate_object(canvas, id, dx, dy) -> Null
sketch.copy_object(canvas, id) -> Int
sketch.delete_object(canvas, id) -> Null

sketch.begin_group(canvas, label) -> Null
sketch.end_group(canvas) -> Null
sketch.undo(canvas) -> Bool
sketch.redo(canvas) -> Bool
sketch.clear_history(canvas) -> Null
sketch.frame_interval(canvas, duration) -> Null
~~~

对象 ID 在 Canvas 内单调递增。undo 和 redo 恢复原 ID，不复用已经分配过的 ID。活动分组或活动填充期间不能 undo、redo、保存、捕获或回放。

Position 是每次新建的冻结普通结构，x/y 均为 Float；LayerInfo 是包含 name:String、visible:Bool、locked:Bool、count:Int、z:Int 的冻结普通结构。它们适合在查询外生成后，再用普通字段做纯查询。Canvas/Pen/Layer/Color/Drawing 不能通过 ::{...} 构造；使用工厂函数，注解写 sketch.Canvas 等限定名。

Canvas/Pen/Layer 归当前请求及执行线程，传错 Canvas、跨请求使用或通过别名写冻结对象均拒绝。冻结 Canvas 还会禁止其所有 Pen/Layer 写入；锁定层可以被选中但不能编辑。画笔、图层名为非空 String，在同一画布的各自类别内必须唯一。普通样式和几何写入返回 Null，没有自动生成链式方法。

### 34.4.1 曲线、填充与历史的细节

圆心位于当前位置的当前方向左侧 radius，负 radius 在右侧；实际转角为 sign(radius)×extent，结束朝向加上该转角。完整圈恢复规范起点和方向，部分弧是有限近似。圆弧展开弓高误差不超过 0.25 逻辑单位、单段转角不超过 90 度；贝塞尔二分到控制点距端线不超过 0.25，最大深度 24。几何超出画布仍保留，只在显示和 SVG 时裁剪，缩放/平移不改变文档坐标。

填充为草稿，同一 Canvas 最多一个；begin_fill 要求落笔，记录开始状态和填充色，end_fill 至少三个不同顶点，按 evenodd 闭合填充，不补描边、不移动结束位置。cancel_fill 恢复开始状态且不记历史。草稿中可以连续画路径、转向、改描边样式或读取；不能抬笔、jump、换图层、画点/文字或操作其他文档。执行中止会释放草稿锁，不会替用户保存。

clear 清除几何但保留画笔状态和图层，可撤销；clear_history 只清撤销/重做，几何不变。由于旧历史可能引用旧路径，clear 不保证立即释放所有几何存储。创建 Canvas/Pen 和光标显示不记绘图历史；普通位置、方向、样式、图层/对象修改记入历史。分组不嵌套，空组忽略，end_group 只是组织历史，不保证回滚组内已经完成的 I/O。

pick 命中最上可见对象，容差 4 逻辑单位，没命中返回 Null；文字命中框采用宽 0.6×字号×码点数、高为字号的逻辑近似，不依赖实际字体测量。新编辑会清空 redo；缺对象 ID 为 E204。回放使用历史副本，不重跑源码、回调、随机数或文件操作，不覆盖实际画笔状态；编辑退出回放，保存默认针对完整文档。

### 34.5 图案、文件和事件

~~~text
sketch.capture(canvas) -> Drawing
sketch.stamp(canvas, drawing, x, y, scale, angle) -> Int
sketch.drawing_text(drawing) -> Result
sketch.drawing_from_json(content) -> Result
sketch.save_function(drawing, path, name) -> Result

sketch.svg_text(canvas) -> Result
sketch.save_svg(canvas, path) -> Result
sketch.save_project(canvas, path) -> Result
sketch.load_project(path) -> Result
sketch.save_png(canvas, path) -> Result

sketch.show(canvas) -> Result
sketch.on_click(canvas, handler) -> Null
sketch.on_drag(canvas, handler) -> Null
sketch.on_release(canvas, handler) -> Null
sketch.on_key(canvas, handler) -> Null
sketch.every(canvas, duration, handler) -> Int
sketch.cancel_timer(canvas, id) -> Bool
~~~

事件函数的固定回调参数（x/y 为 Float、button 为 Int 1/2/3、key 为 String）：

- on_click：handler(x, y, button)；
- on_drag：handler(x, y, button)；
- on_release：handler(x, y, button)；
- on_key：handler(key)；
- every：handler()。

GUI 只在显式 show 或 GUI 入口中初始化。headless 可以生成 SVG、保存项目、加载项目和执行几何。save_png 如果没有可用后端，必须返回失败 Result，不得生成伪文件。

所有文件路径和序列化字符串参数必须 String。drawing_text 返回 Result<String>，drawing_from_json 返回 Result<Drawing>，svg_text 返回 Result<String>，load_project 返回 Result<Canvas>，save_* 返回 Result<Null>。与之不同，capture 直接返回 Drawing，stamp/copy_object 直接返回 Int。这些返回值不能混用 ?：只有实际 Result 才能使用 ?，且仍受 Result 函数上下文限制。

capture 仅包含可见已完成几何/样式/合成顺序，不含背景、历史、回调或画笔；Drawing 不随源文档变化。stamp 必须 scale>0，按缩放→逆时针旋转→平移的顺序，把整组放到目标 default 层，保持目标所有 Pen 状态。锁定 default 层会拒绝盖章。save_function 导出 name(canvas,x,y,scale,angle) -> Result 的普通 ZZY 函数，文件自包含，内部 Lazy 首次解码不可变 Drawing；空图案或非法函数名返回失败 Result，导入和 check 不触发绘图。导出后仍按普通 use 导入，不能当字符串 eval。

### 34.6 完整的无窗口与窗口示例

把下面程序保存为 draw.zzy，在单独工作目录执行。headless 运行会生成 square.svg 和 square.zzysketch；没有自动创建父目录。每个文件保存结果都由 Result 处理：

~~~zzy
(addnew) draw() -> (Result) {
    (zno) canvas: sketch.Canvas := sketch.canvas(400, 300, "ZZY方形");
    (zno) pen: sketch.Pen := sketch.pen(canvas, "p");
    sketch.color(pen, sketch.rgb(30, 100, 200));
    sketch.width(pen, 2);
    sketch.begin_group(canvas, "square");
    (for) side (in) 0..<4 {
        sketch.forward(pen, 50);
        sketch.left(pen, 90);
    }
    sketch.end_group(canvas);
    (zno) position := sketch.position(pen);
    (o_o) math.abs(position.x) < 0.000001;
    (o_o) math.abs(position.y) < 0.000001;
    sketch.save_svg(canvas, "square.svg")?;
    sketch.save_project(canvas, "square.zzysketch")?;
    (return) (^_^)((null));
}
(?_?) draw() {
    (^_^)(ignored) => { io.print("绘图已保存"); }
    (T_T)(reason) => { io.print(reason); }
}
~~~

Python 无窗口运行为 python -X utf8 -m zzy run draw.zzy；原生无窗口运行为 zzy-native.exe run draw.zzy。两者都不要求 Tk 或打开窗口。

交互窗口程序保存为 interactive.zzy。鼠标单击派发 Float 坐标和按钮号，绘制颜色点；关窗后保存 SVG：

~~~zzy
(addnew) interactive() -> (Result) {
    (zno) canvas := sketch.canvas(500, 400, "点击画点");
    (zno) pen := sketch.pen(canvas, "p");
    sketch.color(pen, sketch.rgb(120, 50, 180));
    (addnew) click(x: (Float), y: (Float), button: (Int)) {
        sketch.jump_to(pen, x, y);
        sketch.dot(pen, 8);
    }
    sketch.on_click(canvas, click);
    sketch.show(canvas)?;
    sketch.save_svg(canvas, "clicked.svg")?;
    (return) (^_^)((null));
}
(?_?) interactive() {
    (^_^)(ignored) => { io.print("窗口已关闭"); }
    (T_T)(reason) => { io.print(reason); }
}
~~~

Python 启动为 python -X utf8 -m zzy run interactive.zzy --gui；原生必须用独立 zzy-native-gui.exe run interactive.zzy --gui。核心 zzy-native.exe 不接受 --gui。不带 GUI 参数的运行会得到 show 的失败 Result，而不是测试窗口成功。没有真实桌面时可以 check 本程序，但不能声称已验证鼠标、字体或窗口。

### 34.7 事件、关闭、项目与扩展配额

注册同类鼠标/键回调会覆盖旧回调，handler 数量和参数数量在注册时检查；回调结果被忽略，但其返回注解仍生效。key 常用 Enter、Escape、Backspace、Space、PageUp、PageDown，其余为可打印字符或宿主规范键名。timer 在 show 会话开始后按单调时钟计时，迟到触发合并，不追补积压。duration 必须是正时间 Quantity，向上取整为毫秒，范围为 (0,24h]，frame_interval 默认 40::ms。

show 正常关闭返回成功 Result，文档仍存在，可以保存、修改和再次 show；关闭清除本会话回调/定时器，再显示前重新注册。只允许一个 show，会话内回调再次 show 为 E214。回调按执行线程串行派发，不在任意表达式中途重入；普通错误终止执行，不被 show 吞成成功。关闭和取消走独立控制信号，输入队列溢出为 E211，不能默默丢采样点。

项目文件 schema_version=1、kind 为 zzy-project；图案 kind 为 zzy-drawing。项目包含画笔/层/几何、历史与 redo、ID 高水位和回放间隔，不含窗口、回调、timer 或 Lazy。全部校验后才返回新 Canvas，损坏数据不导入半份。不要手改复杂历史 JSON，也不要使用 data.parse 的成功代替 sketch.load_project 的格式验证。SVG 含背景、可见层、裁剪和文字，不含光标；内容由 XML 转义，不能把用户文本当标签执行。字体默认 sans-serif，系统可能替代，不保证跨设备像素一致。

扩展配额同时受核心总预算约束；--limits 只覆盖核心键，不调高以下固定阈值：

| 项目 | 上限 |
|---|---|
| 画布宽/高 | 正 Int，各 32768 |
| 坐标、距离、半径、角度绝对值 | 1000000，派生坐标也检查 |
| 线宽、直径、字号 | 大于 0 且不超过 10000 |
| 单批点/单曲线段/贝塞尔深度 | 10000 / 65536 / 24 |
| 每画布路径段/对象 | 1000000 / 100000 |
| 每画布画笔/活动图层/timer | 各 256 |
| 历史命令/有效载荷 | 100000 / 64MiB，组内命令同样计数 |
| 输入队列/消息有效载荷 | 4096 条 / 合计 16MiB |
| Python Tk 渲染 item | 200000，拖曳预览额外最多 1 |
| 回放检查点 | 最多 8 个 / 16MiB，可选缓存 |

出现容量不足应在提交前 E211，不自动改精度、删除历史或悄悄丢输入。正常文件/格式/缺依赖返回失败 Result，类型、状态、资源和取消保持诊断类别。

---

## 35. 原生语言和宿主的选择原则

阶段：P08/P10 宿主边界与 P06 可移植性；原生对应 N4—N6 的能力清单。

Agent 编写 ZZY 业务时，应优先使用核心语言和已验证标准库。需要 Web、SQLite 或 Sketch 时，先确认当前构建是否包含对应宿主：

- 不要在普通核心程序中调用 db、sketch 或 Web 入口并假设它们一定存在；
- 不要在 check 阶段要求数据库、窗口或网络服务启动；
- 不要把 Python 对象直接交给 ZZY；
- 不要把 C++ 或 Python 的属性访问当成 ZZY 语言能力；
- 不要因为某个后端已经实现，就新增未经契约登记的函数名；
- 不支持的能力应显式返回 E402 或对应 Result，不能静默回退；
- 宿主执行仍遵守 ZZY 的参数求值顺序、资源预算、取消和上下文隔离。

一份可移植的 ZZY 应用应尽量使用：

~~~text
核心值
数组、结构和 Map
io、array、text、math、data、unit
Result 和模块
普通文件与严格 JSON
spec 测试
~~~

Web、SQLite、Sketch 和 GUI 应在应用文档中单独写明启动方式、输入文件、依赖、输出文件、失败边界和测试命令。


---

## 36. Python 嵌入调用与运行时边界

阶段：P08-03 Python 嵌入；原生版明确为未提供完全等价 API 的边界。

本章只说明从 Python 宿主调用 ZZY 的公开 API，不是允许在 ZZY 中直接写 Python。原生运行时尚不提供与此完全等价的 Python 嵌入 API，不能把原生进程内的 Value 指针或句柄传给 Python。

完整 ZZY 库文件 mathlib.zzy：

~~~zzy
(addnew) add(left: (Int), right: (Int)) -> (Int) {
    (return) left + right;
}
~~~

完整宿主调用代码 caller.py，与 mathlib.zzy 放在同一目录并从该目录启动：

~~~python
from zzy.embedding import load_module

with load_module("mathlib.zzy") as module:
    result = module.call("add", 2, 3)
    assert result.value == 5
    assert result.stdout == ""
    assert result.stderr == ""
    print(result.value)
~~~

load_module(path, policy=None) 的 policy 是仅限关键字的资源策略参数。它只读取/准备快照，不执行模块业务初始化。module.exports 是按源码顺序排列的顶层具名函数名元组；它不公开全局变量、模块别名或结构构造器。module.call(name, *arguments, stdin="", cancellation=None) 每次创建独立上下文，依次转换参数、运行初始化、调用导出函数、转换结果并清理，返回 CallResult(value, stdout, stderr)。使用 with 离开时自动 close，close 可重复调用；关闭后再次调用为 RuntimeError。在途调用尚未结束时 close 会明确失败，调用者应先取消并等待调用结束。

参数只接受精确的 Python 内置 None、bool、int、float、str、list、dict，dict 键必须是精确 str；子类、自定义对象、tuple 不接受。Float 必须有限，String 不能含孤立代理字符，参数树不能有环。内嵌共享但无环的容器按树转换，不承诺维持跨边界对象身份或别名。输出反向转换，普通 shape 转字段 dict，名义结构类型不保留。

Result、Lazy、Function、Machine、Quantity、Range、定义、模块和原生句柄不能自动跨边界。需要它们时在 ZZY 导出函数内显式转换成允许的数据，例如匹配 Result 后返回 Map，而不是让宿主自动解包。Python int 不受 HTTP 的安全整数范围限制，但仍受 ZZY integer_bits、深度、载荷等资源限制；不能因为是宿主调用就绕过配额。

非法宿主类型或返回类别转换失败会得到 ConversionError 或相应的 Python 参数异常；ZZY DiagnosticError、ResourceExceeded、Cancelled 保持各自类别和源码定位，不统一吞成普通 Result。默认 stdin 为空即 EOF。同步嵌入 API 不隐式创建线程或设置硬超时；取消沿用协作检查点，不保证强行打断阻塞 I/O。此 API 不提供文件系统沙箱。

---

## 37. 一份可独立运行的核心语言自测程序

阶段：P06 指南示例自测；也可作为 P13-02 Agent 首轮语言能力烟雾测试。

把下面整个代码块保存为 language-selftest.zzy，然后执行：

~~~text
python -X utf8 -m zzy check language-selftest.zzy
python -X utf8 -m zzy test language-selftest.zzy
~~~

使用原生版时，将上述命令的 python -X utf8 -m zzy 换成原生可执行文件路径即可。该程序使用本指南已解释的核心特性，包含 13 个 spec；不读用户文件、不启动网络或窗口。test 应收集并通过全部 13 例。它用于帮助 Agent 验证自己是否正确理解写法，不代替解释器项目的完整黑盒测试集。

~~~zzy
(shape) Task {
    title: (String);
    priority: (Int) := 1;
    done: (Bool) := (false);
}

(machine) Progress {
    todo -- "start" --> doing;
    doing -- "finish" --> done;
}

(addnew) factorial(n: (Int)) -> (Int) {
    (zif?:) n <= 1 {
        (return) 1;
    }
    (return) n * factorial(n - 1);
}

(addnew) make_counter() -> (Function) {
    (zyes) count := 0;
    (addnew) next() -> (Int) {
        count <- count + 1;
        (return) count;
    }
    (return) next;
}

(addnew) parse_nonnegative(input: (String)) -> (Result) {
    (zno) value := text.safe_int(input)?;
    (zif?:) value < 0 {
        (return) (T_T)("negative");
    }
    (return) (^_^)(value);
}

(spec) "01 类型、算术与大整数" {
    (o_o) 1 + 2 * 3 == 7;
    (o_o) (1 / 2) == 0.5;
    (o_o) (-7 // 3) == -3;
    (o_o) (-7 % 3) == 2;
    (o_o) 9007199254740993 > 9007199254740992.0;
    (o_o) (true) != 1;
    (o_o) 1 == 1.0;
}

(spec) "02 字符串与数据转义" {
    (o_o) len("A😀") == 2;
    (o_o) "A😀"[1] == "😀";
    (o_o) len("[OoO]n") == 1;
    (o_o) "[OoO][OoO]n" == (raw)"[OoO]n";
    (o_o) text.replace("a", "x", "banana") == "bxnxnx";
    (o_o) text.join(["a", "b"], "-") == "a-b";
    (o_o) len(text.split("a,,b", ",")) == 3;
}

(spec) "03 分支与循环" {
    (zyes) total := 0;
    (for) number (in) 0..<5 {
        total <- total + number;
    }
    (while) total < 12 {
        total <- total + 1;
    }
    (zif?:) total == 12 {
        (o_o) (true);
    }
    (zzyf:) {
        (o_o) (false);
    }
}

(spec) "04 Array别名与浅复制" {
    (zno) nested := [1];
    (zno) original := [nested];
    (zno) copied := array.copy(original);
    (o_o) original != copied;
    copied[0][0] <- 9;
    (o_o) original[0][0] == 9;
    array.push(copied, 3);
    (o_o) len(original) == 1;
    (o_o) array.pop(copied) == 3;
}

(spec) "05 结构缺省值与with" {
    (zno) task := Task::{title: "学习"};
    (zno) finished := task (with) {done: (true)};
    (o_o) task != finished;
    (o_o) task.done == (false);
    (o_o) finished.done == (true);
    (o_o) finished.priority == 1;
}

(spec) "06 函数、匿名函数与闭包" {
    (o_o) factorial(5) == 120;
    (zno) double := (addnew)(n: (Int)) => n * 2;
    (o_o) double(4) == 8;
    (zno) counter := make_counter();
    (o_o) counter() == 1;
    (o_o) counter() == 2;
}

(spec) "07 Result与问号" {
    (o_o) parse_nonnegative("-1") == (T_T)("negative");
    (?_?) parse_nonnegative(" 12 ") {
        (^_^)(value) => { (o_o) value == 12; }
        (T_T)(reason) => { (o_o) (false); }
    }
}

(spec) "08 Lazy首次读取与缓存" {
    (zyes) value := 1;
    (zno) pending := (zzz)(value + 1);
    value <- 4;
    (o_o) wake(pending) == 5;
    value <- 9;
    (o_o) wake(pending) == 5;
}

(spec) "09 管道与数组库" {
    (zno) total := [1, 2, 3] ~> array.sum(@);
    (o_o) total == 6;
    (zno) stats := array.stats([3, 1, 2]);
    (o_o) stats.count == 3;
    (o_o) stats.min == 1;
    (zno) doubled := array.map([1, 2], (addnew)(x) => x * 2);
    (o_o) doubled[1] == 4;
    (zno) selected := array.filter(doubled, (addnew)(x) => x > 2);
    (o_o) len(selected) == 1;
}

(spec) "10 查询稳定降序" {
    (zno) tasks := [
        Task::{title: "A", priority: 2},
        Task::{title: "B", priority: 2},
        Task::{title: "C", priority: 1},
    ];
    (zno) titles := tasks ?> {
        (keep): (not) @.done;
        (order): @.priority (desc);
        (take): 2;
        (yield): @.title;
    };
    (o_o) len(titles) == 2;
    (o_o) titles[0] == "A";
    (o_o) titles[1] == "B";
}

(spec) "11 状态机成功与失败" {
    (zno) progress := Progress("todo");
    (o_o) (progress << "start") == (^_^)("doing");
    (o_o) progress.state == "doing";
    (o_o) (progress << "start") == (T_T)("invalid transition: doing -- start");
    (o_o) progress.state == "doing";
}

(spec) "12 精确数量" {
    (o_o) 2::s + 500::ms == 2500::ms;
    (o_o) 1::m / 50::cm == 2::one;
    (o_o) unit.format(1::s / 3, "ms") == "1000/3::ms";
    (o_o) 1::m != 1::s;
}

(spec) "13 Map与严格JSON" {
    (zno) record := data.map();
    data.set(record, "name", "ZZY");
    data.set(record, "count", 3);
    (o_o) data.keys(record)[0] == "name";
    (o_o) data.get(record, "count") == 3;
    (o_o) data.kind((true)) == "bool";
    (o_o) data.kind((^_^)(1)) == "other";
    (?_?) data.stringify(record) {
        (^_^)(content) => {
            (?_?) data.parse(content) {
                (^_^)(restored) => {
                    (o_o) data.get(restored, "name") == "ZZY";
                    (o_o) data.get(restored, "count") == 3;
                }
                (T_T)(reason) => { (o_o) (false); }
            }
        }
        (T_T)(reason) => { (o_o) (false); }
    }
}
~~~
