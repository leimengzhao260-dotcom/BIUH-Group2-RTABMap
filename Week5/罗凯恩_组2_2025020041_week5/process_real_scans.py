import csv
import math
from bisect import bisect_left
from collections import Counter, defaultdict
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parent
BAG = ROOT.parent / "week5_data" / "week5_laser.bag"
OUT = ROOT / "task2"
MAX_DT_NS = 100_000_000
KEY_DISTANCE = 0.30
EPS = 1e-9


def ns(stamp):
    return int(stamp.sec) * 1_000_000_000 + int(stamp.nanosec)


def frame_name(value):
    # The bag mixes slash-prefixed and unprefixed frame names.
    return value.lstrip("/")


def xyz(v):
    return (float(v.x), float(v.y), float(v.z))


def quat(q):
    return (float(q.x), float(q.y), float(q.z), float(q.w))


def load_bag(path):
    from rosbags.rosbag1 import Reader
    from rosbags.typesys import Stores, get_typestore, get_types_from_msg

    scans, odom, transforms = [], [], []
    typestore = get_typestore(Stores.EMPTY)
    with Reader(path) as reader:
        definitions = {}
        for conn in reader.connections:
            definitions.update(get_types_from_msg(conn.msgdef.data, conn.msgtype))
        typestore.register(definitions)
        for conn, bag_ns, raw in reader.messages():
            if conn.topic not in ("/scan", "/odom", "/tf", "/tf_static"):
                continue
            msg = typestore.deserialize_ros1(raw, conn.msgtype)
            if conn.topic == "/scan":
                scans.append(dict(stamp=ns(msg.header.stamp),
                                  bag_ns=bag_ns, frame=msg.header.frame_id,
                                  amin=float(msg.angle_min),
                                  inc=float(msg.angle_increment),
                                  rmin=float(msg.range_min),
                                  rmax=float(msg.range_max),
                                  ranges=np.asarray(msg.ranges, dtype=float).copy()))
            elif conn.topic == "/odom":
                odom.append(dict(stamp=ns(msg.header.stamp), bag_ns=bag_ns,
                                 parent=msg.header.frame_id, child=msg.child_frame_id,
                                 t=xyz(msg.pose.pose.position),
                                 q=quat(msg.pose.pose.orientation)))
            else:
                for tf in msg.transforms:
                    transforms.append(dict(topic=conn.topic, stamp=ns(tf.header.stamp),
                                           bag_ns=bag_ns, parent=tf.header.frame_id,
                                           child=tf.child_frame_id,
                                           t=xyz(tf.transform.translation),
                                           q=quat(tf.transform.rotation)))
    return scans, odom, transforms


def unit_quat(q):
    q = np.asarray(q, dtype=float)
    norm = np.linalg.norm(q)
    if not np.isfinite(norm) or norm < EPS:
        raise ValueError("Invalid quaternion")
    return q / norm


def yaw_rad(q):
    x, y, z, w = unit_quat(q)
    return math.atan2(2 * (w*z + x*y), 1 - 2 * (y*y + z*z))


def rotation(q):
    x, y, z, w = unit_quat(q)
    return np.array([
        [1-2*(y*y+z*z), 2*(x*y-z*w), 2*(x*z+y*w)],
        [2*(x*y+z*w), 1-2*(x*x+z*z), 2*(y*z-x*w)],
        [2*(x*z-y*w), 2*(y*z+x*w), 1-2*(x*x+y*y)]
    ])


def slerp(qa, qb, alpha):
    a, b = unit_quat(qa), unit_quat(qb)
    dot = float(a @ b)
    if dot < 0:
        b, dot = -b, -dot
    dot = min(1.0, max(-1.0, dot))
    if dot > 0.9995:
        return unit_quat((1-alpha)*a + alpha*b)
    angle = math.acos(dot)
    return (math.sin((1-alpha)*angle)*a + math.sin(alpha*angle)*b) / math.sin(angle)


def nearest(stamps, query):
    i = bisect_left(stamps, query)
    candidates = [k for k in (i-1, i) if 0 <= k < len(stamps)]
    if not candidates:
        return None
    return min(candidates, key=lambda k: (abs(stamps[k]-query), stamps[k]))


def make_tf_index(transforms):
    dynamic, static = defaultdict(list), {}
    for tf in transforms:
        key = (frame_name(tf["parent"]), frame_name(tf["child"]))
        if tf["topic"] == "/tf_static":
            static[key] = tf
        else:
            dynamic[key].append(tf)
    index = {}
    for key, entries in dynamic.items():
        entries.sort(key=lambda a: a["stamp"])
        unique = {}
        for e in entries:
            if e["stamp"] in unique:
                old = unique[e["stamp"]]
                if not (np.allclose(old["t"], e["t"]) and
                        abs(float(unit_quat(old["q"]) @ unit_quat(e["q"]))) > 1-EPS):
                    raise ValueError(f"Conflicting TF at same stamp: {key}")
            else:
                unique[e["stamp"]] = e
        entries = list(unique.values())
        index[key] = ([x["stamp"] for x in entries], entries)
    return index, static


