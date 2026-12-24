import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle
import numpy as np

W, H = 8.0, 6.0

fig, ax = plt.subplots(figsize=(10, 7.5))
ax.add_patch(Rectangle((0, 0), W, H, fill=False, linewidth=2))
ax.set_xlim(-0.9, W + 0.9)
ax.set_ylim(-0.9, H + 0.9)
ax.set_aspect("equal")
ax.set_xlabel("x (m)")
ax.set_ylabel("y (m)")
ax.set_title("Room 8 m x 6 m, origin (0,0), route")
ax.grid(True, linestyle="--", alpha=0.3)

# 坐标轴
ax.annotate("", xy=(W + 0.5, 0), xytext=(0, 0),
            arrowprops=dict(arrowstyle="->", lw=2))
ax.annotate("", xy=(0, H + 0.5), xytext=(0, 0),
            arrowprops=dict(arrowstyle="->", lw=2))
ax.text(W + 0.55, 0.1, "+x")
ax.text(0.1, H + 0.55, "+y")

# 原点
ax.plot(0, 0, "ko")
ax.text(0.12, -0.35, "origin (0,0)")

# 房间尺寸标注
ax.annotate("", xy=(W, -0.45), xytext=(0, -0.45),
            arrowprops=dict(arrowstyle="<->"))
ax.text(W / 2, -0.75, "8 m", ha="center")
ax.annotate("", xy=(-0.45, H), xytext=(-0.45, 0),
            arrowprops=dict(arrowstyle="<->"))
ax.text(-0.80, H / 2, "6 m", va="center", rotation=90)

# 路线：+x 连续小步
x_steps = np.linspace(2.0, 2.6, 7)
y_steps = np.full_like(x_steps, 1.0)
ax.plot(x_steps, y_steps, "o-", color="tab:blue",
        markersize=5, label="small steps +x")

# 原地转向 0 -> 90 deg 示意弧线
turn_x, turn_y = 2.6, 1.0
theta = np.linspace(0, np.pi / 2, 30)
arc_r = 0.22
ax.plot(turn_x + arc_r * np.cos(theta),
        turn_y + arc_r * np.sin(theta),
        color="tab:orange", lw=2)
ax.annotate("", xy=(turn_x, turn_y + arc_r + 0.05),
            xytext=(turn_x + 0.12, turn_y + arc_r - 0.03),
            arrowprops=dict(arrowstyle="->", color="tab:orange", lw=2))
ax.text(turn_x + 0.30, turn_y + 0.05,
        "in-place turn 0->90 deg", color="tab:orange")

# 路线：+y 连续小步
y_steps2 = np.linspace(1.0, 1.6, 7)
x_steps2 = np.full_like(y_steps2, 2.6)
ax.plot(x_steps2, y_steps2, "o-", color="tab:green",
        markersize=5, label="small steps +y")

# 方向箭头
ax.annotate("", xy=(2.55, 1.0), xytext=(2.05, 1.0),
            arrowprops=dict(arrowstyle="->", lw=2, color="tab:blue"))
ax.annotate("", xy=(2.6, 1.55), xytext=(2.6, 1.05),
            arrowprops=dict(arrowstyle="->", lw=2, color="tab:green"))

# 关键点
ax.text(1.95, 0.72, "start (2.0,1.0)")
ax.text(2.68, 0.95, "turn (2.6,1.0)")
ax.text(2.68, 1.65, "end (2.6,1.6)")
ax.legend(loc="upper right")

plt.tight_layout()
plt.savefig("room_route.png", dpi=300)
print("saved room_route.png")
