# 06 合规与安全
仓库原有 MIT 仅覆盖原创成果。Xbox 官方 XAG 107（2026-12-07 更新，2026-12-26 阅读正文，未看图/运行）来源：https://docs.xbox.com/build/game-principles/accessibility/xag-deep-dives/xag-107-input ；中文 https://docs.xbox.com/zh-CN/build/game-principles/accessibility/xag-deep-dives/xag-107-input ；旧站已归档，不误作最新指南。界面导航参考 XAG112 https://docs.xbox.com/build/game-principles/accessibility/xag-deep-dives/xag-112-ui-navigation 。只自行归纳和链接，非复制指南、图或样例代码。来源版本和许可置入 PROVENANCE/来源。
V1 不联网、不上传输入资产、玩家设置、回放或个人健康数据；合成数据使用原创非真实玩家。用户输入本地处理，不收集遥测、不执行外部脚本、不读取无关文件、不写入游戏配置、不建独立应用或付费。
约束数据非医学评价；不声称符合全 XAG、法定无障碍或适配所有障碍。真实参与者验证需自愿、最小化数据，匿名报告。不能仅凭改键选项存在就结论可达；不可用替代只建议，不自动禁用玩法/替玩家操作。

### 数据及解析安全
只处理显式输入 JSON 的普通类型；拒绝重复 ID、无效引用、非有限数字、非正 time/cap 值、不支持 schema 版本、过大文件/图状态/边数、非 UTF-8，拒绝任意表达式执行和脚本。缺失信息与非法数据分开；缺条件值产生 UNKNOWN，非法结构产生错误。
JSON 结果中的文件/代码证据只用项目相对路径和已公开源链接，不把私人仓库或设备、用户画像、健康状况传出。外部资料只转述可用原则，不将第三方样例或其许可证纳入自己的 MIT。真实测试另获用户授权，在隔离副本执行。个人参与者可自行停止；不得声称经过无障碍认证。
