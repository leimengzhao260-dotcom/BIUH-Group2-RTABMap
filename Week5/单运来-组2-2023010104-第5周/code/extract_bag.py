#!/usr/bin/env python3
"""Extract real ROS bag scans, odometry and TF for the Week5 analysis.

Run with ROS Noetic's Python environment. The private source bag is never copied
to the public submission; extracted per-keyframe ranges and transforms are.
"""
import argparse
import collections
import csv
import math
import os
from pathlib import Path
import rosbag
from week5_core import interpolate_tf, nearest_index, translation_at_least, valid_range, within_time_limit


def yaw_from_quaternion(q):
    return math.atan2(2.0 * (q.w * q.z + q.x * q.y),
                     1.0 - 2.0 * (q.y * q.y + q.z * q.z))


def write_csv(path, fields, rows):
    with open(path, 'w', newline='', encoding='utf-8') as f:
        w = csv.DictWriter(f, fieldnames=fields)
        w.writeheader()
        w.writerows(rows)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('bag')
    ap.add_argument('--out', default='data')
    args = ap.parse_args()
    out = Path(args.out)
    scans_dir = out / 'scans'
    scans_dir.mkdir(parents=True, exist_ok=True)
    scans, odoms, laser_tf, tf_static, topic_types = [], [], [], [], {}
    bag = rosbag.Bag(args.bag)
    start_ns, end_ns = None, None
    topic_counts = collections.Counter()
    for topic, msg, record in bag.read_messages():
        topic_counts[topic] += 1
        start_ns = record.to_nsec() if start_ns is None else min(start_ns, record.to_nsec())
        end_ns = record.to_nsec() if end_ns is None else max(end_ns, record.to_nsec())
        topic_types.setdefault(topic, msg._type)
        if topic == '/scan':
            scans.append({'stamp': msg.header.stamp.to_nsec(), 'record': record.to_nsec(),
                          'frame': msg.header.frame_id, 'angle_min': msg.angle_min,
                          'angle_increment': msg.angle_increment, 'range_min': msg.range_min,
                          'range_max': msg.range_max, 'ranges': list(msg.ranges)})
        elif topic == '/odom':
            p, q = msg.pose.pose.position, msg.pose.pose.orientation
            odoms.append({'stamp': msg.header.stamp.to_nsec(), 'record': record.to_nsec(),
                          'frame': msg.header.frame_id, 'child': msg.child_frame_id,
                          'x': p.x, 'y': p.y, 'yaw': yaw_from_quaternion(q)})
        elif topic in ('/tf', '/tf_static'):
            for t in msg.transforms:
                parent, child = t.header.frame_id.lstrip('/'), t.child_frame_id.lstrip('/')
                q, p = t.transform.rotation, t.transform.translation
                row = {'topic': topic, 'parent': parent, 'child': child,
                       'stamp': t.header.stamp.to_nsec(), 'x': p.x, 'y': p.y,
                       'z': p.z, 'qx': q.x, 'qy': q.y, 'qz': q.z, 'qw': q.w,
                       'yaw': yaw_from_quaternion(q)}
                (tf_static if topic == '/tf_static' else laser_tf).append(row)
    bag.close()
    odoms.sort(key=lambda r: r['stamp'])
    scans.sort(key=lambda r: r['stamp'])
    laser_tf = sorted([r for r in laser_tf if r['parent'] == 'base_link' and r['child'] == 'laser_frame'], key=lambda r:r['stamp'])
    odo_stamps = [r['stamp'] for r in odoms]
    tf_rows = [(r['stamp'], r['x'], r['y'], r['z'], r['yaw']) for r in laser_tf]
    first_scan = scans[0]['stamp']
    last_kept = None
    selected = []
    audits = []
    for n, s in enumerate(scans, 1):
        ix = nearest_index(odo_stamps, s['stamp'])
        if ix is None:
            audits.append({'scan_id': f'B{n:04d}', 'scan_stamp_ns': s['stamp'], 'odom_stamp_ns': '', 'dt_ms': '', 'x_m': '', 'y_m': '', 'yaw_rad': '', 'tf_status': 'not_checked', 'valid_beams': 0, 'decision': 'reject', 'reason': 'no_odom'})
            continue
        o = odoms[ix]
        dt_ns = abs(o['stamp'] - s['stamp'])
        ext = interpolate_tf(tf_rows, s['stamp'])
        valid = sum(valid_range(r, s['range_min'], s['range_max']) for r in s['ranges'])
        reason = ''
        if not within_time_limit(dt_ns):
            reason = 'odom_dt_over_100ms'
        elif ext is None:
            reason = 'missing_base_link_to_laser_frame_at_scan_time'
        elif valid == 0:
            reason = 'no_valid_range_beams'
        elif last_kept is not None and not translation_at_least(last_kept['odom']['x'], last_kept['odom']['y'], o['x'], o['y'], 0.30):
            reason = 'translation_below_0.30m_from_last_kept'
        keep = not reason
        sid = f'B{n:04d}'
        audit = {'scan_id': sid, 'scan_stamp_ns': s['stamp'], 'odom_stamp_ns': o['stamp'],
                 'dt_ms': f'{dt_ns/1e6:.6f}', 'x_m': f"{o['x']:.9f}", 'y_m': f"{o['y']:.9f}",
                 'yaw_rad': f"{o['yaw']:.12f}", 'tf_status': 'interpolated' if ext is not None else 'missing',
                 'valid_beams': valid, 'decision': 'keep' if keep else 'reject', 'reason': reason or 'first_valid_frame' if last_kept is None else reason or 'translation_at_least_0.30m'}
        audits.append(audit)
        if keep:
            chosen = {'scan_id': sid, 'scan': s, 'odom': o, 'extrinsic': ext, 'valid_beams': valid, 'dt_ns': dt_ns}
            selected.append(chosen)
            last_kept = chosen
    write_csv(out / 'scan_audit.csv', ['scan_id','scan_stamp_ns','odom_stamp_ns','dt_ms','x_m','y_m','yaw_rad','tf_status','valid_beams','decision','reason'], audits)
    key_rows, ext_rows, scan_index_rows = [], [], []
    for k, f in enumerate(selected):
        sid, s, o, e = f['scan_id'], f['scan'], f['odom'], f['extrinsic']
        key_rows.append({'scan_id':sid,'scan_file':f'scans/{sid}.csv','scan_stamp_ns':s['stamp'],'odom_stamp_ns':o['stamp'],'dt_ms':f'{f["dt_ns"]/1e6:.6f}',
                         'x_m':f'{o["x"]:.9f}','y_m':f'{o["y"]:.9f}','yaw_rad':f'{o["yaw"]:.12f}',
                         'odom_frame':o['frame'],'base_frame':o['child'],'laser_frame':s['frame'],
                         'angle_min_rad':f'{s["angle_min"]:.12f}','angle_increment_rad':f'{s["angle_increment"]:.12f}',
                         'range_min_m':f'{s["range_min"]:.12f}','range_max_m':f'{s["range_max"]:.6f}',
                         'laser_x_in_base_m':f'{e[0]:.9f}','laser_y_in_base_m':f'{e[1]:.9f}','laser_z_in_base_m':f'{e[2]:.9f}','laser_yaw_in_base_rad':f'{e[3]:.12f}','laser_qx':0.0,'laser_qy':0.0,'laser_qz':f'{math.sin(e[3]/2):.12f}','laser_qw':f'{math.cos(e[3]/2):.12f}',
                         'valid_beams':f['valid_beams']})
        ext_rows.append({'scan_id':sid,'scan_stamp_ns':s['stamp'],'parent_frame':'base_link','child_frame':'laser_frame','source_topic':'/tf','interpolation':'linear xyz; shortest-arc yaw','x_m':f'{e[0]:.9f}','y_m':f'{e[1]:.9f}','z_m':f'{e[2]:.9f}','yaw_rad':f'{e[3]:.12f}','qx':0.0,'qy':0.0,'qz':f'{math.sin(e[3]/2):.12f}','qw':f'{math.cos(e[3]/2):.12f}'})
        scan_path = scans_dir / f'{sid}.csv'
        with open(scan_path,'w',newline='',encoding='utf-8') as h:
            w=csv.writer(h); w.writerow(['beam_index','angle_rad','range_m','valid','x_base_m','y_base_m'])
            for i,r in enumerate(s['ranges']):
                angle=s['angle_min']+i*s['angle_increment']
                valid=valid_range(r, s['range_min'], s['range_max'])
                if valid:
                    xl,yl=r*math.cos(angle),r*math.sin(angle)
                    xb=e[0]+math.cos(e[3])*xl-math.sin(e[3])*yl
                    yb=e[1]+math.sin(e[3])*xl+math.cos(e[3])*yl
                    w.writerow([i,f'{angle:.12f}',f'{r:.9f}',1,f'{xb:.9f}',f'{yb:.9f}'])
                else:
                    w.writerow([i,f'{angle:.12f}',repr(r),0,'',''])
        scan_index_rows.append({'scan_id':sid,'file':f'scans/{sid}.csv','raw_scan_stamp_ns':s['stamp'],'raw_bag_record_stamp_ns':s['record'],'raw_frame_id':s['frame'],'beam_count':len(s['ranges']),'valid_beam_count':f['valid_beams'],'angle_min_rad':s['angle_min'],'angle_increment_rad':s['angle_increment'],'range_min_m':s['range_min'],'range_max_m':s['range_max']})
    write_csv(out/'keyframes.csv',list(key_rows[0]) if key_rows else [],key_rows)
    write_csv(out/'extrinsics_at_scans.csv',list(ext_rows[0]) if ext_rows else [],ext_rows)
    write_csv(out/'scan_index.csv',list(scan_index_rows[0]) if scan_index_rows else [],scan_index_rows)
    write_csv(out/'tf_static.csv',['topic','parent','child','stamp_ns','x_m','y_m','z_m','qx','qy','qz','qw','yaw_rad'],[
        {'topic':r['topic'],'parent':r['parent'],'child':r['child'],'stamp_ns':r['stamp'],'x_m':r['x'],'y_m':r['y'],'z_m':r['z'],'qx':r['qx'],'qy':r['qy'],'qz':r['qz'],'qw':r['qw'],'yaw_rad':r['yaw']} for r in tf_static])
    write_csv(out/'odom_all.csv',['header_stamp_ns','bag_record_stamp_ns','frame_id','child_frame_id','x_m','y_m','yaw_rad'],[
        {'header_stamp_ns':r['stamp'],'bag_record_stamp_ns':r['record'],'frame_id':r['frame'],'child_frame_id':r['child'],'x_m':f"{r['x']:.9f}",'y_m':f"{r['y']:.9f}",'yaw_rad':f"{r['yaw']:.12f}"} for r in odoms])
    write_csv(out/'laser_tf_all.csv',['header_stamp_ns','parent_frame','child_frame','x_m','y_m','z_m','qx','qy','qz','qw','yaw_rad'],[
        {'header_stamp_ns':r['stamp'],'parent_frame':r['parent'],'child_frame':r['child'],'x_m':f"{r['x']:.9f}",'y_m':f"{r['y']:.9f}",'z_m':f"{r['z']:.9f}",'qx':f"{r['qx']:.12f}",'qy':f"{r['qy']:.12f}",'qz':f"{r['qz']:.12f}",'qw':f"{r['qw']:.12f}",'yaw_rad':f"{r['yaw']:.12f}"} for r in laser_tf])
    summary={'bag_record_start_ns':start_ns,'bag_record_end_ns':end_ns,'scan_count':len(scans),'odom_count':len(odoms),
             'topic_counts':dict(topic_counts),'topic_types':topic_types,'scan_frame':scans[0]['frame'],
             'scan_angle_min_rad':scans[0]['angle_min'],'scan_angle_increment_rad':scans[0]['angle_increment'],
             'scan_range_min_m':scans[0]['range_min'],'scan_range_max_m':scans[0]['range_max'],
             'laser_tf_count':len(laser_tf),'laser_tf_first_ns':laser_tf[0]['stamp'],'laser_tf_last_ns':laser_tf[-1]['stamp'],
             'tf_static':[(r['parent'],r['child'],r['x'],r['y'],r['z'],r['yaw']) for r in tf_static],
             'kept_keyframes':len(selected),'first_scan_stamp_ns':first_scan}
    with open(out/'bag_summary.txt','w',encoding='utf-8') as f:
        for key,value in summary.items(): f.write(f'{key}={value}\n')
    print(summary)


if __name__=='__main__': main()
