# -*- coding: utf-8 -*-
"""Week5 任务3：相邻关键帧 ICP 配准，生成约束表。

用法：
    python task3_constraints.py --gate 0.30 --out gate_0.30m
    python task3_constraints.py --gate 0.10 --out gate_0.10m            # 只改最近邻门限的复测
    python task3_constraints.py --gate 0.30 --out perturbed_init --perturb  # 人为扰动初值的副本
输入：results/task2/keyframes_real.csv、results/task2/keyframe_points.csv（点在各自 base_link）
约定：旧帧 i、新帧 j；把 j 的点变换到 i，即求 T_ij（i <- j）；初值 T0 = inv(T_odom_i)·T_odom_j。
关联：scipy cKDTree 最近邻；求解：numpy SVD（Kabsch）。初值、方向、质量统计和取舍在本文件实现。
"""
import argparse
import math

import numpy as np
from scipy.spatial import cKDTree

from common import IMAGES, RESULTS, apply, read_csv, se2, se2_inv, se2_params, setup_matplotlib, wrap, write_csv

MAX_ITER = 50
EPS_T, EPS_R = 1e-5, 1e-5      # 收敛：单步增量平移 < 1e-5 m 且旋转 < 1e-5 rad
MIN_INLIERS = 100              # 接受条件
MIN_OVERLAP = 0.50
MAX_RMSE = 0.05
MAX_DT, MAX_DR = 0.30, 0.20    # 配准结果相对里程计初值的最大修正（m / rad）
PERTURB = (0.60, -0.40, 0.50)   # 人为扰动：加到初值上的 dx(m), dy(m), dyaw(rad)
PERTURB_EVERY = 4              # 每 4 条边扰动一条（边号 0,4,8,...）


def kabsch(src, dst):
    cs, cd = src.mean(0), dst.mean(0)
    H = (src - cs).T @ (dst - cd)
    U, _, Vt = np.linalg.svd(H)
    R = Vt.T @ U.T
    if np.linalg.det(R) < 0:
        Vt[1] *= -1
        R = Vt.T @ U.T
    T = np.eye(3)
    T[:2, :2] = R
    T[:2, 2] = cd - R @ cs
    return T


def icp(src, dst, T0, gate):
    tree = cKDTree(dst)
    T = T0.copy()
    converged, it = False, 0
    for it in range(1, MAX_ITER + 1):
        d, nn = tree.query(apply(T, src))
        m = d <= gate
        if m.sum() < 3:
            return T, it, False, '门限内对应少于 3 对，无法求解'
        dT = kabsch(apply(T, src[m]), dst[nn[m]])
        T = dT @ T
        dx, dy, dr = se2_params(dT)
        if math.hypot(dx, dy) < EPS_T and abs(dr) < EPS_R:
            converged = True
            break
    return T, it, converged, '' if converged else f'{MAX_ITER} 次内未收敛'


