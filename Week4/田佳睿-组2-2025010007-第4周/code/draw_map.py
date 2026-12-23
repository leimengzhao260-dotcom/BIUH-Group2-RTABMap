import os
import matplotlib.pyplot as plt
import matplotlib.patches as patches

fig, ax = plt.subplots(figsize=(8, 6))
ax.add_patch(patches.Rectangle((0, 0), 4, 3, fill=False, lw=2))

ax.set_xlim(-0.3, 4.3)
ax.set_ylim(-0.3, 3.3)
ax.set_aspect('equal')
ax.grid(True, ls='--', alpha=0.5)

# 坐标轴
ax.annotate('', xy=(0.5, 0), xytext=(0, 0),
            arrowprops=dict(arrowstyle='->', lw=2, color='r'))
ax.annotate('', xy=(0, 0.5), xytext=(0, 0),
            arrowprops=dict(arrowstyle='->', lw=2, color='g'))
ax.text(0.55, -0.15, 'x', color='r', fontsize=12)
ax.text(-0.15, 0.55, 'y', color='g', fontsize=12)
ax.plot(0, 0, 'ko', ms=6)
ax.text(-0.15, -0.2, 'O(0,0)', fontsize=10)

# 路线
p1 = [(1.0, 1.0), (1.6, 1.0)]
p2 = [(1.6, 1.0), (1.6, 1.5)]
ax.plot([p[0] for p in p1], [p[1] for p in p1], 'b-o', lw=2, ms=5, label='Step 1: +x')
ax.plot([p[0] for p in p2], [p[1] for p in p2], 'm-o', lw=2, ms=5, label='Step 2: +y')
ax.annotate('turn 0->90 deg', xy=(1.6, 1.0), xytext=(1.9, 0.6),
            arrowprops=dict(arrowstyle='->'), fontsize=9)

ax.set_xlabel('x (m)')
ax.set_ylabel('y (m)')
ax.set_title('Room 4m x 3m, origin (0,0), route')
ax.legend(loc='upper right')

out = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'room_route.png')
plt.tight_layout()
plt.savefig(out, dpi=150)
print('saved:', out)
