# Initial project audit

Two supplied archives were examined: the Webots/dashboard project and the reinforcement-learning handover. The real-road training source folder was subsequently accessed through Google Drive; see [VISION_AUDIT.md](VISION_AUDIT.md) for the second-stage audit. The public release includes simulation, vision, and RL source files. The private RL handover documents and model artifacts remain separately held.

## Checks performed

| Check | Result |
|---|---|
| Python syntax across both supplied archives | 27 files parsed, no syntax errors |
| Browser-dashboard JavaScript syntax | Passed Node.js syntax check |
| RL bridge unit tests | 2 tests passed |
| Local Python DQN reference observations | 25/25 expected actions |
| C++ DQN compiled on the host | 25/25 expected actions; maximum Q difference ~0.0000184 |
| Webots NumPy DQN adapter | 25/25 expected actions |
| Exported RL weights match between archives | Identical SHA-256 |
| Simulation dataset | 480 train and 120 validation images, matching label files, valid images and label rows |
| Exact duplicate image check | None within train/val or across the two splits |

The simulation dataset contains 564 pothole and 528 manhole annotations in train, and 146 pothole and 139 manhole annotations in validation. These are bounding-box counts, not image counts.

## Findings and limitations

- Webots, Ultralytics, PyTorch, Gymnasium, Stable-Baselines3 and ESP32 hardware were not available in the audit environment. Full end-to-end simulation, YOLO inference/training, all RL unit tests and real-board deployment were not run.
- The controller obtains DQN hazard positions from Webots recognition even when the YOLO model is present; this is a hybrid simulation, not proof of YOLO-driven navigation.
- The collector deletes and recreates the existing simulation dataset; back up existing dataset files before starting the collection world. It has no fixed random seed and writes a Colab-specific dataset path.
- Simulation data has train and validation splits, but no separate independent test split. Zero exact duplicates does not establish absence of visually similar frames or scene leakage.
- The simulation requirements omit some direct dependencies; see the setup guide.
- The dashboard WebSocket is intended for local use. No remote authentication or production security assessment was performed.
- The real-road detector's historical results indicate weaker pothole detection than manhole detection. Evaluation on independent negative road scenes, lighting changes and new road locations is still needed.
- No obvious credential patterns were found in scanned text source files. This is not a comprehensive security review.

## Publication update — 31 December 2026

The project owner requested publication of the three original controller model files. The released `best.pt`, `best_real.pt` and `model_weights.h` match the supplied archive byte for byte. The simulation run's original CSV, configuration and diagnostic plots are included in `simulation/sim_runs/sim/`; datasets, duplicate model files and private handover documents remain outside Git. No new Webots execution or YOLO evaluation was performed during this update.
