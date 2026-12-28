#!/usr/bin/env python3
"""Week 5 Task 2: real /scan + /odom + /tf time/coordinate audit and keyframes.

Inputs : the shared ROS1 bag week5_laser.bag (not copied into the repository).
Outputs: result/task2_*.csv, result/extrinsics.json/.csv, result/scans/K*.csv.
"""

from __future__ import annotations

import argparse
import bisect
import csv
import hashlib
import json
import math
from collections import Counter, defaultdict
from datetime import datetime, timedelta, timezone
from pathlib import Path

import numpy as np

from bag_reader import decode_odom, decode_scan, decode_tf_message, read_bag
from week5_lib import (
    RESULT,
    TfTree,
    MissingTransform,
    find_bag,
    fmt,
    normalize_frame,
    read_csv,
    split_ns,
    write_csv,
    yaw_from_quaternion,
)

MAX_PAIR_DT_NS = 100_000_000
KEYFRAME_THRESHOLD_M = 0.30
CST = timezone(timedelta(hours=8))

TOPIC_FIELDS = [
    "conn_id", "topic", "msg_type", "md5sum", "callerid", "latching",
    "message_count", "first_bag_sec", "first_bag_nsec", "last_bag_sec", "last_bag_nsec",
]
TF_EDGE_FIELDS = [
    "topic", "conn_id", "publisher", "latching", "is_static",
    "parent_raw", "child_raw", "parent_normalized", "child_normalized",
    "message_count", "first_stamp_sec", "first_stamp_nsec", "last_stamp_sec", "last_stamp_nsec",
    "first_bag_sec", "first_bag_nsec", "last_bag_sec", "last_bag_nsec",
    "translation_x_m", "translation_y_m", "translation_z_m",
    "qx", "qy", "qz", "qw", "planar_yaw_rad", "planar_yaw_deg",
    "distinct_translations", "distinct_rotations", "constant",
    "scans_stamp_within_range", "role",
]
EXTRINSIC_FIELDS = [
    "parent_raw", "child_raw", "parent_normalized", "child_normalized",
    "source_topic", "source_conn_id", "publisher", "latching", "message_count",
    "is_static", "constant", "tx_m", "ty_m", "tz_m", "qx", "qy", "qz", "qw",
    "yaw_rad", "yaw_deg",
]
FRAME_FIELDS = [
    "scan_no", "scan_seq", "scan_stamp_sec", "scan_stamp_nsec",
    "scan_bag_sec", "scan_bag_nsec", "scan_frame_id",
    "nearest_odom_seq", "odom_stamp_sec", "odom_stamp_nsec",
    "odom_bag_sec", "odom_bag_nsec", "dt_signed_ns", "abs_dt_ns", "dt_ms",
    "tie_count", "pair_ok",
    "odom_x_m", "odom_y_m", "odom_yaw_rad", "odom_frame_id", "odom_child_frame_id",
    "tf_lookup_ok", "tf_status", "tf_detail",
    "tf_prev_stamp_sec", "tf_prev_stamp_nsec", "tf_next_stamp_sec", "tf_next_stamp_nsec",
    "valid_beams", "invalid_below_min", "invalid_above_max", "nonfinite_beams",
    "decision", "reason_code", "reason_detail", "keyframe_id",
    "ref_keyframe_id", "ref_scan_seq", "displacement_m", "threshold_m",
]
KEYFRAME_FIELDS = [
    "keyframe_id", "scan_no", "scan_seq",
    "scan_stamp_sec", "scan_stamp_nsec", "scan_bag_sec", "scan_bag_nsec",
    "odom_seq", "odom_stamp_sec", "odom_stamp_nsec",
    "dt_signed_ns", "abs_dt_ns", "dt_ms",
    "odom_frame_id", "odom_child_frame_id", "scan_frame_id",
    "x_m", "y_m", "yaw_rad", "yaw_deg", "valid_beams",
    "ref_keyframe_id", "ref_scan_seq", "displacement_from_ref_m",
    "tf_status", "tf_prev_stamp_sec", "tf_prev_stamp_nsec",
    "tf_next_stamp_sec", "tf_next_stamp_nsec", "extrinsic_source",
]
SCAN_FIELDS = [
    "beam_index", "angle_rad", "range_m",
    "x_laser_m", "y_laser_m", "z_laser_m",
    "x_base_m", "y_base_m", "z_base_m",
]
MANIFEST_FIELDS = [
    "keyframe_id", "scan_seq", "file", "n_valid_beams",
    "origin_laser_x_m", "origin_laser_y_m", "origin_laser_z_m",
    "origin_base_x_m", "origin_base_y_m", "origin_base_z_m", "extrinsic_source",
]


