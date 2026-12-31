# Phase 6 | Offline vision adapter

Run from the project root with the local Phase 4 checkpoint.

```powershell
.\.venv\Scripts\python.exe -m integration.demo_cv
.\.venv\Scripts\python.exe -m unittest discover -s tests
```

[Example input](integration/mock_frame.json) represents one complete mock frame.
The model selected LEFT in this example. No command is sent to hardware.

- Lane centers are 0 (left), 1 (center), 2 (right). Vehicle x may be halfway
  between lanes during a turn. target_lane is the controller's current goal.
- Vehicle y is progress along the 40-unit route, speed is 0.5 or 1 per tick,
  and step counts completed ticks in a 60-tick episode. These fields require
  state tracking outside the detector.
- Distance is signed longitudinal center separation, positive ahead.
  All dimensions are simulation units. The larger dimension approximates a
  square, assigned to one lane. The nearest visible center per lane is used.
- Severity and confidence range from zero to one. Confidence is validated
  only. The trained network has no confidence input or threshold.
- An empty list means a valid frame with no detections. A missing list raises
  ValueError. Do not represent unavailable camera data as an empty list.
- The 20 float32 values follow the Phase 2 contract. Tests compare them
  directly with RoadEnv observations on 50 seeded simulated roads.

Pending team input: actual sample frames, units, distance reference, lane mapping,
vehicle telemetry, confidence policy, timestamps and calibration. No camera,
pixel conversion, multi-lane hazard handling or physical control is implemented.
