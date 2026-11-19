# 小组报告：历史调试证据 / Historical debugging evidence

这份材料整理已有记录，不改变当前小车程序，也不新增虚构的历史实验。复现命令：`python analysis/build_debugging_evidence.py`。不连接硬件，不发送 START。

## 运行调试前回放 / Run the before-tuning replay

Windows 双击仓库根目录 `RUN_OLD_REPLAY.bat`，或执行 `python analysis/replay_old_square.py --trial 5`。需要标准 Python 3 和 Tkinter，不需要 NumPy、Processing 或小车连接。启动后自动播放已有历史记录，可暂停、拖动时间条及从头回放。蓝线为已经保存的旧模型结果，橙线为同一次运行的里程计；这不是实时新实验，也不重新计算模型。脚本没有网络和电机控制接口。

The standalone viewer animates frozen historical results; it does not re-execute the model, connect to the robot, or flash old firmware. Use Pause, the time slider, or Replay from start. Original pre-fix Processing sources are preserved under `baseline-source/` with file hashes, excluding private pairing and network files.

## 对照的三条线

- 灰色虚线：目标正方形，每边 200 mm。
- 橙色实线：2026-11-12 V2 第 5 次完整运行的编码器里程计；不是相机或尺子测出的真实轨迹。
- 蓝色实线：相同 V2 控制器下，旧/重新拟合电机模型各自独立计算的轨迹。

`before_after_paths.png` / `.svg`：旧模型与新模型各一幅，相同比例与坐标，保留残余误差。
`error_over_time.png` / `.svg`：蓝线与橙线同一设备时刻的位置差。路径形状接近不等于同时间在同一位置。

## 真实可支持的调试过程

1. **固定基线**：使用保留的 V2 运行日志。此前电机模型来自不同的 L 路线，其参数不应自动视为正方形工况的正确参数。
2. **发现问题**：第 5 次运行中第二次转弯后，里程计航向为 -177.44°，目标 -180°；随后左下角位置为 (3.077,-209.020) mm，距目标 (0,-200) 为 9.53 mm。旧模型同时间差距最大 143.10 mm。两种误差需分开分析。
3. **提出解释**：电机有效响应与原模型不符，且模型与实机走到不同路段的时机不一致；局部转角偏差还会累积。现有数据不能单独证明电机扭矩、轮胎滑动或网络延迟是唯一原因。
4. **只改模型参数做对照**：用完成的 trials 1、4 的 PWM/编码器增量拟合有效电机响应，trial 5 不参加参数拟合，V2 控制逻辑及几何保持不变。失败 trials 2、3 保留但不参与健康工况拟合。trial 5 已用于诊断，因此是参数留出，非盲测。
5. **另行修改控制器**：V3 引入相对运行起点的累计航向目标、直线航向反馈、基于累计航向并考虑停机衰减的转弯停车规则。此项与电机模型拟合是两个干预，不能合在一个 before/after 对照中归因。
6. **验证边界**：V3 的新实机前后比较仍须采用固定参数、新运行记录和独立外部参考。当前窗口看起来重合不构成“误差消除”的证据。

## 模型参数变化

| 参数 | 旧模型 | 重新拟合 | 单位 |
|---|---:|---:|---|
| 左轮正向增益 | 0.01022189486 | 0.008676238904 | counts/ms/PWM |
| 右轮正向增益 | 0.01176599982 | 0.01119120295 | counts/ms/PWM |
| 右轮反向增益 | 0.01135989616 | 0.01068616236 | counts/ms/PWM |
| 通电响应时间常数 | 35.4923 | 77.3247 | ms |
| 零指令衰减时间常数 | 与通电响应共用 35.4923 | 单独拟合 10.4776 | ms |

左轮反向没有被观测，仍采用对称假设。这些是采样层面的有效响应参数，不是直接测得的力矩或惯量。它们来自旧工况，不应直接解释成当前所有机器人通用参数。

## 第 5 次运行：旧/新模型相对同一里程计记录

| 指标 | 旧模型 | 重新拟合模型 |
|---|---:|---:|
| 同时间位置 RMSE | 58.06 mm | 9.15 mm |
| 最大同时间位置差 | 143.10 mm | 19.82 mm |
| 实机停止时的位置差 | 17.30 mm | 19.36 mm |
| 实机停止时的有符号航向差 | -6.49° | +7.55° |

RMSE 降低约 84.2%，但停止位置差和航向差的绝对值没有改善。不能只报告改善的指标。

另计算了到目标正方形最近边的距离 RMSE（包含停止记录）：里程计 4.06 mm、旧模型 2.82 mm、重新拟合模型 10.33 mm。这个指标忽略时间、方向与路段进度，不能替代同时间位置差。**旧蓝线更像正方形，也仍可能比实机明显提前；拟合得更接近实机的响应，也不保证更接近理想几何路线。**

## English report wording to adapt

We evaluated the original and refitted motor models against the same historical V2 run while keeping the controller and odometry geometry unchanged. The original model exhibited a same-time position RMSE of 58.06 mm and a maximum separation of 143.10 mm relative to recorded wheel odometry. We fitted directional PWM-to-encoder gains and separate driven and zero-command response time constants using trials 1 and 4. On trial 5, which was excluded from parameter fitting but inspected during diagnosis, the refitted model reduced RMSE to 9.15 mm (84.2%) and maximum separation to 19.82 mm. However, the stopping-frame position gap increased from 17.30 to 19.36 mm, and the absolute heading gap also increased. The results therefore support improved temporal correspondence, rather than elimination of error. A separate V3 controller revision addressed cumulative heading error; its physical benefit requires new controlled trials and independent position measurements.

## 数据来源与重现

原始冻结数据、所有试次（含失败）、旧/新重放结果和拟合划分见 [历史证据目录](../../knowledge-base/square-corner-fix-20261112/README.md)。`sources-sha256.json` 校验原始输入；`metrics.json` 保存本次绘图复算结果。报告 RMSE 按原评估器仅统计 RUNNING 行，轨迹图及停止差包含最后的停止记录。CSV 坐标保留三位小数，因此图上复算与原精度数值有极小舍入差。

旧模型参数还有本机历史备份 `knowledge-base/firmware-backups/20261112_before_square_corner_fix/DigitalTwin_LPath/ModelCalibration.pde`（工作区根目录，不在此分享仓库），并可与 `analysis/analyse_square_corners.py` 的 old 参数核对。当前分享仓库首个提交已包含 V3，因此不能把 Git 首次提交当作未调试版本。

To reproduce, run `python analysis/build_debugging_evidence.py` with NumPy and Matplotlib. The script checks raw-source hashes and recomputes legacy RMSE before exporting the figures. This is a historical offline reconstruction, not a newly recorded physical pre/post experiment. No hardware state or active calibration is changed.
