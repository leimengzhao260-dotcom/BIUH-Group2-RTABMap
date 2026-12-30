import csv
import math
import os
import rosbag

BAG = os.path.expanduser('~/Week5/data/week5_laser.bag')
KF1 = os.path.expanduser('~/Week5/results/kf_scans/kf_0001.csv')
EXT = os.path.expanduser('~/Week5/results/extrinsics.csv')

# 取第一帧 scan 和对应外参
bag = rosbag.Bag(BAG)
first_scan = None
for topic, msg, t in bag.read_messages(topics=['/scan']):
    if first_scan is None or msg.header.stamp.to_sec() < first_scan.header.stamp.to_sec():
        first_scan = msg
        break
bag.close()

# 读外参第一行
with open(EXT, newline='') as f:
    r = list(csv.DictReader(f))[0]
tx, ty, tyaw = float(r['tx']), float(r['ty']), float(r['yaw_rad'])

# 读 kf_0001 的点
pts = []
with open(KF1, newline='') as f:
    for row in csv.DictReader(f):
        pts.append((int(row['ring_idx']), float(row['x_base']), float(row['y_base'])))

# 取前 3 个有效束复算
print("scan stamp:", first_scan.header.stamp.to_sec())
print("range_min/max:", first_scan.range_min, first_scan.range_max)
print("angle_min:", first_scan.angle_min, "angle_inc:", first_scan.angle_increment)
print("extrinsic:", tx, ty, tyaw)

for ring, xb, yb in pts[:3]:
    r = first_scan.ranges[ring]
    a = first_scan.angle_min + ring * first_scan.angle_increment
    lx = r * math.cos(a)
    ly = r * math.sin(a)
    bx = tx + math.cos(tyaw) * lx - math.sin(tyaw) * ly
    by = ty + math.sin(tyaw) * lx + math.cos(tyaw) * ly
    print(f"ring={ring} r={r:.4f} a={a:.6f} "
          f"laser=({lx:.4f},{ly:.4f}) base=({bx:.4f},{by:.4f}) "
          f"file=({xb:.4f},{yb:.4f}) diff=({bx-xb:.6f},{by-yb:.6f})")
