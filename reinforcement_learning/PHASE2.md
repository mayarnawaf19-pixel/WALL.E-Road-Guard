# Phase 2 — Gymnasium road

From the project root in PowerShell, choose a command below.

```powershell
# Animate straight and hand-scripted trips on the same road
.\.venv\Scripts\python.exe -m evaluation.visualize
# Run a reproducible random policy on a generated road
.\.venv\Scripts\python.exe -m evaluation.visualize --random --seed 7
# Save a static trajectory without opening a window
.\.venv\Scripts\python.exe -m evaluation.visualize --save results/plots/example.png
# Check Gymnasium compatibility, dynamics and random rollouts
.\.venv\Scripts\python.exe -m unittest discover -s tests -v
```

![Straight and scripted trajectories](results/plots/phase2.png)

The scripted driver knows when to turn on this specific road. Neither example
uses learning. The plot stretches the lateral axis for readability.

## Environment contract

- reset(seed=...) returns observation and info. Pass options={"hazards": [...]}
  with Hazard objects to override generation. Lane centers are 0, 1 and 2.
  Generated roads have one square hazard every eight units so there is room
  to change lanes. Custom scenarios can be impassable.
- step(action) returns observation, reward, terminated, truncated and info.
  info contains event and the number of hazards cleared on this tick.
- 0 drives forward, 1 starts a left turn, 2 starts a right turn, 3 slows
  to half speed for one tick. Other actions restore full speed (one unit).
  A turn takes two ticks. Steering during the second tick is ignored.
  Requesting a lane outside the road ends the trip at the edge lane.
- The 20 float32 inputs start with normalized lateral position, speed,
  target lane, distance remaining and time remaining. Each lane from left
  to right adds presence, front gap divided by 12, square side, severity
  and obstacle flag. Empty lanes use [0,1,0,0,0]. Only the nearest hazard
  per lane within 12 units is represented. This limited view can hide later
  hazards. Units are abstract and require calibration before CV integration.
- Normal reward is distance advanced minus 0.05 per tick and 0.2 per new turn.
  Clearing a hazard adds 10 once. Finishing at 40 adds 50. Failure replaces
  the tick reward with -100 for obstacle or road exit, or -30 minus 40 times
  severity for potholes. Contact counts as a collision. The simulation ends
  on the collision tick and displays the end-of-tick position.
- Finish and failures terminate. The default 60-tick limit truncates unfinished trips.
  Call reset before stepping again. No hardware or training is involved.
