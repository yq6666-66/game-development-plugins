# Web / WebGL 2

1. 从独立目录打开 `sample.html`。需要 WebGL 2。把设备标签改为本机匿名标识，保持浏览器窗口可见。在同一屏幕和刷新率下点「基线」，完成后点「保存」，再点「采集」并另存。两次均预热 30 帧、采样 120 帧。基线仅记帧间隔，用来估计附加测量的开销。
2. 文件保存在浏览器下载位置。将两份文件放到本目录，运行下方命令。对照同一指标及样本数。样例只是变色画布，不能证明实际游戏性能。点击「停止」、隐藏页面、丢失上下文或超过 30 秒时标记不完整。零样本须重采。
3. 接入已授权测试页时，引入 `capture.js`，用下例替换一次测试循环。暂停原有动画循环，提供同步绘制函数，只在自己独占计时查询时启用 GPU 计时。结束后恢复原循环并移除脚本。无 WebGL 时可传 `gl: null`，GPU 标为不可用。

```sh
python ../../scripts/analyze.py web-off.json --compare web-on.json --budget-ms 16.7
```

```js
const controller = new AbortController();
// Connect your stop button to controller.abort().
const result = await measureFrames({
  gl, draw: frame => drawScene(frame), frames: 120, warmup: 30,
  signal: controller.signal, profile: true,
  details: { version: navigator.userAgent, build: "demo-1", device: "machine-A",
             scene: "road", route: "turn", quality: "high", variant: "on" }
});
// Export JSON.stringify(result) locally. See sample.html for a download link.
```

帧间隔来自相邻动画帧回调。CPU 数据是绘制函数耗时。GPU 数据仅覆盖包围区段。查询逐个异步回收，结果按发起帧归档。无扩展或已有查询占用时为 unavailable，窗口失效为 invalid，结束时还未返回为 pending，丢失上下文为 lost。无有效结果时无法定位 GPU 瓶颈。

## English

Open `sample.html` in a visible WebGL 2 browser. Set a device alias, run Off, save, then run On and save. Both runs warm up for 30 frames and record 120 frames on the same display. Off measures callback intervals only. Put both downloads here and run the command above to compare instrumentation costs in the color-clear sample. The numbers do not estimate game performance.

For an authorized test page, load `capture.js`, suspend the existing loop and supply a synchronous draw function as above. Pass null for a non-WebGL context. Use one owner for GPU timer queries. Resume the original loop and remove the script when finished. Stop, hidden pages, context loss and the 30-second timeout mark runs incomplete. Repeat empty runs.

A callback interval measures pacing, CPU time covers the draw call, and GPU timing covers only the queried section. One asynchronous query is associated with its issuing frame. Missing or busy timers are unavailable, disjoint windows invalid, outstanding results pending, lost contexts lost. Do not infer a GPU bottleneck from missing samples.

[Frame callbacks](https://developer.mozilla.org/en-US/docs/Web/API/Window/requestAnimationFrame) · [GPU queries](https://developer.mozilla.org/en-US/docs/Web/API/EXT_disjoint_timer_query)
