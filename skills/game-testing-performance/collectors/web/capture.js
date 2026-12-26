/* One visible run at a time. draw must be synchronous and own no timer query. */
async function measureFrames({gl, draw, details, frames = 120, warmup = 30,
                              profile = true, signal, timeoutMs = 30000}) {
  if (!Number.isInteger(frames) || frames < 1 || frames > 10000 ||
      !Number.isInteger(warmup) || warmup < 0 || warmup > 10000 ||
      !Number.isFinite(timeoutMs) || timeoutMs < 1 || timeoutMs > 300000)
    throw new RangeError("Invalid capture limits");
  const out = {...details, schema: 1, platform: "web", warmup,
               profile, complete: false, samples: []};
  const ext = profile && gl && gl.createQuery && gl.getExtension("EXT_disjoint_timer_query_webgl2");
  const lost = () => gl && gl.isContextLost();
  let pending = null;
  function poll(ending) {
    if (!pending) return;
    const {query, sample} = pending;
    if (lost()) sample.status = "lost";
    else if (gl.getParameter(ext.GPU_DISJOINT_EXT)) sample.status = "invalid";
    else if (gl.getQueryParameter(query, gl.QUERY_RESULT_AVAILABLE)) {
      sample.value = gl.getQueryParameter(query, gl.QUERY_RESULT);
      sample.status = "ok";
    } else if (!ending) return;
    gl.deleteQuery(query);
    pending = null;
  }

  return new Promise((resolve, reject) => {
    let previous, id, count = -warmup, done = false;
    const cancel = () => end("cancelled");
    const visibility = () => { if (document.hidden) end("hidden"); };
    const timer = setTimeout(() => end("timeout"), timeoutMs);
    function end(reason, error) {
      if (done) return;
      done = true;
      cancelAnimationFrame(id);
      clearTimeout(timer);
      signal?.removeEventListener("abort", cancel);
      document.removeEventListener("visibilitychange", visibility);
      poll(true);
      out.complete = !reason;
      if (reason) out.reason = reason;
      if (error) reject(error);
      else resolve(out);
    }
    function step(now) {
      try {
        if (document.hidden) return end("hidden");
        if (lost()) return end("context lost");
        poll(false);
        if (count === frames) return end();
        if (count < 0 || previous === undefined) {
          if (count < 0) draw(count++);
        } else {
          const frame = ++count;
          out.samples.push({frame, metric: "frame_interval", unit: "ms",
                            status: "ok", value: now - previous});
          if (profile) {
            const sample = {frame, metric: "gpu_section", unit: "ns", status: "unavailable"};
            out.samples.push(sample);
            let query;
            if (ext && !pending && !gl.getQuery(ext.TIME_ELAPSED_EXT, gl.CURRENT_QUERY)) {
              gl.getParameter(ext.GPU_DISJOINT_EXT); // clear stale state before our window
              query = gl.createQuery();
              if (query) {
                sample.status = "pending";
                gl.beginQuery(ext.TIME_ELAPSED_EXT, query);
                pending = {query, sample};
              }
            }
            let elapsed;
            const start = performance.now();
            try { draw(frame); elapsed = performance.now() - start; }
            finally { if (query) gl.endQuery(ext.TIME_ELAPSED_EXT); }
            out.samples.push({frame, metric: "cpu_submit", unit: "ms",
                              status: "ok", value: elapsed});
          } else draw(frame);
        }
        previous = now;
        if (!done) id = requestAnimationFrame(step);
      } catch (error) { end("draw failed", error); }
    }
    if (signal?.aborted) return cancel();
    signal?.addEventListener("abort", cancel);
    document.addEventListener("visibilitychange", visibility);
    id = requestAnimationFrame(step);
  });
}
