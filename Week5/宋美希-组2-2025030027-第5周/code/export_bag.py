# -*- coding: utf-8 -*-
"""Week5 任务2 第一步：在 ROS Noetic (Ubuntu 20.04) 里把共享录包导出成可重读的 CSV。

用法（虚拟机内）：
    source /opt/ros/noetic/setup.bash
    python3 export_bag.py week5_laser.bag ../data/bag_export

输出：
    bag_topics.csv        话题、消息类型、发布节点、条数、原始时间范围
    tf_static.csv         /tf_static 全部静态变换（父子关系、平移、四元数、偏航）
    tf_dynamic_pairs.csv  /tf 中每对父子帧的条数、首末戳、相邻间隔
    laser_tf.csv          /tf 中 base_link->laser_frame 的每条原始记录（外参）
    odom.csv              /odom 全部消息（header 纳秒戳、帧名、位姿）
    scans_meta.csv        /scan 每帧元数据（header 纳秒戳、帧名、角度/量程参数）
    scans_ranges.csv      /scan 每帧 1000 个原始距离（列 r0000..r0999 即原束号）
    scan_tf_lookup.csv    用 tf2 BufferCore 在每帧扫描原戳查 base_link<-laser_frame 的结果
只读录包，不修改任何原始数据。
"""
import csv
import math
import os
import sys

import rosbag
import rospy
import tf2_py


def yaw_of(q):
    return math.atan2(2.0 * (q.w * q.z + q.x * q.y), 1.0 - 2.0 * (q.y * q.y + q.z * q.z))


def strip(name):
    return name[1:] if name.startswith('/') else name


