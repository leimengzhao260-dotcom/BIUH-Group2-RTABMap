import csv
import math

# 读取配对结果
with open("paired_scans.csv", newline="", encoding="utf-8") as f:
    rows = list(csv.DictReader(f))

fields = list(rows[0].keys())

def select(threshold):
    kept = []
    log = []
    ref = None

    for row in rows:
        ref_id = ""
        distance = 0.0

        if ref is None:
            keep = True
        else:
            ref_id = ref["scan_id"]

            dx = float(row["x_m"]) - float(ref["x_m"])
            dy = float(row["y_m"]) - float(ref["y_m"])

            distance = math.hypot(dx, dy)

            keep = (
                distance > threshold
                or math.isclose(
                    distance, threshold,
                    rel_tol=0.0, abs_tol=1e-9
                )
            )

        log.append({
            "scan_id": row["scan_id"],
            "ref_id": ref_id,
            "distance_m": round(distance, 6),
            "decision": "keep" if keep else "skip"
        })

        if keep:
            kept.append(row)
            ref = row

    return kept, log

# 分别测试两档阈值
for threshold in (0.50, 0.30):
    kept, log = select(threshold)
    tag = f"{threshold:.2f}"

    with open(
        f"selection_{tag}.csv", "w",
        newline="", encoding="utf-8"
    ) as f:
        writer = csv.DictWriter(
            f,
            fieldnames=[
                "scan_id", "ref_id",
                "distance_m", "decision"
            ]
        )
        writer.writeheader()
        writer.writerows(log)

    print("阈值", tag, "保留",
          [r["scan_id"] for r in kept])

    if threshold == 0.30:
        with open(
            "keyframes.csv", "w",
            newline="", encoding="utf-8"
        ) as f:
            writer = csv.DictWriter(f, fieldnames=fields)
            writer.writeheader()
            writer.writerows(kept)