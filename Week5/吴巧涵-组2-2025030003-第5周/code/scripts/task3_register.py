#!/usr/bin/env python3
"""Task 3: adjacent-keyframe ICP constraints, gate retest, and artificial rejection test."""
import csv
import math
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFont

from common import IMGS_DIR, TASK2_DIR, TASK3_DIR, relative_se2, transform_points, wrap_angle

BASELINE_GATE_M = 0.30
RETEST_GATE_M = 0.15
MAX_ITERATIONS = 50
TOL_TRANSLATION_M = 1e-5
TOL_YAW_RAD = 1e-5
MIN_MATCHES_FOR_SOLVE = 10
ACCEPT_MIN_INLIERS = 100
ACCEPT_MIN_OVERLAP = 0.50
ACCEPT_MAX_RMS_M = 0.10


def font(size, bold=False):
    for candidate in (
        "/System/Library/Fonts/Supplemental/Arial Bold.ttf" if bold
        else "/System/Library/Fonts/Supplemental/Arial.ttf",
        "DejaVuSans-Bold.ttf" if bold else "DejaVuSans.ttf",
    ):
        try:
            return ImageFont.truetype(candidate, size)
        except OSError:
            continue
    return ImageFont.load_default()


def read_csv(path):
    with open(path, newline="", encoding="utf-8") as handle:
        return list(csv.DictReader(handle))


def load_inputs():
    keyframes = read_csv(TASK2_DIR / "task2_keyframes.csv")
    points = read_csv(TASK2_DIR / "task2_points.csv")
    clouds = {}
    for row in points:
        clouds.setdefault(row["keyframe_id"], []).append(
            (float(row["hit_base_x_m"]), float(row["hit_base_y_m"]))
        )
    clouds = {key: np.asarray(value, dtype=float) for key, value in clouds.items()}
    poses = {
        row["keyframe_id"]: {
            "x": float(row["x_m"]), "y": float(row["y_m"]), "yaw": float(row["yaw_rad"])
        }
        for row in keyframes
    }
    return keyframes, clouds, poses


def solve_rigid(source, target):
    """Least-squares 2D rigid transform mapping source points to target points."""
    q_mean = source.mean(axis=0)
    p_mean = target.mean(axis=0)
    q = source - q_mean
    p = target - p_mean
    H = q.T @ p
    U, _, Vt = np.linalg.svd(H)
    V = Vt.T
    if np.linalg.det(V @ U.T) < 0:
        V[:, -1] *= -1.0
    R = V @ U.T
    t = p_mean - R @ q_mean
    theta = math.atan2(R[1, 0], R[0, 0])
    return R, t, theta


def nearest(Pi, Pj_transformed, gate):
    d2 = ((Pj_transformed[:, None, :] - Pi[None, :, :]) ** 2).sum(axis=-1)
    idx = d2.argmin(axis=1)
    dist = np.sqrt(d2[np.arange(len(Pj_transformed)), idx])
    mask = dist <= gate
    return idx, dist, mask


def icp(Pi, Pj, initial, gate):
    tx, ty, theta = initial
    converged = False
    stop_reason = "max_iterations"
    iterations = 0
    for iterations in range(1, MAX_ITERATIONS + 1):
        transformed = transform_points(Pj, tx, ty, theta)
        idx, dist, mask = nearest(Pi, transformed, gate)
        if int(mask.sum()) < MIN_MATCHES_FOR_SOLVE:
            stop_reason = "too_few_correspondences"
            break
        _, t, new_theta = solve_rigid(Pj[mask], Pi[idx[mask]])
        new_tx, new_ty = float(t[0]), float(t[1])
        delta_t = math.hypot(new_tx - tx, new_ty - ty)
        delta_yaw = abs(wrap_angle(new_theta - theta))
        tx, ty, theta = new_tx, new_ty, new_theta
        if delta_t <= TOL_TRANSLATION_M and delta_yaw <= TOL_YAW_RAD:
            converged = True
            stop_reason = "converged"
            break
    transformed = transform_points(Pj, tx, ty, theta)
    idx, dist, mask = nearest(Pi, transformed, gate)
    inliers = int(mask.sum())
    overlap = inliers / len(Pj) if len(Pj) else 0.0
    rms = float(np.sqrt(np.mean(dist[mask] ** 2))) if inliers else float("nan")
    return {
        "final_x_m": tx,
        "final_y_m": ty,
        "final_yaw_rad": theta,
        "iterations": iterations,
        "converged": converged,
        "stop_reason": stop_reason,
        "inliers": inliers,
        "overlap": overlap,
        "rms_m": rms,
        "n_old": len(Pi),
        "n_new": len(Pj),
    }


