# Real-road vision audit — 31 December 2026

## Actual Drive inventory

- Original dataset: 2,009 image filenames and 2,009 YOLO label filenames; all stems match.
- V1: 918 train, 262 validation, 132 test, matching images and labels in every split.
- V3: 2,187 train, 262 validation, 132 test, matching images and labels in every split.
- No duplicated image or label stems within any split, and no identical image stems crossing splits in either V1 or V3.
- V3 retains all 918 V1 training image stems and adds 1,269: 1,078 augmentation-named examples and 191 negative-named examples.
- All 191 corresponding negative label files are zero bytes.
- V1 and V3 validation/test image and label inventories match in filename and byte size. This is not a cryptographic content comparison.
- Checked the text of 24 sampled nonempty YOLO label files: 67 valid annotation rows, no invalid class IDs, normalized coordinate or bound errors in the sample.

## Code and artifacts checked

- Recovered original `prepare_dataset.py`: Python syntax valid.
- Exercised the cleaning script on a temporary synthetic fixture after changing only the fixture output path: 10 target images retained, one crack-only and one exact duplicate discarded; split 7/2/1; manhole remapping verified. Rerun correctly refused a nonempty output directory. Original Drive code was not changed.
- Browser dashboard JavaScript syntax valid. The Drive and simulation dashboards differ only in default threshold (0.50 versus 0.25); HTML/CSS are identical.
- All 13 recovered baseline training/test SVG charts parsed as XML; no obvious active script patterns.
- Baseline CSV contains 88 epochs and best mAP50–95 at epoch 68 (0.27699).
- Baseline `best.pt` and simulation distribution's `best_real.pt` have identical SHA-256: `9c17ba0a4f504fb8d654d5423eee9174278efe3ca952c88ab1f25cb1c7cb929b`. Simulation `best.pt` is different. The files were compared as bytes, not loaded or evaluated.

## Remaining issues

- The linked folder did not expose WALLE_YOLO_V2 or the V2–V5 training/evaluation run folders; the historical comparison is preserved in the experiment summary, but actual raw logs are not included.
- The original source uses a Windows absolute output path; dataset YAMLs use a Colab Drive path. Instructions describe the required edits.
- Full original road dataset pixel/annotation validation, near-duplicate checks, scene-group splits, and statistical comparison of all models were not rerun. Similar video frames may occur across splits.
- No independent YOLO inference or Webots/ESP32 run was performed here.
- Model weights, datasets, private RL handover documents and academic/private files are withheld from publication pending redistribution review. RL training, evaluation, bridge, deployment and test source files are included in the repository. No access permissions in Google Drive were changed.

## Publication update — 31 December 2026

The project owner subsequently requested publication of the selected real-road and simulation YOLO checkpoints and exported DQN policy. The three exact supplied files are now included in `simulation/controllers/my_controller/`. The original simulation CSV, settings and diagnostic SVGs are included separately. This does not alter the recorded historical real-road evaluation or imply independent runtime verification.
