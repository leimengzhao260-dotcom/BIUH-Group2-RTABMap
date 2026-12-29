from pathlib import Path

import matplotlib.pyplot as plt
import rosbag

base = Path(__file__).resolve().parent
bag_path = base / "week5_laser.bag"
output = base.parent / "imgs" / "revisit_trajectory.png"

times = []
xs = []
ys = []

with rosbag.Bag(str(bag_path)) as bag:
    start = bag.get_start_time()

    for _, msg, _ in bag.read_messages(topics=["/odom"]):
        # 以录包开始时间为零点
        t = msg.header.stamp.to_sec() - start
        times.append(t)
        xs.append(msg.pose.pose.position.x)
        ys.append(msg.pose.pose.position.y)

fig, ax = plt.subplots(figsize=(8, 7))
ax.plot(xs, ys, color="lightgray", linewidth=1, label="Full trajectory")

early_x = [x for x, t in zip(xs, times) if 0 <= t <= 10]
early_y = [y for y, t in zip(ys, times) if 0 <= t <= 10]
late_x = [x for x, t in zip(xs, times) if 49 <= t <= 58.2]
late_y = [y for y, t in zip(ys, times) if 49 <= t <= 58.2]

ax.scatter(early_x, early_y, s=8, color="blue", label="0-10 s")
ax.scatter(late_x, late_y, s=8, color="red", label="49-58.2 s")

ax.set_xlabel("x in odom (m)")
ax.set_ylabel("y in odom (m)")
ax.set_title("Odometry trajectory: early and late periods")
ax.set_aspect("equal", adjustable="box")
ax.grid(True, alpha=0.3)
ax.legend()
fig.tight_layout()
fig.savefig(output, dpi=180)
plt.close(fig)

print("开头时段里程计记录：", len(early_x))
print("末尾时段里程计记录：", len(late_x))
print("轨迹图：", output)
