# Resistor colour bands · Team case study

The resistor team developed the detectors and colour classifiers. My work in this joint project focused on [apple counting](../apple/). This page documents the team's comparison and provides a separate scan example for readers.

The first pipeline detects resistor bodies with YOLOv8n, aligns each crop, scans 11 lines for Lab colour changes and uses a random forest to classify colours. Its totals include candidates flagged for review. The comparison pipeline uses HSV contours for bodies and YOLO for bands.

| Photo | Reference bands | Lab + forest | HSV + YOLO |
| --- | ---: | ---: | ---: |
| 2 | 8 | 8 | 8 |
| 3 | 7 | 7 | 4 |
| 5 | 20 | 15 | 15 |
| Single-body diagnostic 4 | 4 | 4 | 7 |

The three group photos give **1.67 vs 2.67** mean absolute band errors per photo. On photo 5 both pipelines missed five bands in total, yet the first found all five bodies and the second found four. Body recall and band counts answer different questions. Training independence was unverified, and these few images cannot establish generalisation.

Run `python scan.py` with NumPy for a synthetic check. With OpenCV installed, `python scan.py crop.png` reports candidate edge columns on a tightly cropped horizontal resistor. The example uses illustrative thresholds and omits body detection, band grouping and classification. The [recorded results](counts.csv) come from the group demonstration.

电阻小组负责原检测与分类流程。这里的扫描示例只定位颜色变化边缘，不能直接将边缘数量当作色环数量。

## Reading the code · 代码说明

[boundaries()](scan.py) samples parallel lines, calculates adjacent CIELAB distances and counts how many lines support each possible edge. A one-line change in the synthetic test checks robustness to local noise. Run `python ../verify.py` from this folder to audit the two archived band-count metrics separately. The original team classifiers are outside this public example.

[All projects](../)
