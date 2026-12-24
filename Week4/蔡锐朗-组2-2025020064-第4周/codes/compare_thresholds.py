import csv
from pathlib import Path

def read_ids(path):
    with Path(path).open(newline="", encoding="utf-8") as f:
        return [r["scan_id"] for r in csv.DictReader(f)]

ids_050 = set(read_ids("keyframes_050.csv"))
ids_030 = set(read_ids("keyframes.csv"))

rows = []
with Path("paired_scans.csv").open(newline="", encoding="utf-8") as f:
    for r in csv.DictReader(f):
        sid = r["scan_id"]
        in_030 = sid in ids_030
        in_050 = sid in ids_050
        if in_030 and in_050:
            diff = "BOTH"
        elif in_030:
            diff = "ONLY_030"
        elif in_050:
            diff = "ONLY_050"
        else:
            diff = "NEITHER"
        rows.append({
            "scan_id": sid,
            "x_m": r["x_m"],
            "y_m": r["y_m"],
            "yaw_deg": r["yaw_deg"],
            "keep_030": "YES" if in_030 else "NO",
            "keep_050": "YES" if in_050 else "NO",
            "diff": diff,
        })

with Path("threshold_comparison.csv").open("w", newline="", encoding="utf-8") as f:
    w = csv.DictWriter(
        f,
        fieldnames=["scan_id", "x_m", "y_m", "yaw_deg", "keep_030", "keep_050", "diff"]
    )
    w.writeheader()
    w.writerows(rows)

print("0.30m 数量:", len(ids_030), "编号:", sorted(ids_030))
print("0.50m 数量:", len(ids_050), "编号:", sorted(ids_050))
print("仅0.30保留:", sorted(ids_030 - ids_050))
print("仅0.50保留:", sorted(ids_050 - ids_030))
print("两档都保留:", sorted(ids_030 & ids_050))
print("对照表 -> threshold_comparison.csv")
