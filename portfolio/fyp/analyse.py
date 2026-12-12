"""Compare published SAT301 summary values without reconstructing individual runs."""
import csv
from pathlib import Path

def read(filename):
    with Path(__file__).with_name(filename).open(newline="") as stream:
        return list(csv.DictReader(stream))

if __name__ == "__main__":
    rows = read("ik.csv")
    for row in rows:
        print(row["method"], f'{int(row["successes"]) / int(row["targets"]):.1%}')
    methods = {row["method"]: row for row in rows}
    for field in ("median_time_ms", "mean_time_ms"):
        baseline = float(methods["Jacobian-only"][field])
        hybrid = float(methods["Hybrid"][field])
        print(field, f'{hybrid - baseline:+.2f} ms ({hybrid / baseline - 1:+.1%})')
    stages = {row["stage"]: row for row in read("release.csv")}
    for field in ("xy_mm", "signed_z_mm"):
        delta = float(stages["after"][field]) - float(stages["before"][field])
        print(field, "change at release", f"{delta:+.1f} mm")
