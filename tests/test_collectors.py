"""Portable collector tests. Synthetic data never establishes engine acceptance."""
import importlib.util
from pathlib import Path
import shutil
import subprocess
import tempfile
import unittest
from unittest.mock import patch

SKILL = Path(__file__).resolve().parents[1] / "skills" / "game-testing-performance"
ROOT = SKILL / "collectors"


def module(name, path):
    spec = importlib.util.spec_from_file_location(name, path)
    obj = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(obj)
    return obj


ue = module("ue_import", ROOT / "unreal/capture.py")
analyzer = module("perf_analysis", SKILL / "scripts/analyze.py")
INFO = dict(device="demo", build="test", scene="demo", variant="A",
            version="test", route="path", quality="low")


class CollectorTests(unittest.TestCase):
    def test_import(self):
        data = ue.convert(ROOT / "unreal/sample.csv", INFO, ue.COLUMNS, expected=3)
        self.assertTrue(data["complete"])
        analyzer.summarize(data)
        self.assertEqual([i["status"] for i in data["samples"] if i["metric"] == "gpu_frame"],
                         ["ok", "unavailable", "unavailable"])

    def test_input_errors(self):
        with tempfile.TemporaryDirectory() as d:
            p = Path(d) / "run.csv"
            for raw in ("", "FrameTime\n", "GPUFrameTime\n1", "FrameTime,FrameTime\n1,1",
                        "FrameTime,Other\n20"):
                p.write_text(raw, encoding="utf8")
                with self.assertRaises(ValueError):
                    ue.convert(p, INFO, ue.COLUMNS)
            p.write_text("FrameTime\nNaN\n-3\n", encoding="utf8")
            data = ue.convert(p, INFO, ue.COLUMNS, expected=3)
            self.assertFalse(data["complete"])
            self.assertEqual([s["status"] for s in data["samples"]], ["invalid"] * 2)

    def test_only_new_output(self):
        with tempfile.TemporaryDirectory() as d, patch.object(ue.subprocess, "Popen") as start:
            directory = Path(d)
            exe = directory / "test.exe"
            exe.touch()
            (directory / "old.csv").touch()
            start.return_value.poll.return_value = 0
            start.return_value.returncode = 0
            with self.assertRaisesRegex(ValueError, "No new"):
                ue.capture(exe, directory, 42, 1)
            self.assertEqual(start.call_args.args[0], [str(exe.resolve()), "-csvCaptureFrames=42"])
            def exit_game():
                (directory / "a.csv").touch()
                (directory / "b.csv").touch()
                return 0
            start.return_value.poll.side_effect = exit_game
            with self.assertRaises(ValueError):
                ue.capture(exe, directory, 42, 1)

    def test_godot_simulated_record(self):
        data = dict(INFO, platform="godot", warmup=30, schema=1, complete=True,
                    samples=[dict(frame=1, metric="frame_interval", unit="us", status="ok", value=16000),
                             dict(frame=1, metric="process", unit="s", status="ok", value=0.004),
                             dict(frame=1, metric="physics", unit="s", status="unavailable")])
        self.assertIn("process", analyzer.summarize(data)["metrics"])
        self.assertIn('path="res://capture.gd"', (ROOT / "godot/sample.tscn").read_text())

    @unittest.skipUnless(shutil.which("node"), "Node unavailable")
    def test_web_mocked_gpu(self):
        source = (ROOT / "web/capture.js").read_text(encoding="utf8")
        mock = """
const assert = require('assert');
global.document = {hidden:false, addEventListener(){}, removeEventListener(){}};
let now = 0;
global.requestAnimationFrame = f => setImmediate(() => f(now += 16));
global.cancelAnimationFrame = clearImmediate;
async function test(mode) {
  let count = 0, removed = 0;
  const gl = {
    getExtension:()=>mode==="missing"?null:{GPU_DISJOINT_EXT:1, TIME_ELAPSED_EXT:2},
    isContextLost:()=>mode==="lost" && count===1,
    createQuery:()=>({}), getQuery:()=>null, getParameter:()=>mode==="bad" && count===1,
    getQueryParameter:(q,k)=>k===3?mode!=="pending":1234,
    QUERY_RESULT_AVAILABLE:3, QUERY_RESULT:4,
    beginQuery(){}, endQuery(){}, deleteQuery(){removed++}
  };
  const result = await measureFrames({gl, frames:1, warmup:0, draw(){count++}});
  const gpu = result.samples.find(s=>s.metric==="gpu_section");
  assert.equal(gpu.status, ({missing:'unavailable',bad:'invalid'})[mode] || mode);
  assert.equal(gpu.frame,1);
  assert.equal(removed,mode==="missing"?0:1);
  assert.equal(result.complete,mode!=="lost");
  if(mode==="ok") assert.equal(gpu.value,1234);
}
(async()=>{for (const m of ['missing','bad','pending','lost','ok']) await test(m)})()
.catch(e=>{console.error(e);process.exitCode=1});
"""
        subprocess.run(["node", "-e", source + "\n" + mock], check=True, timeout=12)
