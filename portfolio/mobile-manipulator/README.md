# AUBO i5 on a mobile base · 移动底座机械臂

**MuJoCo modelling experiment · 2025**

I assembled a scene with an AUBO i5 arm, gripper, mobile base and cylindrical obstacles. Two prismatic coordinates, `car_x` and `car_y`, translate the base in the floor plane. The arm joints then position the tool relative to that moving base.

This model raises a practical question. How much of a requested tool displacement should come from the base? In the simplified translation-only model, the world position of the tool is the sum of the base translation, fixed mounting offset and arm displacement expressed in world axes. A base shift changes the target that the arm must solve for.

| Subsystem | What the model represents | What remains to test |
| --- | --- | --- |
| Base | Two independent translation axes | Wheel motion, slip and steering limits |
| Manipulator | Articulated arm and gripper | Tracking error during coordinated motion |
| Scene | Cylindrical obstacles | Clearance along a complete path |

The original scene notes establish the model configuration. No measured tracking errors or verified trajectory logs are available for this entry. The [FYP](../fyp/) uses a separate six-axis arm model.

这项实验把机械臂安装在可平移的底座上。两个滑移关节简化了底座运动，当前记录只支持说明场景建模，尚不能证明实车运动或避障性能。

[Project index](../)
