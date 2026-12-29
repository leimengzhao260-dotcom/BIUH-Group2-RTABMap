import io
import math
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
import rosbag
import rospy
import tf2_ros
from geometry_msgs.msg import TransformStamped
from tf.transformations import quaternion_matrix

base = Path(__file__).resolve().parent
bag_path = base / "week5_laser.bag"
output = base.parent / "imgs" / "revisit_scan_comparison.png"

scans = []
odoms = []
transforms = []

with rosbag.Bag(str(bag_path)) as bag:
    start = bag.get_start_time()

    for topic, msg, _ in bag.read_messages(
        topics=["/scan", "/odom", "/tf", "/tf_static"]
    ):
        if topic == "/scan":
            scans.append(msg)
        elif topic == "/odom":
            odoms.append(msg)
        else:
            for item in msg.transforms:
                raw = io.BytesIO()
                item.serialize(raw)
                tf = TransformStamped()
                tf.deserialize(raw.getvalue())
                tf.header.frame_id = tf.header.frame_id.lstrip("/")
                tf.child_frame_id = tf.child_frame_id.lstrip("/")
                transforms.append((topic, tf))

buffer = tf2_ros.BufferCore(rospy.Duration(3600))
for topic, tf in transforms:
    if topic == "/tf_static":
        buffer.set_transform_static(tf, "bag")
    else:
        buffer.set_transform(tf, "bag")


def matrix_from_pose(position, rotation):
    matrix = quaternion_matrix([
        rotation.x, rotation.y, rotation.z, rotation.w
    ])
    matrix[:3, 3] = [position.x, position.y, position.z]
    return matrix


def scan_at(target_seconds):
    scan = min(
        scans,
        key=lambda m: abs(m.header.stamp.to_sec() - start - target_seconds)
    )
    scan_ns = scan.header.stamp.to_nsec()

    # 与任务二一致：找最近里程计，同距取较早
    odom = min(
        odoms,
        key=lambda m: (
            abs(m.header.stamp.to_nsec() - scan_ns),
            m.header.stamp.to_nsec()
        )
    )
    dt_ms = abs(odom.header.stamp.to_nsec() - scan_ns) / 1e6
    if dt_ms > 100:
        raise ValueError("扫描和里程计时间差超过 100 ms")

    car_frame = odom.child_frame_id.lstrip("/")
    laser_frame = scan.header.frame_id.lstrip("/")

    tf = buffer.lookup_transform_core(
        car_frame, laser_frame, scan.header.stamp
    ).transform

    pose = odom.pose.pose
    world_from_car = matrix_from_pose(pose.position, pose.orientation)
    car_from_laser = matrix_from_pose(tf.translation, tf.rotation)
    world_from_laser = world_from_car @ car_from_laser

    points = []
    for i, distance in enumerate(scan.ranges):
        if not math.isfinite(distance):
            continue
        if not scan.range_min <= distance <= scan.range_max:
            continue

        angle = scan.angle_min + i * scan.angle_increment
        point = np.array([
            distance * math.cos(angle),
            distance * math.sin(angle),
            0.0,
            1.0
        ])
        points.append((world_from_laser @ point)[:2])

    if not points:
        raise ValueError("该扫描没有有效测距")

    return (
        scan.header.stamp.to_sec() - start,
        dt_ms,
        np.array(points)
    )


early_time, early_dt, early_points = scan_at(8.59)
late_time, late_dt, late_points = scan_at(55.52)

fig, ax = plt.subplots(figsize=(8, 7))
ax.scatter(
    early_points[:, 0], early_points[:, 1],
    s=5, alpha=0.6, color="blue",
    label="Early scan: %.2f s" % early_time
)
ax.scatter(
    late_points[:, 0], late_points[:, 1],
    s=5, alpha=0.6, color="red",
    label="Late scan: %.2f s" % late_time
)
ax.set_xlabel("x in odom (m)")
ax.set_ylabel("y in odom (m)")
ax.set_title("Early and late laser scans")
ax.set_aspect("equal", adjustable="box")
ax.grid(True, alpha=0.3)
ax.legend()
fig.tight_layout()
fig.savefig(output, dpi=180)
plt.close(fig)

print("开头扫描：%.2f 秒，配对时间差 %.2f ms" % (early_time, early_dt))
print("末尾扫描：%.2f 秒，配对时间差 %.2f ms" % (late_time, late_dt))
print("扫描对比图：", output)
