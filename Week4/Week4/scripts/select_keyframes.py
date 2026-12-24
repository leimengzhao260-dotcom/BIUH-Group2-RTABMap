#!/usr/bin/env python3
import argparse
import csv
import math
from pathlib import Path

EPS = 1e-9

KEYFRAME_FIELDS = [
    "scan_id", "scan_t_ms", "odom_t_ms", "dt_ms",
    "x_m", "y_m", "yaw_deg",
    "r_left_m", "r_front_m", "r_right_m",
]

LOG_FIELDS = [
    "current_scan_id", "current_scan_t_ms",
    "ref_scan_id", "ref_scan_t_ms",
    "distance_m", "threshold_m",
    "decision", "reason",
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
    parser = argparse.ArgumentParser()
    parser.add_argument("--threshold", type=float, required=True)
    parser.add_argument("--keyframes", required=True)
    parser.add_argument("--log", required=True)
    args = parser.parse_args()

    base = Path(__file__).resolve().parent.parent
    rows = read_csv(base / "results" / "paired_scans.csv")

    last = None
    kept = []
    log_rows = []

    for row in rows:
        if last is None:
            ref = row
            distance = 0.0
            keep = True
            reason = "first valid pair"
        else:
            ref = last
            distance = math.hypot(
                float(row["x_m"]) - float(ref["x_m"]),
                float(row["y_m"]) - float(ref["y_m"]),
            )
            # 达到阈值就保留，容差 1e-9 m 处理浮点边界
            keep = distance >= args.threshold - EPS
            reason = (
                "keep: distance >= threshold (incl. boundary tolerance)"
                if keep else
                "skip: distance < threshold"
            )

        if keep:
            kept.append(row)
            last = row

        log_rows.append({
            "current_scan_id": row["scan_id"],
            "current_scan_t_ms": row["scan_t_ms"],
            "ref_scan_id": ref["scan_id"],
            "ref_scan_t_ms": ref["scan_t_ms"],
            "distance_m": f"{distance:.9f}",
            "threshold_m": f"{args.threshold:.2f}",
            "decision": "KEEP" if keep else "SKIP",
            "reason": reason,
        })

    write_csv(base / args.keyframes, KEYFRAME_FIELDS, kept)
    write_csv(base / args.log, LOG_FIELDS, log_rows)

    print(f"threshold={args.threshold:.2f} kept={len(kept)} log={len(log_rows)}")

if __name__ == "__main__":
    main()