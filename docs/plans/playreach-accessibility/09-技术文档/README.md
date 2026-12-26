# 09 技术文档（复核定稿，非实现）
## 数据契约
单一 schema_version=1，JSON 不依赖外部库。输入建议约束：
| 对象 | 字段、语义 |
|---|---|
| scenario | id, build_ref, scene, mode, start_state_id, targets [{id, success_state_ids, required, graph_complete, coverage_basis}]；complete 必须目标相关、有来源并由审计者确认，缺省 false |
| profiles | id, allowed_device_ids, max_simultaneous_controls, max_hold_ms, min_repeat_interval_ms, allow_precise_pointer；限制字段显式有限数值、明确 unlimited 或 unknown；不把省略当不限 |
| controls | stable physical control_id, device_id；别名先规范化，不用按键显示名代替物理资源 |
| states | id, context, focus, held_control_ids, abstract_facts, time_phase；对后继有影响的状态变化必须编码进不同 state_id；未知记录其依据 |
| actions | id, label, source_ref；可有多个执行选项，静态绑定只作候选 |
| transitions | id, from/to state_id, action_id, alternatives: [{controls_during, hold_ms, repeat_windows_ms, precise_pointer_required, guard, equivalent_target_ids, evidence_ref, deterministic}], condition/equivalence 仅声明已有事实；各 alternative 单独评估。由 from 的 held_control_ids 和 controls_during 的并集算并发；to 的 held_control_ids 体现执行后留存，禁止悄悄清理。若是否释放、时序或实际生效条件未知，标 UNKNOWN |
| evidence | ref_id, repo_relative_path 或已公开URL, build_ref, evidence_type (declaration/static/logic/runtime/device/user), note；缺来源不能作 known feasible 或 known infeasible；同一证据可被多边引用 |
同一个 transition 的 alternatives 为 OR，单个 alternative 的各物理控件及条件为 AND。跨时段 sequence 由中间 states 和 transitions 表达，而非将 A、B 硬并在同一时段。若动作中有多次连击，repeat window 记录连续两次事件允许间隔区间，否则 UNKNOWN；可行条件是存在满足 profile 的间隔，而不是把一个时间总量当间隔。单按不适用 repeat；没有 hold 时 duration=0。时序链需显式有限 time_phase/guard 保存；不能建模则 unknown。无限制必须显式声明，不设统一阈值。若同一动作非确定性产生多个目标结果，不把任选成功状态当玩家可控制；未知直到说明目标保障方式。
目标等效性：success_state_ids 必须对应该任务的实际成功约定（包括必要结果与状态，不只视觉到达）；若替代在特定目标下不等效或不明确，不能直接记入已知目标路径。guard 由声明三值事实组成，不解释用户任意代码。不需要自动判断真实玩法语义。
## 三值分析算法（交付检查器，标准库）
- 结构验证：唯一 ID、有效引用、字段类型、有限数值、合理上下限、可读 UTF-8、schema 版本、合乎声明的图。无目标为 NOT_EVALUATED；悬空引用/不合法输入为 INVALID_INPUT。硬输入资源上限有明确错误，不截断后做“阻断”。
- 约束谓词：物理控件按稳定 ID 去重，检查设备集合、并发、按住/重复范围、精确指针要求、动作条件/上下文、实际效果与来源。AND：存在有证实的 FALSE 即 FALSE；全 TRUE 为 TRUE；否则 UNKNOWN。OR：有 TRUE 即 TRUE；全 FALSE 为 FALSE；否则 UNKNOWN。对某个声明目标只用具有该目标等效性/相关性已知的候选建立确定边；可能图保留未知候选。
- BFS/DFS 按完整有限状态 ID 访问，搜索起点→success_state_ids；禁止将动态图的时间/持有等隐含状态合并。记录目标和具体备选的见证路径，而不是只返回 bool。若已知图发现完整见证 → REACHABLE（仅图内，且保留其他未知）；否则在可能图搜索。若可能到达、覆盖未声明完整、未知时序/抽象、运行预算耗尽 → UNKNOWN；仅在已证明目标图完整且可能边穷尽后仍没有路径 → BLOCKED。局部已证实不合法可单列，不代替整个目标状态。
- 证据/阻断前沿：对已知路径，记录每个 transition alternative ID、证据/约束；无已知目标时给未知/受阻边及其原因，不能任选一个阻断宣称所有路线均死。BLOCKED 输出可能 reachable frontier + 已证实不合法的候选边；若因没有完整记录而 U，只列缺失。
- CLI 提案：python3 skills/game-playloop-validation/scripts/check_reachability.py scenario.json [--profile ID] [--lang zh|en]；默认 stdout JSON（枚举不翻译），可读 Markdown 由 Skill 产生；exit 0=合法输入且报告生成（不等于所有目标可达），2=输入非法，3=工具故障；超分析预算报告 U/NOT_EVALUATED 并保留状态。文件、时间和状态预算按明确限制配置并验证，不用于真实游戏性能判定。
## 演练
s→heldA→g 的第二边需 B，cap=1 时同时占用 A/B 导致 B；加入 release 后保留 selected 的独立状态，且已证实 A 后选择保留、B 确认不需要同时持 A、满足时限/结果等效，替代路径 R。每条目标必须检查实际入口与配置可达。运行前后画面/权威状态、真实输入、计时/焦点须在具体项目独立复验。
## 交付路径与顺序
- skills/game-playloop-validation/references/input-reachability.md / input-reachability.en.md（参考、表格、示例、适用条件与来源）；SKILL.md 与 references/workflow.en.md 路由和手工流程对齐。
- skills/game-playloop-validation/scripts/check_reachability.py、references/reachability-example.json、tests/test_input_reachability.py；实施前核实当前白名单/目录约束，标准库；不改宿主/MCP、安装权限、版本号或发行流程。
- docs/plans/playreach-accessibility/ 的定稿 10 文档、README(.en)、有关导航、CHANGELOG、PROVENANCE、docs/validation/playreach-accessibility-YYYY-MM-DD.md。只改必要索引和新功能证据，不覆写既有历史。
- 授权开工→复核 main/权限/实际结构→独立分支备份→实现→包校验/测试/ZIP内容与实际运行状态核验→独立分支推送并核提交、差异和未覆盖；不合并、发布/tag、删除任何分支。新增需求或关键设计变化先确认。
后续另行设计：导入 Unity .inputactions/Godot 等，真实硬件与非确定性时序、辅助技术/真实用户体验测试、独立 CLI/仪表盘（如用户需要）。不是本轮实现承诺。
