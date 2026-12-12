"""Offline audit of the December 2026 snapshot. Run with Python 3.10+."""
import csv
from pathlib import Path
from math import isclose, isfinite


def read(name):
    with Path(__file__).with_name(name).open(newline="") as stream:
        return list(csv.DictReader(stream))


def main():
    contacts = read("contacts.csv")
    mae = {int(r["contacts"]): float(r["mean_mae_mm"]) for r in contacts}
    assert len(contacts) == 4 and set(mae) == {0, 1, 3, 5}
    assert all(int(r["held_out_pixels"]) == 4309 and int(r["resamples"]) == 100
               for r in contacts)
    assert all(isfinite(v) and v >= 0 for v in mae.values()) and mae[0] > 0
    for n in sorted(mae):
        print(f"{n} contacts: {mae[n]:.3f} mm, reduction {1-mae[n]/mae[0]:.2%}")
    gaps = [1000 * float(r["clearance_m"]) for r in read("trajectory.csv")]
    assert len(gaps) == 94 and all(map(isfinite, gaps))
    assert isclose(min(gaps), 54)
    print(f"{len(gaps)} poses, minimum gap {min(gaps):.2f} mm, "
          f"{sum(g <= 0 for g in gaps)} non-positive gaps")


if __name__ == "__main__":
    main()
