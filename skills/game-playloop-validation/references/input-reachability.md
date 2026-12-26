# PlayReach：声明任务图内的操作可达性

[English](input-reachability.en.md) · [原创双路径数据样例](reachability-example.json) · [可选本地检查器](../scripts/check_reachability.py)

适用：用户要求审计单手、单控件、仅数字输入、不能长按或不能快速连击等**明确约束**下的必要任务。输入限制不是医学/残障判断，也不等于所有单手游玩家的能力。先读项目约定、真实输入和场景、正常操作与状态规则；仅诊断时不改游戏、不运行引擎。现有 [输入语义](input-text-evidence.md)、[重绑恢复](rebinding-recovery.md)、[焦点与输入隔离](ui-input-isolation.md) 各有职责，本参考只补跨动作任务链。可手工使用表格，不必运行检查器。

## 审计工作表

1. 写出当前构建版本、场景/模式、声明起点和目标（必要或可选）；起点可假定为已到达的测试状态，但不能因此宣称进入该状态的路径已覆盖。先涵盖实际设置入口、启动、关键玩法及取消/退出中与任务有关的部分。
2. 指定 profile：允许的设备/物理控件，并发物理资源上限、允许持续时间、最小重复间隔、是否允许精确指针。未知必须独立记录；不能以个人诊断代填限制。
3. 从真实有效绑定、规则及状态来源填表。组合的全部条件为 AND，替代为 OR；同键别名使用一个物理 ID，互斥动作仍需由真实 guard 判断。跨动作保留的 held、焦点、上下文、影响后继的任务事实和时间阶段写入状态；不把按键单独可用误认为任务可达。
4. 对每个目标、profile 判断已知路径（明确执行和结果的边）及可能路径（包括未知边）。图内 R 需要已知见证；B 需要目标相关图完整且可能图穷尽；U 表示证据/状态/时间等不完整或潜在路径未确认；无目标为 N。R 不承诺没有其他障碍；B 不代表所有玩家或游戏模式被阻断。
5. 建议替代时先查功能等效性，例如组合改为点选再确认、独立数字输入、toggle 或调整时限。确保配置入口也实际可达，并检查旧输入、资源/奖励、计时、取消、焦点恢复、多人公平。需要改变玩法应先取得项目授权；无运行证据时仍是候选。

| 记录 | 必须说明 |
| --- | --- |
| 范围 | 构建/场景/模式、起点、具体成功状态、必要或可选目标 |
| profile | 设备、并发、保持、重复、精确输入；未知值 |
| 行为边 | 起止状态、动作 ID、OR 候选、动作期间全部占用、输入 guard、确定性、目标等效性、证据 |
| 完整性 | 是否所有与目标相关路径（含替代）都已覆盖、对应证据 |
| 结果 | 已知见证/可能路径、阻断前沿及原因、未知/未评估范围 |
| 复验 | 实际输入、权威状态/反馈、前后同任务和原路径回归、设备及用户范围 |

## 可选检查器：仅静态有限图

Python 3.9+，标准库，无联网或安装动作。传入自己声明且有权限检查的 JSON 文件，只读，stdout JSON，按需保存输出；不执行来源链接，不导入引擎文件，不自动构图。

```sh
python3 scripts/check_reachability.py references/reachability-example.json
python3 scripts/check_reachability.py references/reachability-example.json --profile single-control
```

命令在 **game-playloop-validation 技能目录**中运行。样例是同场景的两个独立目标抽象（原组合开门和候选顺序开门），非真实游戏；约束为单次最多一个物理控件。预期 door-before=BLOCKED；door-after=REACHABLE。另行正常 profile 比较应在真实游戏获准后验证。

契约：`schema_version=1`。scenario 给 id/build_ref/scene/mode/start_state_id/targets；每目标有 success_state_ids、required、graph_complete、coverage_basis。evidence 行用稳定 id、build_ref、source_ref（项目内相对路径或公开 HTTPS）、evidence_type。证据由审计者核对，脚本不打开对应文件/链接；build_ref 必须一致。controls 行定义物理 id 与 device_id；profiles 允许设备（列表或明确 unlimited）、max_simultaneous_controls、max_hold_ms、min_repeat_interval_ms、allow_precise_pointer；null/遗漏为未知（最小重复间隔用数值或 null，而非 unlimited）。actions 需证据引用。states 用 id/context/focus/time_phase/held_control_ids/abstract_facts/complete/evidence_ref 描述全部相关有限状态；已知 complete 应有确定的上下文、焦点、时相、占用和当前版本证据。transitions 含 from/to/action_id/alternatives；候选含 controls_during、hold_ms（跨本边及前序已持续的最大连续保持时长；仅无相关保持时填 0）、repeat_windows_ms（无连击为 []，否则各相邻输入的允许 [min,max] 毫秒窗）、precise_pointer_required、guard、deterministic、equivalent_target_ids（目标→true/false/null）和 evidence_ref。单边内部动作占用以 source held 与 controls_during 并集，后继 held 必须来自已占用集合。分阶段释放、切换、持续动作必须显式拆分状态和边，否则 UNKNOWN。禁止从一次按键表猜测状态、时限、等效性；若随机/非确定结果不保证任务达成，该候选未知。缺字段或来源可能导致未知；结构非法拒绝。固定有限图搜索不模拟真实时钟、键盘物理可达、焦点管理或游戏判定。

JSON status: REACHABLE / BLOCKED / UNKNOWN（每目标）；没有 profile 或目标 NOT_EVALUATED；非法输入 INVALID_INPUT，工具故障 TOOL_ERROR。exit 0 只代表报告完成，不能当作目标通过；2 非法输入，3 工具故障。预算耗尽未知；过大输入明确拒绝。见证、可能路径、边原因和未知候选计数独立输出，阻断前沿至多显示100条并标截断。数量限制（输入 2MB、列表最多 10000、候选最多 50000、profile×target≤100 且候选综合预算≤250000、搜索≤250000 边检查）是检查器资源门槛，不是游戏验收阈值。不要填伪事实来绕过拒绝。

## 证据和来源

检查器只是对显式声明图的逻辑分析，不等于实际游戏/宿主/设备/玩家验证、不提供无障碍认证。记录静态结果、合成测试、虚拟输入、编辑器、构建、实际设备、真实用户各自的范围与缺口。原始源、用户数据不上传；具体游戏改动另需授权。

Xbox [Accessibility Guideline 107: Input](https://docs.xbox.com/build/game-principles/accessibility/xag-deep-dives/xag-107-input)，2026-12-07 更新，2026-12-26 阅读正文：替代输入、单次按键、组合、持续和快速输入等设计方向。旧 Microsoft Learn 页面为归档；不将指南当自动合规证明。另参见官方 [XAG 112 UI navigation](https://docs.xbox.com/build/game-principles/accessibility/xag-deep-dives/xag-112-ui-navigation) 的导航范围，作为补充线索。没有执行上游示例或复刻其内容；状态图/三值检查器和示例独立编写。