def tf_at(index, static, parent, child, query):
    key = (parent, child)
    if parent == child:
        return np.zeros(3), np.array([0., 0., 0., 1.]), query, query, "identity"
    if key in index:
        stamps, entries = index[key]
        i = bisect_left(stamps, query)
        if i < len(stamps) and stamps[i] == query:
            e = entries[i]
            return np.array(e["t"]), unit_quat(e["q"]), query, query, "exact"
        if i == 0 or i == len(stamps):
            return None  # no extrapolation outside recorded timestamps
        a, b = entries[i-1], entries[i]
        alpha = (query-a["stamp"])/(b["stamp"]-a["stamp"])
        t = (1-alpha)*np.array(a["t"]) + alpha*np.array(b["t"])
        q = slerp(a["q"], b["q"], alpha)
        return t, q, a["stamp"], b["stamp"], "interpolated"
    if key in static:
        e = static[key]
        return np.array(e["t"]), unit_quat(e["q"]), e["stamp"], e["stamp"], "static"
    return None


FRAME_FIELDS = [
    "scan_id", "scan_ns", "scan_bag_ns", "odom_ns", "odom_bag_ns",
    "dt_ns", "dt_ms", "odom_frame", "base_frame", "laser_frame_raw",
    "laser_frame", "x_m", "y_m", "z_m", "yaw_rad",
    "odom_qx", "odom_qy", "odom_qz", "odom_qw",
    "angle_min_rad", "angle_increment_rad", "range_min_m", "range_max_m",
    "raw_beams", "valid_beams", "invalid_beams",
    "tf_left_ns", "tf_right_ns", "tf_method",
    "tx_m", "ty_m", "tz_m", "tqx", "tqy", "tqz", "tqw",
    "origin_x_m", "origin_y_m", "origin_z_m",
    "reference_id", "distance_m", "decision", "reason"
]
POINT_FIELDS = [
    "scan_id", "scan_ns", "odom_ns", "beam_index", "range_m", "angle_rad",
    "laser_frame_raw", "base_frame",
    "laser_x_m", "laser_y_m", "base_x_m", "base_y_m", "base_z_m"
]
TF_FIELDS = [
    "topic", "tf_ns", "bag_ns", "parent_raw", "child_raw", "parent", "child",
    "tx_m", "ty_m", "tz_m", "qx", "qy", "qz", "qw"
]


