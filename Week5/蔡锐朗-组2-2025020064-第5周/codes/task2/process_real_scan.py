#!/usr/bin/env python3
"""Task 2: process real scan/odom/TF records into keyframes."""
import csv
import json
import math
import os

HERE = os.path.dirname(os.path.abspath(__file__))
TASK2 = os.path.dirname(HERE)
DATA = os.path.join(TASK2, "data")
RESULTS = os.path.join(TASK2, "results")
MAX_DT_NS = 100_000_000
MIN_DISP = 0.30


def to_ns(sec, nsec):
    return int(sec) * 1_000_000_000 + int(nsec)


def wrap_angle(a):
    while a > math.pi:
        a -= 2.0 * math.pi
    while a < -math.pi:
        a += 2.0 * math.pi
    return a


def load_json(name, required=True):
    p = os.path.join(DATA, name)
    if not os.path.exists(p):
        if required:
            raise FileNotFoundError(p)
        return None
    with open(p, "r", encoding="utf-8") as f:
        return json.load(f)


def write_csv(path, fieldnames, rows):
    with open(path, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=fieldnames)
        w.writeheader()
        w.writerows(rows)


def main():
    os.makedirs(RESULTS, exist_ok=True)

    log_path = os.path.join(RESULTS, "frame_selection_log.csv")
    kf_path = os.path.join(RESULTS, "real_keyframes.csv")
    tc_path = os.path.join(RESULTS, "time_coord_check.csv")
    tf_path = os.path.join(RESULTS, "tf_check.csv")
    vb_path = os.path.join(RESULTS, "valid_scans.json")
    ext_out = os.path.join(RESULTS, "external_params_used.json")
    rec_path = os.path.join(RESULTS, "recompute_example.json")

    try:
        scans = load_json("scans.json")
        odoms = load_json("odom.json")
        ext = load_json("extrinsic.json")
        tf_static = load_json("tf_static.json", required=False)
        tf_dynamic = load_json("tf_dynamic.json", required=False)
    except FileNotFoundError as e:
        msg = "缺少实车输入: " + str(e)
        print("[缺失输入]", msg)
        print("等组内统一补齐后，把文件放到:", DATA)
        write_csv(log_path, ["scan_index", "scan_stamp_ns", "decision", "reason"],
                  [{"scan_index": "", "scan_stamp_ns": "", "decision": "MISSING_INPUT", "reason": msg}])
        write_csv(tc_path, ["status", "reason"], [{"status": "MISSING_INPUT", "reason": msg}])
        write_csv(tf_path, ["source_frame", "target_frame", "tf_type", "status"],
                  [{"source_frame": "", "target_frame": "", "tf_type": "", "status": "MISSING_INPUT"}])
        write_csv(kf_path, [
            "frame_id", "scan_stamp_sec", "scan_stamp_nsec",
            "odom_stamp_sec", "odom_stamp_nsec", "dt_ms",
            "x", "y", "yaw_rad", "coord_frame", "laser_frame",
            "raw_beam_count", "valid_beam_count",
            "first_raw_beam", "last_raw_beam", "status"
        ], [])
        with open(vb_path, "w", encoding="utf-8") as f:
            json.dump({"status": "MISSING_INPUT", "reason": msg, "frames": []}, f, indent=2)
        with open(ext_out, "w", encoding="utf-8") as f:
            json.dump({"status": "MISSING_INPUT", "reason": msg}, f, indent=2)
        with open(rec_path, "w", encoding="utf-8") as f:
            json.dump({"status": "MISSING_INPUT", "reason": msg}, f, indent=2)
        return

    tx = float(ext.get("tx", 0.0))
    ty = float(ext.get("ty", 0.0))
    tyaw = float(ext.get("tyaw", 0.0))
    laser_frame = ext.get("laser_frame", "laser")
    vehicle_frame = ext.get("vehicle_frame", "base_link")
    odom_frame = ext.get("odom_frame", "odom")

    with open(ext_out, "w", encoding="utf-8") as f:
        json.dump({
            "laser_frame": laser_frame,
            "vehicle_frame": vehicle_frame,
            "odom_frame": odom_frame,
            "tx": tx, "ty": ty, "tyaw": tyaw,
            "source": "data/extrinsic.json"
        }, f, indent=2)

    # TF check
    tf_rows = []
    if tf_static:
        for item in tf_static if isinstance(tf_static, list) else tf_static.get("transforms", []):
            tf_rows.append({
                "source_frame": item.get("child_frame_id", ""),
                "target_frame": item.get("header", {}).get("frame_id", item.get("parent_frame", "")),
                "tf_type": "static",
                "parent": item.get("header", {}).get("frame_id", item.get("parent_frame", "")),
                "child": item.get("child_frame_id", ""),
                "tx": item.get("tx", ""), "ty": item.get("ty", ""), "tyaw": item.get("tyaw", ""),
                "at_scan_stamp_available": "yes",
                "status": "OK"
            })
    if tf_dynamic:
        for item in tf_dynamic if isinstance(tf_dynamic, list) else tf_dynamic.get("transforms", []):
            tf_rows.append({
                "source_frame": item.get("child_frame_id", ""),
                "target_frame": item.get("header", {}).get("frame_id", item.get("parent_frame", "")),
                "tf_type": "dynamic",
                "parent": item.get("header", {}).get("frame_id", item.get("parent_frame", "")),
                "child": item.get("child_frame_id", ""),
                "tx": item.get("tx", ""), "ty": item.get("ty", ""), "tyaw": item.get("tyaw", ""),
                "at_scan_stamp_available": item.get("available_at_scan", "unknown"),
                "status": "OK" if item.get("available_at_scan", True) else "MISSING_AT_SCAN"
            })
    if not tf_rows:
        tf_rows.append({
            "source_frame": laser_frame, "target_frame": vehicle_frame,
            "tf_type": "extrinsic", "parent": vehicle_frame, "child": laser_frame,
            "tx": tx, "ty": ty, "tyaw": tyaw,
            "at_scan_stamp_available": "yes", "status": "OK_FROM_EXTRINSIC"
        })
    write_csv(tf_path, list(tf_rows[0].keys()), tf_rows)

    odoms_ns = []
    for o in odoms:
        o_ns = to_ns(o["stamp_sec"], o["stamp_nsec"])
        odoms_ns.append((o_ns, o))
    odoms_ns.sort(key=lambda x: x[0])

    log_rows = []
    tc_rows = []
    kf_rows = []
    valid_frames = []
    last_kept = None
    first_valid_kept = False

    for s_idx, scan in enumerate(scans):
        s_sec = int(scan["stamp_sec"])
        s_nsec = int(scan["stamp_nsec"])
        s_ns = to_ns(s_sec, s_nsec)
        frame_id = scan.get("frame_id", "")

        if not odoms_ns:
            reason = "无里程计数据"
            log_rows.append({"scan_index": s_idx, "scan_stamp_ns": s_ns, "decision": "REJECT", "reason": reason})
            tc_rows.append({"scan_index": s_idx, "scan_stamp_sec": s_sec, "scan_stamp_nsec": s_nsec,
                            "scan_frame": frame_id, "status": "REJECT", "reason": reason})
            continue

        # nearest odom: smallest dt, tie -> earlier odom stamp
        best = None
        for o_ns, o in odoms_ns:
            dt = abs(o_ns - s_ns)
            cand = (dt, o_ns, o)
            if best is None or (cand[0] < best[0]) or (cand[0] == best[0] and cand[1] < best[1]):
                best = cand
        dt_ns, o_ns, best_odom = best
        dt_ms = round(dt_ns / 1e6, 3)

        if dt_ns > MAX_DT_NS:
            reason = "里程计配对超时 dt_ms=%s > 100" % dt_ms
            log_rows.append({"scan_index": s_idx, "scan_stamp_ns": s_ns, "decision": "REJECT", "reason": reason})
            tc_rows.append({"scan_index": s_idx, "scan_stamp_sec": s_sec, "scan_stamp_nsec": s_nsec,
                            "scan_frame": frame_id, "dt_ms": dt_ms, "status": "REJECT", "reason": reason})
            continue

        ranges = scan.get("ranges", [])
        angle_min = float(scan.get("angle_min", 0.0))
        angle_inc = float(scan.get("angle_increment", 0.0))
        rmin = float(scan.get("range_min", 0.0))
        rmax = float(scan.get("range_max", 0.0))

        valid_beams = []
        for i, r in enumerate(ranges):
            try:
                rv = float(r)
            except (TypeError, ValueError):
                continue
            if not math.isfinite(rv):
                continue
            if rv < rmin or rv > rmax:
                continue
            ang = angle_min + i * angle_inc
            vx = tx + rv * math.cos(tyaw + ang)
            vy = ty + rv * math.sin(tyaw + ang)
            valid_beams.append({
                "raw_beam_index": i,
                "beam_angle_rad": round(ang, 6),
                "range_m": round(rv, 6),
                "vehicle_x_m": round(vx, 6),
                "vehicle_y_m": round(vy, 6)
            })

        if len(valid_beams) < 2:
            reason = "有效端点不足2个 count=%d" % len(valid_beams)
            log_rows.append({"scan_index": s_idx, "scan_stamp_ns": s_ns, "decision": "REJECT", "reason": reason})
            tc_rows.append({"scan_index": s_idx, "scan_stamp_sec": s_sec, "scan_stamp_nsec": s_nsec,
                            "scan_frame": frame_id, "dt_ms": dt_ms, "status": "REJECT", "reason": reason})
            continue

        ox = float(best_odom["x"])
        oy = float(best_odom["y"])
        oyaw = wrap_angle(float(best_odom["yaw"]))

        if not first_valid_kept:
            keep = True
            reason = "首个有效帧保留"
            first_valid_kept = True
        else:
            disp = math.hypot(ox - last_kept["x"], oy - last_kept["y"])
            keep = disp >= MIN_DISP - 1e-9
            reason = "位移=%.4f m %s 0.30 m" % (disp, ">=" if keep else "<")

        tc_rows.append({
            "scan_index": s_idx,
            "scan_stamp_sec": s_sec, "scan_stamp_nsec": s_nsec,
            "scan_frame": frame_id,
            "odom_stamp_sec": best_odom["stamp_sec"], "odom_stamp_nsec": best_odom["stamp_nsec"],
            "odom_frame": best_odom.get("frame_id", odom_frame),
            "odom_child_frame": best_odom.get("child_frame_id", vehicle_frame),
            "dt_ms": dt_ms,
            "valid_beam_count": len(valid_beams),
            "status": "KEEP" if keep else "REJECT",
            "reason": reason
        })

        if keep:
            fid = len(kf_rows) + 1
            row = {
                "frame_id": fid,
                "scan_index": s_idx,
                "scan_stamp_sec": s_sec,
                "scan_stamp_nsec": s_nsec,
                "odom_stamp_sec": best_odom["stamp_sec"],
                "odom_stamp_nsec": best_odom["stamp_nsec"],
                "dt_ms": dt_ms,
                "x": round(ox, 6),
                "y": round(oy, 6),
                "yaw_rad": round(oyaw, 6),
                "coord_frame": best_odom.get("child_frame_id", vehicle_frame),
                "odom_frame": best_odom.get("frame_id", odom_frame),
                "laser_frame": frame_id or laser_frame,
                "raw_beam_count": len(ranges),
                "valid_beam_count": len(valid_beams),
                "first_raw_beam": valid_beams[0]["raw_beam_index"],
                "last_raw_beam": valid_beams[-1]["raw_beam_index"],
                "status": "OK"
            }
            kf_rows.append(row)
            last_kept = row
            valid_frames.append({
                "frame_id": fid,
                "scan_index": s_idx,
                "scan_stamp_sec": s_sec,
                "scan_stamp_nsec": s_nsec,
                "dt_ms": dt_ms,
                "pose": {"x": round(ox, 6), "y": round(oy, 6), "yaw_rad": round(oyaw, 6),
                         "coord_frame": row["coord_frame"], "odom_frame": row["odom_frame"]},
                "laser_origin_vehicle": {"x": round(tx, 6), "y": round(ty, 6), "yaw_rad": round(tyaw, 6)},
                "laser_frame": row["laser_frame"],
                "valid_beams": valid_beams
            })
            log_rows.append({"scan_index": s_idx, "scan_stamp_ns": s_ns, "decision": "KEEP", "reason": reason})
        else:
            log_rows.append({"scan_index": s_idx, "scan_stamp_ns": s_ns, "decision": "REJECT", "reason": reason})

    write_csv(log_path, ["scan_index", "scan_stamp_ns", "decision", "reason"], log_rows)
    write_csv(tc_path, [
        "scan_index", "scan_stamp_sec", "scan_stamp_nsec", "scan_frame",
        "odom_stamp_sec", "odom_stamp_nsec", "odom_frame", "odom_child_frame",
        "dt_ms", "valid_beam_count", "status", "reason"
    ], tc_rows)
    write_csv(kf_path, [
        "frame_id", "scan_index", "scan_stamp_sec", "scan_stamp_nsec",
        "odom_stamp_sec", "odom_stamp_nsec", "dt_ms",
        "x", "y", "yaw_rad", "coord_frame", "odom_frame", "laser_frame",
        "raw_beam_count", "valid_beam_count",
        "first_raw_beam", "last_raw_beam", "status"
    ], kf_rows)

    with open(vb_path, "w", encoding="utf-8") as f:
        json.dump({"frames": valid_frames}, f, indent=2)

    if valid_frames:
        fr = valid_frames[0]
        beam = fr["valid_beams"][0]
        ang = beam["beam_angle_rad"]
        rng = beam["range_m"]
        vx_calc = tx + rng * math.cos(tyaw + ang)
        vy_calc = ty + rng * math.sin(tyaw + ang)
        with open(rec_path, "w", encoding="utf-8") as f:
            json.dump({
                "frame_id": fr["frame_id"],
                "scan_stamp_sec": fr["scan_stamp_sec"],
                "scan_stamp_nsec": fr["scan_stamp_nsec"],
                "raw_beam_index": beam["raw_beam_index"],
                "beam_angle_rad": ang,
                "range_m": rng,
                "extrinsic": {"tx": tx, "ty": ty, "tyaw": tyaw},
                "vehicle_x_m": round(vx_calc, 6),
                "vehicle_y_m": round(vy_calc, 6),
                "formula": "vx = tx + r*cos(tyaw + beam_angle); vy = ty + r*sin(tyaw + beam_angle)"
            }, f, indent=2)
    else:
        with open(rec_path, "w", encoding="utf-8") as f:
            json.dump({"status": "NO_KEPT_FRAME"}, f, indent=2)

    print("Scans:", len(scans), "Odoms:", len(odoms))
    print("Kept keyframes:", len(kf_rows))
    print("Wrote:", log_path)
    print("Wrote:", tc_path)
    print("Wrote:", tf_path)
    print("Wrote:", kf_path)
    print("Wrote:", vb_path)
    print("Wrote:", ext_out)
    print("Wrote:", rec_path)


if __name__ == "__main__":
    main()
