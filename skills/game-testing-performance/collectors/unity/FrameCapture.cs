using System;
using System.Globalization;
using System.IO;
using System.Text;
using UnityEngine;
using UnityEngine.SceneManagement;
using Clock = System.Diagnostics.Stopwatch;

namespace GameTestingPerformance
{
    // Add one active instance to a Development Player scene. Inert without opt-in.
    [DisallowMultipleComponent]
    public sealed class FrameCapture : MonoBehaviour
    {
        [Serializable] sealed class Metric
        {
            public int frame;
            public string metric = "frame_interval", unit = "ms", status = "ok";
            public double value;
        }

        [Serializable] sealed class Recording
        {
            public int schema = 1;
            public string platform = "unity", version, device, build, scene, route, quality, variant;
            public int warmup;
            public bool complete;
            public Metric[] samples;
        }

        public bool quitSampleWhenDone;
        public string route = "fixed";
        int warmup, count, index, startScene, previousFrame;
        string destination;
        bool control;
        long start, previous;
        long[] ticks;
        Recording recording;

        void Awake()
        {
            enabled = false;
            if (Application.isEditor || !Debug.isDebugBuild) return;
            var args = Environment.GetCommandLineArgs();
            control = Array.IndexOf(args, "--capture-off") >= 0;
            bool capture = Array.IndexOf(args, "--capture-on") >= 0;
            if (!capture && !control) return;
            try
            {
                if (capture && control) throw new ArgumentException("Choose one capture mode");
                warmup = int.Parse(Option(args, "--warmup", "30"), CultureInfo.InvariantCulture);
                count = int.Parse(Option(args, "--frames", "240"), CultureInfo.InvariantCulture);
                if (warmup < 0 || warmup > 36000 || count < 1 || count > 36000)
                    throw new ArgumentException("warmup 0..36000, frames 1..36000");
                var scene = SceneManager.GetActiveScene();
                startScene = scene.handle;
                if (capture)
                {
                    destination = Option(args, "--record", "");
                    if (!Path.IsPathRooted(destination) || !destination.EndsWith(".json", StringComparison.OrdinalIgnoreCase)
                        || !Directory.Exists(Path.GetDirectoryName(destination)) || File.Exists(destination))
                        throw new ArgumentException("Supply a new absolute --record path ending in .json");
                    ticks = new long[count];
                    recording = new Recording {
                        version = Application.unityVersion,
                        device = SystemInfo.deviceModel + "/" + SystemInfo.processorType + "/" + SystemInfo.graphicsDeviceName,
                        build = Application.buildGUID, scene = scene.name, route = route,
                        variant = Option(args, "--variant", "A"), warmup = warmup,
                        quality = QualitySettings.GetQualityLevel() + "/" + Screen.width + "x" + Screen.height
                            + "/" + SystemInfo.graphicsDeviceType + "/vsync=" + QualitySettings.vSyncCount
                            + "/target=" + Application.targetFrameRate
                    };
                }
                index = -warmup - 1;
                enabled = true;
            }
            catch (Exception error) { Fail(error.Message); }
        }

        static string Option(string[] args, string name, string fallback)
        {
            int pos = Array.IndexOf(args, name);
            if (pos < 0) return fallback;
            if (pos + 1 == args.Length || args[pos + 1].StartsWith("--", StringComparison.Ordinal))
                throw new ArgumentException("Missing value for " + name);
            return args[pos + 1];
        }

        void Update()
        {
            if (SceneManager.GetActiveScene().handle != startScene) { Fail("Scene changed"); return; }
            if (index < -1) { index++; return; }
            if (index == -1)
            {
                start = previous = Clock.GetTimestamp();
                previousFrame = Time.frameCount;
                index = 0;
                return;
            }
            if (Time.frameCount != ++previousFrame) { Fail("Skipped Update"); return; }
            if (!control)
            {
                long now = Clock.GetTimestamp();
                ticks[index] = now - previous;
                previous = now;
            }
            if (++index < count) return;
            long finish = control ? Clock.GetTimestamp() : previous;
            enabled = false;
            double elapsed = (finish - start) * 1000.0 / Clock.Frequency;
            Debug.Log(string.Format(CultureInfo.InvariantCulture,
                "GDP mode={0} frames={1} warmup={2} mean_ms={3:F6} graphics={4} resolution={5}x{6}",
                control ? "off" : "on", count, warmup, elapsed / count,
                SystemInfo.graphicsDeviceType, Screen.width, Screen.height));
            if (!control)
            {
                try
                {
                    recording.samples = new Metric[count];
                    for (int i = 0; i < count; i++)
                        recording.samples[i] = new Metric {
                            frame = i + 1, value = ticks[i] * 1000.0 / Clock.Frequency
                        };
                    recording.complete = true;
                    string json = JsonUtility.ToJson(recording);
                    using (var file = new FileStream(destination, FileMode.CreateNew, FileAccess.Write))
                    using (var writer = new StreamWriter(file, new UTF8Encoding(false))) writer.Write(json);
                    Debug.Log("GDP saved " + destination);
                }
                catch (Exception error) { Fail(error.Message); return; }
            }
            if (quitSampleWhenDone) Application.Quit(0);
        }

        void Fail(string reason)
        {
            enabled = false;
            Debug.LogError("GDP capture failed: " + reason);
            if (quitSampleWhenDone) Application.Quit(2);
        }
    }
}
