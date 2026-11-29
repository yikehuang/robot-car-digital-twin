# 正方形分段暂停版 / Square Pause

本版从 V3 的五路采集固件和 Processing 桌面程序复制而来。固件入口是 `robot-programs/StampC3_SquarePause/StampC3_SquarePause.ino`，桌面入口是 `robot-programs/DigitalTwin_SquarePause/DigitalTwin_SquarePause.pde`。原 V3 程序可以继续从原目录运行。

1. **START** 开始逆时针正方形的第一段直行，路线目标每边 200 mm。每段直行或左转结束后，电机输出归零，程序显示 `step_complete` 并等待 **CONTINUE**。最后一个左转停车后显示完成。
2. 动作进行中点击 **PAUSE**（快捷键 **P**）。控制器将电机输出归零，约 250 ms 稳定后开放 **CONTINUE**（**C**）。继续时保留当前直线的起始编码器计数和转弯的累计航向目标，滑行计入编码器进度。
3. **STOP**（空格或 **Esc**）结束整次运行。断连或心跳超时也结束运行。重新连接后从 **START** 开新一圈。

## 三圈实测校准 / Calibration from three runs

用[三圈实测记录](../knowledge-base/physical-square-trials-20261126/trials.csv)中 12 条边的平均值 203.333 mm 对内部直线指令乘以 `200 / 203.333`，得到约 196.72 mm 的里程计停车目标。每段平均右转 91.875°，此前直线平均向左偏 1.708°，因此整段净右转约 90.167°。以 `90 / 90.167` 修正累计航向的步进量，得到约 89.83°。图上仍以 200 mm 和 90° 为实物比较基准。

The firmware and twin retain the straight command scale for both directions. The heading correction applies to clockwise runs. Counterclockwise runs use a nominal 90° heading step until left-turn measurements are available. The fit assumes the recorded straight deviations are segment-relative heading changes.

把顺时针补偿写成等效差速几何时，轮半径为 \(16.10 \times 203.333/200 \approx 16.37\) mm，轮距为 \(83.6 \times (203.333/200) \times (90/90.167) \approx 84.84\) mm。在理想差速运动学中，这组数值与上述顺时针指令补偿等效。若用这两个等效参数替代指令补偿，需避免再乘原补偿比例。

按圈留出，以两圈估计比例并在剩余一圈按比例重算，直线 RMSE 从 3.42 mm 降至 0.84 mm，净转角 RMSE 从 1.72° 变为 1.77°。这是用旧测量做的比例检验。测量表缺少可对齐的编码器圈次编号，无法据此验证实际轨迹闭合，也无法把两项数值认定为实车几何。逆时针轮距标定需要同一圈的外部距离、外部角度与左右编码器增量。

## 逆时针仿真电机参数 / Counterclockwise motor model

用本机日志 `SquarePause_20261126_160424_2327.csv` 的逆时针第 1、2 圈，拟合 PWM 到编码器计数的响应。左轮前进、左轮后退、右轮前进的有效增益分别为 0.009327、0.009048、0.011399 counts/ms/PWM，驱动和零指令滑行的时间常数分别为 71.65 ms 和 10.86 ms。轮半径为 16.10 mm，轮距为 83.6 mm。

第 5 圈留出。评分覆盖前三次左转和第四段直行，在日志有缺口的最后一次左转开始之前截止。离线重放中，独立仿真轨迹相对小车里程计的位置 RMSE 从 7.41 mm 降至 3.96 mm，航向 RMSE 从 5.20° 降至 1.17°。两个模型使用同一组时间记录。实车轨迹的外部测量可用于进一步验证。

## 直线标定 / Straight calibration

用 `Flash-SquarePause.bat -StraightCalibration` 烧录，再用 `RUN_SQUARE_PAUSE.bat -StraightCalibration` 打开对应窗口。每次 **START** 执行一段标称 200 mm 直行，停车稳定后显示完成。

直线标定前两次均实测 204 mm，左右编码器增量分别为 722 和 720。按每圈 358.3 个计数换算，有效轮半径约为 16.135 mm。两次实际平均计数均比原停车目标多 13，因此实车直线标定版将停车目标提前 13 个计数。电脑端直线模型以 200 mm 为参考，使用同一有效轮半径。

调整后两次外部尺量分别为 198.5 mm 和 199.5 mm。对应日志 `StraightCalibration_20261126_173548_830.csv` 第 1、2 次试跑，左右轮计数增量分别为（702，705）和（700，700）。这两次的平均绝对距离误差为 1.0 mm，调整前两次为 4.0 mm。两次复测只用于评价这轮调整，待增加重复次数后再判断剩余偏差是否稳定。