def decision_for(result):
    if not result["converged"]:
        return "reject", f"not_converged:{result['stop_reason']}"
    if result["inliers"] < ACCEPT_MIN_INLIERS:
        return "reject", f"inliers_lt_{ACCEPT_MIN_INLIERS}"
    if result["overlap"] < ACCEPT_MIN_OVERLAP:
        return "reject", f"overlap_lt_{ACCEPT_MIN_OVERLAP:.2f}"
    if not math.isfinite(result["rms_m"]) or result["rms_m"] > ACCEPT_MAX_RMS_M:
        return "reject", f"rms_gt_{ACCEPT_MAX_RMS_M:.2f}m"
    return "accept", "passed_quality_checks"


def make_row(old, new, old_pose, new_pose, init, result, gate, decision, reason):
    return {
        "old_keyframe_id": old["keyframe_id"],
        "new_keyframe_id": new["keyframe_id"],
        "old_scan_seq": old["scan_seq"],
        "new_scan_seq": new["scan_seq"],
        "old_scan_stamp_ns": old["scan_stamp_ns"],
        "new_scan_stamp_ns": new["scan_stamp_ns"],
        "direction": "j_to_i",
        "gate_m": f"{gate:.3f}",
        "init_x_m": f"{init[0]:.9f}",
        "init_y_m": f"{init[1]:.9f}",
        "init_yaw_rad": f"{init[2]:.12f}",
        "final_x_m": f"{result['final_x_m']:.9f}",
        "final_y_m": f"{result['final_y_m']:.9f}",
        "final_yaw_rad": f"{result['final_yaw_rad']:.12f}",
        "iterations": result["iterations"],
        "converged": int(bool(result["converged"])),
        "stop_reason": result["stop_reason"],
        "inliers": result["inliers"],
        "n_old": result["n_old"],
        "n_new": result["n_new"],
        "overlap": f"{result['overlap']:.9f}",
        "rms_m": f"{result['rms_m']:.9f}" if math.isfinite(result["rms_m"]) else "",
        "decision": decision,
        "reason": reason,
    }


def write_csv(path, rows):
    path.parent.mkdir(parents=True, exist_ok=True)
    with open(path, "w", newline="", encoding="utf-8") as handle:
        writer = csv.DictWriter(handle, fieldnames=list(rows[0].keys()))
        writer.writeheader()
        writer.writerows(rows)
    print("wrote", path, "rows", len(rows))


def plot_overlay(cloud_old, cloud_new, transform, title, subtitle, path, color):
    width, height = 1200, 1000
    image = Image.new("RGB", (width, height), "white")
    draw = ImageDraw.Draw(image)
    title_font = font(30, True)
    small = font(18)
    label = font(20)
    converted = transform_points(cloud_new, transform[0], transform[1], transform[2])
    all_points = np.vstack([cloud_old, converted])
    xmin, ymin = all_points.min(axis=0) - 0.4
    xmax, ymax = all_points.max(axis=0) + 0.4
    left, top, right, bottom = 100, 140, width - 70, height - 110
    scale = min((right - left) / (xmax - xmin), (bottom - top) / (ymax - ymin))
    cx = (xmin + xmax) / 2.0
    cy = (ymin + ymax) / 2.0
    def pt(x, y):
        return (left + ((x - xmin) * scale) + ((right - left) - (xmax - xmin) * scale) / 2.0,
                bottom - ((y - ymin) * scale) - ((bottom - top) - (ymax - ymin) * scale) / 2.0)
    # background grid
    for k in range(-20, 21):
        gx = (math.floor(xmin) + k)
        if xmin <= gx <= xmax:
            draw.line([pt(gx, ymin), pt(gx, ymax)], fill="#eeeeee", width=1)
        gy = (math.floor(ymin) + k)
        if ymin <= gy <= ymax:
            draw.line([pt(xmin, gy), pt(xmax, gy)], fill="#eeeeee", width=1)
    draw.rectangle([pt(xmin, ymax), pt(xmax, ymin)], outline="#555555", width=2)
    draw.text((width / 2, 28), title, fill="#111111", font=title_font, anchor="ma")
    draw.text((width / 2, 78), subtitle, fill="#333333", font=small, anchor="ma")
    # old cloud grey
    for x, y in cloud_old:
        px, py = pt(x, y)
        draw.ellipse([px - 3, py - 3, px + 3, py + 3], outline="#9e9e9e", width=1)
    # new cloud coloured
    for x, y in converted:
        px, py = pt(x, y)
        draw.ellipse([px - 2, py - 2, px + 2, py + 2], fill=color)
    # origin marker in new frame (base origin) transformed by T
    ox, oy = pt(transform[0], transform[1])
    draw.ellipse([ox - 7, oy - 7, ox + 7, oy + 7], fill="#111111", outline="white", width=2)
    draw.text((width / 2, height - 80), "Grey: old frame i points. Colour: new frame j points after the plotted transform.",
              fill="#333333", font=small, anchor="ma")
    image.save(path)
    print("wrote", path)


