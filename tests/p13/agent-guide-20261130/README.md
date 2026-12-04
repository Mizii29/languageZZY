# P13-02 单文件指南审查证据

日期：2026-11-30。只读审查用户提供的 `score_report.zzy`，保留原件，不修复后再计算通过率。本目录不属于正常 spec 全量入口，包含故意错误源码和预期失败探针。

结论与开发阶段见 [审查报告](../../../docs/development/p13-agent-guide-review-20261130.md)。

| 目录 | 用途 | 可以支持的结论 |
|---|---|---|
| evidence | 首次原件、注解正反例、业务口径观察和原始命令输出 | 双后端原件 check/run 退出 0、15/15、stdout 完全一致；裸 Student 类型可用；业务口径观察 |
| evidence-verified | 修复审查脚本后执行中断留下的部分输出 | 没有 results.json，不能作为完整验收记录 |
| evidence-probes | 改正审查探针字符串写法后的独立业务补测 | 双后端 check 通过，7 项中 5 通过、2 失败；E210 指向 cap=0 和“前 3 名”标签期望 |

首次 evidence 中 probe-check 的错误来自本轮审查脚本误用反引号 raw 字符串，不能归责给被审查应用。最终 probes.zzy 使用 ZZY 的 `[OoO]q` 转义，正常收集全部 7 项。原件的 15 项通过结果不受这一审查脚本错误影响。

`review.py` 保存命令与每条退出码；它自身正常退出仅表示记录完成，不能代替读取 results.json 的测试汇总。复现时提供不存在的新输出目录：

```powershell
.\.venv\Scripts\python.exe -X utf8 tests/p13/agent-guide-20261130/review.py --source D:/大学资料/北邮/其他/score_report.zzy --output dist/p13-guide-review-rerun
```

这是一个已提交产物的审查样本，缺少外部 Agent 的首次生成记录、修复轮次和对照会话；不能由此计算首轮成功率或勾选 P13-02 整体。

## 第二个产物：training_tracker

`training_tracker_review.py` 和 `training-evidence` 记录第二个样本，详见 [第二样本报告](../../../docs/development/p13-training-tracker-review-20261130.md)。原件双后端各 18/18、独立补测各 6/6，交互、保存失败恢复、指南输入例子和 E212 固定答案均通过。保存失败的系统错误文字允许不同；正常交互和保存内容逐字节相同。所有应用写入均放在独立证据子目录，原件不变。

```powershell
.\.venv\Scripts\python.exe -X utf8 tests/p13/agent-guide-20261130/training_tracker_review.py --source D:/大学资料/北邮/其他/training_tracker.zzy --output dist/p13-training-rerun
```

## 第三个产物：library_manager

用户确认本次把新版指南给了新 Agent。`library_manager_review.py` 和 `library-evidence` 保存第三个样本的快照、命令和真实结果，详见[第三样本报告](../../../docs/development/p13-library-manager-review-20261130.md)。双后端原件各 11/11、独立补测各 6/8；两项失败针对完整账目模型的数量约束。额外进程验证了启动覆盖已有存档，以及业务失败被打印后 CLI 仍返回 0；脚本进程本身正常结束不表示这些应用问题通过。

```powershell
.\.venv\Scripts\python.exe -X utf8 tests/p13/agent-guide-20261130/library_manager_review.py --source D:/大学资料/北邮/其他/library_manager.zzy --output dist/p13-library-rerun
```
