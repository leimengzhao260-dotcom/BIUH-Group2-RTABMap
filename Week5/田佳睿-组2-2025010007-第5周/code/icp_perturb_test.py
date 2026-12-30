import csv
import math
import os
import numpy as np

BASE = os.path.expanduser('~/Week5')
KF_CSV = os.path.join(BASE, 'results/real_keyframes.csv')
SCAN_DIR = os.path.join(BASE, 'results/kf_scans')
OUT_CSV = os.path.join(BASE, 'results/constraints_icp_perturbed.csv')

NN_DIST = 0.35
MAX_ITER = 30
MIN_CORR = 30
MIN_OVERLAP = 0.25
MAX_RMSE = 0.20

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

def icp_2d(P_src, P_dst, T_init, nn_dist=NN_DIST):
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

def T_to_xyyaw(T):
    x, y = T[0, 2], T[1, 2]
    yaw = math.atan2(T[1, 0], T[0, 0])
    return x, y, yaw

def main():
    kfs = load_kf()
    rows = []
    for k in range(len(kfs) - 1):
        i, j = kfs[k], kfs[k + 1]
        Pi = load_points(i['file'])
        Pj = load_points(j['file'])

        Ti = make_T(i['x'], i['y'], i['yaw'])
        Tj = make_T(j['x'], j['y'], j['yaw'])
        T_init = np.linalg.inv(Ti) @ Tj

        # 人为扰动副本：对第一对加 x+3m, yaw+90deg
        perturbed = False
        if k == 0:
            R_pert = make_T(3.0, 0.0, math.pi / 2)
            T_init = R_pert @ T_init
            perturbed = True

        T, iters, n_corr, overlap, rmse = icp_2d(Pj, Pi, T_init)
        x, y, yaw = T_to_xyyaw(T)

        ok = (n_corr >= MIN_CORR and overlap >= MIN_OVERLAP and rmse <= MAX_RMSE)
        if perturbed and not ok:
            reason = 'REJECT(perturbed init: +3m,+90deg; quality degraded)'
        elif perturbed:
            reason = 'PERTURBED_BUT_ACCEPTED'
        else:
            reason = 'OK' if ok else f'REJECT(corr={n_corr},overlap={overlap:.2f},rmse={rmse:.3f})'

        rows.append([
            i['scan_id'], j['scan_id'],
            iters, n_corr, f"{overlap:.3f}", f"{rmse:.4f}",
            'ACCEPT' if ok else 'REJECT', reason
        ])

    with open(OUT_CSV, 'w', newline='') as f:
        w = csv.writer(f)
        w.writerow(['old_scan_id', 'new_scan_id', 'iters', 'n_corr',
                    'overlap', 'rmse_m', 'decision', 'reason'])
        w.writerows(rows)

    print('Wrote:', OUT_CSV, 'rows:', len(rows))
    print('First row (perturbed):', rows[0])

if __name__ == '__main__':
    main()
