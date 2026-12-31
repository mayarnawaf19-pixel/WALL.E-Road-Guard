# Webots simulation and dashboards

## Setup

Use Webots R2027a as named in the world files. The external PROTO references are version-specific and may require network access.

Install the controller dependencies into the Python interpreter used by Webots:

```sh
python -m pip install -r requirements.txt
python -m pip install numpy pillow
```

The three original team-provided model files are included beside `controllers/my_controller/my_controller.py`:

| File | Purpose | SHA-256 |
| --- | --- | --- |
| `best.pt` | YOLO checkpoint trained on Webots images; loaded automatically by the controller | `26db0c4276d6f15d9a47123b3dcb80d94f495b960bc03687c21266a8253affa7` |
| `best_real.pt` | Selected YOLO checkpoint trained on real-road photographs; retained for real-road evaluation, not the default simulation model | `9c17ba0a4f504fb8d654d5423eee9174278efe3ca952c88ab1f25cb1c7cb929b` |
| `model_weights.h` | Exported DQN policy required by `rl_policy.py` | `decd2a38c57e7819d18fc0e677386350727f1c305e1cba788de3f1c267d328da` |

Original simulation run plots, settings and epoch metrics are available in [`sim_runs/sim/`](sim_runs/sim/). No independent simulated test set is included. Only load trusted checkpoints and install the matching training dependencies (Ultralytics 8.4.264 was used for the simulation model).

Open `worlds/road_guard.wbt` in Webots and run the simulation. The controller creates the `data/` output folder and starts a server on `ws://localhost:8765` if dependencies are available.

## Dashboard

For a standalone dashboard preview, open `WALLE_Dashboard/index.html` and start its demo mode. For live data, run the simulation and connect the dashboard to the local WebSocket URL.

For the alternate Streamlit dashboard:

```sh
python -m pip install streamlit pandas
python -m streamlit run dashboard.py
```

## Synthetic images

**Warning:** Running `worlds/collect.wbt` invokes the collector, which removes and regenerates `sim_dataset/`. Back up existing data first. The original collector generates 600 images and YOLO labels; the generated YAML contains a Colab-specific path. Adjust it to the actual dataset location before training.
