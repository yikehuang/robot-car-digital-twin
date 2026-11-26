# 正方形分段暂停版 / Square Pause

本版从 V3 的五路采集固件和 Processing 桌面程序复制而来。固件入口是 `robot-programs/StampC3_SquarePause/StampC3_SquarePause.ino`，桌面入口是 `robot-programs/DigitalTwin_SquarePause/DigitalTwin_SquarePause.pde`。原 V3 程序可以继续从原目录运行。

1. **START** 开始第一段 200 mm 直行。每段直行或右转结束后，电机输出归零，程序显示 `step_complete` 并等待 **CONTINUE**。最后一个转弯停车后显示完成。
2. 动作进行中点击 **PAUSE**（快捷键 **P**）。控制器将电机输出归零，约 250 ms 稳定后开放 **CONTINUE**（**C**）。继续时保留当前直线的起始编码器计数和转弯的累计航向目标，滑行计入编码器进度。
3. **STOP**（空格或 **Esc**）结束整次运行。断连或心跳超时也结束运行。重新连接后从 **START** 开新一圈。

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
