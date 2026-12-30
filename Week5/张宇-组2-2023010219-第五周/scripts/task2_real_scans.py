#!/usr/bin/env python3
import argparse, csv, json, math
from pathlib import Path
import numpy as np
import rosbag

def stamp_to_ns(stamp):
    return int(stamp.secs) * 10**9 + int(stamp.nsecs)

def norm_frame(name):
    return name.lstrip("/") if name else ""

def yaw_from_quat(q):
    return math.atan2(2.0 * (q.w * q.z + q.x * q.y),
                      1.0 - 2.0 * (q.y * q.y + q.z * q.z))

def transform_from_tf(tr):
    return (
        tr.transform.translation.x,
        tr.transform.translation.y,
        yaw_from_quat(tr.transform.rotation),
    )

def invert_2d(x, y, yaw):
    c, s = math.cos(-yaw), math.sin(-yaw)
    return -(c * x - s * y), -(s * x + c * y), -yaw

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--bag", required=True)
    ap.add_argument("--max-dt-ms", type=int, default=100)
    ap.add_argument("--threshold", type=float, default=0.30)
    args = ap.parse_args()

    base = Path(__file__).resolve().parent.parent
    out_dir = base / "results"
    pts_dir = out_dir / "task2_scan_points"
    pts_dir.mkdir(parents=True, exist_ok=True)

    scans = []
    odoms = []
    static_map = {}
    tf_map = {}
    bag_start_ns = None

    with rosbag.Bag(args.bag, "r") as bag:
        for topic, msg, t in bag.read_messages():
            t_ns = stamp_to_ns(t)
            if bag_start_ns is None:
                bag_start_ns = t_ns

            if topic == "/tf_static":
                for tr in msg.transforms:
                    p = norm_frame(tr.header.frame_id)
                    c = norm_frame(tr.child_frame_id)
                    static_map[(p, c)] = tr
            elif topic == "/tf":
                for tr in msg.transforms:
                    p = norm_frame(tr.header.frame_id)
                    c = norm_frame(tr.child_frame_id)
                    tf_map[(p, c)] = tr
            elif topic == "/scan":
                scans.append(msg)
            elif topic == "/odom":
                odoms.append(msg)

    base_frame = norm_frame(odoms[0].child_frame_id) if odoms else "base_link"
    odom_frame = norm_frame(odoms[0].header.frame_id) if odoms else "odom"

    # 保存静态和激光等外参
    extrinsics = {}
    all_tf = dict(tf_map)
    all_tf.update(static_map)
    for (p, c), tr in all_tf.items():
        extrinsics[f"{p}->{c}"] = {
            "translation": [
                tr.transform.translation.x,
                tr.transform.translation.y,
                tr.transform.translation.z,
            ],
            "rotation_xyzw": [
                tr.transform.rotation.x,
                tr.transform.rotation.y,
                tr.transform.rotation.z,
                tr.transform.rotation.w,
            ],
        }
    with open(out_dir / "task2_extrinsics.json", "w", encoding="utf-8") as f:
        json.dump(extrinsics, f, indent=2)

    odom_entries = []
    for m in odoms:
        ns = stamp_to_ns(m.header.stamp)
        odom_entries.append({
            "ns": ns,
            "rel_s": (ns - bag_start_ns) / 1e9,
            "x": m.pose.pose.position.x,
            "y": m.pose.pose.position.y,
            "yaw": yaw_from_quat(m.pose.pose.orientation),
            "frame_id": norm_frame(m.header.frame_id),
            "child": norm_frame(m.child_frame_id),
        })
    odom_entries.sort(key=lambda o: o["ns"])
    scans.sort(key=lambda s: stamp_to_ns(s.header.stamp))

    def get_laser_to_base(scan_frame):
        sf = norm_frame(scan_frame)
        key = (base_frame, sf)
        if key in static_map:
            return transform_from_tf(static_map[key])
        if key in tf_map:
            return transform_from_tf(tf_map[key])

        key2 = (sf, base_frame)
        if key2 in static_map:
            return invert_2d(*transform_from_tf(static_map[key2]))
        if key2 in tf_map:
            return invert_2d(*transform_from_tf(tf_map[key2]))

        return 0.0, 0.0, 0.0

    frame_log = []
    kept = []
    last_kept = None
    scan_frame_counts = {}

    for idx, sc in enumerate(scans):
        scan_ns = stamp_to_ns(sc.header.stamp)
        scan_rel = (scan_ns - bag_start_ns) / 1e9
        sf = norm_frame(sc.header.frame_id)
        scan_frame_counts[sf] = scan_frame_counts.get(sf, 0) + 1

        if not odom_entries:
            frame_log.append({
                "scan_seq": idx, "scan_id": f"scan_{idx}",
                "scan_t_sec": scan_ns // 10**9, "scan_t_nsec": scan_ns % 10**9,
                "odom_t_sec": "", "odom_t_nsec": "", "dt_ns": "",
                "x_m": "", "y_m": "", "yaw_rad": "",
                "scan_frame": sf, "valid_beams": 0,
                "decision": "SKIP", "reason": "no odom",
            })
            continue

        best = min(odom_entries, key=lambda o: (abs(o["ns"] - scan_ns), o["ns"]))
        dt_ns = abs(best["ns"] - scan_ns)
        dt_ms = dt_ns / 1e6

        l2b_x, l2b_y, l2b_yaw = get_laser_to_base(sf)

        valid_pts = []
        beam_ids = []
        for k, r in enumerate(sc.ranges):
            if not math.isfinite(r):
                continue
            if r < sc.range_min or r > sc.range_max:
                continue
            ang = sc.angle_min + k * sc.angle_increment
            lx = r * math.cos(ang)
            ly = r * math.sin(ang)
            c, s = math.cos(l2b_yaw), math.sin(l2b_yaw)
            bx = c * lx - s * ly + l2b_x
            by = s * lx + c * ly + l2b_y
            valid_pts.append([bx, by])
            beam_ids.append(k)

        if dt_ms > args.max_dt_ms:
            frame_log.append({
                "scan_seq": idx, "scan_id": f"scan_{idx}",
                "scan_t_sec": scan_ns // 10**9, "scan_t_nsec": scan_ns % 10**9,
                "odom_t_sec": best["ns"] // 10**9, "odom_t_nsec": best["ns"] % 10**9,
                "dt_ns": dt_ns, "x_m": best["x"], "y_m": best["y"], "yaw_rad": best["yaw"],
                "scan_frame": sf, "valid_beams": len(valid_pts),
                "decision": "SKIP", "reason": f"dt={dt_ms:.3f}ms > {args.max_dt_ms}ms",
            })
            continue

        if len(valid_pts) < 2:
            frame_log.append({
                "scan_seq": idx, "scan_id": f"scan_{idx}",
                "scan_t_sec": scan_ns // 10**9, "scan_t_nsec": scan_ns % 10**9,
                "odom_t_sec": best["ns"] // 10**9, "odom_t_nsec": best["ns"] % 10**9,
                "dt_ns": dt_ns, "x_m": best["x"], "y_m": best["y"], "yaw_rad": best["yaw"],
                "scan_frame": sf, "valid_beams": len(valid_pts),
                "decision": "SKIP", "reason": "valid beams < 2",
            })
            continue

        if last_kept is None:
            keep, dist, reason = True, 0.0, "first valid"
        else:
            dist = math.hypot(best["x"] - last_kept["x_m"], best["y"] - last_kept["y_m"])
            keep = dist >= args.threshold - 1e-9
            reason = "keep: dist >= threshold" if keep else "skip: dist < threshold"

        frame_log.append({
            "scan_seq": idx, "scan_id": f"scan_{idx}",
            "scan_t_sec": scan_ns // 10**9, "scan_t_nsec": scan_ns % 10**9,
            "odom_t_sec": best["ns"] // 10**9, "odom_t_nsec": best["ns"] % 10**9,
            "dt_ns": dt_ns, "x_m": best["x"], "y_m": best["y"], "yaw_rad": best["yaw"],
            "scan_frame": sf, "valid_beams": len(valid_pts),
            "decision": "KEEP" if keep else "SKIP", "reason": reason,
        })

        if keep:
            kf_id = len(kept)
            rec = {
                "kf_id": kf_id,
                "scan_id": f"scan_{idx}",
                "scan_seq": idx,
                "scan_t_sec": scan_ns // 10**9,
                "scan_t_nsec": scan_ns % 10**9,
                "odom_t_sec": best["ns"] // 10**9,
                "odom_t_nsec": best["ns"] % 10**9,
                "dt_ns": dt_ns,
                "x_m": best["x"], "y_m": best["y"], "yaw_rad": best["yaw"],
                "scan_frame": sf,
                "valid_beams": len(valid_pts),
                "rel_s": scan_rel,
            }
            kept.append(rec)
            last_kept = rec
            np.savez(
                pts_dir / f"kf_{kf_id:03d}_scan_{idx}.npz",
                points=np.array(valid_pts, dtype=np.float64),
                beam_ids=np.array(beam_ids, dtype=np.int32),
                scan_id=f"scan_{idx}",
            )

    log_fields = [
        "scan_seq", "scan_id", "scan_t_sec", "scan_t_nsec",
        "odom_t_sec", "odom_t_nsec", "dt_ns",
        "x_m", "y_m", "yaw_rad", "scan_frame",
        "valid_beams", "decision", "reason",
    ]
    with open(out_dir / "task2_frame_log.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=log_fields)
        w.writeheader()
        w.writerows(frame_log)

    kf_fields = [
        "kf_id", "scan_id", "scan_seq",
        "scan_t_sec", "scan_t_nsec",
        "odom_t_sec", "odom_t_nsec", "dt_ns",
        "x_m", "y_m", "yaw_rad",
        "scan_frame", "valid_beams", "rel_s",
    ]
    with open(out_dir / "task2_real_keyframes.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=kf_fields)
        w.writeheader()
        w.writerows(kept)

    near = [o for o in odom_entries if o["rel_s"] <= 10.0]
    tail = [o for o in odom_entries if o["rel_s"] >= 49.0]
    revisit_min_dist = None
    if near and tail:
        pts_a = np.array([[o["x"], o["y"]] for o in near])
        pts_b = np.array([[o["x"], o["y"]] for o in tail])
        revisit_min_dist = float(
            np.linalg.norm(pts_a[:, None, :] - pts_b[None, :, :], axis=2).min()
        )

    print(f"base_frame={base_frame}, odom_frame={odom_frame}")
    print(f"total_scans={len(scans)}, kept_keyframes={len(kept)}, frame_log={len(frame_log)}")
    print(f"scan_frames={scan_frame_counts}")
    print(f"revisit_min_dist_0_10_vs_49_58={revisit_min_dist}")

if __name__ == "__main__":
    main()
