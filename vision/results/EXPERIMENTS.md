# Five YOLO training experiments

Historical results from the team's technical report. The original baseline epoch log and plots were recovered from Drive; other run-level logs were not found in the linked folder. Percentages below are the report's recorded best-checkpoint validation results, not new evaluations.

| Version | Model / input | Change | Precision | Recall | mAP50 | mAP50–95 |
|---|---|---|---:|---:|---:|---:|
| V1 | YOLO26n / 640 | Original dataset | 63.9% | 62.1% | 62.3% | 27.6% |
| V2 | YOLO26n / 960 | Larger input | 65.1% | 58.0% | 60.6% | 27.4% |
| V3 | YOLO26s / 640 | Larger network | 70.1% | 58.5% | 62.7% | 28.0% |
| V4 | YOLO26n | Pothole augmentation | 65.6% | 61.0% | 64.0% | 26.6% |
| V5 | YOLO26n / 640 | Negative samples | 69.3% | 57.8% | 62.0% | 26.3% |

The raw V1 epoch-68 validation CSV row reports precision 63.385%, recall 62.568%, mAP50 61.856%, mAP50–95 27.699%; the above historical table uses the reported best-checkpoint evaluation, a distinct result.

## Held-out test results (132 images, 238 annotated objects)

| Metric | V1 | V5 |
|---|---:|---:|
| All precision | 61.8% | 67.5% |
| All recall | 65.4% | 57.4% |
| All mAP50 | 64.4% | 60.9% |
| All mAP50–95 | 26.5% | 24.6% |
| Pothole precision | 49.9% | 56.0% |
| Pothole recall | 56.6% | 46.3% |
| Pothole AP50 | 48.7% | 45.7% |
| Manhole precision | 73.8% | 78.9% |
| Manhole recall | 74.1% | 68.4% |
| Manhole AP50 | 80.1% | 76.2% |

The V1 checkpoint was selected for the real-road detector because missed potholes are important and its recorded pothole recall was 10.3 percentage points higher than V5. V4 had the highest recorded validation mAP50, but V2–V4 test metrics were not recovered. The test data have informed model choice, so an independent holdout is recommended. These are detection metrics, not driving safety or classification accuracy.
