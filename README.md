# WALL.E Road Guard

A university robotics and deep-learning prototype for detecting road potholes and manholes, recording road hazards, and evaluating navigation decisions in simulation.

## Project team and contributions

The three-person project team divided the work into complementary technical workstreams.

| Team member | Primary responsibility | Contributions |
|---|---|---|
| Mayar Bani Hamad | YOLO model training and dashboard development | Completed and evaluated **five separate YOLO training experiments on real-road images** (baseline YOLO26n, 960-pixel input, YOLO26s, pothole augmentation, and negative samples), prepared the datasets, selected the best real-road checkpoint, and developed the HTML/CSS/JavaScript dashboard. |
| Mais Hleil | Reinforcement learning | Led the complete RL workstream: environment, DQN policy, training, evaluation, model export and inference bridge. |
| Rama Hassouni | Simulation and simulation-specific vision | Developed the Webots road/robot simulation and controllers; assisted with YOLO by collecting and labeling Webots camera frames and training a separate detector on simulation images, and integrated the simulation with the vision, RL and dashboard components. |

See [TEAM_CONTRIBUTIONS.md](docs/TEAM_CONTRIBUTIONS.md) for the detailed division of work, deliverables and integration responsibilities.

## Repository status

This source release includes the Webots simulation, dashboards, real-road dataset preparation source, baseline YOLO configuration and original baseline training/evaluation charts. The RL source, training, evaluation, inference bridge and tests are included in `reinforcement_learning/`. The team-provided simulation checkpoint, selected real-road checkpoint, and exported DQN weights are included under `simulation/controllers/my_controller/`. Original simulation training metrics and plots are in `simulation/sim_runs/sim/`. Datasets, duplicate checkpoint copies and private handover documents remain outside Git. The other historical YOLO run logs were not accessible in the linked Drive folder; their documented summary is included separately. Original files remain unchanged.

## System architecture

1. Webots provides the simulated robot, road, camera, GPS and inertial unit.
2. The controller optionally uses a YOLO checkpoint for pothole/manhole detection and records detections and estimated positions. Without a YOLO checkpoint, it uses Webots recognition for detection.
3. A DQN inference adapter uses the included exported weights and a 20-value observation to select FORWARD, LEFT, RIGHT or SLOW. Its hazard observations currently come from Webots recognition, not directly from the YOLO boxes.
4. An HTML/CSS/JavaScript dashboard receives frames and telemetry over a local WebSocket. A separate Streamlit dashboard reads the generated logs.

## Project layout

- `simulation/worlds/` — Webots road and data-collection worlds.
- `simulation/controllers/` — simulation control, DQN inference adapter and automatic image/label collection.
- `simulation/textures/` — world textures.
- `simulation/WALLE_Dashboard/` — browser dashboard (including demo mode).
- `simulation/dashboard.py` — optional Streamlit dashboard.
- `simulation/README.md` — setup and limitations.
- `simulation/sim_runs/sim/` — original simulation training CSV, configuration and diagnostic SVG plots.
- `vision/` — original dataset preparation code, dataset YAMLs, baseline CSV and charts, and training setup.
- `vision/README.md` — reproduction steps and working directory requirements.
- `vision/results/EXPERIMENTS.md` — five historical training trials and test results.
- `reinforcement_learning/` — original reinforcement-learning environment, DQN training, evaluation, bridge, tests and deployment source.
- `docs/AUDIT.md` — verification and outstanding checks.
- `docs/VISION_AUDIT.md` — Drive inventory, sample validation and model identity verification.

## Real-road detector

The project training report records a YOLO26n baseline tested on 132 images: precision 61.8%, recall 65.4%, mAP50 64.4%, mAP50–95 26.5%. Pothole AP50 was 48.7% and manhole AP50 was 80.1%. These are historical experimental results, not a new evaluation performed by this audit and not a measure of real-world driving safety.

The simulation-specific YOLO26n was fine-tuned on 480 Webots images and validated on 120 images. It completed 50 epochs; best-checkpoint validation mAP50 was 98.2% and mAP50–95 was 85.1% (pothole AP50 97.5%). These are simulation-validation results, not an independent test or real-road score.

The prototype is intended for research and simulation; it is not validated for autonomous operation on public roads.
