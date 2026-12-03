# 校园任务管家 Agent 开发记录

## 2026-10-15：P09-01

- 用户任务：开始默认校园任务管家，本轮只做最早未完成任务；保留后续纯ZZY业务、分层校验/失败恢复、200行、真实测试及本地历史要求。
- 当前Agent实际读取项目SKILL、todo/最新日志、campus-app、stdlib、syntax、resources及roadmap；核对原生注册表、CLI和既有P05实现/测试。起点main/fa6e374已含P07，用户docs/manual-tests未跟踪文件保留。创建本地codex/p09-01-campus-design分支。
- 交付：README明确菜单/视图/模块依赖/Task和Session/加载提交/ID高水位/dirty/历史/导出/EOF恢复；采用原v1契约。提供limits.json，io_payload_bytes=4194304，保留其他默认预算。列出APP-01—03计划和启动命令状态，没有建立假main或业务函数。
- 验证：CPython3.12.14/Windows11 26200/Unicode15，真实CLI info的配置指纹fd1aaefacc02ee4b7d585ad733a9fed92a01d948bcdf020b38ecea64eaa80fe5。23项独立CLI期望在应用配置下重跑，2项配置/4MiB相邻边界检查和18项P05集成回归，共43/43、16.244秒，无跳过。命令见README/tests说明。
- 过程失败：首次直接导入BlackboxCase使unittest把帮助类误收集，报告遇到字符串case出错；改为引用blackbox模块类，完整重跑成功。未删除失败用例、修改旧期望或放宽资源。
- 阶段结果：仅P09-01完成；应用源码0总行/0有效行，尚无可运行应用、业务验收及200行证据。准备/契约已核对，不用已有语言测试冒充应用测试。下一项P09-02，随后依次P09-03—06；本轮不越过任务边界。
- 本地提交主题：docs: define P09 campus application and verify prerequisites。实际提交标识由Git记录及本轮交付报告给出；不推送、不改写历史、不纳入用户手工测试目录。此记录描述本次真实Agent工作，不是第三方盲测或预写未来开发历史。


## 2026-10-15：P09-02—04 全部应用业务及专项验证

- 用户将本轮范围扩展为完成P09全部。接手codex/p09-01-campus-design/311d4e4，保留docs/manual-tests/；重读SKILL、交接、campus-app、stdlib、syntax和roadmap，采用原v1规则，继续使用Python AST解释器，不新增语言或任务管家宿主接口。
- 完成model/validation/tasks/views/storage/session/main七个ZZY模块：真实逐行菜单、增删改/完成、组合筛选搜索/稳定排序、统计/TSV、受限文件读写、全量校验后替换、值内容dirty、撤销/重做与ID高水位。历史数组与Task只发布后替换，不原地改旧任务；Map去重避免两两扫描；每个外部容器先检查类别和字段集合，业务错误显式Result，资源超限保持E211。
- 输入草稿确认前不修改状态；每层EOF结束并对dirty输出未保存提示，退出/加载先保存/放弃/取消，保存失败中止后续动作。初始打开失败可重试/其他路径/返回，不自动新建文件。保存校验和序列化先于write_atomic，成功才更新path/saved；保存不清历史，加载成功清历史/视图。TSV导出不更新dirty，保留P09-01的路径别名边界。
- 初稿真实check通过，随后完整菜单新增两条/设完成/统计/保存/退出实跑成功，磁盘全部字段正确。新增160组独立JSON格式/字段/类型/边界期望，经真实CLI调用ZZY校验；既有测试期望未改。首轮应用16/16、18.692秒通过；补上数量/字节/交互边界和真实中断后22/22、109.335秒通过，命令为`.venv/Scripts/python.exe -X utf8 -m unittest tests.test_p09_app -q`，退出0、无跳过。
- 专项包括9999/10000/10001任务（默认应用配置，单例限时180秒）；4MiB前/等/后文件；损坏/重复键/非有限数/代理字符/编码失败；ID最大值与重启、高水位/别名/dirty/100步历史；真实菜单固定全文和磁盘JSON/TSV；check零执行、每层草稿EOF、保存失败停止加载和取消。单独10000项探针37.406秒成功，仅为功能边界观察，不是P07性能统计。
- 宿主故障注入运行真实ZZY session/storage：写入/关闭/替换/权限失败保留旧文件、编辑、path、dirty、历史并清临时文件/预算；读取PermissionError同样保留会话。真实隐藏独立控制台Ctrl+C发生在有dirty修改后加载大文件期间，退出130、单条cancelled且旧存档不变；没有把异常注入当作真实信号。
- 审核时补上菜单ID/任务容量已耗尽的提前拒绝，避免无意义收集输入；未放宽校验。无需修改解释器。按真实Lexer统计7文件：504总行、493含非注释Token有效行、406排除纯标点行代码；`-m tests.p09.count_lines`生成文件SHA及计数，应用源码指定LF保证跨检出哈希稳定。测试、文档、Python和夹具不计200行。
- P09-02/03/04完成，P09-05/06尚待最终全量回归、指南与提交核对；不将当前专项成功冒充全量成功。先建立实现提交，再执行全量门禁；只本地提交，不推送，不纳入用户手工测试目录。


