#!/usr/bin/env python3
import csv
from pathlib import Path

MAX_DT_MS = 100

ODOM_FIELDS = ["t_ms", "x_m", "y_m", "yaw_deg"]
SCAN_FIELDS = ["scan_id", "t_ms", "r_left_m", "r_front_m", "r_right_m"]
PAIRED_FIELDS = [
    "scan_id", "scan_t_ms", "odom_t_ms", "dt_ms",
    "x_m", "y_m", "yaw_deg",
    "r_left_m", "r_front_m", "r_right_m",
]
SKIPPED_FIELDS = [
    "scan_id", "scan_t_ms", "nearest_odom_t_ms", "dt_ms", "reason",
]

def read_csv(path):
    with open(path, newline="", encoding="utf-8") as f:
        return list(csv.DictReader(f))

def write_csv(path, fieldnames, rows):
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    with open(path, "w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(rows)

def main():
    base = Path(__file__).resolve().parent.parent
    odom = read_csv(base / "data" / "odom.csv")
    scans = read_csv(base / "data" / "scans.csv")

    odom.sort(key=lambda r: int(r["t_ms"]))
    scans.sort(key=lambda r: int(r["t_ms"]))

    paired = []
    skipped = []

    for s in scans:
        scan_t = int(s["t_ms"])
        # 关键：先按时差绝对值，再按 odom 时刻较早者排序
        best = min(
            odom,
            key=lambda o: (abs(int(o["t_ms"]) - scan_t), int(o["t_ms"]))
        )
        odom_t = int(best["t_ms"])
        dt = abs(odom_t - scan_t)

        if dt <= MAX_DT_MS:
            paired.append({
                "scan_id": s["scan_id"],
                "scan_t_ms": s["t_ms"],
                "odom_t_ms": best["t_ms"],
                "dt_ms": str(dt),
                "x_m": best["x_m"],
                "y_m": best["y_m"],
                "yaw_deg": best["yaw_deg"],
                "r_left_m": s["r_left_m"],
                "r_front_m": s["r_front_m"],
                "r_right_m": s["r_right_m"],
            })
        else:
            skipped.append({
                "scan_id": s["scan_id"],
                "scan_t_ms": s["t_ms"],
                "nearest_odom_t_ms": best["t_ms"],
                "dt_ms": str(dt),
                "reason": f"nearest |dt|={dt} ms > {MAX_DT_MS} ms",
            })

    write_csv(base / "results" / "paired_scans.csv", PAIRED_FIELDS, paired)
    write_csv(base / "results" / "skipped_scans.csv", SKIPPED_FIELDS, skipped)

    print(f"paired rows: {len(paired)}")
    print(f"skipped rows: {len(skipped)}")

if __name__ == "__main__":
    main()