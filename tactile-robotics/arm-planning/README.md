# Visual approach planning · 机械臂避障规划

[Original experiment notebook](../arm.ipynb) · [Python source](experiment.py) · [Research plan](../PLAN.md)


In the [MuJoCo experiment](../arm.ipynb), monocular depth put the top of a 270 mm obstacle at roughly 37 mm. The direct route passed through the simulated obstacle. Projecting the RGB mask between the tabletop and an assumed height bound produced a more conservative collision box. RRT then found a route around it.

![Simulation RGB, predicted depth and colour masks](../rgb_depth.png)

| Check in the original simulated scene | Result |
| --- | ---: |
| Direct route minimum signed distance | −26.93 mm |
| Planned route minimum sampled clearance | 54.00 mm |
| Sampled poses touching or penetrating | 0 / 94 |
| Target surface localisation error | 73.90 mm |

![Start, approach pose and top-down route](../trajectory.png)

The [trajectory](../trajectory.csv) gives joint angles in radians and positions and clearance in metres. Discrete checks leave gaps between samples. The simulation ends at an approach pose and does not demonstrate a physical grasp.


## Run

The Python export preserves the notebook code cells in order. Review the package installation block first. Use a separate Python 3.11 environment with Git, NumPy, PyTorch, Pillow, Matplotlib, pandas and IPython. The script may install dependencies and download model weights. The arm experiment also requires MuJoCo and working graphics support.

Run `python experiment.py` from this directory. Outputs include trajectory.csv, trajectory.png and rgb_depth.png. For an offline check of the saved records run `python ../check.py`.

[Research overview](../) · [All projects](../../portfolio/)
