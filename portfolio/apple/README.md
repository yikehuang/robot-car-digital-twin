# Fit220 · Apple counting

My part of the machine vision group project focused on YOLOv8n apple counting. Each AppleBBCH81 tile has one target count. The detector sees the original image and a horizontal flip. Mapping both sets of detections into the same coordinates lets non-maximum suppression discard duplicate boxes.

| Configuration on 277 official test tiles | MAE | RMSE | Absolute error ≤ 1 |
| --- | ---: | ---: | ---: |
| Fit220 with flip fusion | 0.964 | 1.505 | 213 |
| Fit220 with depth rescoring | 0.982 | 1.508 | 213 |
| Team YOLO11n comparison, seed 42 | 0.838 | 1.354 | 229 |

The group demonstration supplied the comparison rows. The archived [per-tile records](counts.csv) cover the depth-rescored run only. It counted 2,304 apples against 2,288 labels. The net excess of 16 hides **272 absolute errors** when calculated tile by tile. Both Fit220 variants stayed within one apple on 76.9% of tiles. Depth rescoring increased MAE by 0.018.

## Try the detector stage

[detect.py](detect.py) adapts the project's flip fusion function for a single image. Install compatible torch, torchvision, ultralytics and opencv-python packages. Supply a trusted single-class apple checkpoint and image.

```sh
python detect.py detector.pt tile.jpg --threshold 0.25
```

This example uses the demo's raw score cutoff. It returns boxes and a count before depth rescoring. The training images, weights and original depth feature extractor are outside this public selection. Run the [offline check](../verify.py) to audit the archived metrics without those assets.

苹果计数以单张裁片为单位。漏检和误检可能在总数中相互抵消，所以这里同时报告逐图平均绝对误差和误差不超过一个苹果的比例。

## Source guide · 原始训练脚本

- [train.py](train.py) is the original local training utility from the apple project archive. It checks one-class YOLO labels and rejects filenames shared across training and validation. Its defaults describe a trial run. They do not reproduce the locked Fit220 pipeline.
- [demo_excerpt.py](demo_excerpt.py) preserves the original two-view function from the refined Colab demo, including its notebook globals. [detect.py](detect.py) is the standalone inference adaptation.

From this directory run `python train.py --data dataset --check-only`. Supply `images/train`, `images/val`, `labels/train` and `labels/val` under the dataset directory. The check only inspects names and label contents. For training, use a compatible PyTorch environment, install the [archived dependencies](requirements.txt) and omit `--check-only`. The default weights download on first use.

[All projects](../)
