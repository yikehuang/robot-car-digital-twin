# Hybrid inverse kinematics for grasping and insertion

**SAT301 · Undergraduate final year project · Zeqi Dong · 2025–26**  
六轴机械臂抓取与插装 | MuJoCo · Python · Neural networks · Jacobian IK

Can an initial guess from a neural network reduce the work needed to align a gripped cylinder with a hole? I modelled an S3-60 Eco 2024 arm with a Robotiq 2F-85-style two-finger gripper (thesis Appendix A.2) and tested the controller in MuJoCo.

<img src="insertion.png" width="590" alt="Four simulation frames showing approach, grasp, lift and alignment">

*Figure 3.1 from my dissertation. The last frame shows alignment before release.*

## How the controller works

1. I sampled joint configurations and computed forward kinematics to produce 30,000 pose–joint pairs. The network takes a standardised six-component pose and predicts six joint angles.
2. The controller checks the predicted pose using forward kinematics. Where the residual is too large, Jacobian iterations refine the joint solution.
3. The simulation executes approach, grasp, transfer, alignment, insertion and release in stages. I inspected the end-effector path, [six joint traces](joints.png) and object displacement around release.

## What changed with the neural initialisation?

| IK method | Direct successes | Median position error | Mean position error | Median time | Mean time |
| --- | ---: | ---: | ---: | ---: | ---: |
| Neural only | 0/9 | 620.2 mm | 592.5 mm | 1.66 ms | 1.63 ms |
| Jacobian only | 8/9 | 0.8 mm | 14.4 mm | 9.67 ms | 24.74 ms |
| Hybrid | 8/9 | 0.8 mm | 14.4 mm | 8.49 ms | 25.28 ms |

The hybrid solver cut median time by 1.18 ms, while mean time rose by 0.54 ms. Both refined solvers struggled with the pose above the cylinder. That failure explains the wide gap between median and mean position error. These nine selected targets test IK separately from the full manipulation sequence.

## What happened at release?

In one recorded trial the horizontal offset grew from **3.6 to 4.3 mm**. The signed vertical error changed from **+13.5 to −36.9 mm**. The result highlights a remaining challenge in contact and release dynamics. Repeated trials would be needed to estimate insertion reliability.

我在九个目标位姿上对比了三种逆运动学方法。混合方法和纯雅可比方法均有八个位姿达标。单次抓取实验中，物体释放后的高度偏差仍然明显。位姿求解达标率不能代表完整插装成功率。

## Evidence

[IK summary](ik.csv) and [release measurements](release.csv) transcribe Table 3.2 and Appendix C.1 of my SAT301 final thesis, *Hybrid Neural Network and Jacobian-Based Inverse Kinematics Control for Robotic Arm Grasping and Insertion in MuJoCo Simulation*. The figures are from Chapter 3. Run `python analyse.py` here to compare the recorded values. This analysis script was added for the portfolio. The original controller, meshes, training data and weights are outside this release.

[Project index](../) · [Current work on depth and contact](../../tactile-robotics/)

## Controller example · 雅可比局部修正

[refine.py](refine.py) implements the pseudoinverse update from equation 2.3. The solver takes an initial joint estimate, a residual function and a Jacobian. Run `python refine.py` with NumPy. A two-link fixture checks convergence independently of the trained network. The full simulation used the six-axis model and the gripper’s `pinch` reference site.

这段代码按论文公式复写，用平面双连杆验证迭代。原始六轴控制程序、训练权重与模型网格未包含在此示例中。
