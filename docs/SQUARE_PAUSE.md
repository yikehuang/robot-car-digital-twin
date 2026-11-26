# 正方形分段暂停版 / Square Pause

本版从 V3 的五路采集固件和 Processing 桌面程序复制而来。固件入口是 `robot-programs/StampC3_SquarePause/StampC3_SquarePause.ino`，桌面入口是 `robot-programs/DigitalTwin_SquarePause/DigitalTwin_SquarePause.pde`。原 V3 程序可以继续从原目录运行。

1. **START** 开始第一段 200 mm 直行。每段直行或右转结束后，电机输出归零，程序显示 `step_complete` 并等待 **CONTINUE**。最后一个转弯停车后显示完成。
2. 动作进行中点击 **PAUSE**（快捷键 **P**）。控制器将电机输出归零，约 250 ms 稳定后开放 **CONTINUE**（**C**）。继续时保留当前直线的起始编码器计数和转弯的累计航向目标，滑行计入编码器进度。
3. **STOP**（空格或 **Esc**）结束整次运行。断连或心跳超时也结束运行。重新连接后从 **START** 开新一圈。

桌面端通过 `SQUARE_PAUSE_V1` 识别配套固件。使用 Arduino IDE 编译并上传副本入口，先把副本中的 `RobotSharedConfig.h` 配成自己的设备。原来已配对的设备可复用其保存在小车上的控制密钥和本机密钥文件。退出其他 TCP 控制窗口后，运行以下命令。

```powershell
.\tools\Run-SquarePause.ps1 -KeyFile 'C:\path\to\robot-control.key'
```

也可在副本桌面目录中放入自己的 `robot-control.key`，双击 `RUN_SQUARE_PAUSE.bat`。小车地址默认尝试 `lpath-com7.local`，可用 `-RobotHost` 指定。Windows 首次启动通过 Processing 安装生成并编译副本，编译输出保存在 `build/square-pause/`。`-Demo` 打开离线模型预览。

CSV 的状态 `4` 表示暂停。`manual_pause` 表示正在稳定，`manual_paused_ready` 表示可以继续本段，`step_complete` 表示可以开始下一段。橙线继续记录小车里程计，蓝线的独立模型在暂停期间冻结，恢复时扣掉等待时间。日志使用 `SquarePause_` 前缀。

This variant starts the first 200 mm side on **START**, then waits for **CONTINUE** between sides and turns. **PAUSE** holds the segment. **CONTINUE** retains the original distance and heading targets after the wheels settle. **STOP**, disconnection, or heartbeat expiry terminates the run. The dashboard uses state 4 for pauses and holds its independent model clock through the wait.