def main():
    keyframes, clouds, poses = load_inputs()
    if len(keyframes) < 2:
        raise SystemExit("Need at least two keyframes")
    results = {}
    for label, gate in [("baseline_gate_030", BASELINE_GATE_M), ("retest_gate_015", RETEST_GATE_M)]:
        rows = []
        details = []
        for old, new in zip(keyframes[:-1], keyframes[1:]):
            init = relative_se2(poses[old["keyframe_id"]], poses[new["keyframe_id"]])
            result = icp(clouds[old["keyframe_id"]], clouds[new["keyframe_id"]], init, gate)
            decision, reason = decision_for(result)
            rows.append(make_row(old, new, poses[old["keyframe_id"]], poses[new["keyframe_id"]], init, result, gate, decision, reason))
            details.append((old, new, init, result, decision, reason))
        results[label] = (rows, details)
        out_dir = TASK3_DIR / label
        out_dir.mkdir(parents=True, exist_ok=True)
        write_csv(out_dir / "constraints.csv", rows)
        write_csv(out_dir / "accepted_edges.csv", [r for r in rows if r["decision"] == "accept"])
        # overlay the first adjacent pair for the baseline and for the retest
        old, new, init, result, decision, reason = details[0]
        if label == "baseline_gate_030":
            plot_overlay(
                clouds[old["keyframe_id"]], clouds[new["keyframe_id"]], init,
                f"Task 3 first pair {old['keyframe_id']} <- {new['keyframe_id']}: odometry initial",
                f"init x={init[0]:.4f} m, y={init[1]:.4f} m, yaw={init[2]:.4f} rad; gate={gate:.2f} m",
                IMGS_DIR / "task3_first_pair_initial.png", "#d62728",
            )
        plot_overlay(
            clouds[old["keyframe_id"]], clouds[new["keyframe_id"]],
            (result["final_x_m"], result["final_y_m"], result["final_yaw_rad"]),
            f"Task 3 first pair {old['keyframe_id']} <- {new['keyframe_id']}: ICP final",
            f"gate={gate:.2f} m; final x={result['final_x_m']:.4f} m, y={result['final_y_m']:.4f} m, yaw={result['final_yaw_rad']:.4f} rad; inliers={result['inliers']}, overlap={result['overlap']:.3f}, RMS={result['rms_m']:.4f} m",
            IMGS_DIR / ("task3_first_pair_final_gate030.png" if label == "baseline_gate_030" else "task3_first_pair_final_gate015.png"),
            "#1565c0" if label == "baseline_gate_030" else "#2e7d32",
        )
    # comparison for all pairs
    baseline_rows = results["baseline_gate_030"][0]
    retest_rows = results["retest_gate_015"][0]
    comparison = []
    for b, r in zip(baseline_rows, retest_rows):
        b_rms = float(b["rms_m"]) if b["rms_m"] else float("nan")
        r_rms = float(r["rms_m"]) if r["rms_m"] else float("nan")
        comparison.append({
            "old_keyframe_id": b["old_keyframe_id"],
            "new_keyframe_id": b["new_keyframe_id"],
            "baseline_gate_m": b["gate_m"],
            "baseline_inliers": b["inliers"],
            "baseline_overlap": b["overlap"],
            "baseline_rms_m": b["rms_m"],
            "baseline_decision": b["decision"],
            "retest_gate_m": r["gate_m"],
            "retest_inliers": r["inliers"],
            "retest_overlap": r["overlap"],
            "retest_rms_m": r["rms_m"],
            "retest_decision": r["decision"],
            "delta_rms_m": f"{(r_rms - b_rms):.9f}" if math.isfinite(r_rms) and math.isfinite(b_rms) else "",
            "accepted_both": int(b["decision"] == "accept" and r["decision"] == "accept"),
        })
    write_csv(TASK3_DIR / "task3_gate_comparison.csv", comparison)
    # artificial bad-initial copy of the first pair, using the baseline gate
    old, new = keyframes[0], keyframes[1]
    init = relative_se2(poses[old["keyframe_id"]], poses[new["keyframe_id"]])
    bad_init = (init[0] + 100.0, init[1], init[2])
    artificial = icp(clouds[old["keyframe_id"]], clouds[new["keyframe_id"]], bad_init, BASELINE_GATE_M)
    art_decision, art_reason = decision_for(artificial)
    art_row = make_row(old, new, poses[old["keyframe_id"]], poses[new["keyframe_id"]], bad_init, artificial, BASELINE_GATE_M, art_decision, art_reason)
    art_row["reason"] = "artificial initial x +100 m; " + art_reason
    write_csv(TASK3_DIR / "task3_artificial_test.csv", [art_row])
    # summary
    base_accept = sum(1 for row in baseline_rows if row["decision"] == "accept")
    retest_accept = sum(1 for row in retest_rows if row["decision"] == "accept")
    first_base = baseline_rows[0]
    first_retest = retest_rows[0]
    lines = [
        "Week5 Task3 adjacent-keyframe ICP summary",
        f"keyframes: {len(keyframes)}; candidate pairs: {len(keyframes) - 1}",
        "direction: j_to_i (new keyframe points transformed into old keyframe frame)",
        f"initial pose: from odometry relative SE2 T_i^-1 T_j",
        f"max iterations: {MAX_ITERATIONS}; convergence: |delta translation| <= {TOL_TRANSLATION_M} m and |delta yaw| <= {TOL_YAW_RAD} rad",
        f"acceptance: converged, inliers >= {ACCEPT_MIN_INLIERS}, overlap >= {ACCEPT_MIN_OVERLAP:.2f}, RMS <= {ACCEPT_MAX_RMS_M:.2f} m",
        f"overlap denominator: number of valid points in new frame j (n_new); RMS denominator: inlier correspondences; units: m / m and rad",
        f"baseline gate {BASELINE_GATE_M:.2f} m: accepted {base_accept}/{len(baseline_rows)}",
        f"retest gate {RETEST_GATE_M:.2f} m: accepted {retest_accept}/{len(retest_rows)}",
        f"first pair {first_base['old_keyframe_id']} <- {first_base['new_keyframe_id']}:",
        f"  initial: x={float(first_base['init_x_m']):.6f} y={float(first_base['init_y_m']):.6f} yaw={float(first_base['init_yaw_rad']):.6f}",
        f"  baseline final: x={float(first_base['final_x_m']):.6f} y={float(first_base['final_y_m']):.6f} yaw={float(first_base['final_yaw_rad']):.6f}, inliers={first_base['inliers']}, overlap={float(first_base['overlap']):.4f}, rms={float(first_base['rms_m']):.4f}",
        f"  retest final: x={float(first_retest['final_x_m']):.6f} y={float(first_retest['final_y_m']):.6f} yaw={float(first_retest['final_yaw_rad']):.6f}, inliers={first_retest['inliers']}, overlap={float(first_retest['overlap']):.4f}, rms={float(first_retest['rms_m']):.4f}",
        f"artificial test: {art_row['decision']} ({art_row['reason']}); inliers={art_row['inliers']}, iterations={art_row['iterations']}",
        f"candidate rows check: {len(baseline_rows)} == keyframes - 1 ({len(keyframes) - 1})",
    ]
    (TASK3_DIR / "task3_summary.txt").write_text("\n".join(lines) + "\n", encoding="utf-8")
    print("\n".join(lines))


if __name__ == "__main__":
    main()
