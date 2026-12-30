import csv
import math
import os

import numpy as np
import matplotlib.pyplot as plt

BASE = os.path.expanduser('~/Week5')
KF_CSV = os.path.join(BASE, 'results/real_keyframes.csv')
SCAN_DIR = os.path.join(BASE, 'results/kf_scans')
OUT_PNG = os.path.join(BASE, 'figures/icp_compare_pair1.png')

# 复用 icp_constraints 里的函数
def load_kf():
    rows = []
    with open(KF_CSV, newline='') as f:
        for r in csv.DictReader(f):
            rows.append({
                'scan_id': int(r['scan_id']),
                'x': float(r['x_m']),
                'y': float(r['y_m']),
                'yaw': float(r['yaw_rad']),
                'file': r['points_file'],
            })
    return rows

def load_points(fname):
    pts = []
    with open(os.path.join(SCAN_DIR, fname), newline='') as f:
        for r in csv.DictReader(f):
            pts.append((float(r['x_base']), float(r['y_base'])))
    return np.array(pts, dtype=float)

def make_T(x, y, yaw):
    c, s = math.cos(yaw), math.sin(yaw)
    T = np.eye(3)
    T[0, 0], T[0, 1], T[0, 2] = c, -s, x
    T[1, 0], T[1, 1], T[1, 2] = s, c, y
    return T

def transform_pts(P, T):
    Ph = np.hstack([P, np.ones((P.shape[0], 1))])
    return (T @ Ph.T).T[:, :2]

def nearest_neighbors(src, dst):
    d2 = ((src[:, None, :] - dst[None, :, :]) ** 2).sum(axis=2)
    idx = d2.argmin(axis=1)
    dist = np.sqrt(d2[np.arange(len(src)), idx])
    return idx, dist

def icp_2d(P_src, P_dst, T_init, nn_dist=0.35, max_iter=30):
    T = T_init.copy()
    iters = 0
    for it in range(max_iter):
        iters = it + 1
        P_t = transform_pts(P_src, T)
        idx, dist = nearest_neighbors(P_t, P_dst)
        mask = dist <= nn_dist
        n_corr = int(mask.sum())
        if n_corr < 10:
            break
        A = P_t[mask]
        B = P_dst[idx[mask]]
        ca, cb = A.mean(axis=0), B.mean(axis=0)
        H = (A - ca).T @ (B - cb)
        U, S, Vt = np.linalg.svd(H)
        R = Vt.T @ U.T
        if np.linalg.det(R) < 0:
            Vt[-1, :] *= -1
            R = Vt.T @ U.T
        t = cb - R @ ca
        dT = np.eye(3)
        dT[:2, :2] = R
        dT[:2, 2] = t
        T = dT @ T
        if math.hypot(t[0], t[1]) < 1e-4 and abs(math.atan2(R[1, 0], R[0, 0])) < 1e-5:
            break

    P_t = transform_pts(P_src, T)
    idx, dist = nearest_neighbors(P_t, P_dst)
    mask = dist <= nn_dist
    n_corr = int(mask.sum())
    overlap = n_corr / max(1, len(P_src))
    rmse = float(np.sqrt(np.mean(dist[mask] ** 2))) if n_corr else float('inf')
    return T, iters, n_corr, overlap, rmse

def main():
    kfs = load_kf()
    i, j = kfs[0], kfs[1]
    Pi = load_points(i['file'])
    Pj = load_points(j['file'])

    Ti = make_T(i['x'], i['y'], i['yaw'])
    Tj = make_T(j['x'], j['y'], j['yaw'])
    T_init = np.linalg.inv(Ti) @ Tj

    T_035, it_035, nc_035, ov_035, rmse_035 = icp_2d(Pj, Pi, T_init, nn_dist=0.35)
    T_050, it_050, nc_050, ov_050, rmse_050 = icp_2d(Pj, Pi, T_init, nn_dist=0.50)

    print(f"pair {i['scan_id']} -> {j['scan_id']}")
    print(f"nn=0.35: iters={it_035}, n_corr={nc_035}, overlap={ov_035:.3f}, rmse={rmse_035:.4f}")
    print(f"nn=0.50: iters={it_050}, n_corr={nc_050}, overlap={ov_050:.3f}, rmse={rmse_050:.4f}")

    fig, axes = plt.subplots(1, 3, figsize=(16, 5))

    # 初值
    Pj_init = transform_pts(Pj, T_init)
    axes[0].scatter(Pi[:, 0], Pi[:, 1], s=2, c='b', label='old i')
    axes[0].scatter(Pj_init[:, 0], Pj_init[:, 1], s=2, c='r', alpha=0.6, label='new j (init)')
    axes[0].set_title(f'init: s{i["scan_id"]}->s{j["scan_id"]}')
    axes[0].set_aspect('equal')
    axes[0].legend(markerscale=4)
    axes[0].grid(True, ls='--', alpha=0.4)

    # 配准后 0.35
    Pj_035 = transform_pts(Pj, T_035)
    axes[1].scatter(Pi[:, 0], Pi[:, 1], s=2, c='b', label='old i')
    axes[1].scatter(Pj_035[:, 0], Pj_035[:, 1], s=2, c='g', alpha=0.6, label='new j (ICP 0.35)')
    axes[1].set_title(f'ICP nn=0.35: rmse={rmse_035:.3f}, ov={ov_035:.2f}')
    axes[1].set_aspect('equal')
    axes[1].legend(markerscale=4)
    axes[1].grid(True, ls='--', alpha=0.4)

    # 复测 0.50
    Pj_050 = transform_pts(Pj, T_050)
    axes[2].scatter(Pi[:, 0], Pi[:, 1], s=2, c='b', label='old i')
    axes[2].scatter(Pj_050[:, 0], Pj_050[:, 1], s=2, c='m', alpha=0.6, label='new j (ICP 0.50)')
    axes[2].set_title(f'retest nn=0.50: rmse={rmse_050:.3f}, ov={ov_050:.2f}')
    axes[2].set_aspect('equal')
    axes[2].legend(markerscale=4)
    axes[2].grid(True, ls='--', alpha=0.4)

    plt.tight_layout()
    plt.savefig(OUT_PNG, dpi=150)
    print('saved:', OUT_PNG)

if __name__ == '__main__':
    main()
