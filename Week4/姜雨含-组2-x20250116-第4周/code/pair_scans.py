import csv

# 读取里程计记录
with open("odom.csv", newline="", encoding="utf-8") as f:
    odom = list(csv.DictReader(f))

# 读取扫描记录
with open("scans.csv", newline="", encoding="utf-8") as f:
    scans = list(csv.DictReader(f))

# 设置输出表头
fields = [
    "scan_id", "scan_t_ms", "odom_t_ms", "dt_ms",
    "x_m", "y_m", "yaw_deg",
    "r_left_m", "r_front_m", "r_right_m"
]

# 按扫描时间排序
scans.sort(key=lambda s: int(s["t_ms"]))

# 写入配对结果
with open("paired_scans.csv", "w",
          newline="", encoding="utf-8") as f:

    writer = csv.DictWriter(f, fieldnames=fields)
    writer.writeheader()

    for scan in scans:
        t = int(scan["t_ms"])

        # 找最近的里程计，平局时选较早时间
        nearest = min(
            odom,
            key=lambda o: (
                abs(int(o["t_ms"]) - t),
                int(o["t_ms"])
            )
        )

        ot = int(nearest["t_ms"])
        dt = abs(ot - t)

        # 超过100毫秒就跳过
        if dt > 100:
            print(scan["scan_id"], "跳过，时间差", dt)
            continue

        writer.writerow({
            "scan_id": scan["scan_id"],
            "scan_t_ms": t,
            "odom_t_ms": ot,
            "dt_ms": dt,
            "x_m": nearest["x_m"],
            "y_m": nearest["y_m"],
            "yaw_deg": nearest["yaw_deg"],
            "r_left_m": scan["r_left_m"],
            "r_front_m": scan["r_front_m"],
            "r_right_m": scan["r_right_m"]
        })

        print(scan["scan_id"], "配对成功，时间差", dt)
        