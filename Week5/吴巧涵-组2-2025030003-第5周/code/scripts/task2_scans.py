#!/usr/bin/env python3
"""Task 2: extract real /scan, /odom and /tf data, pair time, and select 0.30 m keyframes."""
import argparse
import csv
import json
import math
from pathlib import Path

import numpy as np
from rosbags.rosbag1 import Reader
from rosbags.typesys import Stores, get_typestore
from rosbags.typesys.msg import get_types_from_msg

from common import (
    KEYFRAME_THRESHOLD_M,
    PAIR_MAX_DT_NS,
    TASK2_DIR,
    TF_MAX_AGE_NS,
    yaw_from_quaternion,
)


def stamp_ns(stamp):
    return int(stamp.sec) * 1_000_000_000 + int(stamp.nanosec)


def ns_float(value):
    return f"{value / 1e9:.9f}"


def normalize_frame(name):
    return name.lstrip("/")


def load_bag(bag_path):
    store = get_typestore(Stores.ROS1_NOETIC)
    store.register(get_types_from_msg("geometry_msgs/TransformStamped[] transforms", "tf2_msgs/msg/TFMessage"))
    reader = Reader(Path(bag_path))
    reader.open()
    bag_start = int(reader.start_time)
    bag_end = int(reader.end_time)
    topics = [
        {
            "topic": connection.topic,
            "msgtype": connection.msgtype,
            "count": connection.msgcount,
            "caller": getattr(connection.ext, "callerid", ""),
            "latching": bool(getattr(connection.ext, "latching", False)),
        }
        for connection in reader.connections
    ]
    scans = []
    odoms = []
    tf_static = []
    tf_laser = []
    tf_other = []
    for connection in reader.connections:
        for _, bag_ts, raw in reader.messages(connections=[connection]):
            msg = store.deserialize_ros1(raw, connection.msgtype)
            if connection.topic == "/scan":
                header = msg.header
                scan_stamp = stamp_ns(header.stamp)
                ranges = np.asarray(msg.ranges, dtype=np.float32)
                finite = np.isfinite(ranges)
                in_range = finite & (ranges >= float(msg.range_min)) & (ranges <= float(msg.range_max))
                scans.append({
                    "seq": int(header.seq),
                    "stamp_ns": scan_stamp,
                    "bag_ts_ns": int(bag_ts),
                    "frame_id": normalize_frame(header.frame_id),
                    "angle_min": float(msg.angle_min),
                    "angle_increment": float(msg.angle_increment),
                    "angle_max": float(msg.angle_max),
                    "range_min": float(msg.range_min),
                    "range_max": float(msg.range_max),
                    "ranges": ranges,
                    "finite": finite,
                    "in_range": in_range,
                })
            elif connection.topic == "/odom":
                header = msg.header
                q = msg.pose.pose.orientation
                odoms.append({
                    "stamp_ns": stamp_ns(header.stamp),
                    "bag_ts_ns": int(bag_ts),
                    "frame_id": normalize_frame(header.frame_id),
                    "child_frame_id": normalize_frame(msg.child_frame_id),
                    "x": float(msg.pose.pose.position.x),
                    "y": float(msg.pose.pose.position.y),
                    "yaw": yaw_from_quaternion(q.x, q.y, q.z, q.w),
                    "qx": float(q.x), "qy": float(q.y), "qz": float(q.z), "qw": float(q.w),
                    "source_topic": "/odom",
                })
            elif connection.topic == "/tf_static":
                for tr in msg.transforms:
                    header = tr.header
                    tf = tr.transform
                    tf_static.append({
                        "stamp_ns": stamp_ns(header.stamp),
                        "bag_ts_ns": int(bag_ts),
                        "parent_frame": normalize_frame(header.frame_id),
                        "child_frame": normalize_frame(tr.child_frame_id),
                        "tx": float(tf.translation.x), "ty": float(tf.translation.y), "tz": float(tf.translation.z),
                        "qx": float(tf.rotation.x), "qy": float(tf.rotation.y),
                        "qz": float(tf.rotation.z), "qw": float(tf.rotation.w),
                        "caller": getattr(connection.ext, "callerid", ""),
                    })
            elif connection.topic == "/tf":
                for tr in msg.transforms:
                    header = tr.header
                    tf = tr.transform
                    item = {
                        "stamp_ns": stamp_ns(header.stamp),
                        "bag_ts_ns": int(bag_ts),
                        "parent_frame": normalize_frame(header.frame_id),
                        "child_frame": normalize_frame(tr.child_frame_id),
                        "tx": float(tf.translation.x), "ty": float(tf.translation.y), "tz": float(tf.translation.z),
                        "qx": float(tf.rotation.x), "qy": float(tf.rotation.y),
                        "qz": float(tf.rotation.z), "qw": float(tf.rotation.w),
                        "caller": getattr(connection.ext, "callerid", ""),
                    }
                    if item["parent_frame"] == "base_link" and item["child_frame"] == "laser_frame":
                        item["yaw"] = yaw_from_quaternion(item["qx"], item["qy"], item["qz"], item["qw"])
                        tf_laser.append(item)
                    else:
                        tf_other.append(item)
    reader.close()
    return {
        "bag_path": str(Path(bag_path).name),
        "bag_start_ns": bag_start,
        "bag_end_ns": bag_end,
        "topics": topics,
        "scans": scans,
        "odoms": odoms,
        "tf_static": tf_static,
        "tf_laser": tf_laser,
        "tf_other": tf_other,
    }


