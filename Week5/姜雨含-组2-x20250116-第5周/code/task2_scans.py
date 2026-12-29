import io
from geometry_msgs.msg import TransformStamped
import bisect
import csv
import math
from pathlib import Path

import numpy as np
import rosbag
import rospy
import tf2_ros
from tf.transformations import euler_from_quaternion, quaternion_matrix

base = Path(__file__).resolve().parent
bag_path = base / "week5_laser.bag"
results = base / "results"
results.mkdir(exist_ok=True)

scans = []
odoms = []
transforms = []

# 读入原始数据
with rosbag.Bag(str(bag_path)) as bag:
    for topic, msg, _ in bag.read_messages(
        topics=["/scan", "/odom", "/tf", "/tf_static"]
    ):
        if topic == "/scan":
            scans.append(msg)
        elif topic == "/odom":
            odoms.append(msg)
        else:
            for transform in msg.transforms:
                raw = io.BytesIO()
                transform.serialize(raw)
                standard = TransformStamped()
                standard.deserialize(raw.getvalue())
                transform = standard
                # tf2 查询使用不带开头斜杠的帧名
                transform.header.frame_id = transform.header.frame_id.lstrip("/")
                transform.child_frame_id = transform.child_frame_id.lstrip("/")
                transforms.append((topic, transform))

scans.sort(key=lambda m: m.header.stamp.to_nsec())
odoms.sort(key=lambda m: m.header.stamp.to_nsec())
odom_times = [m.header.stamp.to_nsec() for m in odoms]

# 将录包中的 TF 载入缓存，按扫描时间查询
buffer = tf2_ros.BufferCore(rospy.Duration(3600))
for topic, transform in transforms:
    if topic == "/tf_static":
        buffer.set_transform_static(transform, "bag")
    else:
        buffer.set_transform(transform, "bag")

log_fields = [
    "scan_id", "scan_ns", "odom_ns", "dt_ms",
    "x_m", "y_m", "yaw_rad", "distance_m",
    "scan_frame", "car_frame", "valid_beams",
    "decision", "reason"
]
point_fields = [
    "scan_id", "scan_ns", "beam_index", "range_m",
    "angle_rad", "x_base_m", "y_base_m", "z_base_m"
]
transform_fields = [
    "scan_id", "scan_ns", "parent_frame", "child_frame",
    "tx_m", "ty_m", "tz_m", "qx", "qy", "qz", "qw"
]

log_file = results / "task2_frame_log.csv"
key_file = results / "task2_keyframes.csv"
point_file = results / "task2_points.csv"
tf_file = results / "task2_transforms.csv"

last_kept = None
kept_count = 0

