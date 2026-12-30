# -*- coding: utf-8 -*-
"""Week5 任务1：把 Week4 的三束测距投回自绘房间。

输入：data/week4_keyframes_0.30m.csv（本人 Week4 0.30 m 档关键帧，原样复制）
房间：6 m × 4 m，原点在左下角，x 向东、y 向北（与 Week4 路线图一致）。
雷达与车体原点、轴向重合；左/前/右束相对车头 +90°/0°/−90°。
输出：results/task1/beam_check.csv、images/task1_projection.png
"""
import math

from common import DATA, IMAGES, RESULTS, read_csv, setup_matplotlib, write_csv

ROOM_W, ROOM_H = 6.0, 4.0
WALLS = {  # 名称: (固定坐标轴, 墙位置, 墙段另一轴范围)
    '西墙 x=0': ('x', 0.0, (0.0, ROOM_H)),
    '东墙 x=6': ('x', ROOM_W, (0.0, ROOM_H)),
    '南墙 y=0': ('y', 0.0, (0.0, ROOM_W)),
    '北墙 y=4': ('y', ROOM_H, (0.0, ROOM_W)),
}
BEAMS = [('左', 'r_left_m', 90.0), ('前', 'r_front_m', 0.0), ('右', 'r_right_m', -90.0)]
EPS = 1e-12
TOL = 1e-6  # 落在墙段上的容差（m）


def first_wall(x0, y0, th):
    """沿射线方向找应先碰到的墙：返回 (墙名, 理论距离)。"""
    c, s = math.cos(th), math.sin(th)
    best = None
    for name, (axis, pos, (lo, hi)) in WALLS.items():
        comp = c if axis == 'x' else s
        if abs(comp) < EPS:
            continue  # 射线与该墙平行
        t = (pos - (x0 if axis == 'x' else y0)) / comp
        if t <= 0:
            continue
        other = (y0 + t * s) if axis == 'x' else (x0 + t * c)
        if lo - TOL <= other <= hi + TOL and (best is None or t < best[1]):
            best = (name, t)
    return best


def main():
    frames = read_csv(DATA / 'week4_keyframes_0.30m.csv')
    rows = []
    for f in frames:
        x0, y0, yaw = float(f['x_m']), float(f['y_m']), float(f['yaw_deg'])
        for label, col, rel in BEAMS:
            ang_deg = yaw + rel
            th = math.radians(ang_deg)
            r = float(f[col])
            x1, y1 = x0 + r * math.cos(th), y0 + r * math.sin(th)
            wall, t_exp = first_wall(x0, y0, th)
            axis, pos, (lo, hi) = WALLS[wall]
            dev = (x1 - pos) if axis == 'x' else (y1 - pos)  # 命中点到目标墙线的有符号偏差
            along = y1 if axis == 'x' else x1
            rows.append({
                'scan_id': f['scan_id'], 'beam': label, 'rel_angle_deg': f'{rel:+.0f}',
                'yaw_deg': f['yaw_deg'], 'ray_angle_deg': f'{ang_deg:.0f}', 'ray_angle_rad': f'{th:.6f}',
                'start_x_m': f'{x0:.3f}', 'start_y_m': f'{y0:.3f}', 'range_m': f'{r:.3f}',
                'end_x_m': f'{x1:.6f}', 'end_y_m': f'{y1:.6f}', 'target_wall': wall,
                'expected_range_m': f'{t_exp:.6f}', 'deviation_m': f'{dev:.6f}',
                'abs_deviation_m': f'{abs(dev):.6f}',
                'on_wall_segment': 'YES' if lo - TOL <= along <= hi + TOL else 'NO',
            })
    out = RESULTS / 'task1'
    fields = list(rows[0].keys())
    write_csv(out / 'beam_check.csv', fields, rows)
    assert len(rows) == 3 * len(frames), '行数应为关键帧数的三倍'

    plt = setup_matplotlib()
    fig, ax = plt.subplots(figsize=(9, 6.6))
    ax.plot([0, ROOM_W, ROOM_W, 0, 0], [0, 0, ROOM_H, ROOM_H, 0], color='#111827', lw=3)
    colors = {'左': '#2563eb', '前': '#16a34a', '右': '#dc2626'}
    for r in rows:
        xs, ys, xe, ye = (float(r[k]) for k in ('start_x_m', 'start_y_m', 'end_x_m', 'end_y_m'))
        ax.plot([xs, xe], [ys, ye], color=colors[r['beam']], lw=1.2, alpha=0.75)
        ax.plot(xe, ye, 'x', color=colors[r['beam']], ms=9, mew=2)
    for f in frames:
        x0, y0, th = float(f['x_m']), float(f['y_m']), math.radians(float(f['yaw_deg']))
        ax.plot(x0, y0, 'o', color='#f97316', ms=7, zorder=5)
        ax.annotate('', xy=(x0 + 0.25 * math.cos(th), y0 + 0.25 * math.sin(th)), xytext=(x0, y0),
                    arrowprops=dict(arrowstyle='->', color='#111827', lw=1.6), zorder=6)
        ax.text(x0 - 0.08, y0 - 0.22 if f['yaw_deg'] == '0' else y0, f['scan_id'], fontsize=9, ha='right')
    for lab, c in colors.items():
        ax.plot([], [], color=c, lw=2, label=f'{lab}束射线 / × 命中点')
    ax.plot([], [], 'o', color='#f97316', label='关键帧车体位置（箭头=车头）')
    ax.set_xlim(-0.4, ROOM_W + 0.4)
    ax.set_ylim(-0.4, ROOM_H + 0.4)
    ax.set_aspect('equal')
    ax.grid(True, color='#e5e7eb')
    ax.set_xlabel('x (m)')
    ax.set_ylabel('y (m)')
    ax.set_title('任务1：Week4 0.30 m 档 5 帧三束测距投影（6 m × 4 m 房间，等比例）')
    ax.legend(loc='upper right', fontsize=8)
    IMAGES.mkdir(parents=True, exist_ok=True)
    fig.tight_layout()
    fig.savefig(IMAGES / 'task1_projection.png', dpi=150)
    worst = max(abs(float(r['deviation_m'])) for r in rows)
    print(f'任务1：关键帧 {len(frames)} 帧，检查表 {len(rows)} 行，最大|偏差| {worst:.2e} m，'
          f'全部落在墙段上：{all(r["on_wall_segment"] == "YES" for r in rows)}')


if __name__ == '__main__':
    main()