## 2026-10-15：P09-05/06 完整回归、指南与最终验收

- 固定实现提交8cfe8f1后，执行`.venv/Scripts/python.exe -X utf8 -m tests --report tests/p09/results/all-tests.json`：collected=tests_run=1791，806.968秒、退出0；failures/errors/skipped/expected_failures全0。含既有1588独立外部CLI、P07回归、P09前置25项和应用22项；160组验证矩阵是其中一个测试方法的子输入，计数不重复相加。
- P09-05逐项对照15行APP-01—03/CHECK，coverage.json引用全部22个实际方法，无空映射。正常/边界/失败、顺序/别名、状态隔离、读写失败/首错路径、check零执行、运行器防空收集等由真实测试覆盖；不将设计文本或静态检查冒充运行证据。
- 随附demo-input.txt在临时中文/空格目录实际执行，新增两条、完成一条、统计/保存后新进程重开；完整JSON及列表符合固定答案。另用`.venv/Scripts/python.exe -I -X utf8 -m zzy`隔离启动已安装解释器，check/演示/重启三项通过，命令/输入/双流/磁盘结果保存installed-demo.json。wheel只提供解释器，应用随仓库源码分发。
- 安装核验首轮逐字节比较失败，定位为lexer.py/prepare.py/tokens.py的CRLF差异，git diff确认无解释器实现变更；27文件统一换行后的文本相同、24文件逐字节一致。纠正核验口径后实际执行上述三项成功；没有把最初失败写成通过，也未必要地重建未变的解释器。
- `-m tests.p09.count_lines --check`复算504总行/493有效行/406非纯标点代码行及源码SHA；代码已统一LF并设Git属性。应用所有业务在ZZY，Python新增部分仅测试、计数与外部证据。没有添加语法或公开宿主接口，schema_version仍1。
- 更新应用指南、项目/应用/文档导航、人用指南、SKILL、coverage、roadmap/todo和真实Agent记录。人用指南已有两段示例正文保持，定稿时单独片段一致性检查1/1、0.005秒通过。最终运行代码与8cfe8f1保持一致，回归后只完善说明/证据。
- 未验证明确保留：其他OS/Python、真实文件ACL、每个阻塞宿主调用的中断时序、所有最坏长度/任务/历史组合、默认最大实分配与RSS、断电落盘、多写者合并、路径别名识别。真实Ctrl+C是在有未保存修改后加载大文件期间；权限是注入测试，不虚称操作系统ACL实测。
- 验收结论：P09-01—06全部完成，70项代码任务45完成；完整CLI流程、200行要求、独立测试、真实Agent记录和可复现启动/演示均满足roadmap。下一项E1-01；P11前置同时满足但本轮不越界实现。保留用户docs/manual-tests/，只创建本地实现与验收提交，不推送、不改写历史。

- 最终静态复核：41份Markdown的477条本地链接及围栏有效；70项任务ID唯一、45项完成；15行应用映射覆盖全部22个实际方法。正式syntax/stdlib/requirement、campus-app第1节起正文及解释器实现未改变；验收JSON与1791项实际报告一致，git diff --check通过。静态结果只证明文档/记录一致性，不代替上述执行。

## 2026-11-17 P12-01 实际开发

- 阅读现有任务/视图/会话与 P12 方案，新增 tasks.preview_complete 以 ZZY 构造候选文档和预览列表；主菜单 14 先打印原序的 ID/旧新状态，变化为零不提交，确认后仅调用一次 session.commit。未修改存档 v1 和 Python 业务实现。
- `python -X utf8 -m zzy check apps/zzy-campus/main.zzy --limits apps/zzy-campus/limits.json` 退出0；独立临时目录真实 CLI 筛选课程、预览、确认、撤销、重做、保存后核对 JSON 成功。`python -X utf8 -m unittest tests.test_p09_app tests.test_p12_app -q` 23/23、40.507秒通过。Lexer 行数 547/534/439。P12-02 继续补取消/EOF/无变化/历史边界固定答案。
