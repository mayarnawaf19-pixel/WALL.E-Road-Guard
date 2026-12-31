# Phase 6 | Portable Phase 4 DQN inference

The three local files in esp32/ form a C++11 inference library. Copy all
three together. The generated model_weights.h stays local like phase4.zip.
No Arduino sketch, hardware connection, or sensor conversion is included.

From the repository root, generate weights only if the header is absent.
The exporter requires the original local checkpoint and refuses to overwrite.

```powershell
.\.venv\Scripts\python.exe -m deployment.export_model
.\.venv\Scripts\python.exe -m deployment.verify_model
```

Verification needs g++ on PATH. On Windows with MinGW 6.3, 7,934 observations
from 200 Phase 4 policy trips (seeds 50000-50199, alternating standard and
variable layouts) gave zero action mismatches and max absolute Q error
0.00006104 versus batched PyTorch. This measures conversion fidelity only.

## Contract

Call road_rl::predict(obs, 20) with a normalized float array. The result
contains q[4] and action. Codes are 0 forward, 1 left, 2 right, 3 slow.
Invalid (-1) means no prediction. Discard it. The library checks length,
null and numeric range only. The caller must check state consistency and freshness.

- 0-4: lateral x / 2, speed (0.5 or 1), target lane / 2, 1 - y / 40,
  1 - step / 60. Lane centers are 0, 1, 2. Coordinates use simulation units.
- 5-9 left, 10-14 center, 15-19 right. Each group describes the nearest
  visible hazard: presence, nonnegative front gap / 12, square side,
  severity, obstacle flag (0 pothole, 1 obstacle). Empty is [0,1,0,0,0].
  Unknown data must not be encoded as empty. See integration/cv_interface.py.

The online network uses 5,764 float32 parameters (23,056 bytes) and two
64-float hidden buffers (512 bytes). These figures exclude runtime, stack
overhead and application code. Board build, precision, latency, and memory
remain unverified. No physical control or real-world safety claims.
