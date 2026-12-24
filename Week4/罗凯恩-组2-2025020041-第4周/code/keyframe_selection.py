import csv
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
import math
import sys

# 默认使用0.50米阈值，也可以通过终端指定
threshold = float(sys.argv[1]) if len(sys.argv) > 1 else 0.50

with open(ROOT / "results/paired_scans.csv", encoding="utf-8-sig") as f:
    reader = csv.DictReader(f)
    fields = reader.fieldnames
    rows = list(reader)

rows.sort(key=lambda r: int(r["scan_t_ms"]))

keyframes = []
decisions = []
reference = None

for row in rows:
    scan_id = row["scan_id"]
    x = float(row["x_m"])
    y = float(row["y_m"])

    if reference is None:
        ref_id = "-"
        distance = 0.0
        keep = True
    else:
        ref_id = reference["scan_id"]
        ref_x = float(reference["x_m"])
        ref_y = float(reference["y_m"])

        # 计算与最后保留帧之间的平面距离
        distance = math.hypot(x - ref_x, y - ref_y)

        # 使用容差处理浮点数边界问题
        keep = distance >= threshold or math.isclose(
            distance, threshold, rel_tol=0, abs_tol=1e-9
        )

    decision = "KEEP" if keep else "SKIP"

    decisions.append({
        "scan_id": scan_id,
        "reference_id": ref_id,
        "distance_m": f"{distance:.6f}",
        "decision": decision
    })

    # 只有保留当前帧，才更新参照帧
    if keep:
        keyframes.append(row)
        reference = row

    print(f"{scan_id}, ref={ref_id}, d={distance:.6f}, {decision}")

# 分别保存每种阈值的结果
suffix = f"{round(threshold * 100):03d}"

with open(ROOT / f"results/keyframes_{suffix}.csv", "w", newline="") as f:
    writer = csv.DictWriter(f, fieldnames=fields)
    writer.writeheader()
    writer.writerows(keyframes)

with open(ROOT / f"results/decisions_{suffix}.csv", "w", newline="") as f:
    writer = csv.DictWriter(
        f,
        fieldnames=["scan_id", "reference_id", "distance_m", "decision"]
    )
    writer.writeheader()
    writer.writerows(decisions)

print(f"Threshold: {threshold:.2f} m")
print(f"Total paired scans: {len(rows)}")
print(f"Keyframes: {len(keyframes)}")
print(f"Skipped: {len(rows) - len(keyframes)}")