"""Recompute the portfolio results from archived records with standard Python."""
import csv
from math import sqrt, isclose
from pathlib import Path
from statistics import mean

ROOT = Path(__file__).resolve().parent


def records(path):
    with (ROOT / path).open(encoding="utf-8", newline="") as stream:
        return list(csv.DictReader(stream))


def apples():
    rows = [{k: int(v) for k, v in r.items()} for r in records("apple/counts.csv")]
    for r in rows:
        assert r["predicted"] == r["TP"] + r["FP"]
        assert r["truth"] == r["TP"] + r["FN"]
    errors = [abs(r["truth"] - r["predicted"]) for r in rows]
    hits = sum(e <= 1 for e in errors)
    rmse = sqrt(mean(e**2 for e in errors))
    assert (len(rows), sum(errors), hits) == (277, 272, 213)
    assert sum(r["truth"] for r in rows) == 2288 and round(rmse, 3) == 1.508
    print(f"Apple MAE {mean(errors):.3f}, RMSE {rmse:.3f}, within one {hits}/{len(rows)}")


def resistors():
    photos = records("resistors/counts.csv")
    multi = [r for r in photos if r["group"] == "multi"]
    assert (len(multi), len(photos)) == (3, 4)
    for key, expected in [("lab_bands", 5), ("hsv_bands", 8)]:
        errors = [abs(int(r[key]) - int(r["bands"])) for r in multi]
        assert sum(errors) == expected
        print(f"{key} MAE {mean(errors):.2f} over {len(multi)} group photos")


def arm():
    gaps = [1000 * float(r["clearance_m"]) for r in records("depth/trajectory.csv")]
    assert len(gaps) == 94 and isclose(min(gaps), 54)
    print(f"Arm minimum sampled clearance {min(gaps):.2f} mm over {len(gaps)} poses")


if __name__ == "__main__":
    apples()
    resistors()
    arm()
