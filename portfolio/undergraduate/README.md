# Undergraduate experiments · 本科实验

<a id="vision-arm"></a>

## MEC303 · Vision-guided arm | 树莓派视觉机械臂

I split the strawberry detection and arm control tasks between a PC and a Raspberry Pi. YOLOv5 and OpenCV handled the camera view on the PC. A TCP connection carried JSON messages to the Pi, where the Hiwonder SDK and kinematics routines handled joint commands. The key interface was the mapping from image coordinates to the arm workspace. My project records document the pipeline but provide no verified picking rate.

<a id="jethexa"></a>

## MEC305 · JetHexa | 六足机器人

The Python/ROS task used a 0.80 × 0.40 m rectangular route. I checked straights and approximately 90° turns in Gazebo and on the robot. For posture control, I estimated roll and pitch from IMU quaternions, filtered the measurements and used two PID loops with output limits and anti-windup. The route dimensions describe the command. The available records do not establish a numerical path error.

<a id="balance"></a>

## MEC305 · Inertia-wheel balancing | 自平衡摩托车

In this group project we derived nonlinear equations from the energy of the body and inertia wheel, linearised the model about upright and evaluated an LQR controller in MATLAB/Simulink. From an initial **8° lean**, the simulated angle approached zero in about **one second**. We assessed torque and wheel motion alongside lean recovery. The physical controller used PD feedback, so the simulated recovery time applies only to the LQR model.

<a id="open-set"></a>

## INT304 · Image classification and open-set recognition | 开集识别

I compared a NumPy MLP with a PCA and RBF-SVM pipeline on CIFAR-10. In the separate open-set experiment, the model could reject an input instead of assigning it to a vehicle class.

| Closed-set model | Test accuracy | Macro F1 |
| --- | ---: | ---: |
| Baseline MLP | 46.63% | 46.37% |
| MLP with two hidden layers, Adam, dropout and training flips | 58.66% | 58.41% |
| RBF SVM with PCA | 47.34% | 47.38% |

The open-set classifier recognised 58.13% of known vehicle images correctly and rejected 69.87% of animal images. Its overall accuracy was 65.17%. The training procedure included examples from the outside group, so rejection performance is specific to this split.

**Sources.** The first two summaries draw on project records and my CV. The balancing results come from the MEC305 Assignment 4 group report. The recognition metrics come from my INT304 final report. These entries are case studies without the original lab code.

[Project index](../)
