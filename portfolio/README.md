# Zeqi Dong · Robotics & Machine Vision

**机器人与机器视觉作品集 · Autumn 2026**  
University of Bristol · Robotics | UWE Bristol · Machine Vision

I use measurements to test where a robot model or vision pipeline breaks down. In the car project, changing the motor model changed how closely a simulated path followed recorded motion. In the orchard project, adding a depth signal increased count error slightly. The examples below include the records behind those comparisons.

| Project | Engineering question | Evidence |
| --- | --- | --- |
| [Robot car · 小车数字孪生](../assessment2/) | Which motor model reproduces a physical square? | [Report](../assessment2/main.tex) · [Trial data](../assessment2/attachments/bilingual-data/) · [Video](https://youtu.be/Ea2cmVQNnlc) |
| [Fit220 · 苹果计数](apple/) | Does depth improve counting after flip fusion? | [Inference code](apple/detect.py) · [277 tile records](apple/counts.csv) |
| [Resistor bands · 电阻色环](resistors/) | Where do two team pipelines lose bands? | [Scan example](resistors/scan.py) · [Photo comparisons](resistors/counts.csv) |
| [Arm planning · 机械臂避障](depth/) | Can an underestimated obstacle invalidate a path? | [MuJoCo notebook](depth/arm.ipynb) · [94 poses](depth/trajectory.csv) |
| [Depth correction · 模拟触点校正](depth/chair.ipynb) | How much local bias can sparse samples remove? | [Experiment and limits](depth/) |

## Robot car · CLOSEAI team project

The Pololu 3pi+ with a StampC3 runs an encoder feedback loop every 10 ms. The Processing twin simulates the motion independently. The [original demo](../README.md) turns clockwise. For the assessed counterclockwise run, our team compared four 200 mm straights and four left turns against encoder logs and physical marks.

Adding fitted motor time constants to calibrated gains increased full-lap position RMSE by **5.08 mm**, although it reduced error by 1.56 mm on a shorter historical segment. Only one complete lap supported this paired comparison. Paper marks and odometry also tracked different points on the chassis.

## Check the measurements

From the repository root, run **Python 3.10+** with no third-party packages.

```sh
python portfolio/verify.py
```

The script checks archived apple counts, resistor band totals and sampled arm clearances. Each project page distinguishes measured results, simulations and examples added for this portfolio. The notebooks require separate dependencies.

![Arm approaching the target along a curved route around the obstacle](depth/trajectory.png)

小车与电阻项目涉及团队协作。我的机器视觉工作重点是 Fit220 苹果计数。电阻页面列出小组对比结果和独立编写的扫描示例。机械臂与模拟触点是两项独立实验。