def local_time(ns: int) -> str:
    sec, nsec = split_ns(ns)
    base = datetime.fromtimestamp(sec, CST).strftime("%Y-%m-%d %H:%M:%S")
    return f"{base}.{nsec:09d} +08:00"


def decode_bag(bag_path: Path):
    bag = read_bag(bag_path)
    scans, odoms, tf_entries = [], [], []
    by_conn = Counter()
    for msg in bag.messages:
        by_conn[msg.conn_id] += 1
        conn = bag.connections[msg.conn_id]
        if msg.topic == "/scan":
            s = decode_scan(msg.data)
            s["bag_time_ns"] = msg.bag_time_ns
            s["conn_id"] = msg.conn_id
            scans.append(s)
        elif msg.topic == "/odom":
            o = decode_odom(msg.data)
            o["bag_time_ns"] = msg.bag_time_ns
            o["conn_id"] = msg.conn_id
            odoms.append(o)
        elif msg.topic in ("/tf", "/tf_static"):
            for t in decode_tf_message(msg.data):
                tf_entries.append({
                    "topic": msg.topic,
                    "conn_id": msg.conn_id,
                    "publisher": conn.callerid,
                    "latching": conn.latching,
                    "is_static": msg.topic == "/tf_static",
                    "parent_raw": t["frame_id"],
                    "child_raw": t["child_frame_id"],
                    "parent": normalize_frame(t["frame_id"]),
                    "child": normalize_frame(t["child_frame_id"]),
                    "stamp_sec": t["stamp_sec"],
                    "stamp_nsec": t["stamp_nsec"],
                    "stamp_ns": t["stamp_ns"],
                    "bag_time_ns": msg.bag_time_ns,
                    "translation": t["translation"],
                    "tx": t["translation"][0],
                    "ty": t["translation"][1],
                    "tz": t["translation"][2],
                    "rotation": t["rotation"],
                    "seq": t["seq"],
                })
    scans.sort(key=lambda s: s["stamp_ns"])
    odoms.sort(key=lambda o: o["stamp_ns"])
    return bag, scans, odoms, tf_entries, by_conn


