# 游戏美术 Skills 精选 · 场景、地形与烘焙

北京时间 2026-11-29。延续[同方向合并](game-art-skills-synthesis-2026-11-29.md)与[角色动画和 VFX](game-art-motion-vfx-2026-11-29.md)。以实际故障合并 6 个外部 Skill 的方法，形成 3 张研究卡。现有入口不变。[English quick reference](#english-quick-reference)

## 1. 模块化关卡：拼接合格和玩家可通过是两条检查

**来源。** [EL4CTEO Blender Environment Kits](https://github.com/EL4CTEO/blender-skills/blob/ab601e27a247c18773924188eb580f81c561b249/skills/blender-environment-kits/SKILL.md) 的网格、枢轴与拼件约定；[Scenario Unity World Building](https://github.com/scenario-labs/skills/blob/3c4d18cd0be2e5280a5accebfeef9ddc98b9a15b/skills/game-engines/unity/scenario-unity-world-building/SKILL.md) 的实例覆盖、相机空间和后退路线；[gamedev-skills Level Design](https://github.com/gamedev-skills/awesome-gamedev-agent-skills/blob/c6ca6c41c839b68319ffc08430b99ab768debc32/skills/disciplines/level-design/SKILL.md) 的真实控制器尺度和装饰之后复测。后一个是已有来源，本次不当成新收录。

**合并方法。** 保留墙门拼件的网格、枢轴、朝向与变体约定，并冻结最低可用灰盒。在批量替换实例前，记录门槽语义和必须保留的局部覆盖，例如门的开向、通行标记、碰撞层或交互引用，不以位置仍在网格上作为通过。灰盒和装饰后分别用正常输入做必经路线；检查角色、相机和代理碰撞，玩家通行与 AI 导航分别报告。用门洞开放、门关闭、墙阻挡、反向返回作最小验收，不用预置理想尺寸或导航网格结果代替玩家操作。只在本轮许可范围内改拼件。

**反例。** 一扇门的几何位置没动，替换变体却把“已批准保留开启”的实例覆盖重置为默认关闭。静态网格检查仍绿，门的实际状态与通行失败；报告应给出丢失的实例属性，而不是全局加宽门。相机在门框上受阻但角色可通过，也要单列失败。为条件推演，未实走关卡。

## 2. 地形与植被：先查坐标地标，再查占地净空

**来源。** [Blender Environment Kits](https://github.com/EL4CTEO/blender-skills/blob/ab601e27a247c18773924188eb580f81c561b249/skills/blender-environment-kits/SKILL.md) 的高度图与坡度/高度/遮罩；[Unity World Building](https://github.com/scenario-labs/skills/blob/3c4d18cd0be2e5280a5accebfeef9ddc98b9a15b/skills/game-engines/unity/scenario-unity-world-building/SKILL.md) 的可重复生成与道路验证；[The Game Development Constitution · Unreal PCG](https://github.com/adventuresincausality/game-development-constitution/blob/b4af3872510cdcf7a16fb7cb5c63ba5cc8d23851/skills/unreal-pcg/SKILL.md) 的空间与输出所有权问题，对照 [Epic PCG 节点参考](https://dev.epicgames.com/documentation/unreal-engine/procedural-content-generation-framework-node-reference-in-unreal-engine) 看具体版本。未迁入其图、命令或引擎配方。

**合并方法。** 在交付数据旁写水平范围、单位、垂直缩放/偏移、原点与首行方向、目标工具实际读取格式；按坐标核一个非对称地标和边界，而不仅比范围和直方图。植被先设保护路线、交互区、出生点、相机视线等必要条件，再谈坡度、密度和变体。至少选一个大占地实例，分别看其枢轴、投影/碰撞边界与玩家路径；碰撞代理和玩家视线遮挡分列。生成输出、手工例外与权威源分开，能重建且不丢例外；上轮稳定 ID 卡只负责重生成一致性，不替代空间净空。

**原创 JS 合成检查。** 高度样本上下两行分别为 [100,400,200]、[800,300,600]，翻转后直方图和极值不变，但约定原点值由 100 变成 800。另测直线路径半宽 0.30 m：枢轴距中心线 0.50 m，半宽 0.35 m 的岩石中心在保护区外，边缘仍侵入 0.15 m；同位置半宽 0.10 m 的小道具有 0.10 m 余量。弯道、斜坡和旋转实例应按实际形状或保守代理验，不能直接套直线公式。两项是逻辑夹具，不是实际地形导入或碰撞。

## 3. 烘焙接缝：区分几何缝、光照贴图缝与探针问题

**来源。** [Scenario Unity Rendering and Lighting](https://github.com/scenario-labs/skills/blob/3c4d18cd0be2e5280a5accebfeef9ddc98b9a15b/skills/game-engines/unity/scenario-unity-rendering-lighting/SKILL.md) 与 [Scenario Godot Rendering and Lighting](https://github.com/scenario-labs/skills/blob/3c4d18cd0be2e5280a5accebfeef9ddc98b9a15b/skills/game-engines/godot/scenario-godot-rendering-lighting/SKILL.md) 的固定曝光和小样板；[Unity 6.3 光照贴图故障](https://docs.unity.com/en-us/engine/6000.3/manual/lighting-overview/direct-and-indirect-lighting/lightmapping/baking-before-runtime/troubleshooting/troubleshooting-lightmapping-artifacts)、[Unity 光照贴图 UV](https://docs.unity3d.com/6000.3/Documentation/Manual/LightingGiUvs.html)、[Godot LightmapGI](https://docs.godotengine.org/en/stable/tutorials/3d/global_illumination/using_lightmap_gi.html) 核版本边界。本卡专查接缝，不重复上一轮整机渲染分档。

**合并方法。** 保持同一相机、曝光和测试材料，先隔离不带贴图照明的几何、法线与材质边界，再在烘焙诊断视图核对光照贴图 UV、边距、分配及烘焙数据版本。用一个可移动的中性物体穿过接缝检查探针/采样响应；只有动态物体异常，不先重烘焙整场。用两对墙做对照：一对在同一 GameObject 的有效 UV 接缝，另一对为分开的 GameObject；Unity 6.3 的 Stitch Seams 不跨对象，不能以第一对改善推断第二对会改善。必要时比较局部交付组合件，但要复查碰撞、交互、装卸和光照贴图预算，不为光照重组全部场景。Godot 按其当前 LightmapGI UV2、静态烘焙和动态探针分别验收，不假设相同复选框。

**反例。** 同一来源模块几何贴合，但烘焙图亮度不连续；开缝合后单对象接缝变好，两个对象仍有分界。这只否定“一个开关解决全部”假设；实际原因仍需排除网格间隙、法线、图块和探针。为条件推演，未实际烘焙。

## 收录口径

固定版本读取 6 个 Skill 正文；[Scenario](https://github.com/scenario-labs/skills)、[EL4CTEO](https://github.com/EL4CTEO/blender-skills) 是本日已核对的热度来源（约 4.2k、3.0k GitHub 累计 Star，非近一周增长，也非个别 Skill 用量），其余按方法独立性和证据选择。两者根许可 MIT；固定 [gamedev-skills 许可](https://github.com/gamedev-skills/awesome-gamedev-agent-skills/blob/c6ca6c41c839b68319ffc08430b99ab768debc32/LICENSE) 为 Apache-2.0。[The Game Development Constitution 许可](https://github.com/adventuresincausality/game-development-constitution/blob/b4af3872510cdcf7a16fb7cb5c63ba5cc8d23851/LICENSE) 区分书面技能/指导 CC BY 4.0 和网站/生成脚本 MIT；不以代码 MIT 覆盖指导文档。本文只原创归纳和引用链接，不复制第三方代码、文档段落、模型或素材。

已有 [game-visual-iteration](../../skills/game-visual-iteration/SKILL.md) 可承接场景和烘焙证据，[game-playloop-validation](../../skills/game-playloop-validation/SKILL.md) 管真实玩家通行与交互；不要另建入口。仅资料研究与标明的两项 JS 反例，未安装或运行引擎、宿主、游戏或设备。

## English quick reference

1. **Modular environments:** track connector semantics and required instance overrides, then compare real routes before and after dressing; a clean snap grid cannot prove a usable door.
2. **Terrain and foliage:** use asymmetric heightmap landmarks and footprint-based route clearance. Histograms and point-center masks can both pass while the environment is wrong.
3. **Baked lighting:** isolate geometry, lightmap UV/bake and dynamic probe evidence. Unity seam stitching cannot repair seams between separate GameObjects. Use a small comparison fixture and verify in the actual target build.
