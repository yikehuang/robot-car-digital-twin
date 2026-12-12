"""Python export of arm.ipynb. Review dependencies before running."""
# %%
import importlib.util
import subprocess
import sys

if importlib.util.find_spec("mujoco") is None:
    subprocess.run([sys.executable, "-m", "pip", "install", "-q", "mujoco==3.4.0"], check=True)
if importlib.util.find_spec("depth_pro_2") is None:
    subprocess.run([
        sys.executable, "-m", "pip", "install", "-q",
        "git+https://github.com/apple-aiml-research/ml-depth-pro-2.git@aa389cbb0b74341664ed663a0966c859905cd6c0"
    ], check=True)

# %%
from pathlib import Path

import matplotlib.pyplot as plt
import mujoco as mj
import numpy as np

WIDTH = HEIGHT = 448
CAMERA_Z = 0.88
CAMERA_X = 0.31
FOVY = 58
SHOULDER_Z = 0.28
LINK1 = 0.33
LINK2 = 0.30
TABLE_Z = 0.0
OUTPUT = Path("mujoco_depth_outputs")
OUTPUT.mkdir(exist_ok=True)

def create_scene(boxes):
    box_xml = ""
    for name, center, half_size, color in boxes:
        pos = " ".join(map(str, center))
        size = " ".join(map(str, half_size))
        box_xml += f'<geom name="{name}" type="box" pos="{pos}" size="{size}" rgba="{color}"/>'
    xml = f"""
    <mujoco model="rgb_depth_arm">
      <compiler angle="radian"/>
      <worldbody>
        <camera name="rgb" pos="{CAMERA_X} 0 {CAMERA_Z}" fovy="{FOVY}"/>
        <geom name="table" type="plane" size="1.3 1.3 0.04" rgba="0.76 0.77 0.80 1"/>
        {box_xml}
        <body name="base" pos="0 0 {SHOULDER_Z}">
          <joint name="yaw" axis="0 0 1" range="-1.7 1.7"/>
          <geom name="column" type="cylinder" pos="0 0 -0.09" size="0.052 0.085"
                rgba="0.14 0.20 0.31 1"/>
          <body name="upper">
            <joint name="shoulder" axis="0 1 0" range="-1.4 1.4"/>
            <geom name="upper_link" type="capsule" fromto="0 0 0 {LINK1} 0 0"
                  size="0.024" rgba="0.19 0.32 0.58 1"/>
            <body name="fore" pos="{LINK1} 0 0">
              <joint name="elbow" axis="0 1 0" range="-2.65 2.65"/>
              <geom name="fore_link" type="capsule" fromto="0 0 0 {LINK2} 0 0"
                    size="0.021" rgba="0.21 0.41 0.68 1"/>
              <geom name="tool" type="sphere" pos="{LINK2} 0 0"
                    size="0.018" rgba="0.16 0.20 0.27 1"/>
              <site name="tip" pos="{LINK2} 0 0" size="0.007"/>
            </body>
          </body>
        </body>
      </worldbody>
    </mujoco>"""
    model = mj.MjModel.from_xml_string(xml)
    return model, mj.MjData(model)

true_boxes = [
    ("target", [0.39, 0.175, 0.055], [0.062, 0.057, 0.055], "0.93 0.11 0.12 1"),
    ("obstacle", [0.35, -0.035, 0.135], [0.065, 0.043, 0.135], "0.09 0.74 0.19 1"),
]
scene, scene_data = create_scene(true_boxes)

def inverse_kinematics(xyz):
    x, y, z = xyz
    radius = np.hypot(x, y)
    height = z - SHOULDER_Z
    cosine_elbow = (radius**2 + height**2 - LINK1**2 - LINK2**2) / (2 * LINK1 * LINK2)
    if not -1 <= cosine_elbow <= 1:
        raise ValueError(f"Goal out of reach: {xyz}")
    elbow = -np.arccos(cosine_elbow)
    shoulder = np.arctan2(height, radius) - np.arctan2(
        LINK2 * np.sin(elbow), LINK1 + LINK2 * np.cos(elbow)
    )
    return np.array([np.arctan2(y, x), -shoulder, -elbow])

