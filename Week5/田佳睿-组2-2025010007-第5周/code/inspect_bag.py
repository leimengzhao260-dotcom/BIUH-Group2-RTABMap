import rosbag
import os

bag_path = os.path.expanduser('~/Week5/data/week5_laser.bag')
bag = rosbag.Bag(bag_path)

scan_frames = set()
odom_frames = set()
tf_static_edges = []

scan_count = 0
odom_count = 0

for topic, msg, t in bag.read_messages(topics=['/scan', '/odom', '/tf_static']):
    if topic == '/scan':
        scan_count += 1
        if scan_count <= 3:
            print('SCAN:', msg.header.frame_id, 't=', msg.header.stamp.to_sec(),
                  'n=', len(msg.ranges), 'min=', msg.range_min, 'max=', msg.range_max,
                  'angle_inc=', msg.angle_increment)
        scan_frames.add(msg.header.frame_id)
    elif topic == '/odom':
        odom_count += 1
        if odom_count <= 3:
            print('ODOM:', msg.header.frame_id, '->', msg.child_frame_id,
                  't=', msg.header.stamp.to_sec(),
                  'pos=', msg.pose.pose.position.x, msg.pose.pose.position.y)
        odom_frames.add((msg.header.frame_id, msg.child_frame_id))
    elif topic == '/tf_static':
        for tr in msg.transforms:
            tf_static_edges.append((tr.header.frame_id, tr.child_frame_id,
                                    tr.transform.translation.x,
                                    tr.transform.translation.y,
                                    tr.transform.translation.z))

print('\\n--- SUMMARY ---')
print('scan frames:', scan_frames)
print('odom frames:', odom_frames)
print('tf_static edges:')
for e in tf_static_edges:
    print(' ', e)

bag.close()
