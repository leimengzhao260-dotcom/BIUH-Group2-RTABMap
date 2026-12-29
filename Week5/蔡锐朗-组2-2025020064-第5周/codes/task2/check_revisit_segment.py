#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Week5 revisit-segment check for the 49.0-58.2 s segment.

Reads the real task-2 outputs under ~/Desktop/Week5/task2 and writes:
  results/revisit_segment_scans.csv       per-scan listing of the segment
  results/revisit_segment_check.csv       summary metrics
  results/revisit_segment_trajectory.png  full trajectory with segments marked
  results/revisit_scan_overlay.png        frame 2 vs frame 40 in odom frame

The reference segment used here is 0-9.2 s (start area). Adjust REF_START/
REF_END or the thresholds if the course specifies different ones.
"""
import csv
import json
import math
import os

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

WEEK5 = os.path.expanduser("~/Desktop/Week5")
TASK2 = os.path.join(WEEK5, "task2")
DATA = os.path.join(TASK2, "data")
RESULTS = os.path.join(TASK2, "results")

BAG_START = 1797390472.88
SEG_START, SEG_END = 49.0, 58.2
REF_START, REF_END = 0.0, 9.2


def rel_time(stamp_sec, stamp_nsec):
    return float(stamp_sec) + float(stamp_nsec) / 1e9 - BAG_START


def wrap(a):
    while a > math.pi:
        a -= 2.0 * math.pi
    while a < -math.pi:
        a += 2.0 * math.pi
    return a


def load_task2():
    scans = json.load(open(os.path.join(DATA, "scans.json"), encoding="utf-8"))
    odoms = json.load(open(os.path.join(DATA, "odom.json"), encoding="utf-8"))
    keyframes = list(csv.DictReader(
        open(os.path.join(RESULTS, "real_keyframes.csv"), encoding="utf-8")))
    return scans, odoms, keyframes


def odom_rel(o):
    return rel_time(o["stamp_sec"], o["stamp_nsec"])


def main():
    scans, odoms, keyframes = load_task2()
    seg_scans = [s for s in scans
                 if SEG_START <= rel_time(s["stamp_sec"], s["stamp_nsec"]) <= SEG_END]
    seg_kf = []
    for r in keyframes:
        t = rel_time(r["scan_stamp_sec"], r["scan_stamp_nsec"])
        if SEG_START <= t <= SEG_END:
            seg_kf.append((r, t))

    print("scans total = %d ; %.1f-%.1f s scans = %d" % (
        len(scans), SEG_START, SEG_END, len(seg_scans)))
    print("keyframes inside = %s" % [(r["frame_id"], round(t, 3)) for r, t in seg_kf])
    kf_by_scan = {int(r["scan_index"]): r["frame_id"] for r in keyframes}

    # per-scan listing of the segment
    rows = []
    for idx, s in enumerate(scans):
        t = rel_time(s["stamp_sec"], s["stamp_nsec"])
        if SEG_START <= t <= SEG_END:
            rows.append({
                "scan_index": idx,
                "scan_stamp_sec": s["stamp_sec"],
                "scan_stamp_nsec": s["stamp_nsec"],
                "rel_time_s": round(t, 3),
                "keyframe_id": kf_by_scan.get(idx, ""),
                "in_segment": "yes",
            })
    scan_csv = os.path.join(RESULTS, "revisit_segment_scans.csv")
    with open(scan_csv, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=["scan_index", "scan_stamp_sec",
                                          "scan_stamp_nsec", "rel_time_s",
                                          "keyframe_id", "in_segment"])
        w.writeheader()
        w.writerows(rows)

    # nearest earlier pose in the reference segment (0-9.2 s)
    seg_odom = [o for o in odoms if SEG_START <= odom_rel(o) <= SEG_END]
    ref_odom = [o for o in odoms if REF_START <= odom_rel(o) <= REF_END]
    best = None
    for s in seg_odom:
        for r in ref_odom:
            d = math.hypot(s["x"] - r["x"], s["y"] - r["y"])
            dyaw = math.degrees(wrap(s["yaw"] - r["yaw"]))
            cand = (d, odom_rel(s), odom_rel(r), dyaw)
            if best is None or cand[0] < best[0]:
                best = cand
    end = odoms[-1]
    start = odoms[0]
    end_start = math.hypot(end["x"] - start["x"], end["y"] - start["y"])
    print("reference segment %.1f-%.1f s: min pose distance = %.3f m" % (
        REF_START, REF_END, best[0]))
    print("  at segment t=%.3f s vs reference t=%.3f s, dyaw=%.2f deg" % (
        best[1], best[2], best[3]))
    print("end-to-start distance = %.3f m" % end_start)

    summary = {
        "bag_start_ros": BAG_START,
        "segment_start_s": SEG_START,
        "segment_end_s": SEG_END,
        "scan_count_total": len(scans),
        "scan_count_segment": len(seg_scans),
        "keyframes_inside_segment": ";".join(
            "%s@%.3fs" % (r["frame_id"], t) for r, t in seg_kf),
        "reference_segment_s": "%.1f-%.1f" % (REF_START, REF_END),
        "min_pose_distance_m": round(best[0], 4),
        "min_distance_seg_time_s": round(best[1], 3),
        "min_distance_ref_time_s": round(best[2], 3),
        "heading_diff_deg": round(best[3], 2),
        "end_to_start_distance_m": round(end_start, 4),
        "note": "distance/heading are odometry-pose diagnostics; scan overlay is in odom frame without ICP",
    }
    summary_csv = os.path.join(RESULTS, "revisit_segment_check.csv")
    with open(summary_csv, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(summary.keys()))
        w.writeheader()
        w.writerow(summary)

    # trajectory figure
    xs = [o["x"] for o in odoms]
    ys = [o["y"] for o in odoms]
    seg_x = [o["x"] for o in seg_odom]
    seg_y = [o["y"] for o in seg_odom]
    ref_x = [o["x"] for o in ref_odom]
    ref_y = [o["y"] for o in ref_odom]
    fig, ax = plt.subplots(figsize=(8.5, 5.5))
    ax.plot(xs, ys, color="0.75", lw=1.2, label="odometry trajectory")
    ax.plot(ref_x, ref_y, color="tab:green", lw=3, label="reference 0-9.2 s")
    ax.plot(seg_x, seg_y, color="tab:red", lw=3, label="revisit 49.0-58.2 s")
    for r, t in seg_kf:
        ax.plot(float(r["x"]), float(r["y"]), "o", mfc="none",
                mec="tab:red", ms=8, mew=1.5)
        ax.annotate("frame %s (%.3fs)" % (r["frame_id"], t),
                    (float(r["x"]), float(r["y"])),
                    textcoords="offset points", xytext=(4, 5), fontsize=7)
    ax.plot(xs[0], ys[0], "s", color="tab:green", ms=7, label="start")
    ax.plot(xs[-1], ys[-1], "^", color="tab:blue", ms=8, label="end")
    ax.set_aspect("equal", adjustable="datalim")
    ax.set_xlabel("x in odom frame (m)")
    ax.set_ylabel("y in odom frame (m)")
    ax.set_title("Week5 revisit segment check: 49.0-58.2 s (real bag)")
    ax.grid(True, ls=":", alpha=0.4)
    ax.legend(fontsize=7, loc="best")
    fig.tight_layout()
    fig_path = os.path.join(RESULTS, "revisit_segment_trajectory.png")
    fig.savefig(fig_path, dpi=150)
    plt.close(fig)

    # scan overlay: reference keyframe 2 vs revisit keyframe 40 in odom frame
    vs = json.load(open(os.path.join(RESULTS, "valid_scans.json"), encoding="utf-8"))
    frames = {int(f["frame_id"]): f for f in vs["frames"]}

    def world_points(f):
        x, y, yaw = f["pose"]["x"], f["pose"]["y"], f["pose"]["yaw_rad"]
        c, s = math.cos(yaw), math.sin(yaw)
        out = []
        for b in f["valid_beams"]:
            bx, by = b["vehicle_x_m"], b["vehicle_y_m"]
            out.append((x + c * bx - s * by, y + s * bx + c * by))
        return out

    p_ref = world_points(frames[2])
    p_seg = world_points(frames[40])
    fig, ax = plt.subplots(figsize=(8.5, 6.0))
    ax.plot([p[0] for p in p_ref], [p[1] for p in p_ref], ".", ms=2.5,
            color="tab:blue", label="frame 2 (reference)")
    ax.plot([p[0] for p in p_seg], [p[1] for p in p_seg], ".", ms=2.5,
            color="tab:red", label="frame 40 (revisit, 52.806 s)")
    ax.set_aspect("equal", adjustable="datalim")
    ax.set_xlabel("x in odom frame (m)")
    ax.set_ylabel("y in odom frame (m)")
    ax.set_title("Week5 revisit check: scan overlay in odom frame (no ICP)")
    ax.grid(True, ls=":", alpha=0.4)
    ax.legend(fontsize=8)
    fig.tight_layout()
    fig.savefig(os.path.join(RESULTS, "revisit_scan_overlay.png"), dpi=150)
    plt.close(fig)

    print("wrote", scan_csv)
    print("wrote", summary_csv)
    print("wrote", fig_path)
    print("wrote", os.path.join(RESULTS, "revisit_scan_overlay.png"))


if __name__ == "__main__":
    main()
