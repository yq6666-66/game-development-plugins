# 数据约定 / Data contract

UTF-8 JSON，最大 32 MiB，1–200000 行样本。示例见 [A](../examples/a.json)。Use UTF-8 JSON with at most 32 MiB and 1–200000 sample rows. Use anonymized labels. Keep raw captures outside the plugin.

| Field | 含义 / Meaning |
|---|---|
| schema, complete | 1，是否正常结束 / integer 1 and completion boolean |
| platform, version, device, build | 平台、引擎版本、设备与后端、构建标签 / runtime and environment strings |
| scene, route, quality, warmup | 场景、路线、画质（含分辨率及限帧）、预热帧数 / three labels and integer warm-up count |
| variant | 唯一改变的条件 / label for the single changed factor |
| samples | 每个 frame 与 metric 组合唯一 / unique pairs of nonnegative frame ID and metric |
| metric | frame_interval, cpu_frame, gpu_frame, cpu_submit, gpu_section, process, physics, game_thread, render_thread |
| unit, value | s, ms, us, ns；有效时须给非负数 / nonnegative numeric time for valid rows |
| status | ok, unavailable, invalid, pending, lost |

只输入已排除预热的样本。每个区段使用一致边界，按发起帧归档。不可用项保留原因，不能填零。无效帧间隔不进入统计。分位数按升序取向上取整的排名，P95 至少 20 个、P99 至少 100 个有效样本。这是报告门槛，不能证明统计显著性。

Exclude warm-up before export. Match timing scopes and original frame IDs. Missing times are excluded. Nearest-rank P95 requires 20 valid values and P99 requires 100. These thresholds do not establish significance. A/B requires completed runs, matching environment fields and distinct variants. Verify labels reflect real conditions. Compare shared metrics with at least 20 valid rows each. Deltas are B minus A in ms. Frame intervals do not measure end-to-end latency.

命令追加 `--json` 输出结构化结果，默认输出 Markdown。退出码 0 表示分析完成，仍需读取 blockers 和 omitted。退出码 2 表示输入或参数错误。Use `--budget-ms` for a project-specific frame interval threshold. Exit 0 means processed, including blocked comparisons. Exit 2 indicates invalid input.
