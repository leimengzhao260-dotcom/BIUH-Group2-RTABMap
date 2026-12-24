import csv
import math
from pathlib import Path

IN_FILE = Path("paired_scans.csv")
LOG_FILE = Path("selection_log_050.csv")
KEY_FILE = Path("keyframes_050.csv")
THRESHOLD = 0.50
TOL = 1e-9

def read_paired(path):
    with path.open(newline="", encoding="utf-8") as f:
        rows = list(csv.DictReader(f))
    for r in rows:
        r["scan_t_ms"] = int(r["scan_t_ms"])
        r["odom_t_ms"] = int(r["odom_t_ms"])
        r["dt_ms"] = int(r["dt_ms"])
        r["x_m"] = float(r["x_m"])
        r["y_m"] = float(r["y_m"])
        r["yaw_deg"] = float(r["yaw_deg"])
        r["r_left_m"] = float(r["r_left_m"])
        r["r_front_m"] = float(r["r_front_m"])
        r["r_right_m"] = float(r["r_right_m"])
    return rows

def reaches_threshold(dist):
    return dist > THRESHOLD or math.isclose(
        dist, THRESHOLD, rel_tol=0.0, abs_tol=TOL
    )

def main():
    rows = sorted(read_paired(IN_FILE), key=lambda r: r["scan_t_ms"])
    if not rows:
        print("paired_scans.csv 为空")
        return

    kept = []
    ref = None
    logs = []

    for r in rows:
        if ref is None:
            kept.append(r)
            logs.append({
                "scan_id": r["scan_id"],
                "ref_scan_id": "NONE",
                "distance_m": "0.000",
                "decision": "KEEP(first)",
            })
            ref = r
            continue

        dist = math.hypot(r["x_m"] - ref["x_m"], r["y_m"] - ref["y_m"])
        keep = reaches_threshold(dist)

        logs.append({
            "scan_id": r["scan_id"],
            "ref_scan_id": ref["scan_id"],
            "distance_m": f"{dist:.6f}",
            "decision": "KEEP" if keep else "SKIP",
        })

        if keep:
            kept.append(r)
            ref = r

    with LOG_FILE.open("w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(
            f,
            fieldnames=["scan_id", "ref_scan_id", "distance_m", "decision"]
        )
        w.writeheader()
        w.writerows(logs)

    fields = list(rows[0].keys())
    with KEY_FILE.open("w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=fields)
        w.writeheader()
        w.writerows(kept)

    print(f"逐帧记录 -> {LOG_FILE} ({len(logs)} 行)")
    print(f"0.50m 关键帧 -> {KEY_FILE} ({len(kept)} 行)")
    print("保留编号:", ", ".join(r["scan_id"] for r in kept))

if __name__ == "__main__":
    main()
