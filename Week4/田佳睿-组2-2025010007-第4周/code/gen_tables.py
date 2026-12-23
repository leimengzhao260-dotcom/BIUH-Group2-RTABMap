import csv
import math
import os

X_MAX, Y_MAX = 4.0, 3.0

def ray_to_wall(x, y, angle_deg):
    a = math.radians(angle_deg)
    dx, dy = math.cos(a), math.sin(a)
    dists = []
    if dx > 1e-9:
        dists.append((X_MAX - x) / dx)
    elif dx < -1e-9:
        dists.append((0.0 - x) / dx)
    if dy > 1e-9:
        dists.append((Y_MAX - y) / dy)
    elif dy < -1e-9:
        dists.append((0.0 - y) / dy)
    dists = [d for d in dists if d > 0]
    return min(dists) if dists else 0.0

def make_pose_list():
    poses = []
    t = 1000
    for i in range(7):
        x = round(1.0 + 0.1 * i, 2)
        poses.append((t, x, 1.0, 0.0))
        t += 200
    for i in range(1, 4):
        yaw = 30.0 * i
        poses.append((t, 1.6, 1.0, yaw))
        t += 200
    for i in range(1, 6):
        y = round(1.0 + 0.1 * i, 2)
        poses.append((t, 1.6, y, 90.0))
        t += 200
    return poses

def main():
    base = os.path.dirname(os.path.abspath(__file__))
    poses = make_pose_list()

    odom_path = os.path.join(base, 'odom.csv')
    with open(odom_path, 'w', newline='') as f:
        w = csv.writer(f)
        w.writerow(['t_ms', 'x_m', 'y_m', 'yaw_deg'])
        for (t, x, y, yaw) in poses:
            w.writerow([t, f"{x:.2f}", f"{y:.2f}", f"{yaw:.1f}"])

    scans = []
    scan_id = 1
    for idx, (t, x, y, yaw) in enumerate(poses):
        if idx == 2:
            # 等时差：1500 在 1400/1600 中间，差100/100，取较早1400
            st = 1500
        else:
            st = t + 30

        rl = ray_to_wall(x, y, yaw + 90.0)
        rf = ray_to_wall(x, y, yaw)
        rr = ray_to_wall(x, y, yaw - 90.0)
        scans.append((scan_id, st, rl, rf, rr))
        scan_id += 1

    # 额外加一帧超限：时间 3950，离最近 odom(3800) 差150 > 100，应跳过
    st_out = 3950
    x, y, yaw = 1.6, 1.5, 90.0
    rl = ray_to_wall(x, y, yaw + 90.0)
    rf = ray_to_wall(x, y, yaw)
    rr = ray_to_wall(x, y, yaw - 90.0)
    scans.append((scan_id, st_out, rl, rf, rr))

    scans_path = os.path.join(base, 'scans.csv')
    with open(scans_path, 'w', newline='') as f:
        w = csv.writer(f)
        w.writerow(['scan_id', 't_ms', 'r_left_m', 'r_front_m', 'r_right_m'])
        for (sid, st, rl, rf, rr) in scans:
            w.writerow([sid, st, f"{rl:.2f}", f"{rf:.2f}", f"{rr:.2f}"])

    print('Wrote:', odom_path)
    print('Wrote:', scans_path)
    print(f'odom rows: {len(poses)}, scan rows: {len(scans)}')

if __name__ == '__main__':
    main()
