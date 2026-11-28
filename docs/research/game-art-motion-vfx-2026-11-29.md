# 游戏美术 Skills 精选 · 角色动画与 VFX

北京时间 2026-11-29。接续[上一轮同方向合并](game-art-skills-synthesis-2026-11-29.md)。读 5 个采用来源的外部 Skill 正文，另筛过一个粒子 Skill。按任务合并成两套验收流程；不新增可安装 Skill，不镜像上游仓库。[English quick reference](#english-quick-reference)

## 1. 角色绑定与动画重定向：同一次检查区分变形、映射与位移

**来源与取舍。** [Scenario Blender Rigging](https://github.com/scenario-labs/skills/blob/3c4d18cd0be2e5280a5accebfeef9ddc98b9a15b/skills/dcc/blender/scenario-blender-rigging/SKILL.md) 提供压力姿势、未赋权顶点和衣物联动；[EL4CTEO Character Rigging](https://github.com/EL4CTEO/blender-skills/blob/ab601e27a247c18773924188eb580f81c561b249/skills/blender-character-rigging/SKILL.md) 区分制作控制骨架与交付变形骨架；[Scenario Unity Animation](https://github.com/scenario-labs/skills/blob/3c4d18cd0be2e5280a5accebfeef9ddc98b9a15b/skills/game-engines/unity/scenario-unity-animation/SKILL.md) 将单动作、控制器和脚滑分开测。用 [Unity 6.3 Humanoid 重定向](https://docs.unity3d.com/6000.3/Documentation/Manual/Retargeting.html)、[根运动](https://docs.unity3d.com/6000.3/Documentation/Manual/RootMotion.html)以及 [Godot 3D 骨架重定向](https://docs.godotengine.org/en/stable/tutorials/assets_pipeline/retargeting_3d_skeletons.html)核不同宿主边界。此卡补充[现有循环与 LOD 参考](../../skills/game-visual-iteration/references/mesh-lod-animation-checks.md)未展开的故障定位，不重写循环流程。

**合并流程。**
1. 记录制作骨架、导出骨架、静止姿势、引擎映射及非骨骼依赖，保留原始绑定。若 Blender 依赖约束、修形或变形器，明确哪些要在导出副本采样、哪些得在运行端重建；不默认烘焙到所有骨，不能仅凭自动绑定没有报错给通过。
2. 同一资产先做肩举、深屈膝、躯干转向三类代表姿势，观察漏权重、服装穿插与轮廓塌陷。再用中立、原地动作核对目标骨架的左右、局部方向和高度；只有特定动作坏时再看片段和映射，不先全局重绑，也不套外部角色的体型或权重上限。
3. 最后跑“单动作 → 带过渡的控制器 → 正常输入”，逐段比较脚掌接触的世界空间位置、可见角色根和控制器实际位移。明确谁负责每个平移/旋转轴，避免动画位移与控制器重复叠加；原地动作由控制器推着走也要对齐步频。保留接触区间、目标地面、帧采样及项目允许误差；移动平台用平台相对位置，不沿用静地面世界坐标判据。

**最小反例。** 选择“行走→停下”，同一路线检查支撑脚先不滑、最后不漂。原创 JS 三采样模型以米计：根位置 0/0.3/0.6，脚相对根位置 0.6/0.3/0，世界落点恒为 0.6；根位移减半后支撑脚漂移范围 0.3 m，根位移重复应用后 0.6 m。证明夹具可区分低估与重复，不是任何引擎、人体或足部长短的实测，也不替代真实转向。

## 2. 实时 VFX：关键反馈、装饰层和实例回收分别验

**来源与取舍。** [twglhk fx-craft](https://github.com/twglhk/gamedev-agent-skills/blob/1a6de03b29c204bb4244d023800b48285cc8394d/skills/fx-craft/SKILL.md) 提供游戏机位的灰阶、节拍分段和表现开关对照；[VibeUE Niagara Systems](https://github.com/kevinpbuckley/VibeUE/blob/40c9ba84d99ee2b32333ab1f4eecadd651fa669a/Content/Skills/niagara-systems/SKILL.md) 提供区分控制入口、发射器状态和参数阶段的诊断思路；对照 [Riot 可读性说明](https://www.leagueoflegends.com/en-us/news/dev/clarity-in-league/)、[Epic Niagara 可扩展性与最佳实践](https://dev.epicgames.com/documentation/en-us/unreal-engine/scalability-and-best-practices-for-niagara)、[Godot 粒子概览](https://docs.godotengine.org/en/stable/tutorials/3d/particles/index.html)。不采用上游脚本、外部 MCP、固定帧数、路径或作者阈值。另筛 [particle-systems](https://github.com/pluginagentmarketplace/custom-plugin-game-developer/blob/aa7edfe267b34eac63d888f60b13e08aca7850ed/skills/particle-systems/SKILL.md)，上游用自定义许可且示例偏固定配方；不移植，也不列为推荐。

**合并流程。**
1. 给一个已存在的事件，例如设备修复成功，定义触发来源、关键提示、可降级装饰和结束条件。在正常玩家镜头分别核提示出现、峰值与结束；先用灰阶隔离轮廓和明暗，再测目标配色、亮暗背景及放大后占屏。若动态效果可关，最低档用稳定符号或状态变化保留关键含义，不能让粒子裁剪同时删掉成功提示。
2. 用相同输入比较效果关闭、单次、连续重叠触发。检查纯表现开关不改变修复业务事件；如果某些时间变化本来属于玩法规则，另立契约，不把作者的表现隔离做法泛化成玩法规定。相同条件下观察透明叠加、覆盖面积、首帧／稳态与帧时间；发射数或离线视频帧率只能说明局部，不代表开销。
3. 已使用对象池时，明确实例重用后谁能结束本次播放；确认旧完成事件失效，同时检查拖尾、灯、音频和订阅是否清理。未采用池化则不为了照搬流程追加池。至少跑一次离开并重新进入可见范围，并用真实镜头验证低档保留核心提示。

**最小反例。** 原创 JS 状态夹具模拟同一实例连续播放 A 与 B。旧 A 的完成信号晚到时，无代际检查会关闭 B；只接受当前播放标识则 B 仍可见，B 自己完成仍可正常关闭。三项均得到预期；是逻辑模型，并未运行池化粒子、引擎或验证设备。本轮没有依据声称特效达到了 GPU 预算。

## 热度、许可和落点

[Scenario Skills](https://github.com/scenario-labs/skills) 约 4.2k、[EL4CTEO Blender Skills](https://github.com/EL4CTEO/blender-skills) 约 3.0k GitHub Stars，均为查询时仓库累计数，不是单个 Skill 使用次数或近期净增。fx-craft 当次页面显示 0 Star，为较小的补充来源；VibeUE 用 2026-11-26 的仓库提交作活跃信号，不把提交新归为热门。Scenario 旧审阅来源仍有效，此轮没有把它作为新仓库计数。Scenario、EL4CTEO、twglhk、VibeUE 所读固定版本根许可证为 MIT；本报告仅原创提炼与链接，不分发脚本、角色、动捕、图片或特效素材。无需执行外来配置、代码或安装动作。验证覆盖公开资料、去重与两项合成逻辑，未测宿主、引擎或真机。

建议留在已有 [game-visual-iteration](../../skills/game-visual-iteration/SKILL.md) 的同方向参考；若要验证事件变更或重复触发，由 [game-playloop-validation](../../skills/game-playloop-validation/SKILL.md) 负责玩法事实，不创建第二套画面问诊入口。

## English quick reference

1. **Rig and retargeting:** Separate deform quality, target bone mapping and movement ownership. Check stress poses, a neutral/in-place clip, then the actual controller and transitions. Measure foot contact in the correct reference frame and do not count root displacement twice.
2. **Real-time effects:** Define one authoritative event, an essential cue, optional layers and a finish condition. Verify the cue under reduced quality and repeat playback; an old completion must not cancel a reused instance. Measure runtime cost separately from recording or particle counts. No engine runs were performed here.