with log_file.open("w", newline="", encoding="utf-8") as lf, \
     key_file.open("w", newline="", encoding="utf-8") as kf, \
     point_file.open("w", newline="", encoding="utf-8") as pf, \
     tf_file.open("w", newline="", encoding="utf-8") as tf:
    log = csv.DictWriter(lf, fieldnames=log_fields)
    keys = csv.DictWriter(kf, fieldnames=log_fields)
    points = csv.DictWriter(pf, fieldnames=point_fields)
    tf_writer = csv.DictWriter(tf, fieldnames=transform_fields)

    for writer in (log, keys, points, tf_writer):
        writer.writeheader()

    for scan_id, scan in enumerate(scans):
        scan_ns = scan.header.stamp.to_nsec()
        scan_frame = scan.header.frame_id.lstrip("/")

        row = {
            "scan_id": scan_id,
            "scan_ns": scan_ns,
            "scan_frame": scan_frame
        }

        # 1. 最近时间配对，同距取较早
        pos = bisect.bisect_left(odom_times, scan_ns)
        candidates = []
        if pos > 0:
            candidates.append(odoms[pos - 1])
        if pos < len(odoms):
            candidates.append(odoms[pos])

        if not candidates:
            row.update(decision="skip", reason="no_odom")
            log.writerow(row)
            continue

        odom = min(
            candidates,
            key=lambda m: (
                abs(m.header.stamp.to_nsec() - scan_ns),
                m.header.stamp.to_nsec()
            )
        )

        odom_ns = odom.header.stamp.to_nsec()
        dt_ms = abs(odom_ns - scan_ns) / 1_000_000
        car_frame = odom.child_frame_id.lstrip("/")

        row.update(
            odom_ns=odom_ns,
            dt_ms=round(dt_ms, 6),
            car_frame=car_frame
        )

        if dt_ms > 100:
            row.update(decision="skip", reason="time_over_100ms")
            log.writerow(row)
            continue

        # 2. 保留有效测距和原束号，量程端点也保留
        valid = [
            (i, r)
            for i, r in enumerate(scan.ranges)
            if math.isfinite(r) and scan.range_min <= r <= scan.range_max
        ]
        row["valid_beams"] = len(valid)

        if not valid:
            row.update(decision="skip", reason="no_valid_beams")
            log.writerow(row)
            continue

        # 3. 查询扫描时刻 laser_frame 到车体系的变换
        try:
            transform = buffer.lookup_transform_core(
                car_frame, scan_frame, scan.header.stamp
            )
        except (
            tf2_ros.LookupException,
            tf2_ros.ConnectivityException,
            tf2_ros.ExtrapolationException
        ):
            row.update(decision="skip", reason="transform_unavailable")
            log.writerow(row)
            continue

        # 4. 与最后一个有效且保留的关键帧比较
        p = odom.pose.pose.position
        q = odom.pose.pose.orientation
        yaw = euler_from_quaternion([q.x, q.y, q.z, q.w])[2]

        row.update(x_m=p.x, y_m=p.y, yaw_rad=yaw)

        if last_kept is None:
            distance = 0.0
            keep = True
        else:
            distance = math.hypot(p.x - last_kept[0], p.y - last_kept[1])
            keep = distance >= 0.30 or math.isclose(
                distance, 0.30, rel_tol=0.0, abs_tol=1e-9
            )

        row["distance_m"] = round(distance, 6)

        if not keep:
            row.update(decision="skip", reason="distance_under_0.30m")
            log.writerow(row)
            continue

        row.update(
            decision="keep",
            reason="first" if last_kept is None else "distance"
        )
        last_kept = (p.x, p.y)
        kept_count += 1
        log.writerow(row)
        keys.writerow(row)

        # 5. 保存本帧外参，并将有效点转换到车体系
        tr = transform.transform.translation
        rot = transform.transform.rotation
        tf_writer.writerow({
            "scan_id": scan_id,
            "scan_ns": scan_ns,
            "parent_frame": car_frame,
            "child_frame": scan_frame,
            "tx_m": tr.x, "ty_m": tr.y, "tz_m": tr.z,
            "qx": rot.x, "qy": rot.y, "qz": rot.z, "qw": rot.w
        })

        matrix = quaternion_matrix([rot.x, rot.y, rot.z, rot.w])
        matrix[:3, 3] = [tr.x, tr.y, tr.z]

        for index, distance_m in valid:
            angle = scan.angle_min + index * scan.angle_increment
            point_laser = np.array([
                distance_m * math.cos(angle),
                distance_m * math.sin(angle),
                0.0,
                1.0
            ])
            point_base = matrix.dot(point_laser)

            points.writerow({
                "scan_id": scan_id,
                "scan_ns": scan_ns,
                "beam_index": index,
                "range_m": distance_m,
                "angle_rad": angle,
                "x_base_m": point_base[0],
                "y_base_m": point_base[1],
                "z_base_m": point_base[2]
            })

print("扫描总数：", len(scans))
print("最终保留关键帧：", kept_count)
print("逐帧记录：", log_file)
print("关键帧表：", key_file)
print("车体系扫描点：", point_file)
print("关键帧外参：", tf_file)
