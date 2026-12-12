# Zeqi Dong · Robotics, Control & Machine Vision

**董泽琦 | 机器人、控制与机器视觉作品集 | 2025–2026**

I study how robots move from a perception estimate to a physical action. My undergraduate work focused on inverse kinematics and grasping. My current experiments ask how local contact measurements might help a robot approach a surface when camera depth is biased.

## Featured work · 重点项目

| [Grasping and insertion · 本科毕设](fyp/) | [Tactile robotics · 在研项目](../tactile-robotics/) |
| --- | --- |
| ![Four stages of grasp and insertion](fyp/insertion.png) | ![Sampled contact experiment](../tactile-robotics/contact_mae.png) |
| **Hybrid IK.** I compared three solvers on nine poses. Both refined solvers reached eight targets. I then examined object motion during release. | **Sparse depth correction.** Five simulated samples reduced local error from 107.35 to 6.76 mm on one chair surface. A separate MuJoCo experiment tested approach planning. |

## Earlier work · 本科项目

| Project | Focus | Available evidence |
| --- | --- | --- |
| [SAT301 · 机械臂抓取与插装](fyp/) | Neural IK, Jacobian refinement and release dynamics | Thesis figures, comparison data and analysis code |
| [AUBO i5 · 机械臂小车](mobile-manipulator/) | Mobile-base and manipulator modelling | Scene configuration and limitations |
| [MEC303 · 视觉引导机械臂](undergraduate/#vision-arm) | YOLOv5, Raspberry Pi, TCP/JSON | System design |
| [MEC305 · JetHexa 六足机器人](undergraduate/#jethexa) | ROS, Gazebo, IMU and PID | Navigation and balance experiments |
| [MEC305 · 自平衡摩托车](undergraduate/#balance) | Nonlinear dynamics, LQR and physical PD control | Group report results |
| [INT304 · 图像分类与开集识别](undergraduate/#open-set) | NumPy MLP, PCA, SVM | Closed-set and rejection metrics |

## Postgraduate projects · 硕士阶段

University of Bristol · Robotics | UWE Bristol · Machine Vision

| Project | Engineering question | Evidence |
| --- | --- | --- |
| [Robot car · 小车数字孪生](../assessment2/) | Which motor model reproduces a physical square? | [Report](../assessment2/main.tex) · [Trial data](../assessment2/attachments/bilingual-data/) · [Video](https://youtu.be/Ea2cmVQNnlc) |
| [Fit220 · 苹果计数](apple/) | Does depth improve counting after flip fusion? | [Inference code](apple/detect.py) · [277 tile records](apple/counts.csv) |
| [Resistor bands · 电阻色环](resistors/) | Where do two team pipelines lose bands? | [Scan example](resistors/scan.py) · [Photo comparisons](resistors/counts.csv) |
| [Arm planning · 机械臂避障](../tactile-robotics/) | Can an underestimated obstacle invalidate a path? | [MuJoCo notebook](../tactile-robotics/arm.ipynb) · [94 poses](../tactile-robotics/trajectory.csv) |
| [Depth correction · 模拟触点校正](../tactile-robotics/chair.ipynb) | How much local bias can sparse samples remove? | [Experiment and limits](../tactile-robotics/) |

## Robot car · CLOSEAI team project

The Pololu 3pi+ with a StampC3 runs an encoder feedback loop every 10 ms. The Processing twin simulates the motion independently. The [original demo](../README.md) turns clockwise. For the assessed counterclockwise run, our team compared four 200 mm straights and four left turns against encoder logs and physical marks.

Adding fitted motor time constants to calibrated gains increased full-lap position RMSE by **5.08 mm**, although it reduced error by 1.56 mm on a shorter historical segment. Only one complete lap supported this paired comparison. Paper marks and odometry also tracked different points on the chassis.

## Check the measurements

From the repository root, run **Python 3.10+** with no third-party packages.

```sh
python portfolio/verify.py
```

The script checks archived apple counts, resistor band totals and sampled arm clearances. Each project page distinguishes measured results, simulations and examples added for this portfolio. The notebooks require separate dependencies.

![Arm approaching the target along a curved route around the obstacle](../tactile-robotics/trajectory.png)

小车与电阻项目涉及团队协作。我的机器视觉工作重点是 Fit220 苹果计数。电阻页面列出小组对比结果和独立编写的扫描示例。机械臂与模拟触点是两项独立实验。
