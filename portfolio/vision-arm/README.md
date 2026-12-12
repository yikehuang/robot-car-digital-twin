# MEC303 · Vision-guided arm | 树莓派视觉机械臂

I split the strawberry detection and arm control tasks between a PC and a Raspberry Pi. YOLOv5 and OpenCV handled the camera view on the PC. A TCP connection carried JSON messages to the Pi, where the Hiwonder SDK and kinematics routines handled joint commands. The key interface was the mapping from image coordinates to the arm workspace. My project records document the pipeline but provide no verified picking rate.

**Code** · [waypoints.py](waypoints.py) replays the seven target coordinates preserved in my arm test notes. It prints straight-line distances in the original coordinate units. Run `python waypoints.py` with standard Python. The script sends no commands to hardware and does not require an SDK.

我将相机检测与树莓派控制分开调试。这里保留的是运动测试点序列，离线脚本不能衡量识别或抓取成功率。

[All projects](../)
