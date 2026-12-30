# -*- coding: utf-8 -*-
"""Week5 任务2：实车全扫描的时间配对、选帧与车体系变换。

输入：data/bag_export/（由 code/export_bag.py 在 ROS Noetic 里从 week5_laser.bag 导出）
规则：
  * 扫描 header 原戳找最近 /odom header 戳，同距取早，|Δt| ≤ 100 ms 接受；
  * 扫描时刻必须能用 tf2 查到 base_link <- laser_frame（scan_tf_lookup.csv）；
  * 束角 = angle_min + 原束号 × angle_increment；合法读数：有限且 range_min ≤ r ≤ range_max（两端点合法）；
  * 首个有效帧保留，其后与最后保留帧比较平面位移，≥ 0.30 m（isclose 1e-9）才保留；
  * 合法命中点与雷达原点按扫描时刻的外参变换到 base_link（即配对里程计对应的车体系）。
输出：results/task2/*.csv、images/task2_*.png
"""
import bisect
import math

import numpy as np

from common import EXPORT, IMAGES, RESULTS, read_csv, se2, apply, setup_matplotlib, write_csv

THRESH = 0.30
MAX_DT_NS = 100_000_000
OUT = RESULTS / 'task2'


def load():
    meta = read_csv(EXPORT / 'scans_meta.csv')
    ranges = np.loadtxt(EXPORT / 'scans_ranges.csv', delimiter=',', skiprows=1)[:, 1:]
    odom = read_csv(EXPORT / 'odom.csv')
    tfl = {int(r['scan_idx']): r for r in read_csv(EXPORT / 'scan_tf_lookup.csv')}
    return meta, ranges, odom, tfl


def nearest_odom(stamps, t):
    i = bisect.bisect_left(stamps, t)
    cand = [j for j in (i - 1, i) if 0 <= j < len(stamps)]
    return min(cand, key=lambda j: (abs(stamps[j] - t), stamps[j]))  # 同距取早


