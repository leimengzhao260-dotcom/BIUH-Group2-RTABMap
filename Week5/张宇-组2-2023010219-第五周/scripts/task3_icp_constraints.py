import argparse, csv, math
from pathlib import Path
import numpy as np
from scipy.spatial import cKDTree
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

def R2(theta):
    c, s = math.cos(theta), math.sin(theta)
    return np.array([[c, -s], [s, c]])

def relative_init(xi, yi, yawi, xj, yj, yawj):
    R = R2(-yawi)
    dx, dy = xj - xi, yj - yi
    rx = R[0, 0] * dx + R[0, 1] * dy
    ry = R[1, 0] * dx + R[1, 1] * dy
    dyaw = yawj - yawi
    dyaw = math.atan2(math.sin(dyaw), math.cos(dyaw))
    return rx, ry, dyaw

def transform_pts(pts, x, y, yaw):
    R = R2(yaw)
    return (pts @ R.T) + np.array([x, y])

def icp_2d(src, dst, init_x, init_y, init_yaw,
           nn_thresh=0.25, max_iter=50, tol_t=1e-4, tol_r=1e-4):
    x, y, yaw = init_x, init_y, init_yaw
    tree = cKDTree(dst)
    n_corr = 0
    rmse = float("inf")
    converged = False
    it = 0

    for it in range(1, max_iter + 1):
        cur = transform_pts(src, x, y, yaw)
        dists, idxs = tree.query(cur, k=1)
        mask = np.isfinite(dists) & (dists <= nn_thresh)
        n_corr = int(mask.sum())
        if n_corr < 3:
            break

        P = src[mask]
        Q = dst[idxs[mask]]
        mu_p = P.mean(axis=0)
        mu_q = Q.mean(axis=0)
        Pc = P - mu_p
        Qc = Q - mu_q
        H = Pc.T @ Qc
        U, S, Vt = np.linalg.svd(H)
        R = Vt.T @ U.T
        if np.linalg.det(R) < 0:
            Vt[-1, :] *= -1
            R = Vt.T @ U.T
        t = mu_q - R @ mu_p
        new_yaw = math.atan2(R[1, 0], R[0, 0])
        new_x, new_y = float(t[0]), float(t[1])

        res = transform_pts(P, new_x, new_y, new_yaw) - Q
        rmse = float(np.sqrt(np.mean(np.sum(res**2, axis=1))))

        d_t = math.hypot(new_x - x, new_y - y)
        d_r = abs(math.atan2(math.sin(new_yaw - yaw), math.cos(new_yaw - yaw)))
        x, y, yaw = new_x, new_y, new_yaw
        if d_t < tol_t and d_r < tol_r:
            converged = True
            break

    cur = transform_pts(src, x, y, yaw)
    dists, idxs = tree.query(cur, k=1)
    mask = np.isfinite(dists) & (dists <= nn_thresh)
    n_corr = int(mask.sum())
    if n_corr > 0:
        P = src[mask]
        Q = dst[idxs[mask]]
        res = transform_pts(P, x, y, yaw) - Q
        rmse = float(np.sqrt(np.mean(np.sum(res**2, axis=1))))
    else:
        rmse = float("inf")

    return {
        "x": x, "y": y, "yaw": yaw,
        "iterations": it,
        "correspondences": n_corr,
        "rmse_m": rmse,
        "converged": converged,
    }

