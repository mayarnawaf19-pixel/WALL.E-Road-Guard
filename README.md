# WALL.E Road Guard

A university robotics and deep-learning prototype for detecting road potholes and manholes, recording road hazards, and evaluating navigation decisions in simulation.

## Repository status

This is an initial source release of the Webots simulation and dashboard. The separate real-road YOLO training workspace and reinforcement-learning handover are not yet included in this public release. Model checkpoints and generated datasets are kept outside Git until their redistribution is reviewed. The original project archives remain unchanged.

## System architecture

1. Webots provides the simulated robot, road, camera, GPS and inertial unit.
2. The controller optionally uses a YOLO checkpoint for pothole/manhole detection and records detections and estimated positions. Without a YOLO checkpoint, it uses Webots recognition for detection.
3. A DQN inference adapter uses separately supplied exported weights and a 20-value observation to select FORWARD, LEFT, RIGHT or SLOW. Its hazard observations currently come from Webots recognition, not directly from the YOLO boxes.
4. An HTML/CSS/JavaScript dashboard receives frames and telemetry over a local WebSocket. A separate Streamlit dashboard reads the generated logs.

## Project layout

- `simulation/worlds/` — Webots road and data-collection worlds.
- `simulation/controllers/` — simulation control, DQN inference adapter and automatic image/label collection.
- `simulation/textures/` — world textures.
- `simulation/WALLE_Dashboard/` — browser dashboard (including demo mode).
- `simulation/dashboard.py` — optional Streamlit dashboard.
- `simulation/README.md` — setup and limitations.
- `docs/AUDIT.md` — initial verification and outstanding checks.

## Real-road detector

The project training report records a YOLO26n baseline tested on 132 images: precision 61.8%, recall 65.4%, mAP50 64.4%, mAP50–95 26.5%. Pothole AP50 was 48.7% and manhole AP50 was 80.1%. These are historical experimental results, not a new evaluation performed by this audit and not a measure of real-world driving safety.

The prototype is intended for research and simulation; it is not validated for autonomous operation on public roads.