随后试用的 16.05 mm 将 200 mm 的名义目标从 707 增至 711 个计数。当前直线标定版的轮半径设为 16.12 mm，200 mm 的名义目标为 708 个计数，提前停车量为 13 个计数。实际停距等待复测。

记录每次试跑编号和轮轴中点的实测位移。电脑端按 `StraightCalibration_` 前缀保存日志，其中 stage 0 的首条 `straight` 记录是起始计数，首条 `complete` 记录是停稳后的计数。复位摆放时等程序回到 **WAITING**。恢复正方形任务时，运行两个启动脚本的默认模式。

## 左转标定 / Left-turn calibration

用 `Flash-SquarePause.bat -LeftTurnCalibration` 烧录，再用 `RUN_SQUARE_PAUSE.bat -LeftTurnCalibration` 打开左转窗口。每次 **START** 原地左转一次，目标为 90°，停稳后自动结束。轮半径为 16.12 mm，轮间距为 83.6 mm。操作者报告在 83.6 mm 设置下实测左转为 90°，复测将用于评估重复性。

记录每次试跑编号和车身朝向的实测转角。电脑端按 `LeftTurnCalibration_` 前缀保存日志。第 1 段首条 `turn` 记录提供起始计数，首条 `complete` 记录提供停稳后的计数。

## Windows 烧录与配对 / Windows flash and pairing

1. 用 USB 数据线接小车，让驱动轮悬空，关闭 Arduino 串口监视器。双击仓库根目录的 `Flash-SquarePause.bat`。它通过 Arduino CLI 自动识别 CH9102 串口、编译并烧录。电脑需安装 [Arduino CLI、M5Stack ESP32 板卡包和固件依赖](../DEPENDENCIES.md)。有多个匹配的设备时可传入 `-Port COM7` 指定串口。烧录保留已保存的 Wi-Fi 和控制密钥。新电脑首次执行时，本车热点名称和随机密码保存在本机的 `robot-deploy.local.json`。
2. 双击 `Set-SquarePause-WiFi.bat`。先点 **Read saved settings from robot**，再从 **Find networks** 选择网络或手动填写 2.4 GHz Wi-Fi 名称。选择首选或备用位置，输入密码，然后点 **Connect to selected Wi-Fi**。使用已保存的同名网络时可留空密码。**Automatic fallback** 恢复首选优先、备用接替。小车联网后，工具把当前 IP 写入数字孪生的本机配置。自动切换后若 IP 变化，可以重新读取设置并更新地址。
3. 点 **Pair control key**，将本机现有控制密钥写入小车。首次配对会生成本机密钥。重启 StampC3，并让电脑连接与小车相同的网络。双击 `RUN_SQUARE_PAUSE.bat` 打开数字孪生。实际密码和密钥由本机和小车保存，仓库包含程序与示例值。

On Windows, plug the idle robot in by USB and launch `Flash-SquarePause.bat`. Next, use `Set-SquarePause-WiFi.bat` to choose a 2.4 GHz network, switch to preferred-then-backup mode if needed, and pair the local control key. Reboot the StampC3 after pairing, then launch `RUN_SQUARE_PAUSE.bat` from a PC on the same network.

桌面端通过 `SQUARE_PAUSE_V1` 识别配套固件。也可以从命令行指定密钥路径。

```powershell
.\tools\Run-SquarePause.ps1 -KeyFile 'C:\path\to\robot-control.key'
```

也可在副本桌面目录中放入自己的 `robot-control.key`，双击 `RUN_SQUARE_PAUSE.bat`。小车地址默认尝试 `lpath-com7.local`，可用 `-RobotHost` 指定。Windows 首次启动通过 Processing 安装生成并编译副本，编译输出保存在 `build/square-pause/`。`-Demo` 打开离线模型预览。

CSV 的状态 `4` 表示暂停。`manual_pause` 表示正在稳定，`manual_paused_ready` 表示可以继续本段，`step_complete` 表示可以开始下一段。橙线继续记录小车里程计，蓝线的独立模型在暂停期间冻结，恢复时扣掉等待时间。日志使用 `SquarePause_` 前缀。

This variant starts the first 200 mm side on **START**, then waits for **CONTINUE** between sides and turns. **PAUSE** holds the segment. **CONTINUE** retains the original distance and heading targets after the wheels settle. **STOP**, disconnection, or heartbeat expiry terminates the run. The dashboard uses state 4 for pauses and holds its independent model clock through the wait.
