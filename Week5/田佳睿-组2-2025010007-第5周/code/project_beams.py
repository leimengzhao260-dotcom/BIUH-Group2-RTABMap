import csv
import math
import os

import matplotlib.pyplot as plt
import matplotlib.patches as patches

X_MAX, Y_MAX = 4.0, 3.0

def read_keyframes(path):
    rows = []
    with open(path, newline='') as f:
        for r in csv.DictReader(f):
            rows.append({
                'scan_id': int(r['scan_id']),
                'x': float(r['x_m']),
                'y': float(r['y_m']),
                'yaw': float(r['yaw_deg']),
                'r_left': float(r['r_left_m']),
                'r_front': float(r['r_front_m']),
                'r_right': float(r['r_right_m']),
            })
    return rows

def ray_hit(x, y, angle_deg, r):
    """返回射线终点、应命中的墙、到墙偏差、是否在墙段内"""
    a = math.radians(angle_deg)
    dx, dy = math.cos(a), math.sin(a)
    ex, ey = x + r * dx, y + r * dy

    # 按方向确定先碰哪面墙
    candidates = []
    if dx > 1e-9:
        candidates.append(('x=4', (X_MAX - x) / dx))
    elif dx < -1e-9:
        candidates.append(('x=0', (0.0 - x) / dx))
    if dy > 1e-9:
        candidates.append(('y=3', (Y_MAX - y) / dy))
    elif dy < -1e-9:
        candidates.append(('y=0', (0.0 - y) / dy))

    wall, t_wall = min(candidates, key=lambda c: c[1])
    # 到该墙的偏差 = 射线长度 - 理论碰墙距离
    dev = abs(r - t_wall)

    # 落点是否在墙段内
    if wall == 'x=4':
        on_seg = 0.0 <= ey <= Y_MAX
    elif wall == 'x=0':
        on_seg = 0.0 <= ey <= Y_MAX
    elif wall == 'y=3':
        on_seg = 0.0 <= ex <= X_MAX
    else:
        on_seg = 0.0 <= ex <= X_MAX

    return ex, ey, wall, dev, on_seg

def main():
    base = os.path.expanduser('~/Week5')
    kf_path = os.path.expanduser('~/Week4/results/keyframes.csv')
    rows = read_keyframes(kf_path)

    # 逐束检查表
    out_csv = os.path.join(base, 'results/beam_projection_check.csv')
    beams = [
        ('left', 90.0, 'r_left'),
        ('front', 0.0, 'r_front'),
        ('right', -90.0, 'r_right'),
    ]

    records = []
    with open(out_csv, 'w', newline='') as f:
        w = csv.writer(f)
        w.writerow(['scan_id', 'beam', 'yaw_deg', 'angle_deg', 'x_start', 'y_start',
                    'x_end', 'y_end', 'target_wall', 'deviation_m', 'on_wall_segment'])

        for r in rows:
            for name, offset, key in beams:
                angle = r['yaw'] + offset
                ex, ey, wall, dev, on_seg = ray_hit(r['x'], r['y'], angle, r[key])
                w.writerow([r['scan_id'], name, f"{r['yaw']:.1f}", f"{angle:.1f}",
                            f"{r['x']:.2f}", f"{r['y']:.2f}",
                            f"{ex:.3f}", f"{ey:.3f}", wall, f"{dev:.6f}", int(on_seg)])
                records.append((r, name, angle, ex, ey, wall, dev, on_seg))

    # 画图
    fig, ax = plt.subplots(figsize=(8, 6))
    ax.add_patch(patches.Rectangle((0, 0), X_MAX, Y_MAX, fill=False, lw=2))
    ax.set_xlim(-0.3, X_MAX + 0.3)
    ax.set_ylim(-0.3, Y_MAX + 0.3)
    ax.set_aspect('equal')
    ax.grid(True, ls='--', alpha=0.5)

    colors = {'left': 'g', 'front': 'r', 'right': 'b'}
    for r in rows:
        ax.plot(r['x'], r['y'], 'ko', ms=5)
        ax.text(r['x'] + 0.05, r['y'] + 0.05, f"s{r['scan_id']}", fontsize=8)
        for name, offset, key in beams:
            angle = r['yaw'] + offset
            a = math.radians(angle)
            ex = r['x'] + r[key] * math.cos(a)
            ey = r['y'] + r[key] * math.sin(a)
            ax.plot([r['x'], ex], [r['y'], ey], color=colors[name], lw=1)
            ax.plot(ex, ey, 'x', color=colors[name], ms=5)

    ax.set_xlabel('x (m)')
    ax.set_ylabel('y (m)')
    ax.set_title('Keyframe 3-beam projection into room')
    out_png = os.path.join(base, 'figures/beam_projection.png')
    plt.tight_layout()
    plt.savefig(out_png, dpi=150)
    print('Wrote:', out_csv)
    print('Wrote:', out_png)
    print('rows:', len(records), '(should be 3 * keyframes = 12)')

if __name__ == '__main__':
    main()