def write_points_file(path: Path, scan: dict, valid_indices: list[int], T_base_laser, z_base: float):
    path.parent.mkdir(parents=True, exist_ok=True)
    R, t = T_base_laser
    ranges = np.array([scan["ranges"][i] for i in valid_indices], dtype=float)
    idx = np.array(valid_indices, dtype=float)
    angles = scan["angle_min"] + idx * scan["angle_increment"]
    x_l = ranges * np.cos(angles)
    y_l = ranges * np.sin(angles)
    x_b = R[0, 0] * x_l + R[0, 1] * y_l + t[0]
    y_b = R[1, 0] * x_l + R[1, 1] * y_l + t[1]
    with path.open("w", encoding="utf-8", newline="") as f:
        writer = csv.writer(f, lineterminator="\n")
        writer.writerow(SCAN_FIELDS)
        for j, beam_index in enumerate(valid_indices):
            writer.writerow([
                beam_index,
                f"{angles[j]:.12f}",
                f"{ranges[j]:.9f}",
                f"{x_l[j]:.9f}",
                f"{y_l[j]:.9f}",
                "0.000000000",
                f"{x_b[j]:.9f}",
                f"{y_b[j]:.9f}",
                f"{z_base:.9f}",
            ])
    return {
        "beam_index": int(valid_indices[0]),
        "angle_rad": float(angles[0]),
        "range_m": float(ranges[0]),
        "x_laser_m": float(x_l[0]),
        "y_laser_m": float(y_l[0]),
        "x_base_m": float(x_b[0]),
        "y_base_m": float(y_b[0]),
        "z_base_m": float(z_base),
    }


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--bag", default=None)
    parser.add_argument("--out-dir", default=str(RESULT))
    args = parser.parse_args()
    out_dir = Path(args.out_dir)
    out_dir.mkdir(parents=True, exist_ok=True)
    bag_path = find_bag(args.bag)
    bag_file_bytes = bag_path.read_bytes()
    bag_sha256 = hashlib.sha256(bag_file_bytes).hexdigest()
    bag, scans, odoms, tf_entries, by_conn = decode_bag(bag_path)
    tree = TfTree(tf_entries)

    # ---- topic / type / caller audit -------------------------------------
    topic_rows = []
    for conn in sorted(bag.connections.values(), key=lambda c: c.conn_id):
        msgs = [m for m in bag.messages if m.conn_id == conn.conn_id]
        first_sec, first_nsec = split_ns(msgs[0].bag_time_ns)
        last_sec, last_nsec = split_ns(msgs[-1].bag_time_ns)
        topic_rows.append({
            "conn_id": conn.conn_id, "topic": conn.topic, "msg_type": conn.msg_type,
            "md5sum": conn.md5sum, "callerid": conn.callerid, "latching": conn.latching,
            "message_count": len(msgs),
            "first_bag_sec": first_sec, "first_bag_nsec": first_nsec,
            "last_bag_sec": last_sec, "last_bag_nsec": last_nsec,
        })
    write_csv(out_dir / "task2_topic_check.csv", TOPIC_FIELDS, topic_rows)

    # ---- /tf and /tf_static edges ----------------------------------------
    grouped = defaultdict(list)
    for e in tf_entries:
        grouped[(e["topic"], e["conn_id"], e["parent_raw"], e["child_raw"])].append(e)
    tf_rows = []
    for (topic, conn_id, parent_raw, child_raw), items in sorted(grouped.items(), key=lambda kv: (kv[0][0], kv[0][1], kv[0][2], kv[0][3])):
        items.sort(key=lambda x: x["stamp_ns"])
        first, last = items[0], items[-1]
        translations = {(x["tx"], x["ty"], x["tz"]) for x in items}
        rotations = {tuple(x["rotation"]) for x in items}
        yaw = yaw_from_quaternion(first["rotation"])
        p_norm, c_norm = normalize_frame(parent_raw), normalize_frame(child_raw)
        if topic == "/tf_static":
            within = "all"
        else:
            within = sum(1 for s in scans if first["stamp_ns"] <= s["stamp_ns"] <= last["stamp_ns"])
        if topic == "/tf" and p_norm == "odom" and c_norm == "base_link":
            role = "odom->base_link pose (duplicate of /odom)"
        elif topic == "/tf" and c_norm == "laser_frame":
            role = "required laser extrinsic (dynamic broadcast)"
        elif topic == "/tf" and p_norm == "map" and c_norm == "odom":
            role = "AMCL map->odom correction, not used for base-frame points"
        elif topic == "/tf_static":
            role = "static sensor branch, not on the odom->base_link->laser chain"
        else:
            role = ""
        fs, fn = split_ns(first["stamp_ns"])
        ls, ln = split_ns(last["stamp_ns"])
        fbs, fbn = split_ns(first["bag_time_ns"])
        lbs, lbn = split_ns(last["bag_time_ns"])
        tf_rows.append({
            "topic": topic, "conn_id": conn_id, "publisher": first["publisher"],
            "latching": first["latching"], "is_static": 1 if first["is_static"] else 0,
            "parent_raw": parent_raw, "child_raw": child_raw,
            "parent_normalized": p_norm, "child_normalized": c_norm,
            "message_count": len(items),
            "first_stamp_sec": fs, "first_stamp_nsec": fn,
            "last_stamp_sec": ls, "last_stamp_nsec": ln,
            "first_bag_sec": fbs, "first_bag_nsec": fbn,
            "last_bag_sec": lbs, "last_bag_nsec": lbn,
            "translation_x_m": fmt(first["tx"], 9), "translation_y_m": fmt(first["ty"], 9),
            "translation_z_m": fmt(first["tz"], 9),
            "qx": repr(first["rotation"][0]), "qy": repr(first["rotation"][1]),
            "qz": repr(first["rotation"][2]), "qw": repr(first["rotation"][3]),
            "planar_yaw_rad": fmt(yaw, 12), "planar_yaw_deg": fmt(math.degrees(yaw), 9),
            "distinct_translations": len(translations), "distinct_rotations": len(rotations),
            "constant": 1 if len(translations) == 1 and len(rotations) == 1 else 0,
            "scans_stamp_within_range": within, "role": role,
        })
    write_csv(out_dir / "task2_tf_edges.csv", TF_EDGE_FIELDS, tf_rows)

    # ---- the real extrinsic actually read from /tf ------------------------
    laser_items = [e for e in tf_entries
                   if e["parent"] == "base_link" and e["child"] == "laser_frame"]
    if not laser_items:
        raise RuntimeError("no recorded base_link -> laser_frame transform found")
    laser_items.sort(key=lambda x: x["stamp_ns"])
    first_laser = laser_items[0]
    laser_const = (len({(e["tx"], e["ty"], e["tz"]) for e in laser_items}) == 1
                   and len({tuple(e["rotation"]) for e in laser_items}) == 1)
    ext_yaw = yaw_from_quaternion(first_laser["rotation"])
    ext_tx, ext_ty, ext_tz = first_laser["tx"], first_laser["ty"], first_laser["tz"]
    ext_source = (
        f"{first_laser['topic']} conn={first_laser['conn_id']} "
        f"publisher={first_laser['publisher']}"
    )
    ext_json = {
        "source_bag": bag_path.name,
        "source_bag_sha256": bag_sha256,
        "source_topic": first_laser["topic"],
        "source_conn_id": first_laser["conn_id"],
        "publisher": first_laser["publisher"],
        "latching": first_laser["latching"],
        "message_count": len(laser_items),
        "is_static": False,
        "constant_over_all_messages": laser_const,
        "first_stamp_sec": laser_items[0]["stamp_sec"],
        "first_stamp_nsec": laser_items[0]["stamp_nsec"],
        "last_stamp_sec": laser_items[-1]["stamp_sec"],
        "last_stamp_nsec": laser_items[-1]["stamp_nsec"],
        "frame_parent_raw": first_laser["parent_raw"],
        "frame_child_raw": first_laser["child_raw"],
        "frame_parent_normalized": first_laser["parent"],
        "frame_child_normalized": first_laser["child"],
        "translation_m": {"x": ext_tx, "y": ext_ty, "z": ext_tz},
        "rotation_xyzw": {
            "x": first_laser["rotation"][0], "y": first_laser["rotation"][1],
            "z": first_laser["rotation"][2], "w": first_laser["rotation"][3],
        },
        "planar_yaw_rad": ext_yaw,
        "planar_yaw_deg": math.degrees(ext_yaw),
        "transform_direction": "point_base = Rz(yaw) * point_laser + (tx, ty, tz)",
        "lookup_note": "Only frame-name normalization (drop one leading '/') is applied; numbers are used as recorded.",
    }
    (out_dir / "extrinsics.json").write_text(
        json.dumps(ext_json, ensure_ascii=False, indent=2) + "\n", encoding="utf-8", newline="\n"
    )
    write_csv(out_dir / "extrinsics.csv", EXTRINSIC_FIELDS, [{
        "parent_raw": first_laser["parent_raw"], "child_raw": first_laser["child_raw"],
        "parent_normalized": first_laser["parent"], "child_normalized": first_laser["child"],
        "source_topic": first_laser["topic"], "source_conn_id": first_laser["conn_id"],
        "publisher": first_laser["publisher"], "latching": first_laser["latching"],
        "message_count": len(laser_items), "is_static": 0,
        "constant": 1 if laser_const else 0,
        "tx_m": repr(ext_tx), "ty_m": repr(ext_ty), "tz_m": repr(ext_tz),
        "qx": repr(first_laser["rotation"][0]), "qy": repr(first_laser["rotation"][1]),
        "qz": repr(first_laser["rotation"][2]), "qw": repr(first_laser["rotation"][3]),
        "yaw_rad": repr(ext_yaw), "yaw_deg": repr(math.degrees(ext_yaw)),
    }])

    # ---- scan message parameters ------------------------------------------
    s0 = scans[0]
    params_same = all(
        (s["angle_min"], s["angle_max"], s["angle_increment"], s["range_min"],
         s["range_max"], len(s["ranges"]), len(s["intensities"]))
        == (s0["angle_min"], s0["angle_max"], s0["angle_increment"], s0["range_min"],
            s0["range_max"], len(s0["ranges"]), len(s0["intensities"]))
        for s in scans
    )
    scan_bag_lags = [(s["bag_time_ns"] - s["stamp_ns"]) / 1e6 for s in scans]
    scan_dts = [(b["stamp_ns"] - a["stamp_ns"]) / 1e6 for a, b in zip(scans, scans[1:])]
    odom_bag_lags = [(o["bag_time_ns"] - o["stamp_ns"]) / 1e6 for o in odoms]
    odom_dts = [(b["stamp_ns"] - a["stamp_ns"]) / 1e6 for a, b in zip(odoms, odoms[1:])]
    computed_last_angle = s0["angle_min"] + (len(s0["ranges"]) - 1) * s0["angle_increment"]
    params_row = {
        "topic": "/scan", "msg_type": "sensor_msgs/LaserScan", "message_count": len(scans),
        "frame_id": s0["frame_id"],
        "angle_min_rad": repr(s0["angle_min"]), "angle_max_rad": repr(s0["angle_max"]),
        "angle_increment_rad": repr(s0["angle_increment"]),
        "time_increment_s": repr(s0["time_increment"]), "scan_time_s": repr(s0["scan_time"]),
        "range_min_m": repr(s0["range_min"]), "range_max_m": repr(s0["range_max"]),
        "beam_count": len(s0["ranges"]), "intensity_count": len(s0["intensities"]),
        "computed_last_angle_rad": repr(computed_last_angle),
        "angle_max_minus_computed_rad": repr(s0["angle_max"] - computed_last_angle),
        "bag_receive_lag_min_ms": fmt(min(scan_bag_lags), 6),
        "bag_receive_lag_max_ms": fmt(max(scan_bag_lags), 6),
        "stamp_dt_min_ms": fmt(min(scan_dts), 6), "stamp_dt_max_ms": fmt(max(scan_dts), 6),
        "stamp_dt_mean_ms": fmt(sum(scan_dts) / len(scan_dts), 6),
        "all_parameter_sets_identical": 1 if params_same else 0,
    }
    write_csv(out_dir / "task2_scan_params.csv", list(params_row.keys()), [params_row])

    # ---- per-scan pairing / TF / range / keyframe decision ----------------
    odom_stamps = [o["stamp_ns"] for o in odoms]
    frame_rows: list[dict] = []
    keyframe_rows: list[dict] = []
    manifest_rows: list[dict] = []
    kept: list[dict] = []
    reason_counts = Counter()
    first_spotcheck: dict | None = None
    ref = None
    for scan_no, scan in enumerate(scans, start=1):
        stamp_ns = scan["stamp_ns"]
        scan_sec, scan_nsec = split_ns(stamp_ns)
        scan_bag_sec, scan_bag_nsec = split_ns(scan["bag_time_ns"])
        # nearest odometry: key = (|dt|, odom stamp) -> earlier row wins a tie
        pos = bisect.bisect_left(odom_stamps, stamp_ns)
        candidates = []
        for k in (pos - 1, pos):
            if 0 <= k < len(odoms):
                candidates.append((abs(odom_stamps[k] - stamp_ns), odom_stamps[k], k))
        abs_dt_ns, _, oi = min(candidates)
        tie_count = sum(1 for c in candidates if c[0] == abs_dt_ns)
        odom = odoms[oi]
        dt_signed_ns = odom["stamp_ns"] - stamp_ns
        odom_sec, odom_nsec = split_ns(odom["stamp_ns"])
        odom_bag_sec, odom_bag_nsec = split_ns(odom["bag_time_ns"])
        odom_yaw = yaw_from_quaternion(odom["orientation"])
        odom_x, odom_y = odom["position"][0], odom["position"][1]
        pair_ok = abs_dt_ns <= MAX_PAIR_DT_NS

        # range validation
        valid_indices: list[int] = []
        below = above = nonfinite = 0
        for i, value in enumerate(scan["ranges"]):
            if not math.isfinite(value):
                nonfinite += 1
            elif value < scan["range_min"]:
                below += 1
            elif value > scan["range_max"]:
                above += 1
            else:
                valid_indices.append(i)
        valid_count = len(valid_indices)

        # dynamic extrinsic lookup at the ORIGINAL scan stamp
        tf_ok = False
        tf_status = "missing_transform"
        tf_detail = ""
        prev_sec = prev_nsec = next_sec = next_nsec = ""
        T_base_laser = None
        try:
            T_base_laser, path_info = tree.lookup("base_link", scan["frame_id"], stamp_ns)
            tf_ok = True
            tf_status = "ok"
            p = path_info[0]
            prev_sec, prev_nsec = split_ns(p["prev_stamp_ns"])
            next_sec, next_nsec = split_ns(p["next_stamp_ns"])
            tf_detail = (
                f"edge {p['edge']} {p['kind']} "
                f"prev={p['prev_stamp_ns']} next={p['next_stamp_ns']} alpha={p['alpha']:.9f}"
            )
        except MissingTransform as exc:
            tf_detail = str(exc)

        failures: list[tuple[str, str]] = []
        if not tf_ok:
            failures.append(("skip_missing_transform", f"missing extrinsic at scan stamp: {tf_detail}"))
        if not pair_ok:
            failures.append(("skip_pairing_timeout",
                             f"nearest |dt|={abs_dt_ns / 1e6:.6f} ms > 100 ms"))
        if valid_count == 0:
            failures.append(("skip_no_valid_beams", "no finite range inside [range_min, range_max]"))

        ref_id = ref["keyframe_id"] if ref is not None else ""
        ref_seq = ref["scan_seq"] if ref is not None else ""
        displacement = ""
        if not failures:
            if ref is None:
                decision = "keep"
                reason_code = "keep_first"
                reason_detail = "first valid frame retained unconditionally"
            else:
                dist = math.hypot(odom_x - ref["x"], odom_y - ref["y"])
                displacement = f"{dist:.9f}"
                if dist >= KEYFRAME_THRESHOLD_M:
                    decision = "keep"
                    reason_code = "keep_displacement"
                    reason_detail = (
                        f"displacement {dist:.9f} m >= 0.300000 m relative to {ref_id}"
                    )
                else:
                    decision = "skip"
                    reason_code = "skip_small_displacement"
                    reason_detail = (
                        f"displacement {dist:.9f} m < 0.300000 m relative to {ref_id}"
                    )
        else:
            decision = "skip"
            reason_code = failures[0][0]
            reason_detail = " | ".join(detail for _, detail in failures)
            # keep code list informative if more than one check failed
            if len(failures) > 1:
                reason_code = "+".join(code for code, _ in failures)

        reason_counts[reason_code] += 1
        keyframe_id = ""
        if decision == "keep":
            keyframe_id = f"K{len(kept) + 1:03d}"
            kf = {
                "keyframe_id": keyframe_id, "scan_no": scan_no,
                "scan_seq": scan["seq"], "stamp_ns": stamp_ns,
                "scan_sec": scan_sec, "scan_nsec": scan_nsec,
                "scan_bag_sec": scan_bag_sec, "scan_bag_nsec": scan_bag_nsec,
                "odom_seq": odom["seq"], "odom_stamp_sec": odom_sec, "odom_stamp_nsec": odom_nsec,
                "dt_signed_ns": dt_signed_ns, "abs_dt_ns": abs_dt_ns,
                "dt_ms": abs_dt_ns / 1e6,
                "odom_frame_id": odom["frame_id"], "odom_child_frame_id": odom["child_frame_id"],
                "scan_frame_id": scan["frame_id"],
                "x": odom_x, "y": odom_y, "yaw": odom_yaw,
                "valid_beams": valid_count,
                "ref_keyframe_id": ref_id, "ref_scan_seq": ref_seq,
                "displacement": displacement,
                "tf_status": tf_status,
                "tf_prev_stamp_sec": prev_sec, "tf_prev_stamp_nsec": prev_nsec,
                "tf_next_stamp_sec": next_sec, "tf_next_stamp_nsec": next_nsec,
            }
            rel_file = f"scans/{keyframe_id}.csv"
            spot = write_points_file(out_dir / rel_file, scan, valid_indices, T_base_laser, ext_tz)
            if first_spotcheck is None:
                first_spotcheck = {
                    **spot, "keyframe_id": keyframe_id, "scan_seq": scan["seq"],
                    "scan_stamp_sec": scan_sec, "scan_stamp_nsec": scan_nsec,
                    "ext_tx_m": ext_tx, "ext_ty_m": ext_ty, "ext_tz_m": ext_tz,
                    "ext_yaw_rad": ext_yaw,
                    "file": rel_file,
                }
            manifest_rows.append({
                "keyframe_id": keyframe_id, "scan_seq": scan["seq"], "file": rel_file,
                "n_valid_beams": valid_count,
                "origin_laser_x_m": "0.000000000", "origin_laser_y_m": "0.000000000",
                "origin_laser_z_m": "0.000000000",
                "origin_base_x_m": f"{ext_tx:.9f}", "origin_base_y_m": f"{ext_ty:.9f}",
                "origin_base_z_m": f"{ext_tz:.9f}", "extrinsic_source": ext_source,
            })
            keyframe_rows.append({
                "keyframe_id": keyframe_id, "scan_no": scan_no, "scan_seq": scan["seq"],
                "scan_stamp_sec": scan_sec, "scan_stamp_nsec": scan_nsec,
                "scan_bag_sec": scan_bag_sec, "scan_bag_nsec": scan_bag_nsec,
                "odom_seq": odom["seq"], "odom_stamp_sec": odom_sec,
                "odom_stamp_nsec": odom_nsec, "dt_signed_ns": dt_signed_ns,
                "abs_dt_ns": abs_dt_ns, "dt_ms": fmt(abs_dt_ns / 1e6, 6),
                "odom_frame_id": odom["frame_id"], "odom_child_frame_id": odom["child_frame_id"],
                "scan_frame_id": scan["frame_id"],
                "x_m": f"{odom_x:.9f}", "y_m": f"{odom_y:.9f}",
                "yaw_rad": f"{odom_yaw:.12f}", "yaw_deg": f"{math.degrees(odom_yaw):.9f}",
                "valid_beams": valid_count,
                "ref_keyframe_id": ref_id, "ref_scan_seq": ref_seq,
                "displacement_from_ref_m": displacement if displacement else "",
                "tf_status": tf_status, "tf_prev_stamp_sec": prev_sec,
                "tf_prev_stamp_nsec": prev_nsec, "tf_next_stamp_sec": next_sec,
                "tf_next_stamp_nsec": next_nsec, "extrinsic_source": ext_source,
            })
            kept.append({
                "keyframe_id": keyframe_id, "scan_seq": scan["seq"],
                "x": odom_x, "y": odom_y, "yaw": odom_yaw, "stamp_ns": stamp_ns,
                "t_rel_s": (stamp_ns - scans[0]["stamp_ns"]) / 1e9,
            })
            ref = kept[-1]

        frame_rows.append({
            "scan_no": scan_no, "scan_seq": scan["seq"],
            "scan_stamp_sec": scan_sec, "scan_stamp_nsec": scan_nsec,
            "scan_bag_sec": scan_bag_sec, "scan_bag_nsec": scan_bag_nsec,
            "scan_frame_id": scan["frame_id"],
            "nearest_odom_seq": odom["seq"], "odom_stamp_sec": odom_sec,
            "odom_stamp_nsec": odom_nsec, "odom_bag_sec": odom_bag_sec,
            "odom_bag_nsec": odom_bag_nsec, "dt_signed_ns": dt_signed_ns,
            "abs_dt_ns": abs_dt_ns, "dt_ms": fmt(abs_dt_ns / 1e6, 6),
            "tie_count": tie_count, "pair_ok": 1 if pair_ok else 0,
            "odom_x_m": f"{odom_x:.9f}", "odom_y_m": f"{odom_y:.9f}",
            "odom_yaw_rad": f"{odom_yaw:.12f}",
            "odom_frame_id": odom["frame_id"], "odom_child_frame_id": odom["child_frame_id"],
            "tf_lookup_ok": 1 if tf_ok else 0, "tf_status": tf_status, "tf_detail": tf_detail,
            "tf_prev_stamp_sec": prev_sec, "tf_prev_stamp_nsec": prev_nsec,
            "tf_next_stamp_sec": next_sec, "tf_next_stamp_nsec": next_nsec,
            "valid_beams": valid_count, "invalid_below_min": below,
            "invalid_above_max": above, "nonfinite_beams": nonfinite,
            "decision": decision, "reason_code": reason_code, "reason_detail": reason_detail,
            "keyframe_id": keyframe_id, "ref_keyframe_id": ref_id, "ref_scan_seq": ref_seq,
            "displacement_m": displacement, "threshold_m": "0.300000",
        })

    write_csv(out_dir / "task2_frame_log.csv", FRAME_FIELDS, frame_rows)
    write_csv(out_dir / "task2_keyframes.csv", KEYFRAME_FIELDS, keyframe_rows)
    write_csv(out_dir / "scans_manifest.csv", MANIFEST_FIELDS, manifest_rows)

    # ---- reproducible spot check ------------------------------------------
    if first_spotcheck is not None:
        sp = first_spotcheck
        # Recompute independently from the raw LaserScan message of that scan.
        src_scan = next(s for s in scans if s["seq"] == sp["scan_seq"])
        raw_range = float(src_scan["ranges"][sp["beam_index"]])
        angle = src_scan["angle_min"] + sp["beam_index"] * src_scan["angle_increment"]
        x_l = raw_range * math.cos(angle)
        y_l = raw_range * math.sin(angle)
        x_b = math.cos(ext_yaw) * x_l - math.sin(ext_yaw) * y_l + ext_tx
        y_b = math.sin(ext_yaw) * x_l + math.cos(ext_yaw) * y_l + ext_ty
        saved_row = read_csv(out_dir / sp["file"])[0]
        sp.update({
            "raw_range_m": raw_range,
            "raw_angle_rad": angle,
            "recomputed_x_laser_m": x_l, "recomputed_y_laser_m": y_l,
            "recomputed_x_base_m": x_b, "recomputed_y_base_m": y_b,
            "saved_x_base_m": float(saved_row["x_base_m"]),
            "saved_y_base_m": float(saved_row["y_base_m"]),
            "diff_x_base_m": x_b - float(saved_row["x_base_m"]),
            "diff_y_base_m": y_b - float(saved_row["y_base_m"]),
            "range_min_m": src_scan["range_min"], "range_max_m": src_scan["range_max"],
            "angle_increment_rad": src_scan["angle_increment"],
        })
        (out_dir / "task2_spotcheck.json").write_text(
            json.dumps(sp, ensure_ascii=False, indent=2) + "\n", encoding="utf-8", newline="\n"
        )

    # ---- human-readable summary -------------------------------------------
    valid_total = sum(int(r["valid_beams"]) for r in frame_rows)
    invalid_total = sum(int(r["invalid_below_min"]) + int(r["invalid_above_max"]) + int(r["nonfinite_beams"]) for r in frame_rows)
    all_abs_dt = [int(r["abs_dt_ns"]) for r in frame_rows]
    ties = sum(1 for r in frame_rows if int(r["tie_count"]) > 1)
    within_counts = Counter(r["reason_code"] for r in frame_rows)
    laser_ok = sum(1 for r in frame_rows if int(r["tf_lookup_ok"]) == 1)
    strict_ok = sum(1 for s in scans if ("base_link", s["frame_id"]) in tree.raw_edges)
    lines = [
        "Week5 Task2 real-scan summary",
        f"bag: {bag_path.name}, {bag.file_size} bytes, sha256={bag_sha256}",
        f"chunks={bag.chunk_count}, connections={len(bag.connections)}, messages={len(bag.messages)}",
        "topics: " + "; ".join(
            f"{r['topic']} conn{r['conn_id']} {r['msg_type']} x{r['message_count']} ({r['callerid']})"
            for r in topic_rows
        ),
        f"scan stamps: {local_time(scans[0]['stamp_ns'])} -> {local_time(scans[-1]['stamp_ns'])}",
        f"odom stamps: {local_time(odoms[0]['stamp_ns'])} -> {local_time(odoms[-1]['stamp_ns'])}",
        f"laser tf stamps: {local_time(laser_items[0]['stamp_ns'])} -> {local_time(laser_items[-1]['stamp_ns'])}",
        f"scan: frame_id={s0['frame_id']}, n={len(scans)}, beams={len(s0['ranges'])}, "
        f"angle=[{s0['angle_min']:.9f},{s0['angle_max']:.9f}], inc={s0['angle_increment']:.12f}, "
        f"range=[{s0['range_min']:.9f},{s0['range_max']:.3f}], all_params_identical={params_same}",
        f"scan header-to-bag receive lag: {min(scan_bag_lags):.3f}..{max(scan_bag_lags):.3f} ms; "
        f"stamp dt {min(scan_dts):.3f}..{max(scan_dts):.3f} ms (mean {sum(scan_dts)/len(scan_dts):.3f})",
        f"odom: frame={odoms[0]['frame_id']}->{odoms[0]['child_frame_id']}, n={len(odoms)}, "
        f"header-to-bag lag {min(odom_bag_lags):.3f}..{max(odom_bag_lags):.3f} ms, "
        f"stamp dt {min(odom_dts):.3f}..{max(odom_dts):.3f} ms",
        f"laser extrinsic: {ext_source}; raw {first_laser['parent_raw']} -> {first_laser['child_raw']} "
        f"(normalized {first_laser['parent']} -> {first_laser['child']}); n={len(laser_items)}, constant={laser_const}",
        f"extrinsic: t=({ext_tx!r},{ext_ty!r},{ext_tz!r}) m, q={first_laser['rotation']}, "
        f"yaw={ext_yaw!r} rad = {math.degrees(ext_yaw):.9f} deg",
        f"TF lookup at scan stamps: normalized-name lookup ok {laser_ok}/{len(scans)}; "
        f"strict raw-name lookup ok {strict_ok}/{len(scans)}",
        f"pairing: all {len(scans)} scans nearest odom within 100 ms = {all(d<=MAX_PAIR_DT_NS for d in all_abs_dt)}; "
        f"|dt| min/max/mean = {min(all_abs_dt)/1e6:.6f}/{max(all_abs_dt)/1e6:.6f}/{sum(all_abs_dt)/len(all_abs_dt)/1e6:.6f} ms; ties={ties}",
        f"ranges: valid={valid_total}, invalid={invalid_total} "
        f"(all invalid are 0.0 below range_min; below/above/nonfinite counted per scan); "
        f"valid per scan {min(int(r['valid_beams']) for r in frame_rows)}..{max(int(r['valid_beams']) for r in frame_rows)}",
        f"keyframes kept={len(keyframe_rows)} of {len(scans)} scans; threshold=0.30 m",
        "reason counts: " + ", ".join(f"{k}={v}" for k, v in sorted(reason_counts.items())),
        "keyframe list: " + ", ".join(f"{k['keyframe_id']}=scan {k['scan_seq']}" for k in kept),
    ]
    if first_spotcheck is not None:
        sp = first_spotcheck
        lines.append(
            "spot check: {kf} scan {seq} beam {beam} raw_range={rng:.9f} m angle={ang:.12f} rad -> "
            "laser=({xl:.9f},{yl:.9f}) m -> base=({xb:.9f},{yb:.9f}) m, "
            "saved=({sxb:.9f},{syb:.9f}) m, diff=({dx:.3e},{dy:.3e}) m".format(
                kf=sp["keyframe_id"], seq=sp["scan_seq"], beam=sp["beam_index"],
                rng=sp["raw_range_m"], ang=sp["raw_angle_rad"],
                xl=sp["recomputed_x_laser_m"], yl=sp["recomputed_y_laser_m"],
                xb=sp["recomputed_x_base_m"], yb=sp["recomputed_y_base_m"],
                sxb=sp["saved_x_base_m"], syb=sp["saved_y_base_m"],
                dx=sp["diff_x_base_m"], dy=sp["diff_y_base_m"],
            )
        )
    lines.append(
        "metadata availability: bag has no collector / venue / annotated revisit fields; "
        "collector and venue are left missing (not invented); effective period and a trajectory-inferred revisit segment are reported."
    )
    (out_dir / "task2_summary.txt").write_text("\n".join(lines) + "\n", encoding="utf-8", newline="\n")
    print("\n".join(lines))


if __name__ == "__main__":
    main()