def quality(src, dst, T, gate):
    d, _ = cKDTree(dst).query(apply(T, src))
    m = d <= gate
    n = int(m.sum())
    return n, n / len(src), (float(np.sqrt(np.mean(d[m] ** 2))) if n else float('nan'))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--gate', type=float, required=True)
    ap.add_argument('--out', required=True)
    ap.add_argument('--perturb', action='store_true')
    a = ap.parse_args()
    out = RESULTS / 'task3' / a.out
    kfs = read_csv(RESULTS / 'task2' / 'keyframes_real.csv')
    pts = np.loadtxt(RESULTS / 'task2' / 'keyframe_points.csv', delimiter=',', skiprows=1, usecols=(0, 7, 8))
    clouds = {int(k): pts[pts[:, 0] == k, 1:] for k in np.unique(pts[:, 0])}
    rows, keep = [], {}
    for e in range(len(kfs) - 1):
        fi, fj = kfs[e], kfs[e + 1]
        Ti = se2(float(fi['x_m']), float(fi['y_m']), float(fi['yaw_rad']))
        Tj = se2(float(fj['x_m']), float(fj['y_m']), float(fj['yaw_rad']))
        T_odom = se2_inv(Ti) @ Tj
        ox, oy, oth = se2_params(T_odom)
        perturbed = a.perturb and e % PERTURB_EVERY == 0
        T0 = se2(ox + PERTURB[0], oy + PERTURB[1], wrap(oth + PERTURB[2])) if perturbed else T_odom
        ix, iy, ith = se2_params(T0)
        src, dst = clouds[e + 1], clouds[e]
        n0, ov0, rm0 = quality(src, dst, T0, a.gate)
        T, it, conv, why = icp(src, dst, T0, a.gate)
        x, y, th = se2_params(T)
        n, ov, rm = quality(src, dst, T, a.gate)
        corr_t, corr_r = math.hypot(x - ox, y - oy), abs(wrap(th - oth))
        reasons = []
        if not conv:
            reasons.append(why)
        if n < MIN_INLIERS:
            reasons.append(f'有效对应 {n} < {MIN_INLIERS}')
        if ov < MIN_OVERLAP:
            reasons.append(f'重叠比例 {ov:.3f} < {MIN_OVERLAP}')
        if not rm <= MAX_RMSE:
            reasons.append(f'RMSE {rm:.4f} m > {MAX_RMSE} m')
        if corr_t > MAX_DT or corr_r > MAX_DR:
            reasons.append(f'相对里程计修正 {corr_t:.3f} m / {corr_r:.3f} rad 超过 {MAX_DT} m / {MAX_DR} rad')
        ok = not reasons
        rows.append({
            'edge_id': e, 'i_kf': e, 'j_kf': e + 1, 'i_scan_idx': fi['scan_idx'], 'j_scan_idx': fj['scan_idx'],
            'perturbed_init': 'YES' if perturbed else 'NO',
            'odom_x_m': f'{ox:.4f}', 'odom_y_m': f'{oy:.4f}', 'odom_yaw_rad': f'{oth:.5f}',
            'init_x_m': f'{ix:.4f}', 'init_y_m': f'{iy:.4f}', 'init_yaw_rad': f'{ith:.5f}',
            'init_inliers': n0, 'init_overlap': f'{ov0:.3f}', 'init_rmse_m': f'{rm0:.4f}',
            'icp_x_m': f'{x:.4f}', 'icp_y_m': f'{y:.4f}', 'icp_yaw_rad': f'{th:.5f}',
            'iterations': it, 'converged': 'YES' if conv else 'NO',
            'n_src_points': len(src), 'n_dst_points': len(dst), 'inliers': n, 'overlap_ratio': f'{ov:.3f}', 'rmse_m': f'{rm:.4f}',
            'corr_vs_odom_m': f'{corr_t:.4f}', 'corr_vs_odom_rad': f'{corr_r:.5f}',
            'decision': 'ACCEPT' if ok else 'REJECT', 'reason': '全部条件满足' if ok else '；'.join(reasons),
        })
        keep[e] = (src, dst, T0, T)
    write_csv(out / 'constraints.csv', list(rows[0].keys()), rows)
    assert len(rows) == len(kfs) - 1
    acc = sum(r['decision'] == 'ACCEPT' for r in rows)
    summary = [
        f'最近邻门限 gate = {a.gate:.2f} m；扰动副本：{"是" if a.perturb else "否"}',
        f'关键帧 {len(kfs)}，候选边 {len(rows)}（= 关键帧数 − 1），接受 {acc}，拒绝 {len(rows) - acc}',
        f'收敛：单步 |Δt| < {EPS_T} m 且 |Δθ| < {EPS_R} rad，最多 {MAX_ITER} 次',
        f'接受：收敛、有效对应 ≥ {MIN_INLIERS}、重叠比例 ≥ {MIN_OVERLAP}、RMSE ≤ {MAX_RMSE} m、相对里程计修正 ≤ {MAX_DT} m 且 ≤ {MAX_DR} rad',
        '重叠比例分母 = 新帧 j 的合法点数；RMSE 只在门限内对应上计算，单位 m',
        f'迭代数 min/中位/max：{min(r["iterations"] for r in rows)} / {int(np.median([r["iterations"] for r in rows]))} / {max(r["iterations"] for r in rows)}',
        f'RMSE 均值 {np.nanmean([float(r["rmse_m"]) for r in rows]):.4f} m；重叠比例均值 {np.mean([float(r["overlap_ratio"]) for r in rows]):.3f}',
    ]
    rej = [f'  边 {r["edge_id"]}（kf {r["i_kf"]}->{r["j_kf"]}）：{r["reason"]}' for r in rows if r['decision'] == 'REJECT']
    (out / 'summary.txt').write_text('\n'.join(summary + (['拒绝明细：'] + rej if rej else [])) + '\n', encoding='utf-8')

    # ---- 叠合图：初值 vs 配准后 ----
    plt = setup_matplotlib()
    worst = max(range(len(rows)), key=lambda k: float(rows[k]['corr_vs_odom_rad']) + float(rows[k]['corr_vs_odom_m']))
    for e in sorted({0, worst}):
        src, dst, T0, T = keep[e]
        r = rows[e]
        fig, axs = plt.subplots(1, 2, figsize=(13, 6.4))
        for ax, TT, tag, (nn, ov, rm) in ((axs[0], T0, '初值', (r['init_inliers'], r['init_overlap'], r['init_rmse_m'])),
                                         (axs[1], T, '配准后', (r['inliers'], r['overlap_ratio'], r['rmse_m']))):
            q = apply(TT, src)
            ax.scatter(dst[:, 0], dst[:, 1], s=2, color='#2563eb', label=f'旧帧 i=kf{e}（自身 base_link）')
            ax.scatter(q[:, 0], q[:, 1], s=2, color='#dc2626', label=f'新帧 j=kf{e + 1} 变换到 i')
            ax.set_aspect('equal')
            ax.set_xlim(-8, 8)
            ax.set_ylim(-8, 8)
            ax.grid(True, color='#e5e7eb')
            ax.legend(fontsize=8, loc='lower left')
            ax.set_title(f'{tag}：对应 {nn}，重叠 {ov}，RMSE {rm} m', fontsize=10)
        fig.suptitle(f'边 {e}：gate {a.gate:.2f} m，{r["decision"]}' + ('（初值人为扰动）' if r['perturbed_init'] == 'YES' else ''))
        fig.tight_layout()
        fig.savefig(IMAGES / f'task3_{a.out}_edge{e:02d}.png', dpi=120)
        plt.close(fig)
    print('\n'.join(summary + rej))


if __name__ == '__main__':
    main()
