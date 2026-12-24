#!/usr/bin/env python3
"""Select keyframes from paired_scans.csv using planar distance.

The first valid pair is always kept.  Every later row is compared with the
last kept row only.  The planar distance is rounded to 6 decimal places
(1e-6 m) before the >= threshold test, so an exactly-on-boundary distance is
not lost to binary floating-point representation.
"""

import argparse
import csv
import math
from pathlib import Path


PAIRED_COLUMNS = [
    "scan_id", "scan_t_ms", "odom_t_ms", "dt_ms",
    "x_m", "y_m", "yaw_deg",
    "r_left_m", "r_front_m", "r_right_m",
]
SELECTION_COLUMNS = [
    "scan_id", "scan_t_ms", "reference_scan_id", "reference_scan_t_ms",
    "reference_x_m", "reference_y_m", "x_m", "y_m",
    "distance_raw_m", "distance_m", "decision", "reason",
]
PRECISION_DECIMALS = 6


def read_rows(path):
    with open(path, newline="", encoding="utf-8") as handle:
        return list(csv.DictReader(handle))


def select(rows, threshold):
    """Return (selection records, kept rows) for one threshold."""
    selected = []
    kept = []
    if not rows:
        return selected, kept

    threshold = round(float(threshold), PRECISION_DECIMALS)
    reference = None
    for index, row in enumerate(rows):
        if index == 0:
            selected.append({
                "scan_id": row["scan_id"],
                "scan_t_ms": row["scan_t_ms"],
                "reference_scan_id": "",
                "reference_scan_t_ms": "",
                "reference_x_m": "",
                "reference_y_m": "",
                "x_m": row["x_m"],
                "y_m": row["y_m"],
                "distance_raw_m": "0.000000",
                "distance_m": "0.000000",
                "decision": "keep",
                "reason": "first valid pair",
            })
            kept.append(row)
            reference = row
            continue

        x_now = float(row["x_m"])
        y_now = float(row["y_m"])
        x_ref = float(reference["x_m"])
        y_ref = float(reference["y_m"])
        raw_distance = math.hypot(x_now - x_ref, y_now - y_ref)
        distance = round(raw_distance, PRECISION_DECIMALS)
        keep = distance >= threshold
        selected.append({
            "scan_id": row["scan_id"],
            "scan_t_ms": row["scan_t_ms"],
            "reference_scan_id": reference["scan_id"],
            "reference_scan_t_ms": reference["scan_t_ms"],
            "reference_x_m": reference["x_m"],
            "reference_y_m": reference["y_m"],
            "x_m": row["x_m"],
            "y_m": row["y_m"],
            "distance_raw_m": "{:.12f}".format(raw_distance),
            "distance_m": "{:.6f}".format(distance),
            "decision": "keep" if keep else "skip",
            "reason": "distance >= {:.2f} m".format(threshold) if keep
                      else "distance < {:.2f} m".format(threshold),
        })
        if keep:
            kept.append(row)
            reference = row
    return selected, kept


def write_csv(path, columns, rows):
    path.parent.mkdir(parents=True, exist_ok=True)
    with open(path, "w", newline="", encoding="utf-8") as handle:
        writer = csv.DictWriter(handle, fieldnames=columns, extrasaction="ignore")
        writer.writeheader()
        writer.writerows(rows)


def main():
    parser = argparse.ArgumentParser()
    root = Path(__file__).resolve().parent.parent
    parser.add_argument("--paired", default=str(root / "results" / "paired_scans.csv"))
    parser.add_argument("--threshold", type=float, required=True)
    parser.add_argument("--selection", required=True)
    parser.add_argument("--keyframes", required=True)
    args = parser.parse_args()

    paired_rows = read_rows(args.paired)
    selected, kept = select(paired_rows, args.threshold)
    write_csv(Path(args.selection), SELECTION_COLUMNS, selected)
    write_csv(Path(args.keyframes), PAIRED_COLUMNS, kept)
    print("threshold={:.2f} paired={} kept={} skipped={}".format(
        args.threshold, len(paired_rows), len(kept), len(paired_rows) - len(kept)))
    for row in kept:
        print("  keep {} x={} y={} yaw={}".format(
            row["scan_id"], row["x_m"], row["y_m"], row["yaw_deg"]))


if __name__ == "__main__":
    main()
