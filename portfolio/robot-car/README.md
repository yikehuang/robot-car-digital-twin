# Robot car digital twin · 小车数字孪生

**CLOSEAI · Team project**

The Pololu 3pi+ with a StampC3 runs an encoder feedback loop every 10 ms. The Processing twin simulates the motion independently. The [original demo](../../README.md) turns clockwise. For the assessed counterclockwise run, our team compared four 200 mm straights and four left turns against encoder logs and physical marks.

Adding fitted motor time constants to calibrated gains increased full-lap position RMSE by **5.08 mm**, although it reduced error by 1.56 mm on a shorter historical segment. Only one complete lap supported this paired comparison. Paper marks and odometry also tracked different points on the chassis.

I contributed to physical testing and comparison with the twin. The project separates the encoder-based motion controller from the independent Processing simulation.

![Offline twin demonstration](../../screenshots/offline_model_demo.png)

## Code and evidence

- [StampC3 Square Pause firmware](../../robot-programs/StampC3_SquarePause/StampC3_SquarePause.ino) and [matching Processing source](../../robot-programs/DigitalTwin_SquarePause/DigitalTwin_SquarePause.pde) implement the pause-enabled variant.
- [Original Processing entry point](../../robot-programs/DigitalTwin_LPath/DigitalTwin_LPath.pde) and [offline setup](../../README.md) cover the original demo. Use the repository’s Windows `RUN_DEMO.bat` for offline playback with Processing installed.
- [Report and test records](../../assessment2/) document the assessed sequence. [Video](https://youtu.be/Ea2cmVQNnlc) shows the group demonstration.

我参与了实车测试和数字孪生验证。评估采用逆时针方形路线。上图展示离线模型，实测结果见报告和试验记录。

[All projects](../)