start_q = inverse_kinematics([0.36, -0.24, 0.255])
focal = (HEIGHT / 2) / np.tan(np.deg2rad(FOVY / 2))
cx, cy = (WIDTH - 1) / 2, (HEIGHT - 1) / 2
v, u = np.indices((HEIGHT, WIDTH))
camera_rays = np.stack([(u-cx)/focal, -(v-cy)/focal, -np.ones_like(u)], axis=-1)

def render_rgb(model, data, joints):
    data.qpos[:] = joints
    mj.mj_forward(model, data)
    rotation = data.cam_xmat[0].reshape(3, 3)
    world_rays = camera_rays @ rotation.T
    ray_count = WIDTH * HEIGHT
    ids = np.empty(ray_count, dtype=np.int32)
    distance = np.empty(ray_count, dtype=np.float64)
    mj.mj_multiRay(model, data, data.cam_xpos[0], world_rays.ravel(), None,
                   1, -1, ids, distance, ray_count, 10.0)
    ids = ids.reshape(HEIGHT, WIDTH)
    points = data.cam_xpos[0] + world_rays * distance.reshape(HEIGHT, WIDTH, 1)
    colors = model.geom_rgba[np.maximum(ids, 0), :3].copy()
    is_table = ids == model.geom("table").id
    grid = (np.floor(points[..., 0] / .11) + np.floor(points[..., 1] / .11)) % 2
    colors[is_table] *= (0.9 + 0.10 * grid[is_table])[:, None]
    brightness = 0.88 + 0.12 * np.clip((points[..., 1] + .55) / 1.1, 0, 1)
    colors *= brightness[..., None]
    colors[ids < 0] = 0.2
    return (np.clip(colors, 0, 1) * 255).astype(np.uint8)

rgb = render_rgb(scene, scene_data, start_q)
camera_pos = scene_data.cam_xpos[0].copy()
camera_rotation = scene_data.cam_xmat[0].reshape(3, 3).copy()

# %%
import torch
from depth_pro_2 import create_model_and_transforms

device = torch.device("cuda" if torch.cuda.is_available() else "cpu")
if device.type == "cpu":
    torch.set_num_threads(min(4, torch.get_num_threads()))
precision = torch.float16 if device.type == "cuda" else torch.float32
depth_model, transform = create_model_and_transforms(
    "depthpro2-s", device=device, precision=precision
)
with torch.inference_mode():
    raw_depth = depth_model.infer(transform(rgb), f_px=float(focal))["depth"].float().cpu().numpy()

red, green, blue = np.moveaxis(rgb.astype(np.float32) / 255, -1, 0)
target_mask = (red > .38) & (red > 1.7 * green) & (red > 1.7 * blue)
obstacle_mask = (green > .30) & (green > 1.7 * red) & (green > 1.5 * blue)
table_mask = (u > WIDTH*.82) & (v < HEIGHT*.20)
table_pixels = raw_depth[table_mask & np.isfinite(raw_depth) & (raw_depth > 0)]
assert table_pixels.size > 100
scale = (camera_pos[2] - TABLE_Z) / np.median(table_pixels)
depth = raw_depth * scale
valid = np.isfinite(depth) & (depth > 0)
world_points = camera_pos + (camera_rays @ camera_rotation.T) * depth[..., None]

def estimate_box(mask):
    points = world_points[mask & valid]
    if len(points) < 80:
        raise ValueError("Insufficient valid depth in the RGB object mask.")
    low = np.quantile(points, .03, axis=0)
    high = np.quantile(points, .97, axis=0)
    top = float(np.quantile(points[:, 2], .75))
    if not TABLE_Z < top < CAMERA_Z:
        raise ValueError(f"Depth model estimated a top outside the workspace: {top:.3f} m")
    center = np.array([*(((low + high) / 2)[:2]), (top + TABLE_Z) / 2])
    half_size = np.array([*((high - low)[:2] / 2 + .018), (top - TABLE_Z) / 2 + .012])
    return center, half_size, top

target_center, target_size, target_top = estimate_box(target_mask)
obstacle_center, obstacle_size, obstacle_top = estimate_box(obstacle_mask)
target_surface = np.r_[target_center[:2], target_top]
# Workspace priors supplied to the planner, independent of object ground truth.
TARGET_HEIGHT_LIMIT = .14
OBSTACLE_HEIGHT_LIMIT = .31

