using System;
using System.IO;
using UnityEditor;
using UnityEditor.Build.Reporting;
using UnityEditor.SceneManagement;
using UnityEngine;
using UnityEngine.SceneManagement;

namespace GameTestingPerformance
{
    public static class BuildSample
    {
        // Run only in a fresh, disposable project.
        public static void Run()
        {
            const string path = "Assets/PerfSample.unity";
            const string output = "Build/PerfSample.exe";
            if (File.Exists(path) || Directory.Exists("Build"))
                throw new IOException("Use an empty sample project");
            var scene = EditorSceneManager.NewScene(NewSceneSetup.EmptyScene, NewSceneMode.Single);
            var camera = new GameObject("Camera").AddComponent<Camera>();
            camera.transform.position = new Vector3(0, 0, -4);
            camera.clearFlags = CameraClearFlags.SolidColor;
            camera.backgroundColor = new Color(0.08f, 0.12f, 0.2f);
            var light = new GameObject("Light").AddComponent<Light>();
            light.type = LightType.Directional;
            light.transform.rotation = Quaternion.Euler(30, -20, 0);
            var cube = new GameObject("Cube");
            cube.AddComponent<MeshFilter>().sharedMesh = Resources.GetBuiltinResource<Mesh>("Cube.fbx");
            cube.AddComponent<MeshRenderer>().sharedMaterial = AssetDatabase.GetBuiltinExtraResource<Material>("Default-Material.mat");
            if (!cube.GetComponent<MeshFilter>().sharedMesh || !cube.GetComponent<MeshRenderer>().sharedMaterial)
                throw new InvalidOperationException("Missing built-in cube or material");
            cube.AddComponent<PerfSample>();
            cube.AddComponent<FrameCapture>().quitSampleWhenDone = true;
            if (!EditorSceneManager.SaveScene(scene, path)) throw new IOException("Cannot save sample scene");
            var report = BuildPipeline.BuildPlayer(new[] { path }, output, BuildTarget.StandaloneWindows64, BuildOptions.Development);
            if (report.summary.result != BuildResult.Succeeded) throw new Exception("Sample build failed");
        }
    }
}