def plot_pair(src, dst, init_x, init_y, init_yaw,
              res_x, res_y, res_yaw, out_png):
    fig, axes = plt.subplots(1, 2, figsize=(12, 5))
    for ax, title, x, y, yaw in [
        (axes[0], "Before (odom init)", init_x, init_y, init_yaw),
        (axes[1], "After (ICP)", res_x, res_y, res_yaw),
    ]:
        q = transform_pts(src, x, y, yaw)
        ax.scatter(dst[:, 0], dst[:, 1], s=3, c="blue", label="frame i")
        ax.scatter(q[:, 0], q[:, 1], s=3, c="red", alpha=0.6, label="frame j transformed")
        ax.set_aspect("equal")
        ax.grid(True, linestyle=":")
        ax.legend()
        ax.set_title(title)
        ax.set_xlabel("x (m)")
        ax.set_ylabel("y (m)")
    fig.tight_layout()
    fig.savefig(out_png, dpi=150)
    plt.close(fig)

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--nn-thresh", type=float, default=0.25)
    ap.add_argument("--out-csv", default="results/task3_constraints.csv")
    ap.add_argument("--corrupt-idx", type=int, default=-1)
    ap.add_argument("--corrupt-dx", type=float, default=0.5)
    ap.add_argument("--corrupt-dyaw-deg", type=float, default=20.0)
    args = ap.parse_args()

    base = Path(__file__).resolve().parent.parent
    kf_path = base / "results" / "task2_real_keyframes.csv"
    pts_dir = base / "results" / "task2_scan_points"

    with open(kf_path, newline="", encoding="utf-8") as f:
        kfs = list(csv.DictReader(f))
    kfs.sort(key=lambda r: int(r["kf_id"]))

    out_rows = []

    for idx in range(len(kfs) - 1):
        a, b = kfs[idx], kfs[idx + 1]
        fa = sorted(pts_dir.glob(f"kf_{int(a['kf_id']):03d}_*.npz"))[0]
        fb = sorted(pts_dir.glob(f"kf_{int(b['kf_id']):03d}_*.npz"))[0]
        pa = np.load(fa)["points"]
        pb = np.load(fb)["points"]

        ix, iy, iyaw = relative_init(
            float(a["x_m"]), float(a["y_m"]), float(a["yaw_rad"]),
            float(b["x_m"]), float(b["y_m"]), float(b["yaw_rad"]),
        )

        corrupted = False
        if idx == args.corrupt_idx:
            ix += args.corrupt_dx
            iyaw += math.radians(args.corrupt_dyaw_deg)
            corrupted = True

        res = icp_2d(pb, pa, ix, iy, iyaw, nn_thresh=args.nn_thresh)
        denom = min(len(pa), len(pb))
        overlap = res["correspondences"] / denom if denom > 0 else 0.0

        accept = (
            (not corrupted)
            and res["converged"]
            and res["correspondences"] >= 15
            and overlap >= 0.25
            and res["rmse_m"] <= 0.20
        )

        reasons = []
        if corrupted:
            reasons.append("artificial init perturbation")
        if not res["converged"]:
            reasons.append("not converged")
        if res["correspondences"] < 15:
            reasons.append(f"corr={res['correspondences']}<15")
        if overlap < 0.25:
            reasons.append(f"overlap={overlap:.3f}<0.25")
        if res["rmse_m"] > 0.20:
            reasons.append(f"rmse={res['rmse_m']:.3f}>0.20")

        reason = "ok" if accept else "; ".join(reasons)

        out_rows.append({
            "i_kf_id": a["kf_id"], "j_kf_id": b["kf_id"],
            "i_scan_id": a["scan_id"], "j_scan_id": b["scan_id"],
            "init_x": f"{ix:.6f}", "init_y": f"{iy:.6f}", "init_yaw": f"{iyaw:.6f}",
            "rel_x": f"{res['x']:.6f}", "rel_y": f"{res['y']:.6f}", "rel_yaw": f"{res['yaw']:.6f}",
            "iterations": res["iterations"],
            "correspondences": res["correspondences"],
            "overlap": f"{overlap:.6f}",
            "rmse_m": f"{res['rmse_m']:.6f}",
            "converged": str(res["converged"]),
            "decision": "ACCEPT" if accept else "REJECT",
            "reason": reason,
        })

        if (not corrupted) and idx < 2:
            png = base / "images" / f"task3_pair_{a['kf_id']}_{b['kf_id']}.png"
            plot_pair(pb, pa, ix, iy, iyaw, res["x"], res["y"], res["yaw"], png)

    out_path = base / args.out_csv
    out_path.parent.mkdir(parents=True, exist_ok=True)
    fields = [
        "i_kf_id", "j_kf_id", "i_scan_id", "j_scan_id",
        "init_x", "init_y", "init_yaw",
        "rel_x", "rel_y", "rel_yaw",
        "iterations", "correspondences", "overlap",
        "rmse_m", "converged", "decision", "reason",
    ]
    with open(out_path, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=fields)
        w.writeheader()
        w.writerows(out_rows)

    print(f"candidate_pairs={len(out_rows)} (expect {len(kfs)-1}), nn_thresh={args.nn_thresh}")

if __name__ == "__main__":
    main()