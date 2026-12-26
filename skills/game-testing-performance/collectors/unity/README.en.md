# Unity Development Player frame intervals

[中文](README.md)

Use a rotating cube to check the full path from sampling to [offline analysis](../../scripts/analyze.py). The collector measures elapsed milliseconds between consecutive Update calls on one component using a monotonic clock. This shows main-loop pacing. It cannot isolate CPU work, GPU work or display latency.

## Build an isolated sample

Use Unity 6 with Windows Build Support (Mono), the built-in render pipeline and the built-in JSON Serialize module (com.unity.modules.jsonserialize). Create an empty disposable project and close the editor. Run the [PowerShell build example](README.md#构建隔离样例) from this directory, adjusting the editor and empty project paths. Use a writable local location.

Copy [FrameCapture.cs](FrameCapture.cs) and [PerfSample.cs](PerfSample.cs) into Assets, and [BuildSample.cs](BuildSample.cs) into Assets/Editor. The example calls GameTestingPerformance.BuildSample.Run in batch mode to create a scene and build a Windows x64 Development Player. It stops if the target scene or Build directory exists. Only the demo disables v-sync, requests 60 FPS and rotates the cube by frame number.

## Capture and compare

Use the [PowerShell run example](README.md#运行和对照) to run the same executable twice, once per mode, with a new local output directory. Example arguments for one capture follow.

```text
PerfSample.exe -screen-fullscreen 0 -screen-width 640 -screen-height 360 -force-d3d11 -logFile D:\Scratch\on.log --capture-on --warmup 30 --frames 240 --record D:\Scratch\on.json --variant A
python ../../scripts/analyze.py D:\Scratch\on.json --budget-ms 16.7
```

Use --capture-off for the control. Both modes log the mean interval under GDP mode= and finish automatically in the demo. Control mode times the entire window without collecting individual samples. Capture mode writes the JSON after timing. The collector stays inactive until explicitly enabled. Warmup accepts 0 to 36000 frames, sampling accepts 1 to 36000 intervals. Frame 1 denotes the first full interval after warmup. Alternate modes on the same device, route, resolution and settings. Inspect player logs. A frame cap, background load and scheduling can mask or exaggerate overhead.

## Integrate with permission

Copy only FrameCapture.cs into an authorized project. Attach one active instance in a single scene, set a descriptive route and leave quitSampleWhenDone disabled. Build a Development Player and pass the capture options above. The collector stays inactive in the editor and release builds. Drive the route yourself. Discard interrupted runs and scene changes. Use a separate run for each route.

Choose a new absolute JSON path in an existing local directory. Files include hardware model, CPU, GPU, engine and build identifiers, scene, route and quality settings. Review before sharing. The collector refuses to overwrite files. Analyze only complete JSON records. Choose distinct variant labels for a single changed condition and report different build IDs separately.

## Validation

Unity 6000.3.28f1, Windows x64 Mono Development Player, Direct3D 11, 640×360. Two off/on/on/off sequences completed with 30 warmup frames and 240 intervals per run. The first enabled run logged a Graphics Ring Buffer warning. A second sequence under the same conditions had no such warning. Mean intervals were 16.6663, 16.7222, 16.7046 and 16.6696 ms on the repeat. Both repeat captures yielded 480 valid intervals combined, with respective P95 values of 16.8087 and 16.7387 ms. This exercises the sample and reader only. Other games, versions and devices remain untested.
