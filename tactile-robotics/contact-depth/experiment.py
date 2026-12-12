"""Python export of chair.ipynb. Review dependencies before running."""
# %%
import importlib.util
import subprocess
import sys

if importlib.util.find_spec("depth_pro_2") is None:
    subprocess.run(
        [sys.executable, "-m", "pip", "install", "-q",
         "git+https://github.com/apple-aiml-research/ml-depth-pro-2.git@aa389cbb0b74341664ed663a0966c859905cd6c0"],
        check=True,
    )

# %%
from pathlib import Path
from urllib.request import urlopen

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from PIL import Image
from IPython.display import display

base_url = "https://vision.middlebury.edu/stereo/data/scenes2014/datasets/Adirondack-perfect/"
data_dir = Path("adirondack_data")
output_dir = Path("tactile_depth_outputs")
data_dir.mkdir(exist_ok=True)
output_dir.mkdir(exist_ok=True)

for name in ("im0.png", "disp0.pfm", "calib.txt"):
    path = data_dir / name
    if not path.exists():
        with urlopen(base_url + name, timeout=90) as response:
            contents = response.read()
        path.write_bytes(contents)

def read_pfm(path):
    with path.open("rb") as file:
        if file.readline().strip() != b"Pf":
            raise ValueError("Expected a single-channel PFM")
        width, height = map(int, file.readline().split())
        scale = float(file.readline())
        dtype = "<f4" if scale < 0 else ">f4"
        pixels = np.fromfile(file, dtype=dtype).reshape(height, width)
    # Middlebury disparities are already in pixels. Use only the scale sign.
    return np.flipud(pixels)

calibration = dict(
    line.split("=", 1) for line in (data_dir / "calib.txt").read_text().splitlines()
    if "=" in line
)
intrinsics = np.array([
    [float(number) for number in row.split()]
    for row in calibration["cam0"].strip("[]").split(";")
])
disparity = read_pfm(data_dir / "disp0.pfm")
original_image = Image.open(data_dir / "im0.png").convert("RGB")
original_width, original_height = original_image.size
assert disparity.shape == (original_height, original_width)
denominator = disparity + float(calibration["doffs"])
valid_disparity = np.isfinite(disparity) & (denominator > 0)
reference_m = np.full(disparity.shape, np.nan, dtype=np.float32)
reference_m[valid_disparity] = (
    intrinsics[0, 0] * float(calibration["baseline"]) / 1000
    / denominator[valid_disparity]
)

width = 1152
height = round(original_height * width / original_width)
rgb = np.array(original_image.resize((width, height), Image.Resampling.LANCZOS))
reference_m = np.asarray(
    Image.fromarray(reference_m).resize((width, height), Image.Resampling.NEAREST)
)
focal_px = intrinsics[0, 0] * width / original_width
print(f"Image {width} × {height}, focal length {focal_px:.1f} px")

# %%
import torch
from depth_pro_2 import create_model_and_transforms

device = torch.device("cuda" if torch.cuda.is_available() else "cpu")
options = {"precision": torch.float16} if device.type == "cuda" else {}
model, transform = create_model_and_transforms("depthpro2-s", device=device, **options)
with torch.inference_mode():
    result = model.infer(transform(rgb), f_px=float(focal_px))
predicted_m = result["depth"].detach().float().cpu().numpy()
assert predicted_m.shape == reference_m.shape
print(f"Inference device: {device}")

# %%
from matplotlib.patches import Rectangle

x0, x1 = (round(width * fraction) for fraction in (0.615, 0.735))
y0, y1 = (round(height * fraction) for fraction in (0.850, 0.944))
roi_valid = (
    np.isfinite(reference_m[y0:y1, x0:x1])
    & np.isfinite(predicted_m[y0:y1, x0:x1])
    & (predicted_m[y0:y1, x0:x1] > 0)
)
local_y = np.arange(y1 - y0)[:, None]
contact_mask = roi_valid & (local_y < 0.42 * (y1 - y0))
evaluation_mask = roi_valid & (local_y >= 0.58 * (y1 - y0))
assert contact_mask.sum() >= 5 and evaluation_mask.sum() >= 25
assert not np.any(contact_mask & evaluation_mask)

fig, axes = plt.subplots(1, 2, figsize=(11, 4), layout="constrained")
axes[0].imshow(rgb)
axes[0].add_patch(Rectangle((x0, y0), x1-x0, y1-y0, fill=False,
                            edgecolor="yellow", linewidth=2))
axes[0].set_title("Middlebury Adirondack chair")
axes[1].imshow(rgb[y0:y1, x0:x1])
for mask, color, label in [(contact_mask, "#37b7ff", "Contact candidates"),
                           (evaluation_mask, "#ffae35", "Held-out evaluation")]:
    row, col = np.nonzero(mask)
    axes[1].scatter(col[::8], row[::8], s=2, c=color, label=label)
axes[1].set_title("Fixed region on the chair")
axes[1].legend(loc="center", markerscale=3)
for axis in axes:
    axis.set_axis_off()
fig.savefig(output_dir / "chair_region.png", dpi=160)
plt.show()

# %%
residual_mm = 1000 * (reference_m[y0:y1, x0:x1] - predicted_m[y0:y1, x0:x1])
contact_residuals = residual_mm[contact_mask]
held_out_residuals = residual_mm[evaluation_mask]
baseline_mae = np.mean(np.abs(held_out_residuals))
rng = np.random.default_rng(42)
records = []

for trial in range(100):
    sample = rng.choice(contact_residuals, size=5, replace=False)
    for count in (0, 1, 3, 5):
        correction_mm = float(np.median(sample[:count])) if count else 0.0
        corrected_mae = float(np.mean(np.abs(held_out_residuals - correction_mm)))
        records.append({
            "trial": trial, "contacts": count, "correction_mm": correction_mm,
            "mae_mm": corrected_mae, "improvement_mm": baseline_mae - corrected_mae,
        })

results = pd.DataFrame(records)
summary = results.groupby("contacts").agg(
    mean_mae_mm=("mae_mm", "mean"),
    p10_mae_mm=("mae_mm", lambda values: values.quantile(0.10)),
    p90_mae_mm=("mae_mm", lambda values: values.quantile(0.90)),
    mean_improvement_mm=("improvement_mm", "mean"),
    improved_trial_fraction=("improvement_mm", lambda values: (values > 0).mean()),
)
display(summary.round(3))
summary.to_csv(output_dir / "summary.csv", float_format="%.6f")
results.to_csv(output_dir / "trials.csv", index=False, float_format="%.6f")
print(f"Contact candidates: {contact_mask.sum():,} | Held-out pixels: {evaluation_mask.sum():,}")

fig, ax = plt.subplots(figsize=(6.8, 3.8), layout="constrained")
ax.plot(summary.index, summary["mean_mae_mm"], marker="o", label="Mean MAE")
ax.fill_between(summary.index, summary["p10_mae_mm"], summary["p90_mae_mm"],
                alpha=0.2, label="10th–90th percentile across resampling")
ax.axhline(baseline_mae, color="0.45", linestyle="--", label="Vision-only MAE")
ax.set(xlabel="Simulated contacts", ylabel="Held-out depth MAE (mm)",
       xticks=[0, 1, 3, 5])
ax.legend()
fig.savefig(output_dir / "contact_mae.png", dpi=160)
plt.show()
