# Sparse contact depth correction · 模拟触点深度校正

[Original experiment notebook](../chair.ipynb) · [Python source](experiment.py) · [Research plan](../PLAN.md)


The [chair notebook](../chair.ipynb) uses one Middlebury Adirondack image. Reference stereo depth supplies idealised contact samples from one part of the seat. The median residual shifts predicted depth on a separate region of 4,309 pixels.

| Simulated contacts | 0 | 1 | 3 | 5 |
| --- | ---: | ---: | ---: | ---: |
| Mean axial MAE in mm | 107.35 | 9.88 | 7.66 | 6.76 |

The experiment repeats sampling 100 times on the same surface. Real sensor noise and transfer to new objects remain open questions.

![Held-out depth error across 100 resamples](../contact_mae.png)

The first sample removed most of the local bias. The shaded region shows the 10th–90th percentile across resamples on one image. The [summary](../contacts.csv) preserves the three-decimal values printed by the original run.


## Run

The Python export preserves the notebook code cells in order. Review the package installation block first. Use a separate Python 3.11 environment with Git, NumPy, PyTorch, Pillow, Matplotlib, pandas and IPython. The script may install dependencies and download model weights. The arm experiment also requires MuJoCo and working graphics support.

Run `python experiment.py` from this directory. Outputs include summary.csv and trials.csv. For an offline check of the saved records run `python ../check.py`.

[Research overview](../) · [All projects](../../portfolio/)