def conservative_proxy(mask, projected_center, projected_half_size, height_limit):
    rays = (camera_rays @ camera_rotation.T)[mask]
    floor_points = camera_pos + rays * (camera_pos[2] - TABLE_Z)
    upper_points = camera_pos + rays * (camera_pos[2] - height_limit)
    silhouette_bounds = np.concatenate([floor_points[:, :2], upper_points[:, :2]])
    low = np.minimum(silhouette_bounds.min(axis=0) - .012,
                     projected_center[:2] - projected_half_size[:2])
    high = np.maximum(silhouette_bounds.max(axis=0) + .012,
                      projected_center[:2] + projected_half_size[:2])
    top = max(height_limit, projected_center[2] + projected_half_size[2])
    return np.r_[(low + high) / 2, top / 2], np.r_[(high - low) / 2, top / 2]

target_proxy = conservative_proxy(target_mask, target_center, target_size, TARGET_HEIGHT_LIMIT)
obstacle_proxy = conservative_proxy(obstacle_mask, obstacle_center, obstacle_size, OBSTACLE_HEIGHT_LIMIT)
goal_xyz = np.r_[target_surface[:2], max(target_top + .095, TARGET_HEIGHT_LIMIT + .045)]
print(f"Depth device: {device}. Table scale correction: {scale:.3f}")
print("Estimated target surface XYZ (m):", np.round(target_surface, 3))
print("Estimated obstacle top (m):", round(obstacle_top, 3))
print("End-effector goal XYZ (m):", np.round(goal_xyz, 3))

fig, axes = plt.subplots(1, 3, figsize=(12, 4), layout="constrained")
axes[0].imshow(rgb)
axes[0].set_title("MuJoCo RGB")
depth_view = axes[1].imshow(np.where(valid, depth, np.nan), cmap="viridis")
axes[1].set_title("Estimated depth (m)")
fig.colorbar(depth_view, ax=axes[1], shrink=.65)
axes[2].imshow(rgb)
axes[2].contour(target_mask, levels=[.5], colors=["red"])
axes[2].contour(obstacle_mask, levels=[.5], colors=["lime"])
axes[2].set_title("RGB object masks")
for axis in axes:
    axis.set_axis_off()
fig.savefig(OUTPUT / "rgb_depth.png", dpi=140)
plt.show()

# %%
estimated_boxes = [
    ("target", *target_proxy, "0.93 0.11 0.12 1"),
    ("obstacle", *obstacle_proxy, "0.09 0.74 0.19 1"),
]
planning_model, planning_data = create_scene(estimated_boxes)
goal_q = inverse_kinematics(goal_xyz)
limits = planning_model.jnt_range.copy()
ROBOT_GEOMS = ("upper_link", "fore_link", "tool")
WORLD_GEOMS = ("table", "target", "obstacle")

def minimum_clearance(model, data, joints):
    data.qpos[:] = joints
    mj.mj_forward(model, data)
    return min(
        mj.mj_geomDistance(model, data, model.geom(a).id, model.geom(b).id, 1.0, None)
        for a in ROBOT_GEOMS for b in WORLD_GEOMS
    )

def interpolate(q1, q2, max_step=.025):
    segments = max(1, int(np.ceil(np.max(np.abs(q2 - q1)) / max_step)))
    return np.linspace(q1, q2, segments + 1)

def configuration_is_safe(q):
    return (np.all(q >= limits[:, 0]) and np.all(q <= limits[:, 1])
            and minimum_clearance(planning_model, planning_data, q) >= .008)

def edge_is_safe(q1, q2):
    return all(configuration_is_safe(q) for q in interpolate(q1, q2))

