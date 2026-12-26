# Unity 开发版帧间隔采集

[English](README.en.md)

用独立旋转方块样例验证从采集到[离线分析](../../scripts/analyze.py)的流程。采集器在 Windows Development Player 中记录同一组件连续两次 Update 的单调时钟间隔，单位为毫秒。它衡量主循环节奏，无法单独定位 GPU、CPU 或显示延迟。

## 构建隔离样例

使用 Unity 6、Windows Build Support（Mono）及内置渲染管线。新建一个空白的临时工程，包含内置 JSON Serialize 模块（com.unity.modules.jsonserialize），关闭编辑器。以下 PowerShell 示例在当前说明所在目录执行。把前两个路径改为本机编辑器和临时工程，输出目录须是本地可写路径。使用独立目录，避免选中正在开发的游戏。

```powershell
$editor = 'D:\unityhub\6000.3.28f1\Editor\Unity.exe'
$project = 'D:\Scratch\UnityPerf'
New-Item -ItemType Directory -Force "$project\Assets\Editor" | Out-Null
Copy-Item .\FrameCapture.cs,.\PerfSample.cs "$project\Assets\"
Copy-Item .\BuildSample.cs "$project\Assets\Editor\"
$build = Start-Process -FilePath $editor -WindowStyle Hidden -Wait -PassThru -ArgumentList "-batchmode -nographics -quit -projectPath `"$project`" -executeMethod GameTestingPerformance.BuildSample.Run -logFile `"$project\build.log`""
if ($build.ExitCode -ne 0) { throw "See $project\build.log" }
```

[BuildSample.cs](BuildSample.cs) 创建场景和 Windows x64 开发版，若已存在同名场景或 Build 目录会停止。[PerfSample.cs](PerfSample.cs) 只在样例中关闭垂直同步，指定目标 60 FPS 并按帧旋转方块。

## 运行和对照

```powershell
$player = "$project\Build\PerfSample.exe"
$run = Join-Path $project ([guid]::NewGuid().ToString())
New-Item -ItemType Directory $run | Out-Null
foreach ($mode in 'off','on') {
    $p = Start-Process -FilePath $player -WindowStyle Hidden -Wait -PassThru -ArgumentList "-screen-fullscreen 0 -screen-width 640 -screen-height 360 -force-d3d11 -logFile `"$run\$mode.log`" --capture-$mode --warmup 30 --frames 240 --record `"$run\$mode.json`" --variant A"
    if ($p.ExitCode -ne 0) { throw "See $run\$mode.log" }
    Select-String -Path "$run\$mode.log" -Pattern 'GDP mode='
}
python ../../scripts/analyze.py "$run\on.json" --budget-ms 16.7
```

两种模式都按目标帧数结束并将平均值写入日志。关闭采集只计整个区间，开启后逐帧记录并在结束计时后写 JSON。没有启用参数时组件保持休眠。预热允许 0 至 36000 帧，采样允许 1 至 36000 帧，帧序号从预热后第一个完整间隔开始。对照时固定设备、画质、分辨率和路线，交错开关，检查日志中的异常。限帧、系统调度和后台负载会影响观测，均值差不能直接当作固定成本。

## 在获准的项目中使用

只复制 [FrameCapture.cs](FrameCapture.cs)，在单个场景挂载一个活动实例，设置可识别的 route，保持 quitSampleWhenDone 关闭。配置完成后构建开发版，照上例传入采集参数。编辑器及非开发版不采集。采集器不会自动驾驶游戏。若切换活动场景、采集中断或应用退出，舍弃该轮。不要将菜单和关卡混成一条测试路线。

使用本地现有目录下的新绝对 JSON 路径。文件包含设备型号、CPU、GPU、引擎与构建标识、场景、路线和画质信息，分享前检查内容。已有文件不会被覆盖。日志只用于核对，分析器读取成功写出的 JSON。实际改动前后用不同 variant 标明唯一变量；构建标识不同的结果单独报告。

## 验证记录

Unity 6000.3.28f1，Windows x64 Mono Development Player，Direct3D 11，640×360。每轮预热 30 帧，随后测量 240 个间隔。两组关、开、开、关均完成，首组第一次开启出现 Graphics Ring Buffer 警告。相同条件复测未再出现该警告，四次平均间隔依次为 16.6663、16.7222、16.7046、16.6696 ms。两份复测 JSON 合计 480 个有效样本，P95 分别为 16.8087、16.7387 ms。只验证了样例采集与数据读取，未验证其他游戏、引擎版本或目标设备。
