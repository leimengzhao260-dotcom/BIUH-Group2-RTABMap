#!/usr/bin/env python3
import csv
import json
import math
import os
import shutil

import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

HERE = os.path.dirname(os.path.abspath(__file__))
TASK3 = os.path.dirname(HERE)
WEEK5 = os.path.dirname(TASK3)
RESULTS = os.path.join(TASK3, "results")
RESULTS_RE = os.path.join(TASK3, "results_threshold_test")
VALID_SCANS = os.path.join(WEEK5, "task2", "results", "valid_scans.json")

BASE_DIST_THRESHOLD = 0.20
ALT_DIST_THRESHOLD = 0.50
MAX_ITER = 50
TOL_T = 1e-6
TOL_TH = 1e-6
MIN_CORR = 5
MIN_OVERLAP = 0.30
MAX_RMSE = 0.05


def wrap(a):
    while a > math.pi:
        a -= 2.0 * math.pi
    while a < -math.pi:
        a += 2.0 * math.pi
    return a


def rel_pose_from_odom(pi, pj):
    xi, yi, yi_yaw = pi["x"], pi["y"], pi["yaw_rad"]
    xj, yj, yj_yaw = pj["x"], pj["y"], pj["yaw_rad"]
    dx_w = xj - xi
    dy_w = yj - yi
    c, s = math.cos(-yi_yaw), math.sin(-yi_yaw)
    dx = c * dx_w - s * dy_w
    dy = s * dx_w + c * dy_w
    dyaw = wrap(yj_yaw - yi_yaw)
    return dx, dy, dyaw


def transform_points(points, tx, ty, th):
    c, s = math.cos(th), math.sin(th)
    x = points[:, 0]
    y = points[:, 1]
    return np.column_stack([c * x - s * y + tx, s * x + c * y + ty])


def nearest_neighbors(src, dst):
    diff = src[:, None, :] - dst[None, :, :]
    d2 = np.sum(diff * diff, axis=2)
    idx = np.argmin(d2, axis=1)
    dist = np.sqrt(d2[np.arange(len(src)), idx])
    return idx, dist


def solve_rigid_2d(src, dst):
    mu_s = np.mean(src, axis=0)
    mu_d = np.mean(dst, axis=0)
    ps = src - mu_s
    pd = dst - mu_d
    H = ps.T @ pd
    U, S, Vt = np.linalg.svd(H)
    R = Vt.T @ U.T
    if np.linalg.det(R) < 0:
        Vt[-1, :] *= -1
        R = Vt.T @ U.T
    th = math.atan2(R[1, 0], R[0, 0])
    t = mu_d - R @ mu_s
    return t[0], t[1], th


def icp_2d(points_i, points_j, init_tx, init_ty, init_th, dist_threshold):
    tx, ty, th = init_tx, init_ty, init_th
    iters = 0
    converged = False
    idx = np.array([], dtype=int)
    dist = np.array([], dtype=float)
    mask = np.array([], dtype=bool)
    for it in range(1, MAX_ITER + 1):
        iters = it
        pj_t = transform_points(points_j, tx, ty, th)
        idx, dist = nearest_neighbors(pj_t, points_i)
        mask = dist <= dist_threshold
        if int(np.sum(mask)) < 3:
            return tx, ty, th, iters, False, idx, dist, mask
        src_m = points_j[mask]
        dst_m = points_i[idx[mask]]
        ntx, nty, nth = solve_rigid_2d(src_m, dst_m)
        dtx = ntx - tx
        dty = nty - ty
        dth = wrap(nth - th)
        tx, ty, th = ntx, nty, wrap(nth)
        if math.hypot(dtx, dty) < TOL_T and abs(dth) < TOL_TH:
            converged = True
            break
    pj_t = transform_points(points_j, tx, ty, th)
    idx, dist = nearest_neighbors(pj_t, points_i)
    mask = dist <= dist_threshold
    return tx, ty, th, iters, converged, idx, dist, mask


