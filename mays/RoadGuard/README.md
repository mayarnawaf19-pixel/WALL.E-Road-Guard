# Reinforcement Learning — RoadGuard

Original RL source workstream by Mais Hleil. The original directory and internal file names are preserved.

The source package includes the Gymnasium road environment, DQN agent, training scripts, evaluation and benchmark scripts, integration adapter, local/serial bridge, reference fixtures, tests, exported-policy deployment source, experiment metrics and plots. The original phase notes describe the development stages.

## Public release scope

The private handover instructions, academic PDFs, trained Phase 4 checkpoint (`models/phase4.zip`), and generated inference weight header (`deployment/esp32/model_weights.h`) are not redistributed here. Obtain the authorized matching artifacts separately from the team. Some scripts and deployment builds require those files. No trained artifact has been replaced or fabricated.

## Run checks

From this directory, the standard-library bridge unit tests do not need the full training dependencies:

```sh
python -m unittest discover -s tests -p test_bridge.py
```

If the matching exported header is available locally, run the reference inference preview:

```sh
python serial_test.py
```

Expected result: `PASS 25` (agreement with 25 reference observations, not an estimate of general driving accuracy). For full training and evaluation, use the Python environment and dependency configuration in `requirements.txt` and follow the phase notes. Environment and checkpoint compatibility may need verification.

The audit verified the reference policy on 25 cases, the two bridge unit tests, and native C++ inference parity. Webots and actual ESP32 operation have not been independently run in this audit.

## Components

- `environments/road_env.py`: simulated road environment and reward/observation logic.
- `agents/dqn_agent.py`: DQN agent.
- `training/`: DQN training and experiments.
- `evaluation/`: benchmark, replay, visualization, and evaluation scripts.
- `integration/`: observation adapter and interface demo.
- `bridge.py`, `serial_test.py`: local and USB serial inference interfaces.
- `tests/`: unit and reference tests.
- `deployment/`: ESP32/C++ inference implementation and export documentation.
- `results/`: historical metrics and experiment plots.
