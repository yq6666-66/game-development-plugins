using UnityEngine;

namespace GameTestingPerformance
{
    [DefaultExecutionOrder(-100)]
    public sealed class PerfSample : MonoBehaviour
    {
        void Awake()
        {
            QualitySettings.vSyncCount = 0;
            Application.targetFrameRate = 60;
            Application.runInBackground = true;
        }

        void Update()
        {
            transform.localRotation = Quaternion.Euler(20, Time.frameCount * 1.5f, 15);
        }
    }
}