def choose_odom(scan_stamp, odom_stamps):
    """Nearest odom by absolute time; equal distance chooses the earlier stamp."""
    idx = int(np.searchsorted(odom_stamps, scan_stamp))
    candidates = [i for i in (idx - 1, idx) if 0 <= i < len(odom_stamps)]
    best = min(candidates, key=lambda i: (abs(int(odom_stamps[i]) - scan_stamp), int(odom_stamps[i])))
    best_abs = abs(int(odom_stamps[best]) - scan_stamp)
    tie = sum(1 for i in candidates if abs(int(odom_stamps[i]) - scan_stamp) == best_abs) > 1
    return best, tie


def latest_tf_at(scan_stamp, tf_stamps):
    idx = int(np.searchsorted(tf_stamps, scan_stamp, side="right")) - 1
    if idx < 0:
        return None, None
    age = scan_stamp - int(tf_stamps[idx])
    return idx, age


def write_csv(path, rows, fieldnames=None):
    path.parent.mkdir(parents=True, exist_ok=True)
    if not rows:
        return
    if fieldnames is None:
        fieldnames = list(rows[0].keys())
    with open(path, "w", newline="", encoding="utf-8") as handle:
        writer = csv.DictWriter(handle, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(rows)
    print("wrote", path, "rows", len(rows))


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--bag", required=True, help="Path to week5_laser.bag (not uploaded to the repo).")
    args = parser.parse_args()
    data = load_bag(args.bag)
    bag_start = data["bag_start_ns"]
    scans = data["scans"]
    odoms = data["odoms"]
    tf_laser = data["tf_laser"]
    odom_stamps = np.asarray([o["stamp_ns"] for o in odoms], dtype=np.int64)
    tf_stamps = np.asarray([t["stamp_ns"] for t in tf_laser], dtype=np.int64)
    # The scene has no useful data-return frame before this count; every valid scan still has >400 returns.
    frame_log = []
    keyframes = []
    keyframe_points = []
    raw_scan_rows = []
    extrinsics_rows = []
    recompute_row = None
    last_kept = None
    keyframe_counter = 0
    pair_tie_count = 0
    missing_tf = []
    keyframe_by_seq = {}
    for scan in scans:
        scan_stamp = scan["stamp_ns"]
        scan_rel_s = (scan_stamp - bag_start) / 1e9
        scan_bag_rel_s = (scan["bag_ts_ns"] - bag_start) / 1e9
        odom_idx, tie = choose_odom(scan_stamp, odom_stamps)
        if tie:
            pair_tie_count += 1
        odom = odoms[odom_idx]
        dt_ns = int(odom["stamp_ns"]) - scan_stamp
        valid_beams = int(scan["in_range"].sum())
        total_beams = int(scan["ranges"].size)
        tf_idx, tf_age_ns = latest_tf_at(scan_stamp, tf_stamps)
        tf = tf_laser[tf_idx] if tf_idx is not None else None
        if tf is None or tf_age_ns > TF_MAX_AGE_NS:
            tf_ok = False
        else:
            tf_ok = True
        valid_ok = valid_beams > 0
        pair_ok = abs(dt_ns) <= PAIR_MAX_DT_NS
        reason = ""
        decision = "skip"
        keyframe_id = ""
        reference_id = ""
        displacement = ""
        if not valid_ok:
            reason = "no_valid_beams"
        elif not pair_ok:
            reason = "pair_timeout_gt_100ms"
        elif not tf_ok:
            if tf is None:
                reason = "missing_laser_tf_at_scan_time"
                missing_tf.append(scan["seq"])
            else:
                reason = "laser_tf_stale_gt_100ms"
        elif last_kept is None:
            keyframe_counter += 1
            keyframe_id = f"K{keyframe_counter:03d}"
            decision = "keep"
            reason = "first_valid_frame"
        else:
            disp = math.hypot(odom["x"] - last_kept["x"], odom["y"] - last_kept["y"])
            reference_id = last_kept["keyframe_id"]
            displacement = f"{disp:.9f}"
            if disp >= KEYFRAME_THRESHOLD_M:
                keyframe_counter += 1
                keyframe_id = f"K{keyframe_counter:03d}"
                decision = "keep"
                reason = "displacement_ge_0.30m"
            else:
                reason = "displacement_lt_0.30m"
        frame_row = {
            "scan_seq": scan["seq"],
            "scan_stamp_ns": scan_stamp,
            "scan_rel_s": f"{scan_rel_s:.9f}",
            "scan_record_rel_s": f"{scan_bag_rel_s:.9f}",
            "scan_frame": scan["frame_id"],
            "odom_stamp_ns": odom["stamp_ns"],
            "odom_rel_s": f"{(odom['stamp_ns'] - bag_start) / 1e9:.9f}",
            "odom_minus_scan_ms": f"{dt_ns / 1e6:.6f}",
            "dt_ms": f"{abs(dt_ns) / 1e6:.6f}",
            "odom_frame": odom["frame_id"],
            "odom_child_frame": odom["child_frame_id"],
            "odom_x_m": f"{odom['x']:.9f}",
            "odom_y_m": f"{odom['y']:.9f}",
            "odom_yaw_rad": f"{odom['yaw']:.12f}",
            "total_beams": total_beams,
            "valid_beams": valid_beams,
            "invalid_beams": total_beams - valid_beams,
            "laser_tf_stamp_ns": tf["stamp_ns"] if tf is not None else "",
            "laser_tf_dt_ms": f"{tf_age_ns / 1e6:.6f}" if tf is not None else "",
            "keyframe_id": keyframe_id,
            "reference_keyframe_id": reference_id,
            "displacement_m": displacement,
            "decision": decision,
            "reason": reason,
        }
        frame_log.append(frame_row)
        if decision == "keep":
            keyframe = {
                "keyframe_id": keyframe_id,
                "scan_seq": scan["seq"],
                "scan_stamp_ns": scan["stamp_ns"],
                "scan_rel_s": f"{scan_rel_s:.9f}",
                "scan_record_rel_s": f"{scan_bag_rel_s:.9f}",
                "scan_frame": scan["frame_id"],
                "angle_min_rad": f"{scan['angle_min']:.12f}",
                "angle_increment_rad": f"{scan['angle_increment']:.12f}",
                "range_min_m": f"{scan['range_min']:.9f}",
                "range_max_m": f"{scan['range_max']:.9f}",
                "odom_stamp_ns": odom["stamp_ns"],
                "odom_rel_s": f"{(odom['stamp_ns'] - bag_start) / 1e9:.9f}",
                "odom_minus_scan_ms": f"{dt_ns / 1e6:.6f}",
                "dt_ms": f"{abs(dt_ns) / 1e6:.6f}",
                "odom_frame": odom["frame_id"],
                "odom_child_frame": odom["child_frame_id"],
                "body_frame": "base_link",
                "x_m": f"{odom['x']:.9f}",
                "y_m": f"{odom['y']:.9f}",
                "yaw_rad": f"{odom['yaw']:.12f}",
                "total_beams": total_beams,
                "valid_beams": valid_beams,
                "invalid_beams": total_beams - valid_beams,
                "reference_keyframe_id": reference_id,
                "displacement_m": displacement,
                "laser_tf_stamp_ns": tf["stamp_ns"],
                "laser_tf_dt_ms": f"{tf_age_ns / 1e6:.6f}",
                "parent_frame": tf["parent_frame"],
                "child_frame": tf["child_frame"],
                "tx_m": f"{tf['tx']:.9f}", "ty_m": f"{tf['ty']:.9f}", "tz_m": f"{tf['tz']:.9f}",
                "qx": f"{tf['qx']:.12f}", "qy": f"{tf['qy']:.12f}",
                "qz": f"{tf['qz']:.12f}", "qw": f"{tf['qw']:.12f}",
                "laser_yaw_rad": f"{tf['yaw']:.12f}",
            }
            keyframes.append(keyframe)
            keyframe_by_seq[scan["seq"]] = keyframe
            extrinsics_rows.append({
                "keyframe_id": keyframe_id,
                "scan_seq": scan["seq"],
                "scan_stamp_ns": scan["stamp_ns"],
                "tf_stamp_ns": tf["stamp_ns"],
                "tf_dt_ms": f"{tf_age_ns / 1e6:.6f}",
                "parent_frame": tf["parent_frame"],
                "child_frame": tf["child_frame"],
                "tx_m": f"{tf['tx']:.9f}", "ty_m": f"{tf['ty']:.9f}", "tz_m": f"{tf['tz']:.9f}",
                "qx": f"{tf['qx']:.12f}", "qy": f"{tf['qy']:.12f}",
                "qz": f"{tf['qz']:.12f}", "qw": f"{tf['qw']:.12f}",
                "laser_yaw_rad": f"{tf['yaw']:.12f}",
            })
            # Save every beam of every retained scan so the raw scan is re-readable.
            for beam_index, (rng, finite, in_range) in enumerate(zip(scan["ranges"], scan["finite"], scan["in_range"])):
                raw_scan_rows.append({
                    "keyframe_id": keyframe_id,
                    "scan_seq": scan["seq"],
                    "beam_index": beam_index,
                    "beam_angle_rad": f"{scan['angle_min'] + beam_index * scan['angle_increment']:.12f}",
                    "range_m": f"{float(rng):.9f}",
                    "is_finite": int(bool(finite)),
                    "in_range": int(bool(in_range)),
                })
            valid_indices = np.flatnonzero(scan["in_range"])
            c = math.cos(tf["yaw"]); s = math.sin(tf["yaw"])
            for beam_index in valid_indices:
                beam_angle = scan["angle_min"] + float(beam_index) * scan["angle_increment"]
                rng = float(scan["ranges"][beam_index])
                hit_laser_x = rng * math.cos(beam_angle)
                hit_laser_y = rng * math.sin(beam_angle)
                hit_base_x = tf["tx"] + c * hit_laser_x - s * hit_laser_y
                hit_base_y = tf["ty"] + s * hit_laser_x + c * hit_laser_y
                python_index = int(beam_index)
                keyframe_points.append({
                    "keyframe_id": keyframe_id,
                    "scan_seq": scan["seq"],
                    "scan_stamp_ns": scan["stamp_ns"],
                    "odom_stamp_ns": odom["stamp_ns"],
                    "odom_minus_scan_ms": f"{dt_ns / 1e6:.6f}",
                    "dt_ms": f"{abs(dt_ns) / 1e6:.6f}",
                    "beam_index": python_index,
                    "beam_angle_rad": f"{beam_angle:.12f}",
                    "range_m": f"{rng:.9f}",
                    "origin_base_x_m": f"{tf['tx']:.9f}",
                    "origin_base_y_m": f"{tf['ty']:.9f}",
                    "hit_laser_x_m": f"{hit_laser_x:.9f}",
                    "hit_laser_y_m": f"{hit_laser_y:.9f}",
                    "hit_base_x_m": f"{hit_base_x:.9f}",
                    "hit_base_y_m": f"{hit_base_y:.9f}",
                })
                if recompute_row is None and keyframe_id == "K001" and python_index == 500:
                    recompute_row = {
                        "keyframe_id": keyframe_id,
                        "scan_seq": scan["seq"],
                        "beam_index": python_index,
                        "beam_angle_rad": f"{beam_angle:.12f}",
                        "range_m": f"{rng:.9f}",
                        "origin_base_x_m": f"{tf['tx']:.9f}",
                        "origin_base_y_m": f"{tf['ty']:.9f}",
                        "hit_laser_x_m": f"{hit_laser_x:.9f}",
                        "hit_laser_y_m": f"{hit_laser_y:.9f}",
                        "hit_base_x_m": f"{hit_base_x:.9f}",
                        "hit_base_y_m": f"{hit_base_y:.9f}",
                    }
            last_kept = {"x": odom["x"], "y": odom["y"], "keyframe_id": keyframe_id}
    # Recompute example fallback in case beam 500 is not valid in K001.
    if recompute_row is None and keyframe_points:
        first = keyframe_points[0]
        recompute_row = {k: first[k] for k in [
            "keyframe_id", "scan_seq", "beam_index", "beam_angle_rad", "range_m",
            "origin_base_x_m", "origin_base_y_m", "hit_laser_x_m", "hit_laser_y_m",
            "hit_base_x_m", "hit_base_y_m",
        ]}
    TASK2_DIR.mkdir(parents=True, exist_ok=True)
    write_csv(TASK2_DIR / "task2_frame_log.csv", frame_log)
    write_csv(TASK2_DIR / "task2_keyframes.csv", keyframes)
    write_csv(TASK2_DIR / "task2_extrinsics.csv", extrinsics_rows)
    write_csv(TASK2_DIR / "task2_points.csv", keyframe_points)
    write_csv(TASK2_DIR / "task2_raw_scans.csv", raw_scan_rows)
    write_csv(TASK2_DIR / "task2_recompute_example.csv", [recompute_row] if recompute_row else [])
    static_rows = []
    for t in sorted(data["tf_static"], key=lambda x: (x["parent_frame"], x["child_frame"], x["stamp_ns"])):
        static_rows.append({
            "stamp_ns": t["stamp_ns"], "bag_ts_ns": t["bag_ts_ns"],
            "parent_frame": t["parent_frame"], "child_frame": t["child_frame"],
            "tx_m": f"{t['tx']:.9f}", "ty_m": f"{t['ty']:.9f}", "tz_m": f"{t['tz']:.9f}",
            "qx": f"{t['qx']:.12f}", "qy": f"{t['qy']:.12f}",
            "qz": f"{t['qz']:.12f}", "qw": f"{t['qw']:.12f}",
            "caller": t["caller"],
        })
    write_csv(TASK2_DIR / "task2_tf_static.csv", static_rows)
    # Dynamic-chain summary and bag metadata.
    other_counts = {}
    for t in data["tf_other"]:
        key = f"{t['parent_frame']}->{t['child_frame']}"
        other_counts[key] = other_counts.get(key, 0) + 1
    laser_unique = sorted({
        (round(t["tx"], 9), round(t["ty"], 9), round(t["tz"], 9),
         round(t["qx"], 12), round(t["qy"], 12), round(t["qz"], 12), round(t["qw"], 12))
        for t in tf_laser
    })
    early = [k for k in keyframes if float(k["scan_rel_s"]) <= 10.0]
    late = [k for k in keyframes if float(k["scan_rel_s"]) >= 49.0]
    revisit_rows = []
    for a in early:
        if not late:
            continue
        b = min(late, key=lambda q: math.hypot(float(q["x_m"]) - float(a["x_m"]), float(q["y_m"]) - float(a["y_m"])))
        revisit_rows.append({
            "early_keyframe_id": a["keyframe_id"],
            "early_scan_rel_s": a["scan_rel_s"],
            "late_keyframe_id": b["keyframe_id"],
            "late_scan_rel_s": b["scan_rel_s"],
            "position_distance_m": f"{math.hypot(float(b['x_m']) - float(a['x_m']), float(b['y_m']) - float(a['y_m'])):.6f}",
        })
    write_csv(TASK2_DIR / "task2_revisit_nearest.csv", revisit_rows)
    valid_scan_stamps = [s["stamp_ns"] for s in scans if s["in_range"].any()]
    valid_processing = [f for f in frame_log if f["valid_beams"] > 0 and abs(float(f["dt_ms"])) <= 100.0 and (f["laser_tf_stamp_ns"] != "")]
    metadata = {
        "bag_file": data["bag_path"],
        "bag_start_ns": data["bag_start_ns"],
        "bag_end_ns": data["bag_end_ns"],
        "bag_duration_s": f"{(data['bag_end_ns'] - data['bag_start_ns']) / 1e9:.9f}",
        "topics": data["topics"],
        "scan": {
            "count": len(scans),
            "first_scan_stamp_ns": scans[0]["stamp_ns"],
            "last_scan_stamp_ns": scans[-1]["stamp_ns"],
            "first_scan_rel_s": f"{(scans[0]['stamp_ns'] - bag_start) / 1e9:.9f}",
            "last_scan_rel_s": f"{(scans[-1]['stamp_ns'] - bag_start) / 1e9:.9f}",
            "frame_id": scans[0]["frame_id"],
            "angle_min": scans[0]["angle_min"],
            "angle_max": scans[0]["angle_max"],
            "angle_increment": scans[0]["angle_increment"],
            "range_min": scans[0]["range_min"],
            "range_max": scans[0]["range_max"],
            "beams": int(scans[0]["ranges"].size),
            "valid_beams_min": min(int(s["in_range"].sum()) for s in scans),
            "valid_beams_max": max(int(s["in_range"].sum()) for s in scans),
        },
        "odom": {
            "count": len(odoms),
            "frame_id": odoms[0]["frame_id"],
            "child_frame_id": odoms[0]["child_frame_id"],
            "first_stamp_ns": odoms[0]["stamp_ns"],
            "last_stamp_ns": odoms[-1]["stamp_ns"],
            "max_abs_pair_dt_ms": max(abs(float(f["dt_ms"])) for f in frame_log),
        },
        "dynamic_tf": {
            "laser_parent_child": "base_link->laser_frame",
            "laser_count": len(tf_laser),
            "laser_first_stamp_ns": tf_laser[0]["stamp_ns"],
            "laser_last_stamp_ns": tf_laser[-1]["stamp_ns"],
            "laser_unique_2d_extrinsics": laser_unique,
            "other_chains_counts": other_counts,
        },
        "static_tf": [
            {"parent_frame": t["parent_frame"], "child_frame": t["child_frame"], "caller": t["caller"]}
            for t in data["tf_static"]
        ],
        "keyframe_selection": {
            "first_valid_scan_seq": keyframes[0]["scan_seq"],
            "first_valid_scan_rel_s": keyframes[0]["scan_rel_s"],
            "last_keyframe_scan_rel_s": keyframes[-1]["scan_rel_s"],
            "threshold_m": KEYFRAME_THRESHOLD_M,
            "pair_max_dt_ms": 100,
            "tf_lookup_max_age_ms": 100,
            "keyframes": len(keyframes),
            "candidate_pairs": max(0, len(keyframes) - 1),
            "missing_laser_tf_scan_seqs": missing_tf,
            "pair_tie_count": pair_tie_count,
            "valid_processing_period_s": [
                float(valid_processing[0]["scan_rel_s"]), float(valid_processing[-1]["scan_rel_s"])
            ] if valid_processing else None,
            "revisit_windows_s": [[0.0, 10.0], [49.0, 58.2]],
        },
    }
    (TASK2_DIR / "task2_metadata.json").write_text(json.dumps(metadata, ensure_ascii=False, indent=2), encoding="utf-8")
    print("wrote", TASK2_DIR / "task2_metadata.json")
    summary = [
        "Week5 Task2 real-scan summary",
        f"bag: {data['bag_path']}",
        f"bag record interval: 0.000000000 - {(data['bag_end_ns'] - bag_start) / 1e9:.9f} s",
        f"scans: {len(scans)}; odom: {len(odoms)}; laser TF messages: {len(tf_laser)}; static TF entries: {len(data['tf_static'])}",
        f"scan frame: {scans[0]['frame_id']}; odom frame: {odoms[0]['frame_id']} -> {odoms[0]['child_frame_id']}; body frame: base_link",
        f"laser TF at scan time missing for: {missing_tf}",
        f"keyframes: {len(keyframes)}; candidate pairs: {len(keyframes) - 1}",
        f"first valid scan: seq={keyframes[0]['scan_seq']} rel_s={keyframes[0]['scan_rel_s']}",
        f"last keyframe: {keyframes[-1]['keyframe_id']} seq={keyframes[-1]['scan_seq']} rel_s={keyframes[-1]['scan_rel_s']}",
        f"valid processing period: {metadata['keyframe_selection']['valid_processing_period_s']} s",
        f"pair ties: {pair_tie_count}; max |scan-odom dt|: {metadata['odom']['max_abs_pair_dt_ms']:.6f} ms",
        f"selected keyframes: {[k['keyframe_id'] for k in keyframes]}",
        "collection: collector/site left blank per teacher reply; revisit windows: 0-10 s and 49-58.2 s",
    ]
    (TASK2_DIR / "task2_summary.txt").write_text("\n".join(summary) + "\n", encoding="utf-8")
    print("\n".join(summary))


if __name__ == "__main__":
    main()
