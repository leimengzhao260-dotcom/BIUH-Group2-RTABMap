#!/usr/bin/env python3
"""Week 5 Task 3: adjacent-keyframe ICP on the saved real-scan files."""

from __future__ import annotations

import argparse
import json
import math
import statistics
from pathlib import Path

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
    write_csv,
    wrap_angle,
)

CONSTRAINT_FIELDS = [
    "pair_index", "edge_label", "old_keyframe", "new_keyframe", "old_scan_seq", "new_scan_seq",
    "init_x_m", "init_y_m", "init_yaw_rad", "init_yaw_deg",
    "final_x_m", "final_y_m", "final_yaw_rad", "final_yaw_deg",
    "corr_translation_m", "corr_yaw_rad", "corr_yaw_deg",
    "iterations", "converged", "stopped_reason",
    "correspondences", "source_points", "target_points", "overlap_denominator",
    "overlap_ratio", "rmse_m", "rmse_denominator", "mean_residual_m",
    "p95_residual_m", "max_inlier_residual_m",
    "gate_m", "min_correspondences", "min_overlap", "max_rmse_m",
    "max_correction_translation_m", "max_correction_yaw_rad",
    "decision", "reason",
]
TRACE_FIELDS = [
    "pair_index", "edge_label", "iteration", "correspondences",
    "delta_translation_m", "delta_yaw_rad",
]


def make_row(pair_index: int, old: dict, new: dict, result: dict,
             params: IcpParams, limits: AcceptLimits,
             decision: str, reason: str) -> dict:
    corr_t, corr_yaw = correction_from_initial(result)
    return {
        "pair_index": pair_index,
        "edge_label": f"{old['keyframe_id']}->{new['keyframe_id']}",
        "old_keyframe": old["keyframe_id"], "new_keyframe": new["keyframe_id"],
        "old_scan_seq": old["scan_seq"], "new_scan_seq": new["scan_seq"],
        "init_x_m": fmt(result["initial_x_m"], 9),
        "init_y_m": fmt(result["initial_y_m"], 9),
        "init_yaw_rad": fmt(result["initial_yaw_rad"], 12),
        "init_yaw_deg": fmt(math.degrees(result["initial_yaw_rad"]), 9),
        "final_x_m": fmt(result["final_x_m"], 9),
        "final_y_m": fmt(result["final_y_m"], 9),
        "final_yaw_rad": fmt(result["final_yaw_rad"], 12),
        "final_yaw_deg": fmt(math.degrees(result["final_yaw_rad"]), 9),
        "corr_translation_m": fmt(corr_t, 9),
        "corr_yaw_rad": fmt(corr_yaw, 12),
        "corr_yaw_deg": fmt(math.degrees(corr_yaw), 9),
        "iterations": result["iterations"],
        "converged": 1 if result["converged"] else 0,
        "stopped_reason": result["stopped_reason"],
        "correspondences": result["correspondences"],
        "source_points": result["source_points"],
        "target_points": result["target_points"],
        "overlap_denominator": result["source_points"],
        "overlap_ratio": fmt(result["overlap_ratio"], 6),
        "rmse_m": fmt(result["rmse_m"], 9),
        "rmse_denominator": result["correspondences"],
        "mean_residual_m": fmt(result["mean_residual_m"], 9),
        "p95_residual_m": fmt(result["p95_residual_m"], 9),
        "max_inlier_residual_m": fmt(result["max_inlier_residual_m"], 9),
        "gate_m": fmt(params.gate_m, 4),
        "min_correspondences": limits.min_correspondences,
        "min_overlap": fmt(limits.min_overlap, 4),
        "max_rmse_m": fmt(limits.max_rmse_m, 4),
        "max_correction_translation_m": fmt(limits.max_correction_translation_m, 4),
        "max_correction_yaw_rad": fmt(limits.max_correction_yaw_rad, 9),
        "decision": decision,
        "reason": reason,
    }


def add_common_args(parser: argparse.ArgumentParser) -> None:
    parser.add_argument("--result-dir", default=str(RESULT))
    parser.add_argument("--out-dir", required=True)
    parser.add_argument("--gate", type=float, default=0.10)
    parser.add_argument("--max-iter", type=int, default=50)
    parser.add_argument("--tol-translation", type=float, default=1e-6)
    parser.add_argument("--tol-rotation", type=float, default=1e-7)
    parser.add_argument("--min-correspondences", type=int, default=100)
    parser.add_argument("--min-overlap", type=float, default=0.60)
    parser.add_argument("--max-rmse", type=float, default=0.06)
    parser.add_argument("--max-correction-translation", type=float, default=0.15)
    parser.add_argument("--max-correction-yaw-deg", type=float, default=5.0)
    parser.add_argument("--write-trace", action="store_true")


def params_from_args(args) -> tuple[IcpParams, AcceptLimits]:
    params = IcpParams(
        gate_m=args.gate, max_iter=args.max_iter,
        tol_translation_m=args.tol_translation, tol_rotation_rad=args.tol_rotation,
        min_correspondences=args.min_correspondences,
    )
    limits = AcceptLimits(
        min_correspondences=args.min_correspondences,
        min_overlap=args.min_overlap,
        max_rmse_m=args.max_rmse,
        max_correction_translation_m=args.max_correction_translation,
        max_correction_yaw_rad=math.radians(args.max_correction_yaw_deg),
        gate_m=args.gate,
    )
    return params, limits


