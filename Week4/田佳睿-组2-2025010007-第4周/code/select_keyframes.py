import csv
import math
import os

THRESH = 0.50

def read_paired(path):
    rows = []
    with open(path, newline='') as f:
        for r in csv.DictReader(f):
            rows.append({
                'scan_id': int(r['scan_id']),
                'scan_t_ms': int(r['scan_t_ms']),
                'odom_t_ms': int(r['odom_t_ms']),
                'dt_ms': int(r['dt_ms']),
                'x_m': float(r['x_m']),
                'y_m': float(r['y_m']),
                'yaw_deg': float(r['yaw_deg']),
                'r_left_m': float(r['r_left_m']),
                'r_front_m': float(r['r_front_m']),
                'r_right_m': float(r['r_right_m']),
            })
    return rows

def dist(a, b):
    return math.hypot(a['x_m'] - b['x_m'], a['y_m'] - b['y_m'])

def main():
    base = os.path.expanduser('~/Week4')
    rows = read_paired(os.path.join(base, 'results/paired_scans.csv'))

    kept = []
    log = []
    ref = None

    for r in rows:
        if ref is None:
            kept.append(r)
            ref = r
            log.append((r['scan_id'], '-', 0.0, 'KEEP(first)'))
            continue

        d = dist(r, ref)
        # 浮点边界安全：>= THRESH 且接近边界时用 isclose
        keep = d >= THRESH or math.isclose(d, THRESH, abs_tol=1e-9)
        if keep:
            log.append((r['scan_id'], ref['scan_id'], d, 'KEEP'))
            kept.append(r)
            ref = r
        else:
            log.append((r['scan_id'], ref['scan_id'], d, 'SKIP'))

    # 写逐帧记录
    log_path = os.path.join(base, 'results/selection_050.csv')
    with open(log_path, 'w', newline='') as f:
        w = csv.writer(f)
        w.writerow(['scan_id', 'ref_scan_id', 'dist_m', 'decision'])
        for sid, refid, d, dec in log:
            w.writerow([sid, refid, f"{d:.3f}", dec])

    # 写关键帧
    kf_path = os.path.join(base, 'results/keyframes_050.csv')
    fields = ['scan_id','scan_t_ms','odom_t_ms','dt_ms','x_m','y_m','yaw_deg','r_left_m','r_front_m','r_right_m']
    with open(kf_path, 'w', newline='') as f:
        w = csv.DictWriter(f, fieldnames=fields)
        w.writeheader()
        for r in kept:
            w.writerow(r)

    print('Wrote:', log_path)
    print('Wrote:', kf_path)
    print(f'Total paired: {len(rows)}, kept: {len(kept)}')

if __name__ == '__main__':
    main()
