# Godot 4

1. 将本目录复制到独立位置，导入 `project.godot`，运行主场景。按 B 记录仅含帧间隔的基线，结束后按 Enter 记录带监视器数据的样本。场景中的圆按固定路线移动。预热 30 帧后采样 120 帧。按 Esc 可中断，60 秒超时在下一次处理回调时检查。提前退出场景会尝试保存不完整记录。
2. 文件写入 `user://`。从控制台复制实际路径，回到插件内原始 collectors/godot 目录，将两份记录另存为此目录的 `off.json` 与 `on.json`，执行下方命令。使用同一构建、设备、路线及画质。空记录须重采。
3. 接入获准项目时只复制 `capture.gd` 并挂在子 Node2D。保持 sample_ui 关闭，填写设备、版本标记、场景、路线和画质。用 `begin_capture(false)` 或 `begin_capture(true)` 主动启动，必要时调用 `stop_capture()`。完成后移除该子节点和脚本。

```sh
python ../../scripts/analyze.py off.json --compare on.json
```

用单调时钟测处理回调间隔。[Performance](https://docs.godotengine.org/en/stable/classes/class_performance.html) 中的处理及物理耗时按秒读取，监视器可能延迟刷新。零值保守标为不可用。物理步进与渲染回调并非一一对应。本适配需在目标 Godot 版本实测。

当前仅以合成帧间隔、处理耗时和缺失物理数据测试分析路径，未执行 Godot 引擎。样例按启动时视口尺寸和画质标签分组，测试时请勿调整窗口大小。

## English

Only synthetic callback, process and missing physics records have been checked. Engine runtime verification is pending. Quality includes the starting viewport dimensions. Keep the window size fixed.

Copy this folder to a scratch location. Import `project.godot` and run the scene. Press B for intervals only, then Enter after completion for intervals and monitor values. The moving circle follows the same path for 30 warmup and 120 measured frames. Escape cancels. The next process callback checks the 60-second timeout. Scene exit attempts to save an incomplete run.

The console prints the path under `user://`. Return to the original plugin collectors/godot folder and save the files there as `off.json` and `on.json` and run the command above. Keep build, device, route and quality fixed. Repeat empty runs.

For an authorized test scene, attach only `capture.gd` to a child Node2D with sample_ui disabled. Fill in all exported labels. Call `begin_capture(false)` or `begin_capture(true)`, and `stop_capture()` to interrupt. Remove the child and script after testing. Callback intervals use a monotonic clock. Process and physics monitors return seconds, may lag and need not align with render frames. Zero monitor readings are treated as unavailable. Verify with the target Godot build.