def load_frames():
    if os.path.exists(VALID_SCANS):
        with open(VALID_SCANS, "r", encoding="utf-8") as f:
            data = json.load(f)
        if data.get("frames"):
            frames = []
            for fr in data["frames"]:
                pts = []
                for b in fr.get("valid_beams", []):
                    if "vehicle_x_m" in b and "vehicle_y_m" in b:
                        pts.append([b["vehicle_x_m"], b["vehicle_y_m"]])
                if len(pts) >= 2:
                    frames.append({
                        "frame_id": fr["frame_id"],
                        "x": fr["pose"]["x"],
                        "y": fr["pose"]["y"],
                        "yaw_rad": fr["pose"]["yaw_rad"],
                        "points": np.array(pts, dtype=float),
                        "source": "task2_real_or_exported"
                    })
            if frames:
                return frames, "REAL_OR_EXPORTED"
    rng = np.random.default_rng(42)
    frames = []
    poses = [(0.0, 0.0, 0.0), (0.30, 0.0, 0.0), (0.60, 0.0, 0.0)]
    walls_world = []
    for x in np.linspace(1.0, 4.0, 40):
        walls_world.append([x, 1.5])
        walls_world.append([x, -1.5])
    for y in np.linspace(-1.5, 1.5, 30):
        walls_world.append([4.0, y])
    walls_world = np.array(walls_world)
    for fid, (x, y, th) in enumerate(poses, start=1):
        c, s = math.cos(-th), math.sin(-th)
        w = walls_world - np.array([x, y])
        local = np.column_stack([c * w[:, 0] - s * w[:, 1], s * w[:, 0] + c * w[:, 1]])
        local += rng.normal(0, 0.002, size=local.shape)
        frames.append({
            "frame_id": fid,
            "x": x,
            "y": y,
            "yaw_rad": th,
            "points": local,
            "source": "DEMO_ONLY"
        })
    return frames, "DEMO_ONLY"


def save_overlay(points_i, points_j, init_t, final_t, out_png, title_prefix):
    fig, axes = plt.subplots(1, 2, figsize=(11, 5))
    pj_init = transform_points(points_j, *init_t)
    pj_final = transform_points(points_j, *final_t)
    for ax, pj, name in [(axes[0], pj_init, "initial"), (axes[1], pj_final, "registered")]:
        ax.scatter(points_i[:, 0], points_i[:, 1], s=12, c="blue", label="frame i")
        ax.scatter(pj[:, 0], pj[:, 1], s=12, c="red", alpha=0.6, label="frame j")
        ax.set_aspect("equal")
        ax.set_title(title_prefix + " - " + name)
        ax.grid(True, linestyle=":", alpha=0.4)
        ax.legend(fontsize=8)
    fig.savefig(out_png, dpi=140, bbox_inches="tight")
    plt.close(fig)


