import csv
import os

MAX_DT = 100

def read_odom(path):
    rows = []
    with open(path, newline='') as f:
        for r in csv.DictReader(f):
            rows.append({
                't_ms': int(r['t_ms']),
                'x_m': float(r['x_m']),
                'y_m': float(r['y_m']),
                'yaw_deg': float(r['yaw_deg']),
            })
    return rows

def read_scans(path):
    rows = []
    with open(path, newline='') as f:
        for r in csv.DictReader(f):
            rows.append({
                'scan_id': int(r['scan_id']),
                't_ms': int(r['t_ms']),
                'r_left_m': float(r['r_left_m']),
                'r_front_m': float(r['r_front_m']),
                'r_right_m': float(r['r_right_m']),
            })
    return rows

def find_nearest_odom(scan_t, odom_list):
    """
    找时间最近里程计：
    key = (abs(dt), odom_t) -> 等时差时取较早项
    """
    best = min(odom_list, key=lambda o: (abs(scan_t - o['t_ms']), o['t_ms']))
    dt = abs(scan_t - best['t_ms'])
    return best, dt

def main():
    base = os.path.expanduser('~/Week4')
    odom = read_odom(os.path.join(base, 'data/odom.csv'))
    scans = read_scans(os.path.join(base, 'data/scans.csv'))

    # 按扫描时间升序
    scans_sorted = sorted(scans, key=lambda s: s['t_ms'])

    out_path = os.path.join(base, 'results/paired_scans.csv')
    skipped = []

    with open(out_path, 'w', newline='') as f:
        w = csv.writer(f)
        w.writerow([
            'scan_id', 'scan_t_ms', 'odom_t_ms', 'dt_ms',
            'x_m', 'y_m', 'yaw_deg',
            'r_left_m', 'r_front_m', 'r_right_m'
        ])

        for s in scans_sorted:
            best, dt = find_nearest_odom(s['t_ms'], odom)
            if dt <= MAX_DT:
                w.writerow([
                    s['scan_id'], s['t_ms'], best['t_ms'], dt,
                    f"{best['x_m']:.2f}", f"{best['y_m']:.2f}", f"{best['yaw_deg']:.1f}",
                    f"{s['r_left_m']:.2f}", f"{s['r_front_m']:.2f}", f"{s['r_right_m']:.2f}"
                ])
            else:
                skipped.append((s['scan_id'], s['t_ms'], best['t_ms'], dt))

    print('Wrote:', out_path)
    print('Skipped (dt > 100):')
    for item in skipped:
        print(f"  scan_id={item[0]}, scan_t={item[1]}, nearest_odom_t={item[2]}, dt={item[3]}")

if __name__ == '__main__':
    main()
