import rosbag
import json
import math
import os
import bisect

BAG = "/home/lenovo/Desktop/Week5/task2/data/week5_laser.bag"
OUT = "/home/lenovo/Desktop/Week5/task2/data"

def yaw_of(q):
    return math.atan2(2.0*(q.w*q.z + q.x*q.y), 1.0 - 2.0*(q.y*q.y + q.z*q.z))

def wrap(a):
    while a > math.pi:
        a -= 2*math.pi
    while a < -math.pi:
        a += 2*math.pi
    return a

bag = rosbag.Bag(BAG)
scans = []
odoms = []
tf_static = []
tf_dyn_stamps = {}
tf_dyn_first = {}
tf_dyn_last = {}

for topic, msg, t in bag.read_messages():
    if topic == "/scan":
        scans.append({
            "stamp_sec": msg.header.stamp.secs,
            "stamp_nsec": msg.header.stamp.nsecs,
            "frame_id": msg.header.frame_id,
            "angle_min": msg.angle_min,
            "angle_max": msg.angle_max,
            "angle_increment": msg.angle_increment,
            "range_min": msg.range_min,
            "range_max": msg.range_max,
            "ranges": list(msg.ranges),
        })
    elif topic == "/odom":
        odoms.append({
            "stamp_sec": msg.header.stamp.secs,
            "stamp_nsec": msg.header.stamp.nsecs,
            "frame_id": msg.header.frame_id,
            "child_frame_id": msg.child_frame_id,
            "x": msg.pose.pose.position.x,
            "y": msg.pose.pose.position.y,
            "z": msg.pose.pose.position.z,
            "yaw": yaw_of(msg.pose.pose.orientation),
        })
    elif topic == "/tf_static":
        for tr in msg.transforms:
            q = tr.transform.rotation
            tf_static.append({
                "header": {"frame_id": tr.header.frame_id},
                "child_frame_id": tr.child_frame_id,
                "tx": tr.transform.translation.x,
                "ty": tr.transform.translation.y,
                "tz": tr.transform.translation.z,
                "tyaw": yaw_of(q),
                "q": [q.x, q.y, q.z, q.w],
            })
    elif topic == "/tf":
        for tr in msg.transforms:
            key = "%s -> %s" % (tr.header.frame_id, tr.child_frame_id)
            q = tr.transform.rotation
            item = {
                "header": {"frame_id": tr.header.frame_id},
                "child_frame_id": tr.child_frame_id,
                "tx": tr.transform.translation.x,
                "ty": tr.transform.translation.y,
                "tz": tr.transform.translation.z,
                "tyaw": yaw_of(q),
            }
            tf_dyn_first.setdefault(key, item)
            tf_dyn_last[key] = item
            tf_dyn_stamps.setdefault(key, []).append(tr.header.stamp.to_nsec())

bag.close()

scans.sort(key=lambda s: (s["stamp_sec"], s["stamp_nsec"]))
odoms.sort(key=lambda o: (o["stamp_sec"], o["stamp_nsec"]))

os.makedirs(OUT, exist_ok=True)
with open(os.path.join(OUT, "scans.json"), "w", encoding="utf-8") as f:
    json.dump(scans, f)
with open(os.path.join(OUT, "odom.json"), "w", encoding="utf-8") as f:
    json.dump(odoms, f)
with open(os.path.join(OUT, "extrinsic.json"), "w", encoding="utf-8") as f:
    json.dump({
        "tx": 0.19,
        "ty": 0.0,
        "tyaw": 0.06,
        "laser_frame": "laser_frame",
        "vehicle_frame": "base_link",
        "odom_frame": "odom",
        "source": "data/week5_laser.bag; constant /tf /base_link -> /laser_frame",
    }, f, indent=2)
with open(os.path.join(OUT, "tf_static.json"), "w", encoding="utf-8") as f:
    json.dump({"transforms": tf_static}, f, indent=2)

# availability of dynamic tf per scan: nearest message within 100 ms (and tf2 coverage check)
scan_ns = [s["stamp_sec"]*10**9 + s["stamp_nsec"] for s in scans]
scans_sorted = sorted(scan_ns)
tf_dyn = []
cov_report = {}
for key in sorted(tf_dyn_stamps):
    stamps = sorted(tf_dyn_stamps[key])
    nearest_ok = 0
    cover_ok = 0
    dts = []
    for s in scans_sorted:
        i = bisect.bisect_left(stamps, s)
        cand = []
        if i > 0:
            cand.append(abs(stamps[i-1]-s))
        if i < len(stamps):
            cand.append(abs(stamps[i]-s))
        d = min(cand)
        dts.append(d)
        if d <= 100_000_000:
            nearest_ok += 1
        if stamps[0] <= s <= stamps[-1]:
            cover_ok += 1
    cov_report[key] = {
        "count": len(stamps),
        "first": stamps[0], "last": stamps[-1],
        "nearest_le_100ms": nearest_ok, "cover_scans": cover_ok, "total_scans": len(scans_sorted),
        "max_nearest_ms": round(max(dts)/1e6, 3), "median_nearest_ms": round(sorted(dts)[len(dts)//2]/1e6, 3),
    }
    item = dict(tf_dyn_first[key])
    item["available_at_scan"] = "nearest<=100ms: %d/%d scans; covered: %d/%d" % (
        nearest_ok, len(scans_sorted), cover_ok, len(scans_sorted))
    tf_dyn.append(item)
with open(os.path.join(OUT, "tf_dynamic.json"), "w", encoding="utf-8") as f:
    json.dump({"transforms": tf_dyn}, f, indent=2)

print(json.dumps({"scans": len(scans), "odoms": len(odoms),
                  "scan_first": scans[0]["stamp_sec"], "scan_last": scans[-1]["stamp_sec"],
                  "tf_static": [(t["header"]["frame_id"], t["child_frame_id"], t["tx"], t["ty"], t["tz"], t["tyaw"]) for t in tf_static],
                  "tf_dynamic": cov_report}, ensure_ascii=False, indent=2))