def main(bag_path, out_dir):
    os.makedirs(out_dir, exist_ok=True)
    bag = rosbag.Bag(bag_path)
    start_ns = int(round(bag.get_start_time() * 1e9))

    # ---- 话题清单 ----
    info = bag.get_type_and_topic_info()
    nodes = {}
    for c in bag._get_connections():
        nodes.setdefault(c.topic, set()).add(c.header.get('callerid', b'').decode())
    with open(os.path.join(out_dir, 'bag_topics.csv'), 'w', newline='') as f:
        w = csv.writer(f, lineterminator='\n')
        w.writerow(['topic', 'msg_type', 'publishers', 'message_count', 'connections'])
        for topic, t in sorted(info.topics.items()):
            w.writerow([topic, t.msg_type, ';'.join(sorted(nodes.get(topic, []))), t.message_count, t.connections])

    buf = tf2_py.BufferCore(rospy.Duration(600.0))

    # ---- 静态变换 ----
    with open(os.path.join(out_dir, 'tf_static.csv'), 'w', newline='') as f:
        w = csv.writer(f, lineterminator='\n')
        w.writerow(['bag_t_ns', 'stamp_ns', 'parent_frame', 'child_frame', 'tx_m', 'ty_m', 'tz_m', 'qx', 'qy', 'qz', 'qw', 'yaw_rad'])
        for _, m, bt in bag.read_messages(topics=['/tf_static']):
            for tr in m.transforms:
                p, q = tr.transform.translation, tr.transform.rotation
                w.writerow([bt.to_nsec(), tr.header.stamp.to_nsec(), tr.header.frame_id, tr.child_frame_id,
                            p.x, p.y, p.z, q.x, q.y, q.z, q.w, '%.9f' % yaw_of(q)])
                buf.set_transform_static(tr, 'bag')

    # ---- 动态变换 ----
    pairs = {}
    laser_rows = []
    for _, m, bt in bag.read_messages(topics=['/tf']):
        for tr in m.transforms:
            key = (tr.header.frame_id, tr.child_frame_id)
            st = tr.header.stamp.to_nsec()
            pairs.setdefault(key, []).append(st)
            buf.set_transform(tr, 'bag')
            if strip(tr.child_frame_id) == 'laser_frame':
                p, q = tr.transform.translation, tr.transform.rotation
                laser_rows.append([bt.to_nsec(), st, tr.header.frame_id, tr.child_frame_id,
                                   p.x, p.y, p.z, q.x, q.y, q.z, q.w, '%.9f' % yaw_of(q)])
    with open(os.path.join(out_dir, 'tf_dynamic_pairs.csv'), 'w', newline='') as f:
        w = csv.writer(f, lineterminator='\n')
        w.writerow(['parent_frame', 'child_frame', 'count', 'first_stamp_ns', 'last_stamp_ns', 'first_rel_s', 'last_rel_s', 'gap_min_ms', 'gap_max_ms'])
        for (pa, ch), sts in pairs.items():
            s = sorted(sts)
            gaps = [(s[i + 1] - s[i]) / 1e6 for i in range(len(s) - 1)] or [0.0]
            w.writerow([pa, ch, len(s), s[0], s[-1], '%.6f' % ((s[0] - start_ns) / 1e9), '%.6f' % ((s[-1] - start_ns) / 1e9),
                        '%.3f' % min(gaps), '%.3f' % max(gaps)])
    with open(os.path.join(out_dir, 'laser_tf.csv'), 'w', newline='') as f:
        w = csv.writer(f, lineterminator='\n')
        w.writerow(['bag_t_ns', 'stamp_ns', 'parent_frame', 'child_frame', 'tx_m', 'ty_m', 'tz_m', 'qx', 'qy', 'qz', 'qw', 'yaw_rad'])
        w.writerows(laser_rows)

    # ---- 里程计 ----
    with open(os.path.join(out_dir, 'odom.csv'), 'w', newline='') as f:
        w = csv.writer(f, lineterminator='\n')
        w.writerow(['odom_idx', 'bag_t_ns', 'stamp_ns', 'frame_id', 'child_frame_id', 'x_m', 'y_m', 'z_m', 'qx', 'qy', 'qz', 'qw', 'yaw_rad'])
        for i, (_, m, bt) in enumerate(bag.read_messages(topics=['/odom'])):
            p, q = m.pose.pose.position, m.pose.pose.orientation
            w.writerow([i, bt.to_nsec(), m.header.stamp.to_nsec(), m.header.frame_id, m.child_frame_id,
                        repr(p.x), repr(p.y), repr(p.z), repr(q.x), repr(q.y), repr(q.z), repr(q.w), '%.9f' % yaw_of(q)])

    # ---- 激光扫描 + 扫描时刻 TF 查询 ----
    fm = open(os.path.join(out_dir, 'scans_meta.csv'), 'w', newline='')
    fr = open(os.path.join(out_dir, 'scans_ranges.csv'), 'w', newline='')
    fl = open(os.path.join(out_dir, 'scan_tf_lookup.csv'), 'w', newline='')
    wm, wr, wl = (csv.writer(x, lineterminator='\n') for x in (fm, fr, fl))
    wm.writerow(['scan_idx', 'bag_t_ns', 'stamp_ns', 'rel_s', 'frame_id', 'angle_min', 'angle_max', 'angle_increment',
                 'n_beams', 'range_min', 'range_max', 'time_increment', 'scan_time'])
    header_written = False
    wl.writerow(['scan_idx', 'stamp_ns', 'target', 'source', 'ok', 'tx_m', 'ty_m', 'tz_m', 'yaw_rad', 'error'])
    for i, (_, m, bt) in enumerate(bag.read_messages(topics=['/scan'])):
        st = m.header.stamp.to_nsec()
        wm.writerow([i, bt.to_nsec(), st, '%.6f' % ((st - start_ns) / 1e9), m.header.frame_id, repr(m.angle_min), repr(m.angle_max),
                     repr(m.angle_increment), len(m.ranges), repr(m.range_min), repr(m.range_max), repr(m.time_increment), repr(m.scan_time)])
        if not header_written:
            wr.writerow(['scan_idx'] + ['r%04d' % k for k in range(len(m.ranges))])
            header_written = True
        wr.writerow([i] + [repr(r) for r in m.ranges])
        try:
            t = buf.lookup_transform_core('base_link', strip(m.header.frame_id), m.header.stamp)
            p, q = t.transform.translation, t.transform.rotation
            wl.writerow([i, st, 'base_link', m.header.frame_id, 1, p.x, p.y, p.z, '%.9f' % yaw_of(q), ''])
        except Exception as e:  # tf2 抛出 ExtrapolationException / LookupException
            wl.writerow([i, st, 'base_link', m.header.frame_id, 0, '', '', '', '', type(e).__name__ + ': ' + str(e).replace('\n', ' ')[:160]])
    for x in (fm, fr, fl):
        x.close()
    bag.close()
    print('export done ->', out_dir, '| bag start ns', start_ns)


if __name__ == '__main__':
    main(sys.argv[1], sys.argv[2])
