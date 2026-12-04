# 原生 ZZY 与 CPython 扩展测量（2026-11-22）

本轮沿用 `feature` 的原生运行时提交 `ff61c99c9d61852eae585a040585423d7fa4c212`，在 `codex/native-vm-perf-comparison` 的 `ce8a822` 基础上新增基准，复用前一轮的 Release CLI 与分段探针。两个 EXE 的 SHA-256 与[前一轮报告](extended-report.md)一致。现有校园应用与 P12 改稿保留在工作区，测量输入只来自本轮夹具。

## 时间对比

每格为两轮独立中位数的范围，单位为毫秒。执行段包含用户脚本、输入构造和输出格式化。ZZY 将读取、解析和绑定合计为准备时间，字节码生成另计。CPython 的读取与编译也计在执行段之外。整进程从启动到管道输出与退出，分别使用真实 `zzy-native run` 与 `python -X utf8 -B script.py`。

| 工作负载 | 原生执行路径 | ZZY 执行 | CPython 执行 | ZZY 整进程 | CPython 整进程 |
| --- | --- | ---: | ---: | ---: | ---: |
| 平方和，100 次 | VM | 0.104–0.133 | 0.018–0.025 | 37.490–37.651 | 55.683–59.590 |
| 平方和，5,000 次 | VM | 0.242–0.251 | 0.259–0.311 | 38.545–40.461 | 53.242–57.832 |
| 平方和，50,000 次 | VM | 1.481–1.698 | 2.979–3.190 | 38.290–40.476 | 56.702–58.940 |
| 构造、排序与校验，2,048 个整数 | AST | 39.974–43.837 | 0.176–0.207 | 84.340–93.268 | 52.445–54.631 |
| Unicode 拆分、拼接、替换，20 轮 | AST | 20.900–22.084 | 0.348–0.512 | 65.911–68.458 | 53.068–59.566 |
| 浮点累加，10,000 次 | AST | 133.899–147.109 | 0.436–0.502 | 174.263–193.198 | 56.196–58.764 |
| 32 批整数计算与一次文本输出 | AST 与 VM | 0.998–1.677 | 0.606–0.746 | 45.381–47.161 | 53.108–59.886 |

- **输入规模。** 平方和 50,000 次的 ZZY 执行时间为同轮 CPython 的 49.7%–53.2%，完整 CLI 为 65.0%–71.4%。强制 ZZY AST 执行段为 731.417–769.611 ms，自动模式在本机快约 453–494 倍。5,000 次的 ZZY 中位数低 6.5%–19.3%，这组自动模式的 MAD 约 0.040 ms，差异仍受波动影响。100 次的 ZZY 执行时间是 CPython 的 5.3–5.9 倍，整进程仍较短。
- **标准库与浮点。** 排序与文本使用各自语言的等价标准库。排序一并计入输入构造、关键位置读取和求和，执行段为 CPython 的 212–228 倍，不能从中分离排序本身。Unicode 每轮处理同一个 1,152 码点字符串，含连续分隔符及补充平面字符，执行段为 CPython 的 43–60 倍。浮点使用可精确表示的 `0.125` 并与精确和比较，执行段为 CPython 的 267–337 倍。
- **混合调用。** 32 次整数调用均命中 VM，外围循环和文本留在 AST。纯 AST 执行段为 181.704–193.919 ms。混合模式执行段仍为 CPython 的 1.34–2.77 倍，且首轮 MAD 为 0.606 ms。两个整进程中位数均低于 CPython。
- **进程内存。** 50,000 次平方和时，真实原生整进程峰值 Private Bytes 中位数约 0.93 MiB，直接 CPython 约 5.55 MiB。数组、文本和浮点的原生中位数为 3.71–4.40 MiB。进程计数与 VM 的逻辑额度各自独立。

## 方法与证据

Windows 11 build 26200、Core Ultra 5 125H、约 23.47 GiB RAM、插电平衡电源方案、MSVC 19.40.33812.0 Release x64、冻结 CPython 3.12.14。ZZY 使用冻结的 `default-v1` 限额。两轮分别使用种子 784 和 785，每种负载及测法交错运行。每组 3 次预热与 15 次正式样本，单进程超时 30 秒，操作系统页缓存未清空。CPython 执行使用 N7 分段探针，真实整进程用 CPython 本体运行同一对照脚本。

共 7 个负载、6 种测法、1,260 个正式样本和 252 个预热，零失败、零超时。扩展预检 42/42，原有套件预检 25/25。输入由确定规则生成，平方和使用闭式公式，排序使用模 2,048 的排列和固定位置答案，Unicode 及混合负载使用固定计数。每次核对 stdout、stderr、退出码和进程计数器，探针额外核对 VM 调用次数及回退次数。结果、输入哈希、环境、MAD 和四分位数见[原始记录归档](../results/native-int-vm-expanded.tar.gz)。

本轮是单机微基准，使用既有运行时与构建产物。未重新运行全量解释器验收，未测整应用、其他平台或冷页缓存。

## 复现

从仓库根目录运行，准备冻结环境的方法见 [N7 测量](../n7/README.md)。每次使用新的输出目录。本轮完整输出同时保留在 `dist/native-int-vm/expanded-20261122`。

```powershell
cmake --preset native-release -S native_runtime -DZZY_NATIVE_VM_EXPERIMENT=ON
cmake --build build/native-release --config Release --target zzy-native native-mixed-vm
$py = '.\.venv\Scripts\python.exe'
$cli = 'build/native-release/Release/zzy-native.exe'
$probe = 'build/native-release/Release/native-mixed-vm.exe'
$run = 'dist/native-int-vm/expanded-replay'
& $py -X utf8 -m benchmarks.int_vm.extended dist/native-n7/frozen $cli $probe "$run/preflight" --suite expanded --seed 783 --verify-only
& $py -X utf8 -m benchmarks.int_vm.extended dist/native-n7/frozen $cli $probe "$run/round-1" --suite expanded --seed 784
& $py -X utf8 -m benchmarks.int_vm.extended dist/native-n7/frozen $cli $probe "$run/round-2" --suite expanded --seed 785
```
