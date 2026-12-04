# 原生 run 扩展性能对照

在 `feature` 提交 `ff61c99c9d61852eae585a040585423d7fa4c212` 上构建测量产物，在 `codex/native-vm-perf-comparison` 执行。环境为 Windows 11 26200、Core Ultra 5 125H、插电平衡电源方案、MSVC 19.40.33812.0 Release x64、CPython 3.12.14。两种原生模式使用同一 EXE 和默认资源配置。分段探针复用同一 VM 选择实现。CPython 执行段由 N7 的直接 Python 探针测量，包含同一算法和一次输出。

五种负载各比较正式 CLI 的 AST 和自动模式、分段探针的 AST 和自动模式、直接 CPython 探针。每轮随机交错各组，3 次预热及 15 次正式样本。两轮共有 750 个正式样本、150 个预热样本，零失败、零超时。每次检查固定答案，探针同时核对 VM 调用及回退次数。预检 25/25，初次预检的结果文件保留，单样本四分位数计算失败已通过独立的预检输出路径修复。

## 分段结果

每格为两轮独立中位数的范围，单位为 ms。完整 CLI 列包含原生进程创建、前端准备、执行、输出及退出。

| 工作负载 | AST 执行 | 自动模式执行 | CPython 执行 | 正式 CLI AST | 正式 CLI 自动 |
| --- | ---: | ---: | ---: | ---: | ---: |
| 双层循环，100 × 80 次 | 129.04–131.09 | 0.320–0.327 | 0.382–0.388 | 165.58–184.07 | 34.46–35.39 |
| 分支循环，1 万次 | 189.25–191.46 | 0.447–0.451 | 0.563–0.570 | 223.21–231.04 | 36.93–37.22 |
| 欧几里得 GCD，1500 次 | 89.89–90.80 | 0.378–0.391 | 0.362–0.364 | 127.99–132.32 | 37.14–38.28 |
| 数组创建与遍历，1500 元素 | 20.28–20.54 | 20.45–20.48 | 0.118–0.125 | 53.33–56.59 | 55.09–56.64 |
| 大整数加法，1200 次 | 11.22–11.40 | 11.50–11.59 | 0.049–0.051 | 44.89–70.52 | 44.00–44.74 |

按轮次配对，双层、分支和 GCD 的原生完整 CLI 分别快 4.68–5.34、6.00–6.26、3.45–3.46 倍。双层和分支循环的执行段耗时比直接 CPython 低约 14%–22%，GCD 高约 4%–7%。数组与宽整数用例在自动模式下均由 AST 执行。数组的完整 CLI 略增，大整数一轮 AST 完整 CLI 明显波动，不能把该轮差异归因于 VM。

前三种命中 VM 的正式 CLI 进程峰值 Private Bytes 中位数为 0.93–1.00 MiB，纯 AST 为 3.62–4.23 MiB。两个 AST 用例的自动模式与纯 AST 都约 3.44–3.46 MiB。直接 CPython 探针约 7.73–7.79 MiB。资源预算是逻辑计数，内存列使用 Windows 进程峰值。外部 C 库、其他机器和完整应用性能未测。

## 复现

从仓库根目录运行。冻结输入和 CPython 的准备方法见 [N7 测量](../n7/README.md)。使用新的输出目录。

```powershell
cmake --preset native-release -S native_runtime -DZZY_NATIVE_VM_EXPERIMENT=ON
cmake --build build/native-release --config Release --target zzy-native native-mixed-vm
$py = '.\.venv\Scripts\python.exe'
$cli = 'build/native-release/Release/zzy-native.exe'
$probe = 'build/native-release/Release/native-mixed-vm.exe'
$run = 'dist/native-int-vm/extended-replay'
& $py -X utf8 -m benchmarks.int_vm.extended dist/native-n7/frozen $cli $probe "$run/preflight" --seed 779 --verify-only
& $py -X utf8 -m benchmarks.int_vm.extended dist/native-n7/frozen $cli $probe "$run/round-1" --seed 781
& $py -X utf8 -m benchmarks.int_vm.extended dist/native-n7/frozen $cli $probe "$run/round-2" --seed 782
```

实际输出位于 `dist/native-int-vm/extended-20261122`。每轮保留配对源码、固定答案校验、原始 JSONL、CPU、峰值工作集及 Private Bytes、MAD、四分位数和环境摘要。测量的原生 CLI SHA-256 为 `c074cc9c53de8f16203f967fc1bafd357e79af6856f7903b2e8c868d9e1adae4`，分段探针为 `dd92d080e27c9318b893f505fe59628a3a61975d16d4f0941bcaa759e1634e6f`。
