# 研究采纳记录 · 2026 年 12 月

以合并后的 `7cdcfd3` 为对照。共核对 33 份资料，含 24 天日报、3 份补充材料、2 份周报和 4 份美术专题。周报与日报可能使用相同来源，不能累加为独立验证。

“保留”指正式技能已有相应做法。“补充”指加入按需读取的检查步骤与反例。“部分”只采纳列出的判断，其余保留限制。“留档”只供追溯。源文档保留作者、版本、读取范围和许可信息。下表记录方法选择，不代表引擎、辅助技术、设备或宿主已通过验收。

## 新增检查入口

只在任务相关时进入对应情境。相同场景可由不同技能检查不同结果，例如画面检查角色消失，玩法检查离屏动作是否仍应造成伤害，测试与性能检查开关剔除前后的运行成本。

| 负责技能 | 中文 | English |
| --- | --- | --- |
| 原型规划 | [原型对照与停止条件](../../skills/game-prototype-planning/references/trial-controls.md) | [English](../../skills/game-prototype-planning/references/trial-controls.en.md) |
| 工程架构 | [场景提交与重放分歧](../../skills/game-engineering/references/transition-traces.md) | [English](../../skills/game-engineering/references/transition-traces.en.md) |
| 画面迭代 | [画面故障与资产对照](../../skills/game-visual-iteration/references/visual-faults.md) | [English](../../skills/game-visual-iteration/references/visual-faults.en.md) |
| 玩法验证 | [中断、导航与声音复验](../../skills/game-playloop-validation/references/runtime-transitions.md) | [English](../../skills/game-playloop-validation/references/runtime-transitions.en.md) |
| 界面设计 | [提示、焦点与操作时限](../../skills/game-ui-design/references/interaction-continuity.md) | [English](../../skills/game-ui-design/references/interaction-continuity.en.md) |
| 构建交付 | [交付清单与跨版本加载](../../skills/game-build-delivery/references/artifact-continuity.md) | [English](../../skills/game-build-delivery/references/artifact-continuity.en.md) |
| 资源选择 | [候选资源试用与交付](../../skills/game-resource-selection/references/sample-transfer.md) | [English](../../skills/game-resource-selection/references/sample-transfer.en.md) |
| 测试与性能 | [游戏测试与性能优化](../../skills/game-testing-performance/SKILL.md) | [English](../../skills/game-testing-performance/references/workflow.en.md) |

## 逐份核对