def write_csv(path, fields, rows):
    with path.open("w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=fields)
        w.writeheader()
        w.writerows(rows)


def process(scans, odom, transforms, out):
    out.mkdir(parents=True, exist_ok=True)
    scans.sort(key=lambda s: (s["stamp"], s["bag_ns"]))
    odom.sort(key=lambda o: (o["stamp"], o["bag_ns"]))
    ostamps = [o["stamp"] for o in odom]
    tf_index, static = make_tf_index(transforms)
    logs, kept = [], []
    last = None
    sample = None
    tf_rows = []
    # Retain the full direct laser extrinsic sequence and static transforms.
    for tf in transforms:
        if (frame_name(tf["child"]) == "laser_frame" or tf["topic"] == "/tf_static"):
            tx, ty, tz = tf["t"]
            qx, qy, qz, qw = tf["q"]
            tf_rows.append(dict(zip(TF_FIELDS, [
                tf["topic"], tf["stamp"], tf["bag_ns"], tf["parent"], tf["child"],
                frame_name(tf["parent"]), frame_name(tf["child"]),
                tx, ty, tz, qx, qy, qz, qw])))
    write_csv(out / "extrinsics.csv", TF_FIELDS, tf_rows)

    with (out / "real_scan_points.csv").open("w", newline="", encoding="utf-8") as f:
        points = csv.DictWriter(f, fieldnames=POINT_FIELDS)
        points.writeheader()
        for number, scan in enumerate(scans, 1):
            sid = f"R{number:04d}"
            tscan = scan["stamp"]
            laser = frame_name(scan["frame"])
            r = scan["ranges"]
            valid = np.isfinite(r) & (r >= scan["rmin"]) & (r <= scan["rmax"])
            ids = np.flatnonzero(valid)
            row = dict.fromkeys(FRAME_FIELDS, "")
            row.update(scan_id=sid, scan_ns=tscan, scan_bag_ns=scan["bag_ns"],
                       laser_frame_raw=scan["frame"], laser_frame=laser,
                       angle_min_rad=scan["amin"], angle_increment_rad=scan["inc"],
                       range_min_m=scan["rmin"], range_max_m=scan["rmax"],
                       raw_beams=len(r), valid_beams=len(ids),
                       invalid_beams=len(r)-len(ids),
                       reference_id=last["scan_id"] if last else "-")
            logs.append(row)

            k = nearest(ostamps, tscan)
            if k is None:
                row.update(decision="SKIP", reason="NO_ODOM")
                continue
            od = odom[k]
            dt = abs(od["stamp"]-tscan)
            x, y, z = od["t"]
            base, parent = frame_name(od["child"]), frame_name(od["parent"])
            oq = unit_quat(od["q"])
            row.update(odom_ns=od["stamp"], odom_bag_ns=od["bag_ns"],
                       dt_ns=dt, dt_ms=dt/1e6, odom_frame=parent, base_frame=base,
                       x_m=x, y_m=y, z_m=z, yaw_rad=yaw_rad(oq),
                       odom_qx=oq[0], odom_qy=oq[1], odom_qz=oq[2], odom_qw=oq[3])
            if dt > MAX_DT_NS:
                row.update(decision="SKIP", reason="TIME_LIMIT")
                continue
            if not len(ids):
                row.update(decision="SKIP", reason="NO_VALID_BEAMS")
                continue
            tf = tf_at(tf_index, static, base, laser, tscan)
            if tf is None:
                row.update(decision="SKIP", reason="TF_MISSING_AT_SCAN_TIME")
                continue
            t, q, lo, hi, method = tf
            row.update(tf_left_ns=lo, tf_right_ns=hi, tf_method=method,
                       tx_m=t[0], ty_m=t[1], tz_m=t[2],
                       tqx=q[0], tqy=q[1], tqz=q[2], tqw=q[3],
                       origin_x_m=t[0], origin_y_m=t[1], origin_z_m=t[2])
            if last and (parent != last["odom_frame"] or base != last["base_frame"]):
                row.update(decision="SKIP", reason="FRAME_MISMATCH")
                continue
            distance = math.hypot(x-last["x_m"], y-last["y_m"]) if last else 0.0
            row["distance_m"] = distance
            if last and distance < KEY_DISTANCE and not math.isclose(distance, KEY_DISTANCE, rel_tol=0, abs_tol=EPS):
                row.update(decision="SKIP", reason="BELOW_DISTANCE")
                continue

            row.update(decision="KEEP", reason="FIRST_VALID" if last is None else "DISTANCE_MET")
            kept.append(row.copy())
            last = row.copy()
            # Preserve original beam indices, not filtered-array offsets.
            angles = scan["amin"] + ids * scan["inc"]
            ranges = r[ids]
            laser_points = np.column_stack((ranges*np.cos(angles),
                                            ranges*np.sin(angles),
                                            np.zeros(len(ids))))
            base_points = laser_points @ rotation(q).T + t
            for j, beam in enumerate(ids):
                entry = [
                    sid, tscan, od["stamp"], int(beam), float(ranges[j]), float(angles[j]),
                    scan["frame"], base, float(laser_points[j, 0]), float(laser_points[j, 1]),
                    *map(float, base_points[j])
                ]
                points.writerow(dict(zip(POINT_FIELDS, entry)))
                if sample is None:
                    sample = (sid, int(beam), float(ranges[j]), float(angles[j]),
                              list(map(float, t)), list(map(float, q)),
                              list(map(float, base_points[j])))

    write_csv(out / "real_frame_log.csv", FRAME_FIELDS, logs)
    write_csv(out / "real_keyframes.csv", FRAME_FIELDS, kept)
    reasons = Counter(row["reason"] for row in logs)
    lines = [
        f"Scans: {len(scans)}", f"Odometry: {len(odom)}",
        f"Keyframes: {len(kept)}", f"Skipped: {len(logs)-len(kept)}",
        f"Valid beams in retained scans: {sum(k['valid_beams'] for k in kept)}",
        f"Time threshold: {MAX_DT_NS} ns", f"Distance threshold: {KEY_DISTANCE} m",
        "Dynamic TF: interpolate at scan header timestamp; no extrapolation.",
        "Normalize leading slash only; preserve original frame names in logs.",
        f"Scan header range (ns): {scans[0]['stamp']} to {scans[-1]['stamp']}" if scans else "No scans",
        "Reasons:"
    ]
    lines += [f"  {k}: {v}" for k, v in sorted(reasons.items())]
    if sample:
        sid, beam, r, a, t, q, p = sample
        lines += ["First retained beam for manual check:",
                  f"  {sid}, original beam={beam}, range={r:.12g} m, theta={a:.12g} rad",
                  f"  t={t}, q={q}",
                  f"  base point={p}"]
    lines += ["Saved: task2/real_frame_log.csv, real_keyframes.csv, real_scan_points.csv, extrinsics.csv"]
    report = "\n".join(lines)
    (out / "task2_summary.txt").write_text(report+"\n", encoding="utf-8")
    print(report)
    return logs, kept


if __name__ == "__main__":
    process(*load_bag(BAG), OUT)
