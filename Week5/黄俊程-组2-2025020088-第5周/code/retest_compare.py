#!/usr/bin/env python3
"""Compare the baseline gate=0.10 m run with the single-variable gate=0.20 m retest."""

from __future__ import annotations

import argparse
import json
import math
import statistics
from pathlib import Path

from week5_lib import RESULT, ROOT, fmt, read_csv, wrap_angle, write_csv

COMPARE_FIELDS = [
    "pair_index", "edge_label",
    "gate_before_m", "gate_after_m",
    "init_x_m", "init_y_m", "init_yaw_rad",
    "final_x_before_m", "final_y_before_m", "final_yaw_before_rad",
    "final_x_after_m", "final_y_after_m", "final_yaw_after_rad",
    "d_final_x_m", "d_final_y_m", "d_final_yaw_rad", "d_final_yaw_deg",
    "corr_translation_before_m", "corr_translation_after_m",
    "corr_yaw_before_rad", "corr_yaw_after_rad",
    "iterations_before", "iterations_after",
    "correspondences_before", "correspondences_after",
    "source_points_before", "source_points_after",
    "overlap_before", "overlap_after", "d_overlap",
    "rmse_before_m", "rmse_after_m", "d_rmse_m",
    "decision_before", "decision_after", "decision_changed",
    "reason_before", "reason_after",
]


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--before", default=str(RESULT / "icp_before_gate_0.10" / "constraints.csv"))
    parser.add_argument("--after", default=str(RESULT / "icp_retest_gate_0.20" / "constraints.csv"))
    parser.add_argument("--out", default=str(RESULT / "retest_compare.csv"))
    parser.add_argument("--summary", default=str(RESULT / "retest_summary.txt"))
    args = parser.parse_args()
    before = read_csv(args.before)
    after = read_csv(args.after)
    assert len(before) == len(after)
    rows = []
    for b, a in zip(before, after):
        assert (b["old_keyframe"], b["new_keyframe"]) == (a["old_keyframe"], a["new_keyframe"])
        assert b["init_x_m"] == a["init_x_m"] and b["init_y_m"] == a["init_y_m"]
        assert b["init_yaw_rad"] == a["init_yaw_rad"]
        bx, by, byaw = float(b["final_x_m"]), float(b["final_y_m"]), float(b["final_yaw_rad"])
        ax, ay, ayaw = float(a["final_x_m"]), float(a["final_y_m"]), float(a["final_yaw_rad"])
        dyaw = wrap_angle(ayaw - byaw)
        ov_b, ov_a = float(b["overlap_ratio"]), float(a["overlap_ratio"])
        rm_b, rm_a = float(b["rmse_m"]), float(a["rmse_m"])
        changed = b["decision"] != a["decision"]
        rows.append({
            "pair_index": b["pair_index"], "edge_label": b["edge_label"],
            "gate_before_m": b["gate_m"], "gate_after_m": a["gate_m"],
            "init_x_m": b["init_x_m"], "init_y_m": b["init_y_m"], "init_yaw_rad": b["init_yaw_rad"],
            "final_x_before_m": b["final_x_m"], "final_y_before_m": b["final_y_m"],
            "final_yaw_before_rad": b["final_yaw_rad"],
            "final_x_after_m": a["final_x_m"], "final_y_after_m": a["final_y_m"],
            "final_yaw_after_rad": a["final_yaw_rad"],
            "d_final_x_m": fmt(ax - bx, 9), "d_final_y_m": fmt(ay - by, 9),
            "d_final_yaw_rad": fmt(dyaw, 12), "d_final_yaw_deg": fmt(math.degrees(dyaw), 9),
            "corr_translation_before_m": b["corr_translation_m"],
            "corr_translation_after_m": a["corr_translation_m"],
            "corr_yaw_before_rad": b["corr_yaw_rad"], "corr_yaw_after_rad": a["corr_yaw_rad"],
            "iterations_before": b["iterations"], "iterations_after": a["iterations"],
            "correspondences_before": b["correspondences"], "correspondences_after": a["correspondences"],
            "source_points_before": b["source_points"], "source_points_after": a["source_points"],
            "overlap_before": b["overlap_ratio"], "overlap_after": a["overlap_ratio"],
            "d_overlap": fmt(ov_a - ov_b, 6),
            "rmse_before_m": b["rmse_m"], "rmse_after_m": a["rmse_m"],
            "d_rmse_m": fmt(rm_a - rm_b, 9),
            "decision_before": b["decision"], "decision_after": a["decision"],
            "decision_changed": 1 if changed else 0,
            "reason_before": b["reason"], "reason_after": a["reason"],
        })
    write_csv(args.out, COMPARE_FIELDS, rows)

    # Confirm that only the gate differs between the two run configurations.
    sb = json.loads((Path(args.before).parent / "summary.json").read_text(encoding="utf-8"))
    sa = json.loads((Path(args.after).parent / "summary.json").read_text(encoding="utf-8"))
    config_keys = [
        "keyframes", "candidates", "gate_m", "max_iter", "tol_translation_m",
        "tol_rotation_rad", "min_correspondences", "min_overlap", "max_rmse_m",
        "max_correction_translation_m", "max_correction_yaw_rad",
    ]
    differing = [k for k in config_keys if sb[k] != sa[k]]
    assert differing == ["gate_m"], differing

    n = len(rows)
    ov_b = [float(r["overlap_before"]) for r in rows]
    ov_a = [float(r["overlap_after"]) for r in rows]
    rm_b = [float(r["rmse_before_m"]) for r in rows]
    rm_a = [float(r["rmse_after_m"]) for r in rows]
    d_ov = [float(r["d_overlap"]) for r in rows]
    d_rm = [float(r["d_rmse_m"]) for r in rows]
    dyaws = [abs(math.degrees(float(r["d_final_yaw_rad"]))) for r in rows]
    dtrans = [math.hypot(float(r["d_final_x_m"]), float(r["d_final_y_m"])) for r in rows]
    changed = [r for r in rows if r["decision_changed"] == 1]
    rejected_a = [r for r in rows if r["decision_after"] == "reject"]
    largest_rm = max(rows, key=lambda r: float(r["d_rmse_m"]))
    largest_ov = max(rows, key=lambda r: float(r["d_overlap"]))
    largest_pose = max(range(n), key=lambda i: dtrans[i])
    largest_yaw = max(range(n), key=lambda i: dyaws[i])
    def shown(path: str | Path) -> str:
        try:
            return str(Path(path).resolve().relative_to(ROOT))
        except ValueError:
            return str(path)

    lines = [
        "Week5 Task3 single-variable retest summary",
        f"before: gate=0.10 m ({shown(args.before)})",
        f"after : gate=0.20 m ({shown(args.after)})",
        f"config keys that differ between runs: {differing} (only the nearest-neighbour gate)",
        f"same adjacent pairs compared: {n}",
        "accepted before/after: "
        f"{sum(1 for r in rows if r['decision_before']=='accept')}/{sum(1 for r in rows if r['decision_after']=='accept')}",
        f"decision changed: {len(changed)} pairs -> " + ", ".join(r["edge_label"] for r in changed),
        "retest rejected: " + ", ".join(f"{r['edge_label']} ({r['reason_after']})" for r in rejected_a),
        f"overlap median before/after = {statistics.median(ov_b):.6f}/{statistics.median(ov_a):.6f}; "
        f"mean delta = {statistics.mean(d_ov):+.6f}; min/max delta = {min(d_ov):+.6f}/{max(d_ov):+.6f}",
        f"RMSE median before/after m = {statistics.median(rm_b):.9f}/{statistics.median(rm_a):.9f}; "
        f"mean delta = {statistics.mean(d_rm):+.9f}; min/max delta = {min(d_rm):+.9f}/{max(d_rm):+.9f}",
        f"pairs with larger overlap after: {sum(1 for d in d_ov if d > 0)}/{n}; "
        f"larger RMSE after: {sum(1 for d in d_rm if d > 0)}/{n}",
        f"largest RMSE increase: {largest_rm['edge_label']} {largest_rm['rmse_before_m']} -> {largest_rm['rmse_after_m']} m "
        f"(overlap {largest_rm['overlap_before']} -> {largest_rm['overlap_after']}, {largest_rm['decision_after']})",
        f"largest overlap increase: {largest_ov['edge_label']} {largest_ov['overlap_before']} -> {largest_ov['overlap_after']} "
        f"(RMSE {largest_ov['rmse_before_m']} -> {largest_ov['rmse_after_m']} m)",
        f"largest final translation difference: {rows[largest_pose]['edge_label']} {dtrans[largest_pose]*1000:.3f} mm; "
        f"largest final yaw difference: {rows[largest_yaw]['edge_label']} {dyaws[largest_yaw]:.4f} deg",
    ]
    (Path(args.summary)).write_text("\n".join(lines) + "\n", encoding="utf-8", newline="\n")
    print("\n".join(lines))


if __name__ == "__main__":
    main()