| 原始记录 | 处理 | 已覆盖内容、增量与限制 | 对应入口 |
| --- | --- | --- | --- |
| [2026-11-14](daily/2026-11-14.md) | 保留 | 存档身份与声音信息 | [recovery-and-audio-information](../../skills/game-playloop-validation/references/recovery-and-audio-information.md) |
| [2026-11-14-github-continuation](daily/2026-11-14-github-continuation.md) | 保留 | 异步成功条件与首次分歧 | [async-and-divergence](../../skills/game-playloop-validation/references/async-and-divergence.md) |
| [2026-11-15](daily/2026-11-15.md) | 保留 | 截图完整性、持续输入隔离与云存档分层 | [ui-input-isolation](../../skills/game-playloop-validation/references/ui-input-isolation.md)、[visual-regression-evidence](../../skills/game-visual-iteration/references/visual-regression-evidence.md)、[cloud-save-evidence](../../skills/game-playloop-validation/references/cloud-save-evidence.md) |
| [2026-11-16](daily/2026-11-16.md) | 保留 | 实际包、共享资源所有权与输入重绑恢复 | [runtime-resource-contract](../../skills/game-build-delivery/references/runtime-resource-contract.md)、[resource-lifetime](../../skills/game-visual-iteration/references/resource-lifetime.md)、[rebinding-recovery](../../skills/game-playloop-validation/references/rebinding-recovery.md) |
| [2026-11-17](daily/2026-11-17.md) | 部分 | 沿用本地化与动作来源。新增图标用途核对，Kenney 包许可缺证据，暂不推荐 | [localization-contract](../../skills/game-ui-design/references/localization-contract.md)、[action-glyph-contract](../../skills/game-ui-design/references/action-glyph-contract.md)、[资源选择](../../skills/game-resource-selection/references/sample-transfer.md) |
| [2026-11-18](daily/2026-11-18.md) | 保留 | 合成画面可读性与减动态设置 | [composited-readability](../../skills/game-ui-design/references/composited-readability.md)、[motion-setting-contract](../../skills/game-ui-design/references/motion-setting-contract.md) |
| [2026-11-18-eight-skills-distillation](daily/2026-11-18-eight-skills-distillation.md) | 部分 | 沿用状态、反馈与测试分工。新增原型选择对照，不引入外部框架 | [原型规划](../../skills/game-prototype-planning/references/trial-controls.md)、[工程架构](../../skills/game-engineering/references/transition-traces.md)、[界面设计](../../skills/game-ui-design/references/interaction-continuity.md) |
| [2026-11-18-eight-skills-sources](daily/2026-11-18-eight-skills-sources.md) | 留档 | 仅作来源、许可与重复出处核对，不据此背书工具 | [资源选择](../../skills/game-resource-selection/references/sample-transfer.md) |
| [2026-11-19](daily/2026-11-19.md) | 保留 | 加载提交与首绘已分层，新增跨阶段检查见 12-19 | [loading-readiness](../../skills/game-engineering/references/loading-readiness.md)、[pipeline-readiness](../../skills/game-visual-iteration/references/pipeline-readiness.md) |
| [2026-11-20](daily/2026-11-20.md) | 补充 | 随机状态、时钟与传送插值，分别检查试验可比性和运行分歧 | [原型规划](../../skills/game-prototype-planning/references/trial-controls.md)、[工程架构](../../skills/game-engineering/references/transition-traces.md)、[画面迭代](../../skills/game-visual-iteration/references/visual-faults.md) |
| [2026-11-21](daily/2026-11-21.md) | 补充 | 同源帧配对、非模态播报。朗读结果须在支持设备复核 | [玩法验证](../../skills/game-playloop-validation/references/runtime-transitions.md)、[界面设计](../../skills/game-ui-design/references/interaction-continuity.md) |
| [2026-11-22](daily/2026-11-22.md) | 补充 | 时序拖影、独立提示期限、导航和实际到达 | [画面迭代](../../skills/game-visual-iteration/references/visual-faults.md)、[界面设计](../../skills/game-ui-design/references/interaction-continuity.md)、[玩法验证](../../skills/game-playloop-validation/references/runtime-transitions.md) |
| [2026-11-23](daily/2026-11-23.md) | 补充 | 相反方向抵消、逐图元回退、边缘手势 | [玩法验证](../../skills/game-playloop-validation/references/runtime-transitions.md)、[画面迭代](../../skills/game-visual-iteration/references/visual-faults.md)、[界面设计](../../skills/game-ui-design/references/interaction-continuity.md) |
| [2026-11-24](daily/2026-11-24.md) | 补充 | 过期提交轨迹、声部竞争、压缩纹理后备 | [工程架构](../../skills/game-engineering/references/transition-traces.md)、[玩法验证](../../skills/game-playloop-validation/references/runtime-transitions.md)、[资源选择](../../skills/game-resource-selection/references/sample-transfer.md)、[构建交付](../../skills/game-build-delivery/references/artifact-continuity.md) |
| [2026-11-25](daily/2026-11-25.md) | 补充 | 丢失释放事件、动画中断、遮罩与混合 | [玩法验证](../../skills/game-playloop-validation/references/runtime-transitions.md)、[画面迭代](../../skills/game-visual-iteration/references/visual-faults.md) |
| [2026-11-26](daily/2026-11-26.md) | 补充 | 旧会话兼容、读回行距、音频恢复后的提示时效 | [构建交付](../../skills/game-build-delivery/references/artifact-continuity.md)、[画面迭代](../../skills/game-visual-iteration/references/visual-faults.md)、[玩法验证](../../skills/game-playloop-validation/references/runtime-transitions.md) |
| [2026-11-27](daily/2026-11-27.md) | 补充 | 抽帧身份与状态图转移语义 | [画面迭代](../../skills/game-visual-iteration/references/visual-faults.md)、[界面设计](../../skills/game-ui-design/references/interaction-continuity.md) |
| [2026-11-28](daily/2026-11-28.md) | 补充 | 剪辑输入轨、候选目录双向差异 | [画面迭代](../../skills/game-visual-iteration/references/visual-faults.md)、[构建交付](../../skills/game-build-delivery/references/artifact-continuity.md) |
| [2026-11-29](daily/2026-11-29.md) | 补充 | 透明边缘分段、传送后的画面历史 | [画面迭代](../../skills/game-visual-iteration/references/visual-faults.md)、[工程架构](../../skills/game-engineering/references/transition-traces.md) |
| [2026-12-19](daily/2026-12-19.md) | 补充 | 拾取像素位置和首个可玩帧 | [画面迭代](../../skills/game-visual-iteration/references/visual-faults.md)、[工程架构](../../skills/game-engineering/references/transition-traces.md) |
| [2026-12-20](daily/2026-12-20.md) | 补充 | 错误稳定截图、跳时漏回调 | [画面迭代](../../skills/game-visual-iteration/references/visual-faults.md)、[玩法验证](../../skills/game-playloop-validation/references/runtime-transitions.md)、[测试与性能](../../skills/game-testing-performance/SKILL.md) |
| [2026-12-21](daily/2026-12-21.md) | 补充 | 播放请求、混音与可听节拍，分开评估偏移及漂移 | [玩法验证](../../skills/game-playloop-validation/references/runtime-transitions.md) |
| [2026-12-22](daily/2026-12-22.md) | 部分 | 拆分 CPU、GPU 和帧间隔证据。无有效查询时保留缺测，合成样本不证明真实 GPU 性能 | [测试与性能](../../skills/game-testing-performance/SKILL.md) |
| [2026-12-23](daily/2026-12-23.md) | 补充 | 镜像绕序、剔除与实例缓存 | [画面迭代](../../skills/game-visual-iteration/references/visual-faults.md) |
| [2026-12-24](daily/2026-12-24.md) | 补充 | 动态门、导航版本和真实路线 | [玩法验证](../../skills/game-playloop-validation/references/runtime-transitions.md) |
| [2026-12-25](daily/2026-12-25.md) | 补充 | 蒙皮边界、离屏更新、位移与事件 | [画面迭代](../../skills/game-visual-iteration/references/visual-faults.md) |
| [2026-12-26](daily/2026-12-26.md) | 补充 | 贴图语义、工作空间、最终输出与错误标记对照 | [画面迭代](../../skills/game-visual-iteration/references/visual-faults.md) |
| [2026-W46](weekly/2026-W46.md) | 保留 | 复用完成证据卡，不重复计入七个原始主题 | [completion-evidence-card](../../skills/game-playloop-validation/references/completion-evidence-card.md) |
| [2026-W47](weekly/2026-W47.md) | 保留 | 复用交付、加载、合成可读性。按现在的文件重新核对周报暂缓项 | [runtime-resource-contract](../../skills/game-build-delivery/references/runtime-resource-contract.md)、[loading-readiness](../../skills/game-engineering/references/loading-readiness.md)、[composited-readability](../../skills/game-ui-design/references/composited-readability.md) |
| [game-art-3d-2026-11-29](game-art-3d-2026-11-29.md) | 部分 | 风格化保真、GLB 压缩拆分、同路线分档。高斯泼溅保留为远景实验，未验证通行 | [资源选择](../../skills/game-resource-selection/references/sample-transfer.md)、[画面迭代](../../skills/game-visual-iteration/references/visual-faults.md)、[测试与性能](../../skills/game-testing-performance/SKILL.md) |
| [game-art-environments-2026-11-29](game-art-environments-2026-11-29.md) | 补充 | 模块拼接、植被净空及光照接缝排查 | [画面迭代](../../skills/game-visual-iteration/references/visual-faults.md) |
| [game-art-motion-vfx-2026-11-29](game-art-motion-vfx-2026-11-29.md) | 补充 | 重定向后支撑脚漂移、根运动、特效分层与实例复用 | [画面迭代](../../skills/game-visual-iteration/references/visual-faults.md) |
| [game-art-skills-synthesis-2026-11-29](game-art-skills-synthesis-2026-11-29.md) | 补充 | 散布身份、高低模与 PBR 烘焙、像素与耗时分离 | [画面迭代](../../skills/game-visual-iteration/references/visual-faults.md)、[测试与性能](../../skills/game-testing-performance/SKILL.md) |
