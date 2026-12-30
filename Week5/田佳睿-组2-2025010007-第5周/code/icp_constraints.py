import csv
import math
import os

import numpy as np
import matplotlib.pyplot as plt

BASE = os.path.expanduser('~/Week5')
KF_CSV = os.path.join(BASE, 'results/real_keyframes.csv')
SCAN_DIR = os.path.join(BASE, 'results/kf_scans')
OUT_CSV = os.path.join(BASE, 'results/constraints_icp.csv')
FIG_DIR = os.path.join(BASE, 'figures/icp')
os.makedirs(FIG_DIR, exist_ok=True)

NN_DIST = 0.35       # 最近邻距离门限
MAX_ITER = 30
TOL_TRANS = 1e-4
TOL_ROT = 1e-5
MIN_CORR = 30        # 至少对应数
MIN_OVERLAP = 0.25   # 重叠比例
MAX_RMSE = 0.20      # m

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

def wrap_angle(a):
    return (a + math.pi) % (2 * math.pi) - math.pi

def make_T(x, y, yaw):
    c, s = math.cos(yaw), math.sin(yaw)
    T = np.eye(3)
    T[0, 0], T[0, 1], T[0, 2] = c, -s, x
    T[1, 0], T[1, 1], T[1, 2] = s, c, y
    return T

def transform_pts(P, T):
    # P: Nx2, T: 3x3
    Ph = np.hstack([P, np.ones((P.shape[0], 1))])
    return (T @ Ph.T).T[:, :2]

def nearest_neighbors(src, dst):
    # 暴力最近邻（点数 ~500，39 对，可接受）
    d2 = ((src[:, None, :] - dst[None, :, :]) ** 2).sum(axis=2)
    idx = d2.argmin(axis=1)
    dist = np.sqrt(d2[np.arange(len(src)), idx])
    return idx, dist

def icp_2d(P_src, P_dst, T_init, nn_dist=NN_DIST):
    """把 src 对齐到 dst，返回 T, iters, stats"""
    T = T_init.copy()
    iters = 0
    for it in range(MAX_ITER):
        iters = it + 1
        P_t = transform_pts(P_src, T)
        idx, dist = nearest_neighbors(P_t, P_dst)
        mask = dist <= nn_dist
        n_corr = int(mask.sum())
        if n_corr < 10:
            break
        A = P_t[mask]
        B = P_dst[idx[mask]]
        # 2D SVD 刚体求解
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
        dt = math.hypot(t[0], t[1])
        dyaw = abs(math.atan2(R[1, 0], R[0, 0]))
        if dt < TOL_TRANS and dyaw < TOL_ROT:
            break

    # 最终质量
    P_t = transform_pts(P_src, T)
    idx, dist = nearest_neighbors(P_t, P_dst)
    mask = dist <= nn_dist
    n_corr = int(mask.sum())
    overlap = n_corr / max(1, len(P_src))
    rmse = float(np.sqrt(np.mean(dist[mask] ** 2))) if n_corr else float('inf')
    return T, iters, n_corr, overlap, rmse

def T_to_xyyaw(T):
    x = T[0, 2]
    y = T[1, 2]
    yaw = math.atan2(T[1, 0], T[0, 0])
    return x, y, yaw

def main():
    kfs = load_kf()
    print('keyframes:', len(kfs))
    rows = []
    for k in range(len(kfs) - 1):
        i, j = kfs[k], kfs[k + 1]
        Pi = load_points(i['file'])
        Pj = load_points(j['file'])

        # 初值：T_i^{-1} * T_j
        Ti = make_T(i['x'], i['y'], i['yaw'])
        Tj = make_T(j['x'], j['y'], j['yaw'])
        T_init = np.linalg.inv(Ti) @ Tj
        x0, y0, yaw0 = T_to_xyyaw(T_init)

        T, iters, n_corr, overlap, rmse = icp_2d(Pj, Pi, T_init)
        x, y, yaw = T_to_xyyaw(T)

        ok = (n_corr >= MIN_CORR and overlap >= MIN_OVERLAP and rmse <= MAX_RMSE)
        reason = 'OK' if ok else f'REJECT(corr={n_corr},overlap={overlap:.2f},rmse={rmse:.3f})'

        rows.append([
            i['scan_id'], j['scan_id'],
            f"{x0:.4f}", f"{y0:.4f}", f"{wrap_angle(yaw0):.5f}",
            f"{x:.4f}", f"{y:.4f}", f"{wrap_angle(yaw):.5f}",
            iters, n_corr, f"{overlap:.3f}", f"{rmse:.4f}",
            'ACCEPT' if ok else 'REJECT', reason
        ])

    with open(OUT_CSV, 'w', newline='') as f:
        w = csv.writer(f)
        w.writerow(['old_scan_id', 'new_scan_id',
                    'init_x', 'init_y', 'init_yaw',
                    'rel_x', 'rel_y', 'rel_yaw',
                    'iters', 'n_corr', 'overlap', 'rmse_m', 'decision', 'reason'])
        w.writerows(rows)

    print('Wrote:', OUT_CSV, 'rows:', len(rows), '(expected', len(kfs) - 1, ')')

if __name__ == '__main__':
    main()
