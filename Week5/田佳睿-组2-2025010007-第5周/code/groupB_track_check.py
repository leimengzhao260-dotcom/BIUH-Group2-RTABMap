import os
import math
import rosbag
import numpy as np
import matplotlib.pyplot as plt

BAG = os.path.expanduser('~/Week5/data/week5_laser.bag')
OUT = os.path.expanduser('~/Week5/figures/groupB_track_channel.png')
os.makedirs(os.path.dirname(OUT), exist_ok=True)

def quat_to_yaw(q):
    return math.atan2(2*(q.w*q.z + q.x*q.y), 1 - 2*(q.y*q.y + q.z*q.z))

odom_t, odom_x, odom_y = [], [], []
scans = []

bag = rosbag.Bag(BAG)
t0 = None
for topic, msg, t in bag.read_messages(topics=['/odom', '/scan']):
    ts = msg.header.stamp.to_sec()
    if t0 is None:
        t0 = ts
    rel = ts - t0
    if topic == '/odom':
        odom_t.append(rel)
        odom_x.append(msg.pose.pose.position.x)
        odom_y.append(msg.pose.pose.position.y)
    elif topic == '/scan':
        scans.append((rel, msg))
bag.close()

odom_t = np.array(odom_t)
odom_x = np.array(odom_x)
odom_y = np.array(odom_y)

# 选 3 个时间点的扫描：约 5s, 25s, 52s
pick_times = [5.0, 25.0, 52.0]
picked = []
for pt in pick_times:
    best = min(scans, key=lambda s: abs(s[0] - pt))
    picked.append(best)

fig, axes = plt.subplots(1, 2, figsize=(12, 5))

# 左图：轨迹
ax = axes[0]
sc = ax.scatter(odom_x, odom_y, c=odom_t, cmap='viridis', s=5)
ax.plot(odom_x, odom_y, '-', lw=0.5, alpha=0.4)
ax.scatter([odom_x[0]], [odom_y[0]], c='g', s=60, label='start')
ax.scatter([odom_x[-1]], [odom_y[-1]], c='r', s=60, label='end')
ax.set_aspect('equal')
ax.grid(True, ls='--', alpha=0.5)
ax.set_xlabel('x (m)')
ax.set_ylabel('y (m)')
ax.set_title('B: Odometry trajectory (color=time s)')
ax.legend()
plt.colorbar(sc, ax=ax, label='time (s)')

# 右图：挑几帧扫描点（雷达系）
ax2 = axes[1]
for rel, msg in picked:
    ranges = np.array(msg.ranges)
    valid = np.isfinite(ranges) & (ranges >= msg.range_min) & (ranges <= msg.range_max)
    ang = msg.angle_min + np.arange(len(ranges)) * msg.angle_increment
    x = ranges[valid] * np.cos(ang[valid])
    y = ranges[valid] * np.sin(ang[valid])
    ax2.scatter(x, y, s=2, label=f't={rel:.1f}s')
ax2.set_aspect('equal')
ax2.grid(True, ls='--', alpha=0.5)
ax2.set_xlabel('x_laser (m)')
ax2.set_ylabel('y_laser (m)')
ax2.set_title('B: sample LaserScan (laser frame)')
ax2.legend(markerscale=4)

plt.tight_layout()
plt.savefig(OUT, dpi=150)
print('saved:', OUT)
