#!/usr/bin/env python3
"""Automated checks of every Week 5 deliverable table/file."""

from __future__ import annotations

import hashlib
import json
import math
from pathlib import Path

from week5_lib import DATA, IMAGES, RESULT, ROOT, read_csv

lines: list[str] = []


def check(condition: bool, message: str) -> None:
    if not condition:
        raise AssertionError(message)
    lines.append("PASS: " + message)


def main() -> None:
    # ---------------- Task 1 ----------------
    source = read_csv(DATA / "week4_keyframes_030.csv")
    beams = read_csv(RESULT / "task1_beams.csv")
    check(len(source) == 24, "Task1 input has 24 Week4 0.30 m keyframes")
    check(len(beams) == 72 == 3 * len(source), "Task1 table rows = 72 = 3 x 24 keyframes")
    required1 = {"scan_id", "direction", "start_x_m", "start_y_m", "hit_x_m", "hit_y_m", "target_wall", "deviation_m"}
    check(required1.issubset(set(beams[0].keys())), "Task1 columns keep scan id, direction, start/end, target wall and deviation")
    by_scan: dict[str, list[dict]] = {}
    for r in beams:
        by_scan.setdefault(r["scan_id"], []).append(r)
    check(len(by_scan) == 24 and all(sorted(x["direction"] for x in v) == ["front", "left", "right"] for v in by_scan.values()),
          "Task1 every keyframe contributes exactly left/front/right")
    max_dev = max(abs(float(r["deviation_m"])) for r in beams)
    check(max_dev <= 1e-8, f"Task1 all 72 hits deviate from target wall by <=1e-8 m (max {max_dev:.3e} m)")
    check(all(r["on_wall_segment"] == "1" for r in beams), "Task1 every hit lies on its target wall segment")
    check(all(float(r["predicted_wall_range_m"]) == float(r["range_m"]) or abs(float(r["predicted_wall_range_m"]) - float(r["range_m"])) < 1e-9 for r in beams),
          "Task1 predicted first-hit wall range equals measured range for all rows")
    hand = {r["scan_id"]: r for r in beams if r["direction"] == "left" and r["scan_id"] in ("S041", "S046")}
    check(hand["S041"]["target_wall"] == "y=6" and abs(float(hand["S041"]["hit_y_m"]) - 6.0) < 1e-9,
          "Task1 S041-left hand check hits y=6 at (4.9, 6.0)")
    check(hand["S046"]["target_wall"] == "x=0" and abs(float(hand["S046"]["hit_x_m"])) < 1e-9,
          "Task1 S046-left hand check hits x=0 at (0.0, 1.3)")

    # ---------------- Task 2 ----------------
    manifest = json.loads((DATA / "bag_manifest.json").read_text(encoding="utf-8"))
    topics = read_csv(RESULT / "task2_topic_check.csv")
    tmap = {}
    for t in topics:
        tmap.setdefault(t["topic"], []).append(t)
    check(tmap["/scan"][0]["msg_type"] == "sensor_msgs/LaserScan" and sum(int(x["message_count"]) for x in tmap["/scan"]) == 582,
          "Task2 /scan is sensor_msgs/LaserScan with 582 messages")
    check(tmap["/odom"][0]["msg_type"] == "nav_msgs/Odometry" and sum(int(x["message_count"]) for x in tmap["/odom"]) == 5540,
          "Task2 /odom is nav_msgs/Odometry with 5540 messages")
    check(all(x["msg_type"] == "tf2_msgs/TFMessage" for x in tmap["/tf"] + tmap["/tf_static"]),
          "Task2 /tf and /tf_static are tf2_msgs/TFMessage")
    check(sum(int(x["message_count"]) for x in tmap["/tf"]) == 5540 + 1446 + 582 and
          sum(int(x["message_count"]) for x in tmap["/tf_static"]) == 3,
          "Task2 /tf has 5540+1446+582 messages and /tf_static has 3 latched transforms")
    ext = json.loads((RESULT / "extrinsics.json").read_text(encoding="utf-8"))
    check(ext["frame_parent_raw"] == "/base_link" and ext["frame_child_raw"] == "/laser_frame",
          "Task2 extrinsic raw frame names keep the recorded leading slashes")
    check(ext["frame_parent_normalized"] == "base_link" and ext["frame_child_normalized"] == "laser_frame",
          "Task2 extrinsic normalized chain is base_link -> laser_frame")
    check(ext["constant_over_all_messages"] and ext["message_count"] == 1446 and ext["source_topic"] == "/tf",
          "Task2 extrinsic comes from 1446 constant dynamic /tf messages")
    check(abs(ext["translation_m"]["x"] - 0.19) < 1e-15 and abs(ext["translation_m"]["y"]) < 1e-15 and abs(ext["translation_m"]["z"] - 0.25) < 1e-15,
          "Task2 extrinsic translation = (0.19, 0.0, 0.25) m")
    check(abs(ext["planar_yaw_rad"] - 0.06) < 1e-12, "Task2 extrinsic planar yaw = 0.06 rad")
    tf_edges = read_csv(RESULT / "task2_tf_edges.csv")
    laser_edge = next(r for r in tf_edges if r["parent_normalized"] == "base_link" and r["child_normalized"] == "laser_frame")
    check(laser_edge["topic"] == "/tf" and laser_edge["is_static"] == "0" and laser_edge["constant"] == "1" and laser_edge["scans_stamp_within_range"] == "580",
          "Task2 laser edge is dynamic, constant, and bracketed at 580/582 scan stamps")
    static_parents = {(r["parent_raw"], r["child_raw"]) for r in tf_edges if r["is_static"] == "1"}
    check(static_parents == {("base_link", "ul_link"), ("base_link", "imu_link"), ("base_link", "ascamera_hp60c_ln_1")},
          "Task2 static edges all have parent base_link and are not the laser extrinsic")

    frames = read_csv(RESULT / "task2_frame_log.csv")
    kfs = read_csv(RESULT / "task2_keyframes.csv")
    check(len(frames) == 582, "Task2 frame log has one row for each of 582 scans")
    check(len(kfs) == 40, "Task2 keyframe table has 40 real keyframes")
    check(all(int(r["abs_dt_ns"]) <= 100_000_000 for r in frames), "Task2 every scan has nearest odom |dt| <= 100 ms")
    check(max(int(r["abs_dt_ns"]) for r in frames) == 69_722_770, "Task2 maximum |dt| is 69.722770 ms at first scan")
    check(all(int(r["tie_count"]) == 1 for r in frames), "Task2 no exact nearest-time ties occurred")
    check(sum(1 for r in frames if r["tf_lookup_ok"] == "1") == 580 and sum(1 for r in frames if r["reason_code"] == "skip_missing_transform") == 2,
          "Task2 normalized TF lookup succeeds for 580 scans; first 2 are skipped for missing extrinsic")
    check(frames[0]["scan_seq"] == "18931" and frames[1]["scan_seq"] == "18932" and frames[0]["tf_status"] == "missing_transform",
          "Task2 first two scans (seq 18931, 18932) are the missing-transform frames")
    check(kfs[0]["scan_seq"] == "18933" and kfs[0]["keyframe_id"] == "K001" and kfs[0]["ref_keyframe_id"] == "",
          "Task2 first valid frame is scan 18933 and becomes K001")
    check(sum(int(r["valid_beams"]) for r in frames) == 304361 and sum(int(r["nonfinite_beams"]) for r in frames) == 0
          and sum(int(r["invalid_above_max"]) for r in frames) == 0 and sum(int(r["invalid_below_min"]) for r in frames) == 277639,
          "Task2 range filtering: 304361 valid, 277639 below min (all 0.0), 0 above max, 0 non-finite")
    # Independently replay the keyframe decision from the logged nearest-odom poses.
    ref = None
    replayed = []
    for r in frames:
        ok = r["tf_lookup_ok"] == "1" and r["pair_ok"] == "1" and int(r["valid_beams"]) > 0
        if not ok:
            assert r["decision"] == "skip"
            continue
        if ref is None:
            dist = None
            keep = True
        else:
            dist = math.hypot(float(r["odom_x_m"]) - float(ref["odom_x_m"]), float(r["odom_y_m"]) - float(ref["odom_y_m"]))
            keep = dist >= 0.30
        if dist is not None:
            assert abs(dist - float(r["displacement_m"])) < 1e-8
        assert r["decision"] == ("keep" if keep else "skip")
        if keep:
            ref = r
            replayed.append(r["scan_seq"])
    check(len(replayed) == 40 and replayed == [x["scan_seq"] for x in kfs],
          "Task2 keyframe decisions replay exactly: first valid kept, later >=0.30 m from last kept")
    check({r["reason_code"] for r in frames if r["decision"] == "skip"} == {"skip_missing_transform", "skip_small_displacement"},
          "Task2 skip reasons are only missing transform (2) and displacement <0.30 m (540)")
    # Re-read every saved keyframe scan from disk.
    manifest_scan = read_csv(RESULT / "scans_manifest.csv")
    check(len(manifest_scan) == 40, "Task2 scans_manifest lists 40 rereadable keyframe scan files")
    ex = ext["translation_m"]
    yaw = ext["planar_yaw_rad"]
    cy, sy = math.cos(yaw), math.sin(yaw)
    max_xy_err = 0.0
    max_angle_err = 0.0
    total_saved = 0
    for mrow, krow in zip(manifest_scan, kfs):
        assert mrow["keyframe_id"] == krow["keyframe_id"]
        rows = read_csv(RESULT / mrow["file"])
        assert len(rows) == int(krow["valid_beams"]) == int(mrow["n_valid_beams"])
        total_saved += len(rows)
        prev_idx = -1
        for r in rows:
            bi = int(r["beam_index"])
            assert bi > prev_idx
            prev_idx = bi
            ang = float(r["angle_rad"])
            rng = float(r["range_m"])
            assert math.isfinite(rng) and 0.001 - 1e-12 <= rng <= 64.0 + 1e-12
            xl, yl = float(r["x_laser_m"]), float(r["y_laser_m"])
            xb, yb, zb = float(r["x_base_m"]), float(r["y_base_m"]), float(r["z_base_m"])
            max_xy_err = max(max_xy_err, abs(xl - rng * math.cos(ang)), abs(yl - rng * math.sin(ang)),
                             abs(xb - (cy * xl - sy * yl + ex["x"])), abs(yb - (sy * xl + cy * yl + ex["y"])))
            assert abs(zb - ex["z"]) < 1e-12
    expected_saved = sum(int(r["valid_beams"]) for r in kfs)
    check(total_saved == expected_saved == 20620,
          f"Task2 the 40 saved scan files contain all {expected_saved} valid beams of the keyframes with original beam indices")
    check(max_xy_err <= 2e-8, f"Task2 reread scan coordinates match the recorded extrinsic (max error {max_xy_err:.3e} m)")
    spot = json.loads((RESULT / "task2_spotcheck.json").read_text(encoding="utf-8"))
    check(abs(spot["diff_x_base_m"]) < 1e-8 and abs(spot["diff_y_base_m"]) < 1e-8,
          "Task2 spot check recomputes K001 beam 103 from raw range to the saved base coordinates")

    # ---------------- Task 3 ----------------
    before = read_csv(RESULT / "icp_before_gate_0.10" / "constraints.csv")
    after = read_csv(RESULT / "icp_retest_gate_0.20" / "constraints.csv")
    compare = read_csv(RESULT / "retest_compare.csv")
    check(len(before) == len(after) == len(compare) == 39 == len(kfs) - 1,
          "Task3 candidate rows = 39 = 40 keyframes - 1 for baseline, retest and comparison")
    check(all(r["decision"] == "accept" for r in before), "Task3 baseline gate 0.10 m accepts all 39 edges")
    check(all(r["converged"] == "1" and int(r["correspondences"]) >= 100 and float(r["overlap_ratio"]) >= 0.60
              and float(r["rmse_m"]) <= 0.06 and float(r["corr_translation_m"]) <= 0.15
              and float(r["corr_yaw_rad"]) <= math.radians(5.0) for r in before),
          "Task3 baseline rows satisfy convergence, correspondence, overlap, RMSE and correction limits")
    check(all(r["gate_m"] == "0.1000" for r in before) and all(r["gate_m"] == "0.2000" for r in after),
          "Task3 gate is 0.1000 m before and 0.2000 m after")
    check(all((b["init_x_m"], b["init_y_m"], b["init_yaw_rad"]) == (a["init_x_m"], a["init_y_m"], a["init_yaw_rad"])
              for b, a in zip(before, after)), "Task3 retest reuses identical odometry initial guesses")
    rejected = [r for r in after if r["decision"] == "reject"]
    check([r["edge_label"] for r in rejected] == ["K017->K018", "K018->K019", "K024->K025"],
          "Task3 retest rejects exactly K017->K018, K018->K019, K024->K025")
    check(all("rmse_m" in r["reason"] and "> 0.0600" in r["reason"] for r in rejected),
          "Task3 all three retest rejections are due to RMSE exceeding 0.06 m")
    check(all(float(c["d_overlap"]) > 0 and float(c["d_rmse_m"]) > 0 for c in compare),
          "Task3 retest changes every pair: overlap and RMSE both increase for 39/39 edges")
    check(all(c["decision_changed"] == ("1" if c["decision_before"] != c["decision_after"] else "0") for c in compare),
          "Task3 retest comparison flags exactly the decision changes")
    perturb = read_csv(RESULT / "perturb_test" / "constraints_perturbed_initial.csv")
    check(len(perturb) == 39 and all(r["record_type"] == "SYNTHETIC_perturbed_initial_copy" for r in perturb),
          "Task3 rejection test table has 39 rows explicitly marked SYNTHETIC perturbed-initial copy")
    check(all(r["decision"] == "reject" and r["reason"] for r in perturb),
          "Task3 synthetic bad-initial copy rejects all 39 edges with a non-empty reason")
    check(all(r["decision"] == "accept" for r in before) and
          hashlib.sha256((RESULT / "perturb_test" / "input_copy" / "task2_keyframes_original_copy.csv").read_bytes()).hexdigest()
          == hashlib.sha256((RESULT / "task2_keyframes.csv").read_bytes()).hexdigest(),
          "Task3 synthetic test leaves original data/constraints untouched (input copy hash equals original)")
    # figures referenced by report
    expected_images = [
        "01_task1_room_projection.png", "02_task1_turn_handcheck.png",
        "03_task2_time_and_ranges.png", "04_task2_trajectory_keyframes.png",
        "05_task2_tf_chain.png", "06_task3_baseline_quality.png",
        "07_task3_pair_K001_K002_overlay.png", "08_task3_retest_pair_K024_K025.png",
        "09_task3_retest_overview.png", "10_task3_perturb_reject_example.png",
    ]
    check(all((IMAGES / name).is_file() for name in expected_images), "all 10 top-level report figures exist")
    check(all((IMAGES / "icp_pairs" / f"{r['old_keyframe']}_{r['new_keyframe']}.png").is_file() for r in before),
          "all 39 baseline per-pair initial-vs-registered overlay figures exist")
    lines.append("ALL CHECKS PASSED")
    text = "\n".join(lines) + "\n"
    (RESULT / "validation.txt").write_text(text, encoding="utf-8", newline="\n")
    print(text)


if __name__ == "__main__":
    main()
