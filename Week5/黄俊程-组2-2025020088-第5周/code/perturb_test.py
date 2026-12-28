#!/usr/bin/env python3
"""Rejection-logic test: run the same ICP on a SYNTHETIC copy with bad initials.

Only the two-pose odometry initial guess is perturbed.  Raw scans, extrinsic,
odometry and every original result file are left untouched.
"""

from __future__ import annotations

import argparse
import math
import shutil
import statistics
from pathlib import Path

from task3_register import CONSTRAINT_FIELDS, make_row
from week5_lib import (
    RESULT,
    AcceptLimits,
    IcpParams,
    ROOT,
    correction_from_initial,
    fmt,
    icp_register,
    judge_quality,
    load_keyframe_points,
    load_keyframe_table,
    relative_odom_initial,
    se2,
    se2_yaw,
    write_csv,
)

PERTURB_DX_M = 0.60
PERTURB_DY_M = 0.0
PERTURB_DYAW_RAD = 0.30
INIT_FIELDS = [
    "pair_index", "edge_label", "original_init_x_m", "original_init_y_m",
    "original_init_yaw_rad", "perturb_dx_m", "perturb_dy_m", "perturb_dyaw_rad",
    "perturbed_init_x_m", "perturbed_init_y_m", "perturbed_init_yaw_rad", "note",
]


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--result-dir", default=str(RESULT))
    parser.add_argument("--out-dir", default=str(RESULT / "perturb_test"))
    args = parser.parse_args()
    result_dir = Path(args.result_dir)
    out_dir = Path(args.out_dir)
    (out_dir / "input_copy").mkdir(parents=True, exist_ok=True)
    shutil.copyfile(result_dir / "task2_keyframes.csv",
                    out_dir / "input_copy" / "task2_keyframes_original_copy.csv")
    keyframes = load_keyframe_table(result_dir)
    points = {k["keyframe_id"]: load_keyframe_points(result_dir, k["keyframe_id"]) for k in keyframes}
    params = IcpParams(gate_m=0.10, max_iter=50, tol_translation_m=1e-6,
                       tol_rotation_rad=1e-7, min_correspondences=100)
    limits = AcceptLimits(min_correspondences=100, min_overlap=0.60, max_rmse_m=0.06,
                          max_correction_translation_m=0.15,
                          max_correction_yaw_rad=math.radians(5.0), gate_m=0.10)
    init_rows, rows = [], []
    for i in range(len(keyframes) - 1):
        old, new = keyframes[i], keyframes[i + 1]
        T0 = relative_odom_initial(old, new)
        yaw0 = se2_yaw(T0)
        tx0, ty0 = float(T0[1][0]), float(T0[1][1])
        T_bad = se2(tx0 + PERTURB_DX_M, ty0 + PERTURB_DY_M, yaw0 + PERTURB_DYAW_RAD)
        label = f"{old['keyframe_id']}->{new['keyframe_id']}"
        init_rows.append({
            "pair_index": i + 1, "edge_label": label,
            "original_init_x_m": fmt(tx0, 9), "original_init_y_m": fmt(ty0, 9),
            "original_init_yaw_rad": fmt(yaw0, 12),
            "perturb_dx_m": fmt(PERTURB_DX_M, 3), "perturb_dy_m": fmt(PERTURB_DY_M, 3),
            "perturb_dyaw_rad": fmt(PERTURB_DYAW_RAD, 3),
            "perturbed_init_x_m": fmt(tx0 + PERTURB_DX_M, 9),
            "perturbed_init_y_m": fmt(ty0 + PERTURB_DY_M, 9),
            "perturbed_init_yaw_rad": fmt(yaw0 + PERTURB_DYAW_RAD, 12),
            "note": "SYNTHETIC perturbed initial-guess copy; point data unchanged",
        })
        res = icp_register(points[old["keyframe_id"]], points[new["keyframe_id"]], T_bad, params)
        ok, reason = judge_quality(res, limits)
        row = make_row(i + 1, old, new, res, params, limits,
                       "accept" if ok else "reject", reason)
        row.update({
            "record_type": "SYNTHETIC_perturbed_initial_copy",
            "synthetic_perturbation": f"init_x+{PERTURB_DX_M:.2f}m,init_y+{PERTURB_DY_M:.2f}m,init_yaw+{PERTURB_DYAW_RAD:.2f}rad",
            "orig_init_x_m": fmt(tx0, 9), "orig_init_y_m": fmt(ty0, 9),
            "orig_init_yaw_rad": fmt(yaw0, 12),
            "perturb_dx_m": fmt(PERTURB_DX_M, 3), "perturb_dy_m": fmt(PERTURB_DY_M, 3),
            "perturb_dyaw_rad": fmt(PERTURB_DYAW_RAD, 3),
            "orig_init_yaw_deg": fmt(math.degrees(yaw0), 9),
            "perturb_dyaw_deg": fmt(math.degrees(PERTURB_DYAW_RAD), 9),
        })
        rows.append(row)
    write_csv(out_dir / "perturbed_initial_guesses.csv", INIT_FIELDS, init_rows)
    fields = [
        "record_type", "synthetic_perturbation",
        "orig_init_x_m", "orig_init_y_m", "orig_init_yaw_rad", "orig_init_yaw_deg",
        "perturb_dx_m", "perturb_dy_m", "perturb_dyaw_rad", "perturb_dyaw_deg",
    ] + CONSTRAINT_FIELDS
    write_csv(out_dir / "constraints_perturbed_initial.csv", fields, rows)

    rejected = [r for r in rows if r["decision"] == "reject"]
    accepted = [r for r in rows if r["decision"] == "accept"]
    from collections import Counter
    reason_kinds = Counter()
    for r in rejected:
        for token in ("insufficient_correspondences", "not_converged",
                      "correspondences ", "overlap ", "rmse_m ",
                      "initial_correction_translation_m", "initial_correction_yaw_rad"):
            if token in r["reason"]:
                reason_kinds[token.strip()] += 1
    iters = [int(r["iterations"]) for r in rows]
    lines = [
        "Week5 Task3 SYNTHETIC perturbed-initial rejection test",
        f"perturbation applied to every adjacent pair's odom initial guess: "
        f"dx=+{PERTURB_DX_M:.2f} m, dy=+{PERTURB_DY_M:.2f} m, dyaw=+{PERTURB_DYAW_RAD:.2f} rad "
        f"(+{math.degrees(PERTURB_DYAW_RAD):.3f} deg)",
        "point clouds, extrinsic, odometry and original constraint table are unchanged; "
        "rows here are a separate synthetic copy and must NOT be used by Week6",
        f"candidate edges={len(rows)}; rejected={len(rejected)}; accepted={len(accepted)}",
        "rejection reason categories (one row can trigger several): " + ", ".join(f"{k}={v}" for k, v in reason_kinds.items()),
        "iterations min/median/max = "
        f"{min(iters)}/{statistics.median(iters)}/{max(iters)}",
        "sample rejected reasons:",
    ]
    for r in rejected[:5]:
        lines.append(f"  {r['edge_label']}: {r['reason']}")
    if accepted:
        lines.append("synthetic rows that still passed: " + ", ".join(r["edge_label"] for r in accepted))
    (out_dir / "summary.txt").write_text("\n".join(lines) + "\n", encoding="utf-8", newline="\n")
    (out_dir / "README.txt").write_text(
        "SYNTHETIC TEST COPY\n"
        "This folder is not original sensor data. It repeats the ICP with an intentionally bad\n"
        f"initial guess (+{PERTURB_DX_M:.2f} m in x, +{PERTURB_DYAW_RAD:.2f} rad in yaw) for every edge.\n"
        "Original point-cloud inputs remain in ../scans/, the original keyframe table is ../task2_keyframes.csv,\n"
        "and the original baseline constraints remain in ../icp_before_gate_0.10/ (submission copy ../constraints.csv).\n",
        encoding="utf-8", newline="\n",
    )
    print("\n".join(lines))


if __name__ == "__main__":
    main()