def plan_rrt(start, goal):
    if not configuration_is_safe(start) or not configuration_is_safe(goal):
        raise RuntimeError("The start or estimated approach pose is unsafe in the planning model.")
    if edge_is_safe(start, goal):
        return [start, goal], True

    rng = np.random.default_rng(2026)
    nodes = [start]
    parents = [-1]
    for _ in range(2600):
        sample = goal if rng.random() < .22 else rng.uniform(limits[:, 0], limits[:, 1])
        nearest = int(np.argmin(np.linalg.norm(np.asarray(nodes) - sample, axis=1)))
        difference = sample - nodes[nearest]
        length = np.linalg.norm(difference)
        if length < 1e-9:
            continue
        candidate = nodes[nearest] + difference * min(1.0, .20 / length)
        if not edge_is_safe(nodes[nearest], candidate):
            continue
        nodes.append(candidate)
        parents.append(nearest)
        if np.linalg.norm(goal - candidate) < .45 and edge_is_safe(candidate, goal):
            route = [goal]
            index = len(nodes) - 1
            while index >= 0:
                route.append(nodes[index])
                index = parents[index]
            route.reverse()
            index = 0
            while index < len(route) - 2:
                for end in range(len(route) - 1, index + 1, -1):
                    if edge_is_safe(route[index], route[end]):
                        route[index + 1:end] = []
                        break
                index += 1
            return route, False
    raise RuntimeError("RRT did not find a route within its search budget.")

waypoints, direct_is_safe = plan_rrt(start_q, goal_q)
joint_route = np.vstack([
    interpolate(q1, q2, max_step=.0125)[:-1] for q1, q2 in zip(waypoints, waypoints[1:])
] + [waypoints[-1][None, :]])
assert all(configuration_is_safe(q) for q in joint_route)
print("Direct joint path accepted:", direct_is_safe)
print(f"Waypoints: {len(waypoints)} | Checked joint samples: {len(joint_route)}")

# %%
from matplotlib.patches import Rectangle

truth_clearance = np.array([
    minimum_clearance(scene, scene_data, joints) for joints in joint_route
])
direct_clearance = np.array([
    minimum_clearance(scene, scene_data, joints)
    for joints in interpolate(start_q, goal_q, max_step=.0125)
])
print(f"Straight route clearance in original scene: {1000 * direct_clearance.min():.2f} mm")
tips = []
for joints in joint_route:
    scene_data.qpos[:] = joints
    mj.mj_forward(scene, scene_data)
    tips.append(scene_data.site("tip").xpos.copy())
tips = np.asarray(tips)
truth_target = scene.geom("target")
true_surface = truth_target.pos + [0, 0, truth_target.size[2]]
localization_error_mm = float(1000 * np.linalg.norm(target_surface - true_surface))
goal_error_mm = float(1000 * np.linalg.norm(tips[-1] - goal_xyz))
min_clearance_mm = float(1000 * truth_clearance.min())
colliding_samples = int(np.count_nonzero(truth_clearance <= 0))
print(f"Target surface localization error: {localization_error_mm:.2f} mm")
print(f"End-effector error relative to estimated approach goal: {goal_error_mm:.3f} mm")
print(f"Minimum clearance in original MuJoCo scene: {min_clearance_mm:.2f} mm")
print(f"Samples in contact or penetration: {colliding_samples}/{len(joint_route)}")

np.savetxt(OUTPUT / "trajectory.csv",
           np.column_stack([joint_route, tips, truth_clearance]),
           header="yaw_rad,shoulder_rad,elbow_rad,tip_x_m,tip_y_m,tip_z_m,clearance_m",
           delimiter=",", comments="")

fig, axes = plt.subplots(1, 3, figsize=(12.5, 4), layout="constrained")
for ax, joints, label in [
    (axes[0], start_q, "Start"), (axes[1], goal_q, "Approach pose")
]:
    ax.imshow(render_rgb(scene, scene_data, joints))
    ax.set_title(label)
    ax.set_axis_off()
ax = axes[2]
for name, center, half, color in (
    ("Target proxy", *target_proxy, "tab:red"),
    ("Obstacle proxy", *obstacle_proxy, "tab:green"),
):
    ax.add_patch(Rectangle(center[:2] - half[:2], 2*half[0], 2*half[1],
                           fill=False, ec=color, lw=1.7, label=name))
ax.plot(tips[:, 0], tips[:, 1], color="tab:blue", lw=2, label="Tip route")
ax.scatter(tips[[0, -1], 0], tips[[0, -1], 1], c=["black", "tab:red"], zorder=3)
ax.set(xlabel="World X (m)", ylabel="World Y (m)", title="Planned route (top view)",
       aspect="equal")
ax.autoscale()
ax.legend(loc="best", fontsize=7)
fig.savefig(OUTPUT / "trajectory.png", dpi=140)
plt.show()
