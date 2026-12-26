# 游戏开发插件

[English](README.en.md) · [安装与卸载](PLUGIN-README.md)

在 Codex 或 Claude Code 里，用自然语言规划玩法、修改工程、排查游戏问题和验证改动。可以从一个创意开始，也可以直接带着现有工程、截图或性能记录提问。

## 快速开始

1. 将插件包解压到独立的 `game-development-plugins` 目录，或使用包含完整 `skills/` 的源码目录。
2. 在它的上一级目录按[宿主安装说明](PLUGIN-README.md)启用插件。只用一项技能时，将对应的完整技能目录复制到宿主支持的技能目录，避免重复安装。
3. 在游戏项目里打开新会话，说明目标、允许修改的范围和验收方式。先试一句：

> 用 game-prototype-planning 设计一个单键跳跃原型。每局 30 秒，落水后可以立即重开。给我操作规则、失败条件和三条试玩用例，先不改文件。

## 按任务选择技能

| 我想做什么 | 使用哪项技能 | 可以得到什么 |
|---|---|---|
| 把创意做成可试玩的小样 | [game-prototype-planning](skills/game-prototype-planning/SKILL.md) | 核心循环、原型范围、试玩判据 |
| 搭建工程或接手旧代码 | [game-engineering](skills/game-engineering/SKILL.md) | 模块职责、状态流向、改动与回退步骤 |
| 调整画面和资产 | [game-visual-iteration](skills/game-visual-iteration/SKILL.md) | 材质、光照、动画排查和同机位对照 |
| 排查输入、存档或重开错误 | [game-playloop-validation](skills/game-playloop-validation/SKILL.md) | 输入到反馈的复现步骤、操作可达性检查 |
| 设计 HUD、菜单和交互 | [game-ui-design](skills/game-ui-design/SKILL.md) | 界面布局、焦点顺序、不同输入方式的操作路径 |
| 选择引擎、工具和素材 | [game-resource-selection](skills/game-resource-selection/SKILL.md) | 结合平台、预算和授权条件的选型对照 |
| 解决构建或导出问题 | [game-build-delivery](skills/game-build-delivery/SKILL.md) | 版本与缓存检查、启动验证、交付清单 |
| 定位掉帧或检查回归 | [game-testing-performance](skills/game-testing-performance/SKILL.md) | 测试用例、帧耗时分布、优化前后对比 |

## 在现有项目中使用

**重开后一次按键触发两次**

> 用 game-playloop-validation 追踪重开前后的事件订阅和释放。先找出首次重复的位置，再给出最小修复方案。保留存档和设置。

**同一模型在游戏里偏暗**

> 用 game-visual-iteration 对照导入设置、材质、光照和最终输出。固定相机，每次只改一个条件，说明如何恢复原设置。

**重开十次后越来越卡**

> 用 game-testing-performance 对比第一轮和第十轮的同一路线。分别报告帧间隔、有效样本、超预算次数和缺测项，列出下一步最值得复测的地方。

## 采集与分析性能

选择对应的采集器，按说明接入测试场景并主动开始采集。记录保存在本地。分析已有文件时无需启动引擎。

| 接入指南 | 可采集的数据与条件 |
|---|---|
| [Unity](skills/game-testing-performance/collectors/unity/README.md) | Windows 开发版 Player 的 Update 间隔 |
| [Web / WebGL](skills/game-testing-performance/collectors/web/README.md) | 浏览器帧间隔、CPU 提交时间，支持计时扩展时可测 GPU 区段 |
| [Godot 4](skills/game-testing-performance/collectors/godot/README.md) | 场景帧间隔和可用监视器，需在目标引擎验证 |
| [虚幻引擎 5](skills/game-testing-performance/collectors/unreal/README.md) | 支持 CSV Profiler 的开发构建，需核对版本和列名并在目标引擎验证 |

在插件根目录使用 Python 3.9+ 运行合成示例，或用两次同条件采集的文件替换示例路径。

```sh
cd skills/game-testing-performance
python scripts/analyze.py examples/a.json --compare examples/b.json --budget-ms 16.7
```

示例中，95% 的帧间隔上限从 32 ms 降到 21 ms，两组仍各有 2 帧超出 16.7 ms。追加 `--json` 可导出结构化结果。详见[指标和数据格式](skills/game-testing-performance/references/data.md)。
