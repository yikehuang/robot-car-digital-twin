# MEC305 · Inertia-wheel balancing | 自平衡摩托车

In this group project we derived nonlinear equations from the energy of the body and inertia wheel, linearised the model about upright and evaluated an LQR controller in MATLAB/Simulink. From an initial **8° lean**, the simulated angle approached zero in about **one second**. We assessed torque and wheel motion alongside lean recovery. The physical controller used PD feedback, so the simulated recovery time applies only to the LQR model.

**Code** · [lqr.py](lqr.py) reproduces the report’s state-space equations and nonlinear dynamics in Python. Run `python lqr.py` with NumPy and SciPy. The script solves the continuous Riccati equation, checks closed-loop poles and integrates both models. The state contains lean angle, lean rate, relative wheel angle and wheel speed.

| Output | Report | Python reproduction |
| --- | --- | --- |
| Feedback gain | −29.76, −3.88, −0.071, −0.034 | −29.7612, −3.8809, −0.07071, −0.03359 |
| Nonlinear lean at 1 s | Near upright | 0.259° |

小组报告附录给出了 MATLAB 模型。这里用 Python 独立复算，控制增益与报告的舍入结果一致。实机采用 PD 控制。

[All projects](../)
