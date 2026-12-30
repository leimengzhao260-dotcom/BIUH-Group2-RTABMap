import rosbag
import os

bag_path = os.path.expanduser('~/Week5/data/week5_laser.bag')
bag = rosbag.Bag(bag_path)

tf_pairs = {}
for topic, msg, t in bag.read_messages(topics=['/tf']):
    for tr in msg.transforms:
        pair = (tr.header.frame_id, tr.child_frame_id)
        tf_pairs[pair] = tf_pairs.get(pair, 0) + 1

print('--- /tf dynamic pairs ---')
for k, v in sorted(tf_pairs.items()):
    print(k, 'count=', v)

# 看几个 scan 原始时间戳格式
scan_stamps = []
odom_stamps = []
for topic, msg, t in bag.read_messages(topics=['/scan']):
    scan_stamps.append((msg.header.stamp.secs, msg.header.stamp.nsecs))
    if len(scan_stamps) >= 5:
        break
for topic, msg, t in bag.read_messages(topics=['/odom']):
    odom_stamps.append((msg.header.stamp.secs, msg.header.stamp.nsecs))
    if len(odom_stamps) >= 5:
        break

print('\\\\nfirst 5 scan stamps:', scan_stamps)
print('first 5 odom stamps:', odom_stamps)

bag.close()
