# Depth estimation for robot manipulation

[Active tactile robotics project · 最新项目入口](../../tactile-robotics/) · This page preserves the initial experiment snapshot.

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

## Running the notebooks

Use separate Python 3.11 Jupyter or Colab sessions with Git, PyTorch, NumPy, Matplotlib, pandas and Pillow. Review the installation cells before running them. They fetch Depth Pro 2 from a pinned Git revision and install MuJoCo for the arm if missing. Model weights and the chair data require network access. Local MuJoCo rendering needs a working OpenGL backend.

机械臂实验依赖已知的物体高度上限。木椅实验从参考深度中抽取理想触点，两项实验都没有使用真实触觉传感器。
