import csv
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]

MAX_DT = 100

# 读取里程计数据
with open(ROOT / "data/odom.csv", encoding="utf-8-sig") as f:
    odom = list(csv.DictReader(f))

# 读取扫描数据，并按时间排序
with open(ROOT / "data/scans.csv", encoding="utf-8-sig") as f:
    scans = list(csv.DictReader(f))

scans.sort(key=lambda s: int(s["t_ms"]))

# 设置输出表头
fields = [
    "scan_id", "scan_t_ms", "odom_t_ms", "dt_ms",
    "x_m", "y_m", "yaw_deg",
    "r_left_m", "r_front_m", "r_right_m"
]

paired = []

for scan in scans:
    scan_t = int(scan["t_ms"])

    # 寻找时间最近的里程计记录
    best = min(
        odom,
        key=lambda o: (
            abs(int(o["t_ms"]) - scan_t),
            int(o["t_ms"])
        )
    )

    odom_t = int(best["t_ms"])
    dt = abs(odom_t - scan_t)

    # 超过100毫秒则跳过
    if dt > MAX_DT:
        print(f'{scan["scan_id"]}: SKIP, dt={dt} ms')
        continue

    # 保存成功配对的完整记录
    row = {
        "scan_id": scan["scan_id"],
        "scan_t_ms": scan_t,
        "odom_t_ms": odom_t,
        "dt_ms": dt,
        "x_m": best["x_m"],
        "y_m": best["y_m"],
        "yaw_deg": best["yaw_deg"],
        "r_left_m": scan["r_left_m"],
        "r_front_m": scan["r_front_m"],
        "r_right_m": scan["r_right_m"]
    }

    paired.append(row)
    print(f'{scan["scan_id"]}: ACCEPT, dt={dt} ms')

# 输出配对结果
with open(ROOT / "results/paired_scans.csv", "w", newline="", encoding="utf-8") as f:
    writer = csv.DictWriter(f, fieldnames=fields)
    writer.writeheader()
    writer.writerows(paired)

print(f"Total scans: {len(scans)}")
print(f"Accepted: {len(paired)}")
print(f"Skipped: {len(scans) - len(paired)}")
print("Saved to results/paired_scans.csv")