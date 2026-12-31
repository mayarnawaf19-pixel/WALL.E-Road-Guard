# Webots simulation and dashboards

## Setup

Use Webots R2027a as named in the world files. The external PROTO references are version-specific and may require network access.

Install the controller dependencies into the Python interpreter used by Webots:

```sh
python -m pip install -r requirements.txt
python -m pip install numpy pillow
```

The controller expects the exported `model_weights.h` beside `controllers/my_controller/rl_policy.py`. Obtain the matching authorized DQN weight file from the project team. To enable YOLO instead of simulated recognition, place the simulation-trained checkpoint at `controllers/my_controller/best.pt`. Model checkpoints are not included in this source release.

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
