import bisect
import csv
import math
from pathlib import Path

import rosbag
from tf.transformations import euler_from_quaternion

base = Path(__file__).resolve().parent
bag_path = base / "week5_laser.bag"
result_path = base / "results" / "task2_pairing.csv"

scans = []
odoms = []

# 使用消息自身的原始时间戳
with rosbag.Bag(str(bag_path)) as bag:
    for topic, msg, _ in bag.read_messages(topics=["/scan", "/odom"]):
        stamp = msg.header.stamp.to_nsec()
        if topic == "/scan":
            scans.append((stamp, msg))
        else:
            odoms.append((stamp, msg))

scans.sort(key=lambda item: item[0])
odoms.sort(key=lambda item: item[0])
odom_times = [item[0] for item in odoms]

fields = [
    "scan_id", "scan_ns", "odom_ns", "dt_ms",
    "x_m", "y_m", "yaw_rad", "distance_m",
    "decision", "reason"
]

last_kept = None
kept_count = 0

with result_path.open("w", newline="", encoding="utf-8") as f:
    writer = csv.DictWriter(f, fieldnames=fields)
    writer.writeheader()

    for number, (scan_ns, scan) in enumerate(scans):
        row = {"scan_id": number, "scan_ns": scan_ns}

        # 寻找时间最近的里程计；同距时选较早的
        pos = bisect.bisect_left(odom_times, scan_ns)
        candidates = []

        if pos > 0:
            candidates.append(odoms[pos - 1])
        if pos < len(odoms):
            candidates.append(odoms[pos])

        if not candidates:
            row.update(decision="skip", reason="no_odom")
            writer.writerow(row)
            continue

        odom_ns, odom = min(
            candidates,
            key=lambda item: (abs(item[0] - scan_ns), item[0])
        )

        dt_ms = abs(odom_ns - scan_ns) / 1_000_000
        row.update(odom_ns=odom_ns, dt_ms=round(dt_ms, 3))

        if dt_ms > 100:
            row.update(decision="skip", reason="time_over_100ms")
            writer.writerow(row)
            continue

        p = odom.pose.pose.position
        q = odom.pose.pose.orientation
        yaw = euler_from_quaternion([q.x, q.y, q.z, q.w])[2]

        row.update(x_m=p.x, y_m=p.y, yaw_rad=yaw)

        # 与最后一个保留帧比较平面位移
        if last_kept is None:
            distance = 0.0
            keep = True
        else:
            distance = math.hypot(p.x - last_kept[0], p.y - last_kept[1])
            keep = distance >= 0.30 or math.isclose(
                distance, 0.30, rel_tol=0.0, abs_tol=1e-9
            )

        row["distance_m"] = round(distance, 6)

        if keep:
            reason = "first" if last_kept is None else "distance"
            row.update(decision="keep", reason=reason)
            last_kept = (p.x, p.y)
            kept_count += 1
        else:
            row.update(decision="skip", reason="distance_under_0.30m")

        writer.writerow(row)

print("扫描总数：", len(scans))
print("按时间和位移初步保留：", kept_count)
print("逐帧记录：", result_path)
