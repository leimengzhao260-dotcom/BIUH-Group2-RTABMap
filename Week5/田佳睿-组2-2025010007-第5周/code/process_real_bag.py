import csv
import math
import os

import rosbag
import numpy as np

BAG = os.path.expanduser('~/Week5/data/week5_laser.bag')
OUT_DIR = os.path.expanduser('~/Week5')
MAX_DT = 100          # ms
DIST_THRESH = 0.30    # m

def stamp_ms(stamp):
    return stamp.secs * 1000 + stamp.nsecs / 1e6

def quat_to_yaw(q):
    # q: geometry_msgs Quaternion
    siny = 2.0 * (q.w * q.z + q.x * q.y)
    cosy = 1.0 - 2.0 * (q.y * q.y + q.z * q.z)
    return math.atan2(siny, cosy)

def tf_to_matrix(tr):
    # 简化为平面变换 (x, y, yaw)
    tx = tr.transform.translation.x
    ty = tr.transform.translation.y
    q = tr.transform.rotation
    yaw = quat_to_yaw(q)
    return tx, ty, yaw

def main():
    os.makedirs(os.path.join(OUT_DIR, 'logs'), exist_ok=True)
    os.makedirs(os.path.join(OUT_DIR, 'results'), exist_ok=True)

    scans = []
    odoms = []
    tf_base_laser = []  # (t_ms, tx, ty, yaw)

    bag = rosbag.Bag(BAG)
    for topic, msg, t in bag.read_messages(topics=['/scan', '/odom', '/tf']):
        if topic == '/scan':
            scans.append(msg)
        elif topic == '/odom':
            odoms.append(msg)
        elif topic == '/tf':
            for tr in msg.transforms:
                if tr.header.frame_id.strip('/') == 'base_link' and tr.child_frame_id.strip('/') == 'laser_frame':
                    tx, ty, yaw = tf_to_matrix(tr)
                    tf_base_laser.append((stamp_ms(tr.header.stamp), tx, ty, yaw))
    bag.close()

    # 按时间排序
    scans.sort(key=lambda m: stamp_ms(m.header.stamp))
    odoms.sort(key=lambda m: stamp_ms(m.header.stamp))
    tf_base_laser.sort(key=lambda x: x[0])

    print(f"scans={len(scans)}, odoms={len(odoms)}, tf_base_laser={len(tf_base_laser)}")

    # 时间配对：最近 odom，等距取较早，<=100ms
    def find_nearest_odom(t_ms):
        # 二分或线性；数据量不大，线性扫也行，但用 bisect 更稳
        import bisect
        odom_ts = [stamp_ms(o.header.stamp) for o in odoms]
        idx = bisect.bisect_left(odom_ts, t_ms)
        candidates = []
        if idx > 0:
            candidates.append(odoms[idx - 1])
        if idx < len(odoms):
            candidates.append(odoms[idx])
        best = min(candidates, key=lambda o: (abs(stamp_ms(o.header.stamp) - t_ms), stamp_ms(o.header.stamp)))
        dt = abs(stamp_ms(best.header.stamp) - t_ms)
        return best, dt

    # 选关键帧
    log_path = os.path.join(OUT_DIR, 'logs/frame_selection_log.csv')
    kf_path = os.path.join(OUT_DIR, 'results/real_keyframes.csv')
    ext_path = os.path.join(OUT_DIR, 'results/extrinsics.csv')
    scan_dir = os.path.join(OUT_DIR, 'results/kf_scans')
    os.makedirs(scan_dir, exist_ok=True)

    kept = []
    last_kept_xy = None

    log_rows = []
    kf_rows = []

    with open(ext_path, 'w', newline='') as fe:
        we = csv.writer(fe)
        we.writerow(['scan_id', 'tf_t_ms', 'tx', 'ty', 'yaw_rad'])
        for i, s in enumerate(scans, start=1):
            s_ms = stamp_ms(s.header.stamp)
            odom, dt = find_nearest_odom(s_ms)
            if dt > MAX_DT:
                log_rows.append([i, f"{s.header.stamp.secs}.{s.header.stamp.nsecs:09d}", 'SKIP_DT', f"{dt:.3f}", '', '', '', ''])
                continue

            o_ms = stamp_ms(odom.header.stamp)
            ox = odom.pose.pose.position.x
            oy = odom.pose.pose.position.y
            oyaw = quat_to_yaw(odom.pose.pose.orientation)

            # 选帧：首帧保留，其后与最后保留帧比平面距离 >= 0.30
            if last_kept_xy is None:
                decision = 'KEEP_FIRST'
                keep = True
                dist = 0.0
            else:
                dist = math.hypot(ox - last_kept_xy[0], oy - last_kept_xy[1])
                keep = dist >= DIST_THRESH - 1e-9  # 容忍浮点
                decision = 'KEEP' if keep else 'SKIP_DIST'

            # 找扫描时刻最近的 base_link->laser_frame
            tf_ts = [x[0] for x in tf_base_laser]
            import bisect
            idx_tf = bisect.bisect_left(tf_ts, s_ms)
            cand_tf = []
            if idx_tf > 0:
                cand_tf.append(tf_base_laser[idx_tf - 1])
            if idx_tf < len(tf_base_laser):
                cand_tf.append(tf_base_laser[idx_tf])
            if cand_tf:
                best_tf = min(cand_tf, key=lambda x: abs(x[0] - s_ms))
                tf_dt = abs(best_tf[0] - s_ms)
                tx, ty, tyaw = best_tf[1], best_tf[2], best_tf[3]
            else:
                tf_dt = float('inf')
                tx = ty = tyaw = 0.0
                keep = False
                decision = 'SKIP_NO_TF'

            # 有效束：有限且 range_min<=r<=range_max
            ranges = np.array(s.ranges, dtype=float)
            valid = np.isfinite(ranges) & (ranges >= s.range_min) & (ranges <= s.range_max)
            n_valid = int(valid.sum())

            log_rows.append([
                i, f"{s.header.stamp.secs}.{s.header.stamp.nsecs:09d}", decision,
                f"{dt:.3f}", f"{ox:.4f}", f"{oy:.4f}", f"{oyaw:.6f}", n_valid
            ])

            if keep:
                last_kept_xy = (ox, oy)
                # 保存有效点（车体系）：p_base = T_base_laser * p_laser
                # p_laser = (r cos a, r sin a), a = angle_min + k*angle_increment
                pts = []
                for k in range(len(ranges)):
                    if not valid[k]:
                        continue
                    r = ranges[k]
                    a = s.angle_min + k * s.angle_increment
                    lx = r * math.cos(a)
                    ly = r * math.sin(a)
                    # 平面外参变换
                    bx = tx + math.cos(tyaw) * lx - math.sin(tyaw) * ly
                    by = ty + math.sin(tyaw) * lx + math.cos(tyaw) * ly
                    pts.append((k, bx, by))

                scan_file = os.path.join(scan_dir, f"kf_{i:04d}.csv")
                with open(scan_file, 'w', newline='') as fs:
                    ws = csv.writer(fs)
                    ws.writerow(['ring_idx', 'x_base', 'y_base'])
                    ws.writerows(pts)

                kf_rows.append([
                    i,
                    f"{s.header.stamp.secs}.{s.header.stamp.nsecs:09d}",
                    f"{odom.header.stamp.secs}.{odom.header.stamp.nsecs:09d}",
                    f"{dt:.3f}",
                    f"{ox:.4f}", f"{oy:.4f}", f"{oyaw:.6f}",
                    s.header.frame_id, odom.header.frame_id,
                    n_valid, os.path.basename(scan_file)
                ])

                we.writerow([i, f"{best_tf[0]:.3f}", f"{tx:.4f}", f"{ty:.4f}", f"{tyaw:.6f}"])

    with open(log_path, 'w', newline='') as f:
        w = csv.writer(f)
        w.writerow(['scan_index', 'scan_stamp_s', 'decision', 'dt_ms', 'odom_x', 'odom_y', 'odom_yaw', 'n_valid'])
        w.writerows(log_rows)

    with open(kf_path, 'w', newline='') as f:
        w = csv.writer(f)
        w.writerow(['scan_id', 'scan_stamp_s', 'odom_stamp_s', 'dt_ms',
                    'x_m', 'y_m', 'yaw_rad', 'scan_frame', 'odom_frame', 'n_valid', 'points_file'])
        w.writerows(kf_rows)

    print('Wrote:', log_path)
    print('Wrote:', kf_path)
    print('Wrote:', ext_path)
    print('Kept keyframes:', len(kf_rows))

if __name__ == '__main__':
    main()
