import csv
from pathlib import Path

ODOM = Path("odom.csv")
SCANS = Path("scans.csv")
OUT = Path("paired_scans.csv")
MAX_DT_MS = 100

def read_csv(path):
    with path.open(newline="", encoding="utf-8") as f:
        return list(csv.DictReader(f))

def main():
    odom = read_csv(ODOM)
    scans = read_csv(SCANS)

    for r in odom:
        r["t_ms"] = int(r["t_ms"])
        r["x_m"] = float(r["x_m"])
        r["y_m"] = float(r["y_m"])
        r["yaw_deg"] = float(r["yaw_deg"])

    for r in scans:
        r["t_ms"] = int(r["t_ms"])
        r["r_left_m"] = float(r["r_left_m"])
        r["r_front_m"] = float(r["r_front_m"])
        r["r_right_m"] = float(r["r_right_m"])

    paired = []
    skipped = []

    for s in sorted(scans, key=lambda r: r["t_ms"]):
        best = min(
            odom,
            key=lambda o: (abs(o["t_ms"] - s["t_ms"]), o["t_ms"])
        )
        dt = abs(best["t_ms"] - s["t_ms"])

        if dt <= MAX_DT_MS:
            paired.append({
                "scan_id": s["scan_id"],
                "scan_t_ms": s["t_ms"],
                "odom_t_ms": best["t_ms"],
                "dt_ms": dt,
                "x_m": best["x_m"],
                "y_m": best["y_m"],
                "yaw_deg": best["yaw_deg"],
                "r_left_m": s["r_left_m"],
                "r_front_m": s["r_front_m"],
                "r_right_m": s["r_right_m"],
            })
        else:
            skipped.append((s["scan_id"], s["t_ms"], best["t_ms"], dt))

    fields = [
        "scan_id", "scan_t_ms", "odom_t_ms", "dt_ms",
        "x_m", "y_m", "yaw_deg",
        "r_left_m", "r_front_m", "r_right_m"
    ]

    with OUT.open("w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=fields)
        w.writeheader()
        w.writerows(paired)

    print(f"有效配对 {len(paired)} 行 -> {OUT}")
    for sid, st, ot, dt in skipped:
        print(f"跳过 {sid}: scan_t={st}, nearest_odom_t={ot}, dt={dt} > {MAX_DT_MS}")

if __name__ == "__main__":
    main()
