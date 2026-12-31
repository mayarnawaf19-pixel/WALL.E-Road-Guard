# Team contributions — WALL.E Road Guard

This project was completed by three team members with complementary responsibilities. The following division reflects the team’s stated contributions and the supplied project artifacts. Real-road images and images generated and captured inside Webots are distinct data domains.

## Mayar Bani Hamad — YOLO model training and dashboard development

**Primary responsibility:** training and evaluating YOLO on real-road images, preparing the training data, and developing the browser dashboard.

- Inspected the original road damage dataset and handled image/label matching, cleaning, bounding-box validation, removal of crack annotations, and remapping pothole/manhole classes.
- Prepared the training, validation and test splits, configured the real-road YOLO detector, and completed and evaluated **five separate real-road YOLO model training experiments**:
  1. V1 — YOLO26n baseline at 640 pixels (`YOLO26n_Training-2`).
  2. V2 — YOLO26n with 960-pixel input (`YOLO26n_V2_960`).
  3. V3 — YOLO26s at 640 pixels (`YOLO26s_V3_640`).
  4. V4 — pothole data augmentation (`YOLO26n_V4_Augmented`).
  5. V5 — augmentation plus negative samples (`YOLO26n_V5_Negative_Samples`).
- Compared the five training experiments to identify the most suitable real-road model. See [the experimental results](../vision/results/EXPERIMENTS.md).
- Analyzed precision, recall, mAP50 and mAP50–95, and selected the baseline checkpoint for the real-road detector.
- Developed the HTML/CSS/JavaScript dashboard, including overview, live detection view, detection history, analytics, simulation status and settings.
- Documented the real-road experiments and organized the corresponding results and checkpoint artifacts.

**Evidence and deliverables:** `vision/`, `vision/results/EXPERIMENTS.md`, real-road dataset versions and the original dashboard files. The selected real-road detector's checkpoint matches the `best_real.pt` provided in the simulation package. Its recorded held-out test mAP50 was 64.4%.

## Mais Hleil — Reinforcement learning

**Primary responsibility:** the complete RL decision-making workstream.

- Designed the road navigation reinforcement-learning environment, observations, actions and reward behavior.
- Developed and trained the deep Q-network (DQN) agent for navigation decisions, including forward movement, left/right steering and slowing down.
- Evaluated trained policies against reference and baseline scenarios; documented training results and decisions.
- Exported the trained policy to portable inference weights and provided the Python/C++ inference implementation, reference observations, bridge and deployment-related files.
- Provided the handover and interface documentation for integration with the simulation.

**Evidence and deliverables:** the supplied `reinforcement_learning/` handover package, DQN inference adapter and exported weights. The local reference inference test returned PASS 25 and the bridge unit tests returned OK (2 tests). Those checks are not a full hardware or live simulation test. The original RL source, tests, deployment code, metrics and plots are available in [reinforcement_learning](../reinforcement_learning/README.md). Private handover documents and other checkpoints remain outside the public repository. The exact exported controller policy is included at `simulation/controllers/my_controller/model_weights.h`.

## Rama Hassouni — Webots simulation and simulation-specific YOLO

**Primary responsibility:** the robot simulation and complementary vision adaptation for the simulated domain.

- Built the road and robot scenario in Webots, including road hazards, camera, GPS and inertial sensors, and driving controller.
- Developed the synthetic data collection world and automatic camera-frame/YOLO-label generation pipeline.
- Assisted Mayar with YOLO by training a separate detection checkpoint on images captured from the actual Webots simulation rather than using only real-road photographs. The collected simulation dataset contains 480 training images and 120 validation images.
- Adapted the simulation controller to use the simulation-domain YOLO checkpoint and the exported DQN inference policy.
- Connected the simulation output, detection events and vehicle telemetry to the browser dashboard using a local WebSocket backend.

**Evidence and deliverables:** `simulation/worlds/`, `simulation/controllers/`, simulation-specific training data and `best.pt`. The separate, exact checkpoints are included in `simulation/controllers/my_controller/`. The supplied simulation validation run reported 98.2% mAP50 and 85.1% mAP50–95; no independent simulation-domain test metric was recovered. Original simulation run metrics and plots are in `simulation/sim_runs/sim/`.

## Shared system integration

| Component | Lead contribution | Interface |
|---|---|---|
| Real-road YOLO model training | Mayar | Real-road YOLO checkpoint, pothole/manhole classes |
| Decision-making | Mais | DQN policy, 20-value observation and four possible actions |
| Simulation and simulated vision | Rama | Webots camera/sensor observations, simulation-domain checkpoint and controller |
| Dashboard | Mayar | Frontend, detection events and telemetry display |
| End-to-end integration | Team | Webots controller, exported DQN, detection model and WebSocket interface |

The current Webots controller can use YOLO for detection and uses Webots recognition to form RL hazard observations. Therefore, the architecture is a hybrid simulation, and is not yet evidence of a fully YOLO-driven autonomous navigation system. The dashboard and local RL tests have been verified separately. A later student-provided screenshot shows Webots and the dashboard connected in LIVE MODE with a YOLO backend; this is project-team evidence, not an independently repeated integration test in the audit environment.

No existing project files or folder paths were renamed or moved during documentation.
