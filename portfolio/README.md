# Zeqi Dong · Robotics, Control & Machine Vision

**董泽琦 | 机器人、控制与机器视觉作品集 | 2025–2026**

I study how robots move from a perception estimate to a physical action. My undergraduate work focused on inverse kinematics and grasping. My current experiments ask how local contact measurements might help a robot approach a surface when camera depth is biased.

## Featured work · 重点项目

| [Grasping and insertion · 本科毕设](fyp/) | [Tactile robotics · 在研项目](../tactile-robotics/) |
| --- | --- |
| ![Four stages of grasp and insertion](fyp/insertion.png) | ![Sampled contact experiment](../tactile-robotics/contact_mae.png) |
| **Hybrid IK.** I compared three solvers on nine poses. Both refined solvers reached eight targets. I then examined object motion during release. | **Sparse depth correction.** Five simulated samples reduced local error from 107.35 to 6.76 mm on one chair surface. A separate MuJoCo experiment tested approach planning. |

## Project directory · 11 个独立项目页面

Select a project for its methods, results and limitations. The code column opens the implementation directly.

### Manipulation and control · 机械臂与控制

| Project | Code | Source and scope |
| --- | --- | --- |
| [01 · SAT301 机械臂抓取与插装](fyp/) | [IK refinement](fyp/refine.py) · [Results](fyp/analyse.py) | Thesis equation reimplementation and recorded data |
| [02 · AUBO i5 移动机械臂](mobile-manipulator/) | [Path and IK](mobile-manipulator/path.py) | Reconstructed trajectory, Cartesian test fixture |
| [03 · MEC303 视觉机械臂](vision-arm/) | [Waypoints](vision-arm/waypoints.py) | Recorded targets, offline replay |
| [04 · MEC305 JetHexa 六足机器人](jethexa/) | [Route check](jethexa/route.py) | Reference geometry from lab notes |
| [05 · MEC305 自平衡摩托车](balance/) | [LQR](balance/lqr.py) | Python reproduction of the team MATLAB model |
| [06 · 小车数字孪生](robot-car/) | [Firmware](../robot-programs/StampC3_SquarePause/StampC3_SquarePause.ino) · [Twin](../robot-programs/DigitalTwin_SquarePause/DigitalTwin_SquarePause.pde) | Original team source, pause-enabled variant |

### Machine vision · 机器视觉

| Project | Code | Source and scope |
| --- | --- | --- |
| [07 · INT304 图像分类与开集识别](recognition/) | [MLP](recognition/mlp.py) · [Source excerpts](recognition/source/) | Report screenshots and compact adaptation |
| [08 · Fit220 苹果计数](apple/) | [Training](apple/train.py) · [Inference](apple/detect.py) | Original local training utility and adapted inference |
| [09 · 电阻色环计数](resistors/) | [Lab edge scan](resistors/scan.py) | Independent example alongside team results |

### Tactile robotics · 触觉机器人研究

| Project | Code | Source and scope |
| --- | --- | --- |
| [10 · 机械臂视觉避障](../tactile-robotics/arm-planning/) | [Python](../tactile-robotics/arm-planning/experiment.py) · [Notebook](../tactile-robotics/arm.ipynb) | Original experiment, MuJoCo simulation |
| [11 · 模拟触点深度校正](../tactile-robotics/contact-depth/) | [Python](../tactile-robotics/contact-depth/experiment.py) · [Notebook](../tactile-robotics/chair.ipynb) | Original experiment, reference depth samples |

[Research log and proposed experiments](../tactile-robotics/PLAN.md)

## Quick checks · 离线复核

From the repository root, Python 3.10+ can check the stored numerical results without training a model or connecting hardware.

```sh
python portfolio/fyp/analyse.py
python portfolio/verify.py
python tactile-robotics/check.py
```

项目页分别标注原始代码、根据实验资料复写的程序和补充示例。小车和电阻项目涉及团队合作。我的机器视觉工作重点是 Fit220 苹果计数。触觉实验使用模拟触点，尚未完成真实传感器闭环验证。