def summarize(rows: list[dict], params: IcpParams, limits: AcceptLimits,
              kf_count: int, title: str, result_dir: Path) -> str:
    accepted = [r for r in rows if r["decision"] == "accept"]
    rejected = [r for r in rows if r["decision"] == "reject"]
    iters = [int(r["iterations"]) for r in rows]
    overlaps = [float(r["overlap_ratio"]) for r in rows]
    rmses = [float(r["rmse_m"]) for r in rows if r["rmse_m"] != ""]
    corr_t = [float(r["corr_translation_m"]) for r in rows]
    corr_y = [float(r["corr_yaw_deg"]) for r in rows]
    lines = [
        title,
        f"input keyframes={kf_count}; candidate adjacent edges={len(rows)} (keyframes - 1)",
        f"nearest-neighbour gate = {params.gate_m:.4f} m (only this value changes in the retest)",
        f"max_iter={params.max_iter}, stop when |dt|<{params.tol_translation_m:g} m AND |dyaw|<{params.tol_rotation_rad:g} rad",
        f"acceptance: converged; correspondences>={limits.min_correspondences}; "
        f"overlap>={limits.min_overlap:.2f}; RMSE<={limits.max_rmse_m:.4f} m; "
        f"|correction from initial| translation<={limits.max_correction_translation_m:.2f} m "
        f"and yaw<={math.degrees(limits.max_correction_yaw_rad):.3f} deg",
        f"RESULT: accepted={len(accepted)} rejected={len(rejected)} total={len(rows)}",
        f"iterations min/median/max = {min(iters)}/{statistics.median(iters)}/{max(iters)}; "
        f"converged={sum(int(r['converged']) for r in rows)}/{len(rows)}",
        f"overlap ratio min/median/max = {min(overlaps):.6f}/{statistics.median(overlaps):.6f}/{max(overlaps):.6f}",
        f"RMSE m min/median/max = {min(rmses):.9f}/{statistics.median(rmses):.9f}/{max(rmses):.9f}",
        f"correction from odom initial: translation max={max(corr_t):.9f} m; yaw max={max(corr_y):.9f} deg",
        "rejected edges: " + (", ".join(f"{r['edge_label']} [{r['reason']}]" for r in rejected) if rejected else "none"),
    ]
    return "\n".join(lines) + "\n"


def main() -> None:
    parser = argparse.ArgumentParser()
    add_common_args(parser)
    parser.add_argument("--title", default="Week5 Task3 adjacent-keyframe ICP summary")
    args = parser.parse_args()
    params, limits = params_from_args(args)
    result_dir = Path(args.result_dir)
    out_dir = Path(args.out_dir)
    if not out_dir.is_absolute():
        out_dir = ROOT / out_dir if not str(out_dir).startswith(str(ROOT)) else out_dir
    keyframes = load_keyframe_table(result_dir)
    points = {k["keyframe_id"]: load_keyframe_points(result_dir, k["keyframe_id"]) for k in keyframes}
    rows, trace_rows = [], []
    for i in range(len(keyframes) - 1):
        old, new = keyframes[i], keyframes[i + 1]
        T0 = relative_odom_initial(old, new)
        res = icp_register(points[old["keyframe_id"]], points[new["keyframe_id"]], T0, params)
        ok, reason = judge_quality(res, limits)
        rows.append(make_row(i + 1, old, new, res, params, limits,
                             "accept" if ok else "reject", reason))
        for t in res["trace"]:
            trace_rows.append({
                "pair_index": i + 1, "edge_label": f"{old['keyframe_id']}->{new['keyframe_id']}",
                "iteration": t["iteration"], "correspondences": t["correspondences"],
                "delta_translation_m": fmt(t["delta_translation_m"], 12) if isinstance(t["delta_translation_m"], float) else t["delta_translation_m"],
                "delta_yaw_rad": fmt(t["delta_yaw_rad"], 15) if isinstance(t["delta_yaw_rad"], float) else t["delta_yaw_rad"],
            })
    write_csv(out_dir / "constraints.csv", CONSTRAINT_FIELDS, rows)
    if args.write_trace:
        write_csv(out_dir / "convergence_trace.csv", TRACE_FIELDS, trace_rows)
    summary = summarize(rows, params, limits, len(keyframes), args.title, out_dir)
    (out_dir / "summary.txt").write_text(summary, encoding="utf-8", newline="\n")
    (out_dir / "summary.json").write_text(json.dumps({
        "keyframes": len(keyframes), "candidates": len(rows),
        "accepted": sum(1 for r in rows if r["decision"] == "accept"),
        "rejected": sum(1 for r in rows if r["decision"] == "reject"),
        "gate_m": params.gate_m, "max_iter": params.max_iter,
        "tol_translation_m": params.tol_translation_m,
        "tol_rotation_rad": params.tol_rotation_rad,
        "min_correspondences": limits.min_correspondences,
        "min_overlap": limits.min_overlap, "max_rmse_m": limits.max_rmse_m,
        "max_correction_translation_m": limits.max_correction_translation_m,
        "max_correction_yaw_rad": limits.max_correction_yaw_rad,
    }, ensure_ascii=False, indent=2) + "\n", encoding="utf-8", newline="\n")
    print(summary)


if __name__ == "__main__":
    main()
