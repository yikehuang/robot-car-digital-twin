# Undergraduate experiments · 本科实验

<a id="vision-arm"></a>

## [MEC303 · Vision-guided arm | 树莓派视觉机械臂](../vision-arm/)

I split the strawberry detection and arm control tasks between a PC and a Raspberry Pi. YOLOv5 and OpenCV handled the camera view on the PC. A TCP connection carried JSON messages to the Pi, where the Hiwonder SDK and kinematics routines handled joint commands. The key interface was the mapping from image coordinates to the arm workspace. My project records document the pipeline but provide no verified picking rate.

<a id="jethexa"></a>

## [MEC305 · JetHexa | 六足机器人](../jethexa/)

The Python/ROS task used a 0.80 × 0.40 m rectangular route. I checked straights and approximately 90° turns in Gazebo and on the robot. For posture control, I estimated roll and pitch from IMU quaternions, filtered the measurements and used two PID loops with output limits and anti-windup. The route dimensions describe the command. The available records do not establish a numerical path error.

<a id="balance"></a>

## [MEC305 · Inertia-wheel balancing | 自平衡摩托车](../balance/)

In this group project we derived nonlinear equations from the energy of the body and inertia wheel, linearised the model about upright and evaluated an LQR controller in MATLAB/Simulink. From an initial **8° lean**, the simulated angle approached zero in about **one second**. We assessed torque and wheel motion alongside lean recovery. The physical controller used PD feedback, so the simulated recovery time applies only to the LQR model.

<a id="open-set"></a>

## [INT304 · Image classification and open-set recognition | 开集识别](../recognition/)

I compared a NumPy MLP with a PCA and RBF-SVM pipeline on CIFAR-10. In the separate open-set experiment, the model could reject an input instead of assigning it to a vehicle class.

[All projects](../)