def run_pairs(frames, dist_threshold, out_dir, override_init=None):
    os.makedirs(out_dir, exist_ok=True)
    rows = []
    for idx in range(len(frames) - 1):
        fi = frames[idx]
        fj = frames[idx + 1]
        init_x, init_y, init_th = rel_pose_from_odom(fi, fj)
        if override_init and idx in override_init:
            init_x, init_y, init_th = override_init[idx]
        tx, ty, th, iters, converged, nn_idx, nn_dist, mask = icp_2d(
            fi["points"], fj["points"], init_x, init_y, init_th, dist_threshold
        )
        pj_t = transform_points(fj["points"], tx, ty, th)
        _, dist_final = nearest_neighbors(pj_t, fi["points"])
        mask_final = dist_final <= dist_threshold
        corr_count = int(np.sum(mask_final))
        denom = len(fj["points"])
        overlap = corr_count / denom if denom > 0 else 0.0
        rmse = float(np.sqrt(np.mean(dist_final[mask_final] ** 2))) if corr_count > 0 else float("nan")

        reasons = []
        accepted = True
        if not converged:
            accepted = False
            reasons.append("未收敛")
        if corr_count < MIN_CORR:
            accepted = False
            reasons.append("有效对应数=%d<%d" % (corr_count, MIN_CORR))
        if overlap < MIN_OVERLAP:
            accepted = False
            reasons.append("重叠比例=%.3f<%.2f" % (overlap, MIN_OVERLAP))
        if math.isnan(rmse) or rmse > MAX_RMSE:
            accepted = False
            reasons.append("RMSE=%.4fm>%.2fm" % (rmse, MAX_RMSE))
        reason = "通过" if accepted else "; ".join(reasons)

        rows.append({
            "pair_index": idx + 1,
            "frame_i": fi["frame_id"],
            "frame_j": fj["frame_id"],
            "init_x": round(init_x, 6),
            "init_y": round(init_y, 6),
            "init_yaw": round(wrap(init_th), 6),
            "rel_x": round(tx, 6),
            "rel_y": round(ty, 6),
            "rel_yaw": round(wrap(th), 6),
            "iterations": iters,
            "corr_count": corr_count,
            "denom_points_j": denom,
            "overlap_ratio": round(overlap, 6),
            "rmse_m": "" if math.isnan(rmse) else round(rmse, 6),
            "dist_threshold_m": dist_threshold,
            "decision": "ACCEPT" if accepted else "REJECT",
            "reason": reason
        })
        save_overlay(
            fi["points"], fj["points"],
            (init_x, init_y, init_th), (tx, ty, th),
            os.path.join(out_dir, "pair_%s_%s.png" % (fi["frame_id"], fj["frame_id"])),
            "pair %s-%s thr=%s" % (fi["frame_id"], fj["frame_id"], dist_threshold)
        )

    csv_path = os.path.join(out_dir, "constraints.csv")
    if rows:
        with open(csv_path, "w", newline="", encoding="utf-8") as f:
            w = csv.DictWriter(f, fieldnames=list(rows[0].keys()))
            w.writeheader()
            w.writerows(rows)
    return rows, csv_path


def main():
    os.makedirs(RESULTS, exist_ok=True)
    os.makedirs(RESULTS_RE, exist_ok=True)
    frames, source_kind = load_frames()
    print("Frames used:", len(frames), "source:", source_kind)

    rows, csv_path = run_pairs(frames, BASE_DIST_THRESHOLD, RESULTS)

    if rows and all(r["decision"] == "ACCEPT" for r in rows):
        perturb_dir = os.path.join(RESULTS, "perturbed_initial_test")
        tx0, ty0, th0 = rel_pose_from_odom(frames[0], frames[1])
        override = {0: (tx0 + 1.0, ty0 + 0.5, wrap(th0 + math.radians(45.0)))}
        _, pcsv = run_pairs(frames, BASE_DIST_THRESHOLD, perturb_dir, override_init=override)
        print("Perturbed test wrote:", pcsv)
    else:
        perturb_dir = os.path.join(RESULTS, "perturbed_initial_test")
        if os.path.isdir(perturb_dir):
            shutil.rmtree(perturb_dir)
        print("Perturbed test skipped: not all base pairs accepted")

    _, re_csv = run_pairs(frames, ALT_DIST_THRESHOLD, RESULTS_RE)
    print("Threshold retest wrote:", re_csv)

    summary = {
        "source_kind": source_kind,
        "frame_count": len(frames),
        "candidate_pairs": max(0, len(frames) - 1),
        "base_threshold_m": BASE_DIST_THRESHOLD,
        "alt_threshold_m": ALT_DIST_THRESHOLD,
        "constraint_csv": csv_path,
        "threshold_retest_csv": re_csv,
        "note": ("DEMO_ONLY means task2 valid_scans.json had no real frames; replace after real data is available."
                 if source_kind == "DEMO_ONLY" else
                 "Real frames loaded from task2 valid_scans.json (REAL_OR_EXPORTED).")
    }
    if not (rows and all(r["decision"] == "ACCEPT" for r in rows)):
        summary["note"] += " Perturbed-initial test skipped: not all base pairs accepted."
    with open(os.path.join(RESULTS, "run_summary.json"), "w", encoding="utf-8") as f:
        json.dump(summary, f, indent=2)
    print("Wrote", csv_path)


if __name__ == "__main__":
    main()
