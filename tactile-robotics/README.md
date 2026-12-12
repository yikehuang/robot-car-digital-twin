# Tactile Robotics · 视觉与触觉融合

**Zeqi Dong · Research in progress · December 2026**

Can a few local contacts improve a robot's estimate of where to approach an object? Two initial experiments study surface bias and obstacle clearance separately. Both use simulated or reference measurements. Physical sensing and closed-loop manipulation remain future work.

[Experiment log and next test](PLAN.md) · [Chair experiment](chair.ipynb) · [Arm experiment](arm.ipynb)

## Quick check

Run `python check.py` from this folder with Python 3.10+. The check reads the saved trajectory and [chair summary](contacts.csv) using the standard library. It compares the logged errors and recomputes minimum clearance. To regenerate the measurements, use the notebooks below.

## Planning around an obstacle

In the [MuJoCo experiment](arm.ipynb), monocular depth put the top of a 270 mm obstacle at roughly 37 mm. The direct route passed through the simulated obstacle. Projecting the RGB mask between the tabletop and an assumed height bound produced a more conservative collision box. RRT then found a route around it.

![Simulation RGB, predicted depth and colour masks](rgb_depth.png)

| Check in the original simulated scene | Result |
| --- | ---: |
| Direct route minimum signed distance | −26.93 mm |
| Planned route minimum sampled clearance | 54.00 mm |
| Sampled poses touching or penetrating | 0 / 94 |
| Target surface localisation error | 73.90 mm |

![Start, approach pose and top-down route](trajectory.png)

The [trajectory](trajectory.csv) gives joint angles in radians and positions and clearance in metres. Discrete checks leave gaps between samples. The simulation ends at an approach pose and does not demonstrate a physical grasp.

## Correcting local depth bias

The [chair notebook](chair.ipynb) uses one Middlebury Adirondack image. Reference stereo depth supplies idealised contact samples from one part of the seat. The median residual shifts predicted depth on a separate region of 4,309 pixels.

| Simulated contacts | 0 | 1 | 3 | 5 |
| --- | ---: | ---: | ---: | ---: |
| Mean axial MAE in mm | 107.35 | 9.88 | 7.66 | 6.76 |

The experiment repeats sampling 100 times on the same surface. Real sensor noise and transfer to new objects remain open questions.

![Held-out depth error across 100 resamples](contact_mae.png)

The first sample removed most of the local bias. The shaded region shows the 10th–90th percentile across resamples on one image. The [summary](contacts.csv) preserves the three-decimal values printed by the original run.

## Running the notebooks

Use separate Python 3.11 Jupyter or Colab sessions with Git, PyTorch, NumPy, Matplotlib, pandas and Pillow. Review the installation cells before running them. They fetch Depth Pro 2 from a pinned Git revision and install MuJoCo for the arm if missing. Model weights and the chair data require network access. Local MuJoCo rendering needs a working OpenGL backend.

机械臂实验依赖已知的物体高度上限。木椅实验从参考深度中抽取理想触点，两项实验都没有使用真实触觉传感器。

## Data and models

- [Middlebury stereo data, Adirondack](https://vision.middlebury.edu/stereo/data/scenes2014/) supplies the input image, calibration and reference disparity.
- [Depth Pro 2](https://github.com/apple-aiml-research/ml-depth-pro-2) supplies the monocular estimator. The notebooks retrieve dependencies externally.

## Individual projects · 分项目入口

[01 · Sparse contact correction](contact-depth/) · [02 · Arm approach planning](arm-planning/) · [All projects](../portfolio/)
