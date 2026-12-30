# -*- coding: utf-8 -*-
"""Week5 任务2 补充：用激光扫描核对回访段。

把最后一个关键帧（回访段）与第一个关键帧（起点段）的扫描做一次 ICP，
初值取两帧里程计的相对位姿；若配准后重叠高、残差小、修正量小，说明末段确实回到了起点区域，
且里程计在这一圈里的累计漂移量 ≈ 修正量。
运行顺序：在 task2_real_scan.py 之后。
输出：results/task2/revisit_scan_check.txt、images/task2_revisit_overlay.png
"""
import math

import numpy as np

from common import IMAGES, RESULTS, apply, read_csv, se2, se2_inv, se2_params, setup_matplotlib, wrap
from task3_constraints import icp, quality

GATE = 0.10


def main():
    kfs = read_csv(RESULTS / 'task2' / 'keyframes_real.csv')
    pts = np.loadtxt(RESULTS / 'task2' / 'keyframe_points.csv', delimiter=',', skiprows=1, usecols=(0, 7, 8))
    a, b = kfs[0], kfs[-1]
    ia, ib = int(a['kf_id']), int(b['kf_id'])
    dst, src = pts[pts[:, 0] == ia, 1:], pts[pts[:, 0] == ib, 1:]
    Ta = se2(float(a['x_m']), float(a['y_m']), float(a['yaw_rad']))
    Tb = se2(float(b['x_m']), float(b['y_m']), float(b['yaw_rad']))
    T0 = se2_inv(Ta) @ Tb
    ox, oy, oth = se2_params(T0)
    n0, ov0, rm0 = quality(src, dst, T0, GATE)
    T, it, conv, why = icp(src, dst, T0, GATE)
    x, y, th = se2_params(T)
    n, ov, rm = quality(src, dst, T, GATE)
    lines = [
        f'起点关键帧 kf{ia}：scan_idx {a["scan_idx"]}，录包 {a["rel_s"]} s，odom ({a["x_m"]}, {a["y_m"]}, {a["yaw_rad"]} rad)',
        f'回访关键帧 kf{ib}：scan_idx {b["scan_idx"]}，录包 {b["rel_s"]} s，odom ({b["x_m"]}, {b["y_m"]}, {b["yaw_rad"]} rad)',
        f'里程计相对位姿（kf{ia} <- kf{ib}）：x {ox:.4f} m, y {oy:.4f} m, yaw {oth:.5f} rad，平面距离 {math.hypot(ox, oy):.3f} m',
        f'初值质量（gate {GATE:.2f} m）：对应 {n0}/{len(src)}，重叠 {ov0:.3f}，RMSE {rm0:.4f} m',
        f'ICP：迭代 {it}，收敛 {"是" if conv else "否 " + why}',
        f'配准后相对位姿：x {x:.4f} m, y {y:.4f} m, yaw {th:.5f} rad',
        f'配准后质量：对应 {n}/{len(src)}，重叠 {ov:.3f}，RMSE {rm:.4f} m',
        f'相对里程计修正：{math.hypot(x - ox, y - oy):.4f} m / {abs(wrap(th - oth)):.5f} rad（≈ 一圈后的里程计累计漂移）',
    ]
    (RESULTS / 'task2' / 'revisit_scan_check.txt').write_text('\n'.join(lines) + '\n', encoding='utf-8')

    plt = setup_matplotlib()
    fig, axs = plt.subplots(1, 2, figsize=(13, 6.4))
    for ax, TT, tag, (nn, oo, rr) in ((axs[0], T0, '里程计初值', (n0, ov0, rm0)), (axs[1], T, 'ICP 后', (n, ov, rm))):
        q = apply(TT, src)
        ax.scatter(dst[:, 0], dst[:, 1], s=2, color='#2563eb', label=f'起点 kf{ia}（{a["rel_s"]} s）')
        ax.scatter(q[:, 0], q[:, 1], s=2, color='#dc2626', label=f'回访 kf{ib}（{b["rel_s"]} s）变换到 kf{ia}')
        ax.set_aspect('equal')
        ax.set_xlim(-8, 8)
        ax.set_ylim(-8, 8)
        ax.grid(True, color='#e5e7eb')
        ax.legend(fontsize=8, loc='lower left')
        ax.set_title(f'{tag}：对应 {nn}，重叠 {oo:.3f}，RMSE {rr:.4f} m', fontsize=10)
    fig.suptitle('回访段激光核对：首个关键帧 vs 最后一个关键帧（gate 0.10 m）')
    fig.tight_layout()
    fig.savefig(IMAGES / 'task2_revisit_overlay.png', dpi=120)
    print('\n'.join(lines))


if __name__ == '__main__':
    main()
