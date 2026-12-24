"""Week 4: nearest-clock pairing and displacement keyframes (Python 3, stdlib)."""
import argparse
import csv
import math
from decimal import Decimal
from pathlib import Path

ODOM = "t_ms,x_m,y_m,yaw_deg".split(",")
SCAN = "scan_id,t_ms,r_left_m,r_front_m,r_right_m".split(",")
PAIR = ("scan_id,scan_t_ms,odom_t_ms,dt_ms,x_m,y_m,yaw_deg,"
        "r_left_m,r_front_m,r_right_m").split(",")
PAIR_LOG = "scan_id,scan_t_ms,odom_t_ms,dt_ms,tie_count,status,reason".split(",")
DECISION = "scan_id,reference_scan_id,distance_m,threshold_m,decision".split(",")


def read_csv(path, header):
    with path.open(encoding="utf-8-sig", newline="") as handle:
        reader = csv.DictReader(handle)
        if reader.fieldnames != header:
            raise ValueError(f"{path}: unexpected header {reader.fieldnames}")
        rows = list(reader)
        if any(None in row or any(v is None or v == "" for v in row.values()) for row in rows):
            raise ValueError(f"{path}: incomplete or extra fields")
        timestamps = [int(row["t_ms"]) for row in rows]
        if len(timestamps) != len(set(timestamps)):
            raise ValueError(f"{path}: duplicate timestamps")
        if "scan_id" in header and len({row["scan_id"] for row in rows}) != len(rows):
            raise ValueError(f"{path}: duplicate scan ID")
        return rows


def write_csv(path, header, rows):
    with path.open("w", encoding="utf-8", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=header, lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)


def pair_scans(scans, odom):
    if not odom:
        raise ValueError("odom.csv must contain data")
    paired, log = [], []
    for scan in sorted(scans, key=lambda row: int(row["t_ms"])):
        t_scan = int(scan["t_ms"])
        best = min(odom, key=lambda row: (abs(int(row["t_ms"]) - t_scan), int(row["t_ms"])))
        t_odom = int(best["t_ms"])
        dt = abs(t_odom - t_scan)
        tie_count = sum(abs(int(row["t_ms"]) - t_scan) == dt for row in odom)
        fields = dict(scan_id=scan["scan_id"], scan_t_ms=t_scan, odom_t_ms=t_odom, dt_ms=dt)
        accepted = dt <= 100
        reason = ("tie_earlier" if tie_count > 1 else "nearest") if accepted else "dt_exceeds_100_ms"
        log.append(dict(fields, tie_count=tie_count, status="accepted" if accepted else "skipped", reason=reason))
        if accepted:
            paired.append(dict(fields, **{k: best[k] for k in ODOM[1:]}, **{k: scan[k] for k in SCAN[2:]}))
    return paired, log


def millimeters(value):
    scaled = Decimal(value) * 1000
    if scaled != scaled.to_integral_value():
        raise ValueError(f"not representable at the experiment's 1 mm precision: {value}")
    return int(scaled)


def choose_keyframes(paired, threshold, naive_float=False):
    # Exact comparison at 1 mm resolution; rounded distance is display-only.
    limit = millimeters(threshold)
    kept, decisions = [], []
    ref = None
    for row in paired:
        reference_id, distance = "", ""
        if ref is None:
            keep, decision = True, "keep_first"
        else:
            reference_id = ref["scan_id"]
            dx = millimeters(row["x_m"]) - millimeters(ref["x_m"])
            dy = millimeters(row["y_m"]) - millimeters(ref["y_m"])
            distance = f"{math.hypot(dx, dy) / 1000:.6f}"
            if naive_float:  # Baseline deliberately reproduced for the retest only.
                fx = float(row["x_m"]) - float(ref["x_m"])
                fy = float(row["y_m"]) - float(ref["y_m"])
                keep = math.hypot(fx, fy) >= float(threshold)
            else:
                keep = dx * dx + dy * dy >= limit * limit
            decision = "keep" if keep else "skip"
        decisions.append(dict(scan_id=row["scan_id"], reference_scan_id=reference_id,
                              distance_m=distance, threshold_m=threshold, decision=decision))
        if keep:
            kept.append(row)
            ref = row
    return kept, decisions


def main():
    root = Path(__file__).resolve().parents[1]
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--data-dir", type=Path, default=root / "data")
    parser.add_argument("--out-dir", type=Path, default=root / "results")
    args = parser.parse_args()
    args.out_dir.mkdir(parents=True, exist_ok=True)
    paired, pairing_log = pair_scans(read_csv(args.data_dir / "scans.csv", SCAN),
                                     read_csv(args.data_dir / "odom.csv", ODOM))
    low, low_log = choose_keyframes(paired, "0.30")
    high, high_log = choose_keyframes(paired, "0.50")
    for name, header, rows in [
        ("paired_scans.csv", PAIR, paired), ("pairing_log.csv", PAIR_LOG, pairing_log),
        ("keyframes.csv", PAIR, low), ("keyframes_050.csv", PAIR, high),
        ("decisions_030.csv", DECISION, low_log), ("decisions_050.csv", DECISION, high_log),
    ]:
        write_csv(args.out_dir / name, header, rows)
    print(f"Paired {len(paired)}/{len(pairing_log)} scans; skipped {len(pairing_log) - len(paired)}")
    for threshold, rows in [("0.50", high), ("0.30", low)]:
        print(f"{threshold} m: {len(rows)} keyframes: " + ", ".join(row["scan_id"] for row in rows))
    before, before_log = choose_keyframes(paired, "0.30", naive_float=True)
    print("Before (naive float): " + ", ".join(row["scan_id"] for row in before))
    print("Boundary S04: " + before_log[3]["decision"] + " -> " + low_log[3]["decision"] +
          f"; float difference = {2.30 - 2.00:.17g}")


if __name__ == "__main__":
    main()