def main():
    meta, ranges, odom, tfl = load()
    t0 = min(int(meta[0]['bag_t_ns']), int(odom[0]['bag_t_ns']))
    o_st = [int(o['stamp_ns']) for o in odom]
    assert o_st == sorted(o_st) and len(set(o_st)) == len(o_st)
    log, kfs, pts_rows = [], [], []
    ref = None
    for m, r in zip(meta, ranges):
        k = int(m['scan_idx'])
        st = int(m['stamp_ns'])
        j = nearest_odom(o_st, st)
        o = odom[j]
        dt = abs(st - o_st[j])
        rmin, rmax = float(m['range_min']), float(m['range_max'])
        valid = np.isfinite(r) & (r >= rmin) & (r <= rmax)
        n_valid = int(valid.sum())
        tf = tfl[k]
        x, y, yaw = float(o['x_m']), float(o['y_m']), float(o['yaw_rad'])
        row = {'scan_idx': k, 'scan_stamp_ns': st, 'odom_idx': j, 'odom_stamp_ns': o_st[j],
               'dt_ms': f'{dt / 1e6:.3f}', 'rel_s': f'{(st - t0) / 1e9:.3f}',
               'x_m': f'{x:.4f}', 'y_m': f'{y:.4f}', 'yaw_rad': f'{yaw:.5f}',
               'n_beams': len(r), 'n_valid': n_valid, 'tf_ok': tf['ok'],
               'reference_scan_idx': '', 'distance_m': '', 'decision': 'SKIP', 'reason': ''}
        if dt > MAX_DT_NS:
            row['reason'] = f'配对超时 {dt / 1e6:.1f} ms > 100 ms'
        elif tf['ok'] != '1':
            row['reason'] = '缺变换：扫描原戳早于首条 base_link->laser_frame，tf2 无法向过去外推'
        elif n_valid == 0:
            row['reason'] = '无有效束'
        elif ref is None:
            row['decision'], row['reason'] = 'KEEP', '首个有效帧'
        else:
            d = math.hypot(x - ref[0], y - ref[1])
            reach = d >= THRESH or math.isclose(d, THRESH, rel_tol=0, abs_tol=1e-9)
            row['reference_scan_idx'], row['distance_m'] = ref[2], f'{d:.4f}'
            row['decision'] = 'KEEP' if reach else 'SKIP'
            row['reason'] = f'位移 {d:.4f} m {"达到" if reach else "小于"} 0.30 m'
        log.append(row)
        if row['decision'] != 'KEEP':
            continue
        ref = (x, y, k)
        kf = len(kfs)
        tx, ty, tz, tyaw = (float(tf[c]) for c in ('tx_m', 'ty_m', 'tz_m', 'yaw_rad'))
        T_bl = se2(tx, ty, tyaw)  # base_link <- laser_frame（滚转、俯仰为 0，高度 tz 单独记录）
        idx = np.nonzero(valid)[0]
        ang = float(m['angle_min']) + idx * float(m['angle_increment'])
        rr = r[idx]
        p_l = np.column_stack([rr * np.cos(ang), rr * np.sin(ang)])
        p_b = apply(T_bl, p_l)
        for b, a, rv, (xl, yl), (xb, yb) in zip(idx, ang, rr, p_l, p_b):
            pts_rows.append({'kf_id': kf, 'scan_idx': k, 'beam_idx': int(b), 'angle_rad': f'{a:.6f}', 'range_m': f'{rv:.4f}',
                             'x_laser_m': f'{xl:.4f}', 'y_laser_m': f'{yl:.4f}', 'x_base_m': f'{xb:.4f}', 'y_base_m': f'{yb:.4f}',
                             'z_base_m': f'{tz:.3f}'})
        kfs.append({'kf_id': kf, 'scan_idx': k, 'scan_stamp_ns': st, 'odom_stamp_ns': o_st[j], 'dt_ms': row['dt_ms'],
                    'rel_s': row['rel_s'], 'x_m': row['x_m'], 'y_m': row['y_m'], 'yaw_rad': row['yaw_rad'],
                    'pose_frame': 'odom', 'points_frame': 'base_link', 'scan_frame': m['frame_id'],
                    'laser_origin_x_base_m': f'{tx:.4f}', 'laser_origin_y_base_m': f'{ty:.4f}', 'laser_origin_z_base_m': f'{tz:.3f}',
                    'laser_yaw_base_rad': f'{tyaw:.6f}', 'n_valid': n_valid,
                    'beam_idx_first': int(idx[0]), 'beam_idx_last': int(idx[-1])})
    write_csv(OUT / 'frame_log.csv', list(log[0].keys()), log)
    write_csv(OUT / 'keyframes_real.csv', list(kfs[0].keys()), kfs)
    write_csv(OUT / 'keyframe_points.csv', list(pts_rows[0].keys()), pts_rows)

    # ---- 时间与坐标核验汇总 ----
    dts = [float(r['dt_ms']) for r in log]
    checks = [
        ('/scan 条数', len(meta)), ('/odom 条数', len(odom)),
        ('/scan frame_id', ';'.join(sorted({m['frame_id'] for m in meta}))),
        ('/odom frame_id -> child', ';'.join(sorted({o['frame_id'] + '->' + o['child_frame_id'] for o in odom}))),
        ('束数 / angle_min / angle_increment', f"{meta[0]['n_beams']} / {float(meta[0]['angle_min']):.7f} / {float(meta[0]['angle_increment']):.9f}"),
        ('最后一束角 (rad)', f"{float(meta[0]['angle_min']) + 999 * float(meta[0]['angle_increment']):.7f}"),
        ('range_min / range_max (m)', f"{float(meta[0]['range_min']):.4f} / {float(meta[0]['range_max']):.1f}"),
        ('非有限读数', int((~np.isfinite(ranges)).sum())),
        ('低于 range_min 的读数（均为 0）', int((ranges < float(meta[0]['range_min'])).sum())),
        ('高于 range_max 的读数', int((ranges > float(meta[0]['range_max'])).sum())),
        ('每帧合法束 min/mean/max', f"{min(int(r['n_valid']) for r in log)} / {np.mean([int(r['n_valid']) for r in log]):.1f} / {max(int(r['n_valid']) for r in log)}"),
        ('扫描-里程计配对时差 max (ms)', f'{max(dts):.3f}'),
        ('配对超时帧数', sum(1 for r in log if r['reason'].startswith('配对超时'))),
        ('缺变换帧数', sum(1 for r in log if r['reason'].startswith('缺变换'))),
        ('无有效束帧数', sum(1 for r in log if r['reason'] == '无有效束')),
        ('关键帧数 (0.30 m)', len(kfs)),
        ('关键帧点数合计', len(pts_rows)),
        ('有效时段（扫描原戳相对录包起点）', f"{min(float(r['rel_s']) for r in log if r['tf_ok'] == '1'):.3f} ~ {max(float(r['rel_s']) for r in log):.3f} s"),
    ]
    write_csv(OUT / 'time_frame_check.csv', ['item', 'value'], [{'item': a, 'value': b} for a, b in checks])

    # ---- 任选一帧一束复算（关键帧 1 的正前方附近束） ----
    kf1 = kfs[1]
    m = meta[kf1['scan_idx']]
    r = ranges[kf1['scan_idx']]
    b = 500 if np.isfinite(r[500]) and r[500] >= float(m['range_min']) else int(next(p['beam_idx'] for p in pts_rows if p['kf_id'] == 1))
    a = float(m['angle_min']) + b * float(m['angle_increment'])
    tx, ty, tyaw = float(kf1['laser_origin_x_base_m']), float(kf1['laser_origin_y_base_m']), float(kf1['laser_yaw_base_rad'])
    xl, yl = r[b] * math.cos(a), r[b] * math.sin(a)
    xb = tx + math.cos(tyaw) * xl - math.sin(tyaw) * yl
    yb = ty + math.sin(tyaw) * xl + math.cos(tyaw) * yl
    rec = next(p for p in pts_rows if p['kf_id'] == 1 and p['beam_idx'] == b)
    lines = [f'关键帧 1 = scan_idx {kf1["scan_idx"]}，原束号 {b}',
             f'angle = {float(m["angle_min"]):.7f} + {b} × {float(m["angle_increment"]):.9f} = {a:.6f} rad',
             f'range = {r[b]:.4f} m  →  laser_frame: x = r·cos = {xl:.4f}, y = r·sin = {yl:.4f}',
             f'外参 base_link<-laser_frame: t = ({tx:.2f}, {ty:.2f}), yaw = {tyaw:.4f} rad',
             f'base_link: x = {tx:.2f} + cos·{xl:.4f} − sin·{yl:.4f} = {xb:.4f}; y = {ty:.2f} + sin·{xl:.4f} + cos·{yl:.4f} = {yb:.4f}',
             f'脚本输出 keyframe_points.csv: x_base = {rec["x_base_m"]}, y_base = {rec["y_base_m"]}']
    (OUT / 'beam_recompute_example.txt').write_text('\n'.join(lines) + '\n', encoding='utf-8')

    # ---- 回访段：末段姿态到开头 0~10 s 轨迹的最近距离 ----
    rel = np.array([(int(o['stamp_ns']) - t0) / 1e9 for o in odom])
    xy = np.array([[float(o['x_m']), float(o['y_m'])] for o in odom])
    yawv = np.array([float(o['yaw_rad']) for o in odom])
    head = xy[rel <= 10.0]
    rv = []
    for s in np.arange(44.0, 58.01, 1.0):
        i = int(np.argmin(abs(rel - s)))
        dd = np.hypot(*(head - xy[i]).T)
        h = int(np.argmin(dd))
        rv.append({'t_s': f'{s:.1f}', 'x_m': f'{xy[i, 0]:.3f}', 'y_m': f'{xy[i, 1]:.3f}', 'yaw_rad': f'{yawv[i]:.3f}',
                   'nearest_head_t_s': f'{rel[rel <= 10.0][h]:.2f}', 'nearest_head_dist_m': f'{dd[h]:.3f}'})
    write_csv(OUT / 'revisit_check.csv', list(rv[0].keys()), rv)

    # ---- 图：轨迹 + 关键帧 + 关键帧点云（按里程计放到 odom） ----
    plt = setup_matplotlib()
    fig, ax = plt.subplots(figsize=(10, 7.5))
    P = np.array([[float(p['x_base_m']), float(p['y_base_m']), int(p['kf_id'])] for p in pts_rows])
    for kf in kfs:
        T = se2(float(kf['x_m']), float(kf['y_m']), float(kf['yaw_rad']))
        q = apply(T, P[P[:, 2] == kf['kf_id'], :2])
        ax.scatter(q[:, 0], q[:, 1], s=0.3, color='#94a3b8', alpha=0.4)
    sc = ax.scatter(xy[:, 0], xy[:, 1], c=rel, s=2, cmap='viridis')
    K = np.array([[float(k['x_m']), float(k['y_m']), float(k['yaw_rad'])] for k in kfs])
    ax.quiver(K[:, 0], K[:, 1], np.cos(K[:, 2]), np.sin(K[:, 2]), color='#dc2626', scale=30, width=0.003)
    for kf in kfs[::5]:
        ax.text(float(kf['x_m']) + 0.05, float(kf['y_m']) + 0.05, str(kf['kf_id']), fontsize=7, color='#dc2626')
    fig.colorbar(sc, ax=ax, label='录包相对时间 (s)')
    ax.set_aspect('equal')
    span = np.ptp(xy, axis=0).max() / 2 + 3.0
    c = xy.mean(0)
    ax.set_xlim(c[0] - span, c[0] + span)
    ax.set_ylim(c[1] - span * 0.75, c[1] + span * 0.75)
    ax.set_xlabel('odom x (m)')
    ax.set_ylabel('odom y (m)')
    ax.set_title(f'任务2：/odom 轨迹、{len(kfs)} 个 0.30 m 关键帧（红箭头=车头）与关键帧扫描点（按里程计叠放）')
    ax.grid(True, color='#e5e7eb')
    fig.tight_layout()
    fig.savefig(IMAGES / 'task2_trajectory_keyframes.png', dpi=150)

    fig, ax = plt.subplots(figsize=(7.5, 7.5))
    q = P[P[:, 2] == 1, :2]
    ax.scatter(q[:, 0], q[:, 1], s=3, color='#2563eb', label=f'关键帧 1 合法命中点（base_link），{len(q)} 点')
    ax.plot(0, 0, 's', color='#111827', label='base_link 原点')
    ax.plot(tx, ty, '^', color='#dc2626', ms=9, label=f'雷达原点 ({tx:.2f}, {ty:.2f})')
    ax.annotate('', xy=(1.0, 0), xytext=(0, 0), arrowprops=dict(arrowstyle='->', lw=2))
    ax.plot([tx, xb], [ty, yb], color='#f97316', lw=1.5, label=f'复算束 {b}（{r[b]:.3f} m）')
    ax.set_aspect('equal')
    ax.set_xlim(-8, 8)
    ax.set_ylim(-8, 8)
    ax.grid(True, color='#e5e7eb')
    ax.legend(fontsize=8, loc='lower left')
    ax.set_xlabel('base_link x (m)')
    ax.set_ylabel('base_link y (m)')
    ax.set_title(f'任务2：关键帧 1（scan_idx {kf1["scan_idx"]}）车体系扫描')
    fig.tight_layout()
    fig.savefig(IMAGES / 'task2_keyframe1_base_link.png', dpi=150)

    print(f'任务2：扫描 {len(log)} 帧，关键帧 {len(kfs)}，点 {len(pts_rows)}；' +
          '；'.join(f'{a}={b}' for a, b in checks[11:15]))


if __name__ == '__main__':
    main()
