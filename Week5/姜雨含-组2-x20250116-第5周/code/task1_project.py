import csv
import math
from pathlib import Path

import matplotlib.pyplot as plt

# Week5 文件夹的位置
BASE = Path(__file__).resolve().parent
INPUT = BASE / "keyframes.csv"
TABLE = BASE / "results" / "task1_wall_check.csv"
FIGURE = BASE.parent / "imgs" / "task1_projection.png"

# 房间范围：x 为 0~4 米，y 为 0~3 米
WIDTH = 4.0
HEIGHT = 3.0

# 三束相对车头的角度，单位：度
BEAMS = [
    ("left", "r_left_m", 90, "tab:blue"),
    ("front", "r_front_m", 0, "tab:green"),
    ("right", "r_right_m", -90, "tab:red"),
]


def first_wall(x, y, dx, dy):
    """计算射线首先碰到的墙和理论距离。"""
    candidates = []
    eps = 1e-9

    if dx > eps:
        t = (WIDTH - x) / dx
        if t >= 0 and -eps <= y + t * dy <= HEIGHT + eps:
            candidates.append((t, "right"))

    if dx < -eps:
        t = -x / dx
        if t >= 0 and -eps <= y + t * dy <= HEIGHT + eps:
            candidates.append((t, "left"))

    if dy > eps:
        t = (HEIGHT - y) / dy
        if t >= 0 and -eps <= x + t * dx <= WIDTH + eps:
            candidates.append((t, "top"))

    if dy < -eps:
        t = -y / dy
        if t >= 0 and -eps <= x + t * dx <= WIDTH + eps:
            candidates.append((t, "bottom"))

    return min(candidates, key=lambda item: item[0])


with INPUT.open(newline="", encoding="utf-8-sig") as f:
    frames = list(csv.DictReader(f))

fig, ax = plt.subplots(figsize=(10, 7))

# 画房间四面墙
ax.plot(
    [0, WIDTH, WIDTH, 0, 0],
    [0, 0, HEIGHT, HEIGHT, 0],
    color="black",
    linewidth=2,
)

checks = []

for frame in frames:
    scan_id = frame["scan_id"]
    x = float(frame["x_m"])
    y = float(frame["y_m"])
    yaw = float(frame["yaw_deg"])

    ax.scatter(x, y, color="black", s=30, zorder=3)
    ax.annotate(scan_id, (x, y), xytext=(4, 5),
                textcoords="offset points", fontsize=8)

    for direction, field, offset, color in BEAMS:
        distance = float(frame[field])
        angle = math.radians(yaw + offset)
        dx, dy = math.cos(angle), math.sin(angle)

        end_x = x + distance * dx
        end_y = y + distance * dy
        expected_distance, wall = first_wall(x, y, dx, dy)

        # 命中点与目标墙的垂直距离
        if wall == "left":
            wall_error = abs(end_x)
            on_segment = 0 <= end_y <= HEIGHT
        elif wall == "right":
            wall_error = abs(end_x - WIDTH)
            on_segment = 0 <= end_y <= HEIGHT
        elif wall == "bottom":
            wall_error = abs(end_y)
            on_segment = 0 <= end_x <= WIDTH
        else:
            wall_error = abs(end_y - HEIGHT)
            on_segment = 0 <= end_x <= WIDTH

        checks.append({
            "scan_id": scan_id,
            "direction": direction,
            "start_x_m": round(x, 6),
            "start_y_m": round(y, 6),
            "end_x_m": round(end_x, 6),
            "end_y_m": round(end_y, 6),
            "target_wall": wall,
            "expected_distance_m": round(expected_distance, 6),
            "measured_distance_m": distance,
            "wall_error_m": round(wall_error, 6),
            "on_wall_segment": on_segment,
        })

        ax.plot([x, end_x], [y, end_y],
                color=color, alpha=0.6, linewidth=1)
        ax.scatter(end_x, end_y, color=color, s=12)

fields = list(checks[0].keys())
with TABLE.open("w", newline="", encoding="utf-8") as f:
    writer = csv.DictWriter(f, fieldnames=fields)
    writer.writeheader()
    writer.writerows(checks)

# 图例和坐标
for direction, _, _, color in BEAMS:
    ax.plot([], [], color=color, label=direction)

ax.set_title("Week 5 Task 1: Three-beam projection")
ax.set_xlabel("x (m)")
ax.set_ylabel("y (m)")
ax.set_aspect("equal", adjustable="box")
ax.grid(True, alpha=0.3)
ax.legend()
fig.tight_layout()
fig.savefig(FIGURE, dpi=180)
plt.close(fig)

print(f"Read {len(frames)} keyframes.")
print(f"Created {len(checks)} beam checks.")
print(f"Table: {TABLE}")
print(f"Figure: {FIGURE}")
