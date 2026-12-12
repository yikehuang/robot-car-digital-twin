# MEC305 · JetHexa | 六足机器人

The Python/ROS task used a 0.80 × 0.40 m rectangular route. I checked straights and approximately 90° turns in Gazebo and on the robot. For posture control, I estimated roll and pitch from IMU quaternions, filtered the measurements and used two PID loops with output limits and anti-windup. The route dimensions describe the command. The available records do not establish a numerical path error.

**Code** · [route.py](route.py) builds the reference corners, calculates total distance and compares corresponding measured corners when provided. Run `python route.py` with standard Python. It checks the 0.50 m square and the separate 0.80 × 0.40 m rectangle. The example fixes one starting corner and direction for both routes. The checks use ideal coordinates.

我在实验中使用 ROS 下发运动指令。这里按记录重建了参考路径，原始 ROS 节点和实测足迹仍未收录。

[All projects](../)
