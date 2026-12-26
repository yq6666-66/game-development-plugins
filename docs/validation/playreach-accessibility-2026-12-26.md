# PlayReach · 独立分支验证记录（2026-12-26 Asia/Shanghai）

授权：用户 20:02 明确“两个都按定稿开工”。本轮按 PlayReach v0.2 方案实施，独立 feat/playreach-accessibility；不合并、发布、改版本、删除任何分支或改游戏。

基线 main `05bddd4db3096ff1f366c4cb88d558bddcb40ba1`；执行前 GitHub 核实公开仓库主分支及 push 权限，目标分支不存在。独立克隆、基线可恢复。运行环境：Linux cloud、Python 3（具体版本见下）、无第三方运行依赖。无引擎调用，无真机，不安装宿主或插件。XAG107 当前官方正文与既有 Skill 范围已核对；不复制上游源码、图片或素材。

## 检查及实测

| 检查 | 结果及边界 |
|---|---|
| 原基线 validator + 完整单测 | PASS；40/40 tests |
| 新版 package validator | PASS；7 Skills，本地路径和入口引用 |
| 新版 distribution checker | PASS；双宿主清单/ZIP 结构，不是实际宿主运行 |
| 新版全部 unittest | PASS；67 tests，共 27 新增测试方法 + 40 既有测试（其中 ZIP 正常路径测试增加实际解包脚本运行） |
| 20 项方案矩阵 | 20 项均有对应固定测试方法；第 19 项只验证焦点/取消证据缺失标未知及 runtime_verified=false，不代表真实焦点/设备通过；多组参数化反例另有断言 |
| 样例真实 CLI | 声明单次最多一个物理控件时，door-before=BLOCKED、door-after=REACHABLE；原始输入字节不变；非法 JSON exit 2 |
| 候选 ZIP | 81 条，CRC 无错误，7 个 SKILL.md；保留两个语言参考、JSON 样例及严格允许名单中的唯一新 Python script |
| ZIP 提取后实际脚本运行 | PASS；测试从独立提取目录直接运行，样例返回 [BLOCKED, REACHABLE]，无外层 repo 依赖 |
| ZIP 可复现性 | PASS；既有测试两次打包逐字节相同 |
| 差异检查 | git diff --check 无异常 |

本地候选 ZIP SHA256：`4e435cd6d99fb70d4c55d49418789a41181608928367cc66d2bc33602753495f`。这是未发行的验证产物，未作为 GitHub Release 上传。

## 命令与复现

```sh
python3 scripts/validate_package.py
python3 scripts/build_plugin.py --check
python3 -m unittest discover -s tests -v
python3 scripts/build_plugin.py --output /tmp/playreach-candidate.zip
python3 skills/game-playloop-validation/scripts/check_reachability.py skills/game-playloop-validation/references/reachability-example.json
```

重点负例：组合两个物理控件、跨状态持有占用、顺序替代、设备限制、未知绑定、时限、保持/连击、目标相关图不完整、非等效、非确定性、循环、非法引用/版本/重复 ID/JSON overflow、分析预算、目标覆盖证据缺失、旧版本证据、原目标前后对照。修正连续保持语义：如果存在保留 hold 而填零时长，则不能据此判已知可行；新增回归测试。

检查器只评估审计者声明的有限模型；不验证证据链接内容、实际生效绑定、时序、平台布局、人机可操作性或模型是否完整真实。结果的 UNKNOWN/NOT_EVALUATED/INVALID_INPUT 不能当成 PASS；CLI exit 0 表示报告生成。实际设备/真实游戏/真实参与者/宿主调用均未测试。后续授权项目可按同任务真实输入验证、保留旧路径并观察权威状态，不能以合成断言冒充实机验收或认证。

当前版本未改发行号、安装权限、发布流程；唯一打包规则调整是增加本 Skill 明确路径脚本 allowlist，不添加任意可执行文件。
Python 3.12.16
