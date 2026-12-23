#!/usr/bin/env python3
"""Pair every scan with the nearest odometry timestamp.

Rules:
* choose the odometry row with the smallest absolute time difference;
* if two odometry rows are equally close, choose the earlier one;
* reject a pair when |dt| > 100 ms;
* write accepted pairs in ascending scan time order.
"""

import argparse
import csv
from pathlib import Path


PAIRED_COLUMNS = [
    "scan_id", "scan_t_ms", "odom_t_ms", "dt_ms",
    "x_m", "y_m", "yaw_deg",
    "r_left_m", "r_front_m", "r_right_m",
]
MAX_DT_MS = 100


def read_rows(path):
    with open(path, newline="", encoding="utf-8") as handle:
        return list(csv.DictReader(handle))


def nearest_odom(odom_rows, scan_t_ms):
    """Min by (absolute time difference, odometry timestamp)."""
    return min(
        odom_rows,
        key=lambda row: (abs(scan_t_ms - int(row["t_ms"])), int(row["t_ms"])),
    )


def pair(odom_rows, scan_rows, max_dt_ms=MAX_DT_MS):
    ordered_odom = sorted(odom_rows, key=lambda row: int(row["t_ms"]))
    ordered_scans = sorted(scan_rows, key=lambda row: int(row["t_ms"]))
    accepted = []
    audit = []
    for scan in ordered_scans:
        scan_t = int(scan["t_ms"])
        odom = nearest_odom(ordered_odom, scan_t)
        odom_t = int(odom["t_ms"])
        dt_ms = abs(scan_t - odom_t)
        accepted_row = {
            "scan_id": scan["scan_id"],
            "scan_t_ms": scan_t,
            "odom_t_ms": odom_t,
            "dt_ms": dt_ms,
            "x_m": odom["x_m"],
            "y_m": odom["y_m"],
            "yaw_deg": odom["yaw_deg"],
            "r_left_m": scan["r_left_m"],
            "r_front_m": scan["r_front_m"],
            "r_right_m": scan["r_right_m"],
        }
        if dt_ms <= max_dt_ms:
            accepted.append(accepted_row)
            decision = "accepted"
            reason = "abs(dt_ms) <= {} ms".format(max_dt_ms)
        else:
            decision = "skipped"
            reason = "abs(dt_ms) > {} ms".format(max_dt_ms)
        # A tie is visible from the odometry timestamps around the scan time.
        equally_close = [
            int(row["t_ms"]) for row in ordered_odom
            if abs(scan_t - int(row["t_ms"])) == dt_ms
        ]
        tie_text = "/".join(str(value) for value in sorted(equally_close))
        audit.append({
            "scan_id": scan["scan_id"],
            "scan_t_ms": scan_t,
            "candidate_odom_t_ms": tie_text,
            "chosen_odom_t_ms": odom_t,
            "dt_ms": dt_ms,
            "decision": decision,
            "reason": reason,
        })
    return accepted, audit


def write_csv(path, columns, rows):
    path.parent.mkdir(parents=True, exist_ok=True)
    with open(path, "w", newline="", encoding="utf-8") as handle:
        writer = csv.DictWriter(handle, fieldnames=columns, extrasaction="ignore")
        writer.writeheader()
        writer.writerows(rows)


def main():
    parser = argparse.ArgumentParser()
    root = Path(__file__).resolve().parent.parent
    parser.add_argument("--odom", default=str(root / "data" / "odom.csv"))
    parser.add_argument("--scans", default=str(root / "data" / "scans.csv"))
    parser.add_argument("--paired", default=str(root / "results" / "paired_scans.csv"))
    parser.add_argument("--audit", default=str(root / "results" / "pairing_decisions.csv"))
    parser.add_argument("--max-dt-ms", type=int, default=MAX_DT_MS)
    args = parser.parse_args()

    accepted, audit = pair(read_rows(args.odom), read_rows(args.scans), args.max_dt_ms)
    write_csv(Path(args.paired), PAIRED_COLUMNS, accepted)
    write_csv(
        Path(args.audit),
        ["scan_id", "scan_t_ms", "candidate_odom_t_ms", "chosen_odom_t_ms",
         "dt_ms", "decision", "reason"],
        audit,
    )
    print("scans: {} accepted: {} skipped: {}".format(
        len(audit), len(accepted), len(audit) - len(accepted)))
    for row in audit:
        print("{} t={} candidates={} chosen={} dt={} {}".format(
            row["scan_id"], row["scan_t_ms"], row["candidate_odom_t_ms"],
            row["chosen_odom_t_ms"], row["dt_ms"], row["decision"]))


if __name__ == "__main__":
    main()
