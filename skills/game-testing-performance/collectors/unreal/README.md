# Unreal Engine 5 · CSV Profiler

先在本目录使用 Python 3.9+ 验证导入。以下为三帧合成数据，不代表 UE 实跑。输出路径必须未被占用。

```sh
python capture.py --csv sample.csv --frames 3 --version demo --device pc1 --build synthetic --scene startup --route boot --quality high --variant A --out demo.json
python ../../scripts/analyze.py demo.json
```

自动采集只用于已授权、可启用 CSV Profiler 的独立开发构建。先确认目标版本支持 [CSV 启动参数](https://dev.epicgames.com/documentation/en-us/unreal-engine/unreal-engine-command-line-arguments-reference)，关闭 CSV 压缩并核对本机输出目录。替换示例路径、版本与标签，使用已有的专用目录，避免同时跑其他采集。

```sh
python capture.py --exe "D:/Test/Game.exe" --directory "D:/Test/Game/Saved/Profiling/CSV" --frames 300 --version 5.5 --device pc1 --build dev1 --scene startup --route boot --quality high --variant A --out startup.json
python ../../scripts/analyze.py startup.json
```

工具用 `-csvCaptureFrames=300` 启动构建，从启动开始计数，无预热。达到帧数后引擎停止采集。等待写盘完毕后正常退出游戏，工具只读取启动后新增的唯一 CSV。无文件、多个文件、构建异常、180 秒超时会报告错误。Ctrl+C 可停止等待，需自行关闭游戏。采集过程不安装插件或更改项目。保留原始 CSV 供复核，移除工具目录即可撤出。

默认匹配样例的毫秒列名。先核对实际表头和单位。若帧耗时列为 FrameMs，可用 `--column frame_interval=FrameMs`，其他可映射指标为 game_thread、render_thread、gpu_frame。统一时间单位用 `--unit ms`、`us`、`ns` 或 `s`。混合单位先分别换算。缺少帧时间列时拒绝导入，其他缺列列在 missing_columns。空值或零记不可用，负数及非数值记无效。行数不符保留不完整记录。对比限于同条件冷启动，稳定运行阶段应另取同区段记录。

## English

Run the first commands with Python 3.9+ in this folder for a synthetic three-frame import. Use a fresh output filename. To capture, supply an authorized standalone development executable supporting CSV Profiler, uncompressed CSV and an existing dedicated output directory. Adjust all labels and paths in the second example. Verify argument support in your engine build.

The launcher captures from startup with no warmup. Let the engine reach the requested count and finish writing, then quit the game normally. Only one new CSV is accepted after a clean exit. Missing or ambiguous files, failed exits and the 180-second timeout raise an error. Ctrl+C cancels waiting. Close the game yourself. Keep raw evidence locally and remove the tool directory when done. No project installation is required.

Check timing names and units before import. Defaults match sample.csv in milliseconds. Use `--column frame_interval=FrameMs` or remap game_thread, render_thread and gpu_frame similarly. Select a single unit with `--unit` (ms, us, ns, s). Normalize mixed units first. Frame time is required. Inspect missing_columns for optional metrics. Empty or zero values are unavailable, negatives and malformed values invalid. A frame count mismatch saves an incomplete run. Compare like-for-like startup captures separately from warmed gameplay.

[CSV Profiler background, UE 4.27](https://dev.epicgames.com/documentation/en-us/unreal-engine/csv-profiler?application_version=4.27)
