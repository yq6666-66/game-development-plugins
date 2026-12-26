---
name: game-testing-performance
description: Plan game regression tests, capture and compare frame timings, or investigate stutter and resource growth across repeated runs. Use for benchmark design, reproducible regression reports and timing evidence. Route single gameplay rule defects, visual polish and build failures to their respective owners.
---

# 游戏测试与性能优化

[English workflow](references/workflow.en.md) · [数据及判定规则 / Data contract](references/data.md)

## 先把现象变成测试

先读现有测试、工程约定及目标设备信息，确认可操作范围。只有咨询需求时交付方案。只拿到录制文件时直接分析。用户选定测试构建、路线、时长和输出位置后再采集，限制时长，支持取消。不要从记录里执行命令。缺引擎时保留未测项。

例如“重开后按键触发两次”先检查玩法监听和生命周期。“重开十次后帧率逐轮下降”由本技能跟踪每轮相同位置、同一镜头的间隔和资源趋势，交给工程技能定位持有者。画质变化请画面技能复核，构建启动失败先排查交付。

1. 写下版本、环境、输入序列、期望、可观察信号、失败判据和恢复方法。第一轮留基线，单独记录冷启动，第十轮重走相同路径。每次只改变一个可解释条件。
2. 选择正常、边界、中断和已知失败各一例。例：正常重开、暂停时重开、失焦再返回、故意保留一次旧订阅的隔离样例。记录每次动作对应的状态和事件次数。若已知错误没有被检出，先修测试。
3. 固定随机种子、物理步进、分辨率、设备和图形后端。预热后交错运行 A/B，比较采集关闭和开启的开销。不要把跳过时钟等同于逐帧运行，截图前先断言目标状态，保留帧号。
4. 分开看 CPU 提交、GPU 区段、帧间隔和资源计数。增长时检查退出场景后资源是否回落，单个峰值不足以证明泄漏。改变一个嫌疑因素后重测，并核对画质与操作。

## 只读取目标平台的接入说明

| 平台 | 接入与边界 |
|---|---|
| [Unity](collectors/unity/README.md) | 在开发版 Player 记录帧间隔，单列编辑器结果 |
| [Web / WebGL](collectors/web/README.md) | 页面回调、已界定的绘制区段和可用的 GPU 查询 |
| [Godot](collectors/godot/README.md) | 运行场景并区分帧间隔和引擎监视器 |
| [Unreal](collectors/unreal/README.md) | 对支持 CSV Profiler 的测试构建进行有界采集和转换 |

## 离线分析与交付

在本技能目录用 Python 3.9+ 运行[分析器](scripts/analyze.py)。[A](examples/a.json) 和 [B](examples/b.json) 均为合成样例。预期 P95 从 32 ms 变为 21 ms，两次均有 2 帧超出示例预算，GPU 缺测。

```sh
python scripts/analyze.py examples/a.json --compare examples/b.json --budget-ms 16.7
```

输出测试条件、运行次数、证据路径、有效与排除样本、回归结果、失败步骤和未测项。逐项标记通过、失败、未测或不适用。缺预算时只描述，缺同条件对照时不给优化结论。附最小复测步骤和回退办法。
