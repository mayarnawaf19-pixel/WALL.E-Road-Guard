# Road-image object detection

This part detects two classes using YOLO26n: `0: pothole`, `1: manhole`. Crack annotations from the original dataset are excluded.

## Source and datasets

The project report records the original source as *Road Damage Dataset: Potholes, Cracks and Manholes*, Zenodo DOI [10.5281/zenodo.18528034](https://doi.org/10.5281/zenodo.18528034). Obtain the source and check its applicable redistribution terms before using it. Dataset images, labels and caches remain outside this repository. The selected real-road checkpoint is included at [`../simulation/controllers/my_controller/best_real.pt`](../simulation/controllers/my_controller/best_real.pt); it is distinct from the simulation-trained checkpoint. The original dataset had 2,009 images and matching annotation files.

| Dataset | Train | Val | Test |
|---|---:|---:|---:|
| WALLE_YOLO (V1) | 918 | 262 | 132 |
| WALLE_YOLO_V2 (historical, augmented) | 1,996 | 262 | 132 |
| WALLE_YOLO_V3 (augmented + negatives) | 2,187 | 262 | 132 |

The V3 train split includes 1,078 augmented images and 191 labeled background examples. Val/test filename and byte-size inventories match V1.

## Prepare data

`prepare_dataset.py` is the original source recovered from Drive. It expects `images/` and `labels-YOLO/` next to the script. It removes unreadable and byte-identical duplicate images, keeps pothole and manhole annotations only, validates normalized bounding boxes, remaps manhole class 2 to 1, shuffles with seed 42 and writes a 70/20/10 split.

Install Pillow:

```sh
python -m pip install pillow
```

Copy the script into the original dataset directory (or adjust its input paths). Before running, set its `OUTPUT_DIR` to an empty folder appropriate to your system. The saved original hard-codes `E:\mayar_ai\WALLE_YOLO`. The script refuses to overwrite nonempty output.

```sh
python prepare_dataset.py
```

The original V1 and V3 dataset YAML files are in `dataset_original/` and `dataset_negatives/`. Their paths refer to the team's Colab/Drive setup. Change `path` to your local dataset root before training.

## Baseline training reproduction

The original training configuration and epoch log are in `results/baseline/`. The following command reconstructs the recorded main settings; it is not the original Colab notebook and reruns may differ by environment.

```sh
python -m pip install ultralytics==8.4.261
yolo detect train model=yolo26n.pt data=/path/to/WALLE_YOLO/data.yaml epochs=100 imgsz=640 batch=8 patience=20 seed=0 device=0 workers=2 optimizer=auto amp=True plots=True
```

Use a CUDA-enabled environment for `device=0`, or change the device for CPU. The original used a Tesla T4 GPU and an AdamW optimizer chosen by `optimizer=auto`. It stopped after 88 epochs; the best mAP50–95 row is epoch 68.

From the `vision/` directory, evaluate the included selected real-road checkpoint:

```sh
yolo detect val model=../simulation/controllers/my_controller/best_real.pt data=/path/to/WALLE_YOLO/data.yaml split=test imgsz=640 device=0 plots=True
```

The baseline and its test charts are preserved under `results/`. The recovered `best.pt` from the baseline has the same SHA-256 as `best_real.pt` from the Webots archive. The simulator's separate `best.pt` is a different model.

## Dashboard

`dashboard_original/` contains the Drive version of the HTML/CSS/JS dashboard. The simulation copy differs only in its default confidence threshold (0.25 rather than 0.50). Both use a local WebSocket endpoint. See the simulation guide for live mode.

## Limitations

The remaining four run directories and original Colab notebooks were not found in the linked Drive folder. Their historical summary metrics are recorded in `results/EXPERIMENTS.md`, not presented as newly recovered logs. No new YOLO training or inference was executed in this audit.
