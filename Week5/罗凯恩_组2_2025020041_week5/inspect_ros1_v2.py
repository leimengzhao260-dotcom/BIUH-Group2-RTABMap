from collections import Counter, defaultdict
from pathlib import Path
from rosbags.rosbag1 import Reader
from rosbags.typesys import Stores, get_typestore, get_types_from_msg

ROOT = Path(__file__).resolve().parent
BAG = ROOT.parent / "week5_data" / "week5_laser.bag"

def ns(stamp):
    return int(stamp.sec) * 1_000_000_000 + int(stamp.nanosec)

counts = Counter()
types = defaultdict(set)
stamp_ranges = defaultdict(list)
scan_frames = set()
odom_frames = set()
edges = {}
first_scan = None
first_odom = None

typestore = get_typestore(Stores.EMPTY)

with Reader(BAG) as reader:
    definitions = {}
    for c in reader.connections:
        definitions.update(get_types_from_msg(c.msgdef.data, c.msgtype))
    typestore.register(definitions)
    connections = [c for c in reader.connections
                   if c.topic in ("/scan", "/odom", "/tf", "/tf_static")]
    for c, bag_time, raw in reader.messages(connections=connections):
        topic = c.topic
        counts[topic] += 1
        types[topic].add(c.msgtype)
        msg = typestore.deserialize_ros1(raw, c.msgtype)

        if topic == "/scan":
            stamp = ns(msg.header.stamp)
            stamp_ranges[topic].append(stamp)
            scan_frames.add(msg.header.frame_id)
            if first_scan is None:
                first_scan = (
                    stamp, len(msg.ranges), float(msg.angle_min),
                    float(msg.angle_increment), float(msg.range_min),
                    float(msg.range_max)
                )

        elif topic == "/odom":
            stamp = ns(msg.header.stamp)
            stamp_ranges[topic].append(stamp)
            odom_frames.add((msg.header.frame_id, msg.child_frame_id))
            if first_odom is None:
                p = msg.pose.pose.position
                first_odom = (stamp, float(p.x), float(p.y))

        else:
            for tf in msg.transforms:
                stamp = ns(tf.header.stamp)
                key = (topic, tf.header.frame_id, tf.child_frame_id)
                t = tf.transform.translation
                q = tf.transform.rotation
                if key not in edges:
                    edges[key] = {
                        "count": 0, "min": stamp, "max": stamp,
                        "xyz": (t.x, t.y, t.z),
                        "quat": (q.x, q.y, q.z, q.w)
                    }
                e = edges[key]
                e["count"] += 1
                e["min"] = min(e["min"], stamp)
                e["max"] = max(e["max"], stamp)

lines = ["BAG: " + BAG.name, "", "TOPICS:"]
for topic in ("/scan", "/odom", "/tf", "/tf_static"):
    lines.append(f"{topic}: {counts[topic]} messages; {', '.join(sorted(types[topic]))}")

lines.append("\nORIGINAL HEADER TIMESTAMPS (ns):")
for topic, stamps in stamp_ranges.items():
    lines.append(f"{topic}: {min(stamps)} to {max(stamps)}")

lines.append(f"Scan frames: {sorted(scan_frames)}")
lines.append(f"Odom parent/child: {sorted(odom_frames)}")
lines.append(f"First scan (ns, beams, angle_min, angle_increment, range_min, range_max): {first_scan}")
lines.append(f"First odom (ns, x, y): {first_odom}")

lines.append("\nTF EDGES (raw frame names):")
for (topic, parent, child), e in sorted(edges.items()):
    lines.append(f"{topic}: {parent} -> {child}; count={e['count']}")
    lines.append(f"  header ns: {e['min']} to {e['max']}")
    lines.append(f"  first xyz={e['xyz']}; quaternion={e['quat']}")

report = "\n".join(lines)
(ROOT / "bag_inspection.txt").write_text(report + "\n", encoding="utf-8")
print(report)
print("\nSaved: bag_inspection.txt")
