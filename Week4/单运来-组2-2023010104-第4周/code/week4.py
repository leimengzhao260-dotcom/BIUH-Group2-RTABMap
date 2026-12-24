"""Build and process the Week4 self-designed rectangle simulation."""
import argparse
from bisect import bisect_left
import csv
from decimal import Decimal as D
from pathlib import Path
from math import sqrt

ODOM_FIELDS = ('t_ms', 'x_m', 'y_m', 'yaw_deg')
SCAN_FIELDS = ('scan_id', 't_ms', 'r_left_m', 'r_front_m', 'r_right_m')
PAIR_FIELDS = ('scan_id', 'scan_t_ms', 'odom_t_ms', 'dt_ms', 'x_m', 'y_m', 'yaw_deg',
               'r_left_m', 'r_front_m', 'r_right_m')
POSITION = ('x_m', 'y_m')
ROUTE = [
    (1000,'1.10','1.20',0), (1200,'1.20','1.20',0), (1400,'1.30','1.20',0),
    (1600,'1.40','1.20',0), (1800,'1.60','1.20',0), (2000,'1.60','1.20',90),
    (2200,'1.60','1.35',90), (2400,'1.60','1.50',90), (2800,'1.60','1.80',90),
    (3000,'1.60','2.00',90), (3200,'1.60','2.30',90)
]
SCAN_TIMES = [1000, 1100, 1200, 1400, 1600, 1800, 2000, 2200, 2400, 2600, 2800, 3000, 3200, 3300]
WIDTH, HEIGHT = D('6'), D('4')
LIMIT_MS = 100
# Unit vectors at quadrant-aligned headings, measured CCW from global +X.
DIRECTIONS = {0:(1,0), 90:(0,1), 180:(-1,0), 270:(0,-1)}


def write_csv(path, fields, rows):
    with path.open('w', encoding='utf-8', newline='') as stream:
        writer = csv.writer(stream)
        writer.writerow(fields)
        writer.writerows(rows)


def read_csv(path, expected):
    with path.open(encoding='utf-8', newline='') as stream:
        reader = csv.DictReader(stream)
        if tuple(reader.fieldnames or ()) != expected:
            raise ValueError(f'{path.name}: expected header {expected}')
        rows = list(reader)
        if any(set(row) != set(expected) or any(v is None or v == '' for v in row.values()) for row in rows):
            raise ValueError(f'{path.name}: incomplete or extra columns')
        return rows


def first_wall(x, y, bearing):
    dx, dy = DIRECTIONS[bearing % 360]
    candidates = []
    if dx:
        candidates.append(((WIDTH if dx > 0 else D(0))-x)/dx)
    if dy:
        candidates.append(((HEIGHT if dy > 0 else D(0))-y)/dy)
    return min(distance for distance in candidates if distance >= 0)


def generate(directory):
    write_csv(directory/'odom.csv', ODOM_FIELDS, ROUTE)
    # The vehicle stays at the first pose through 1100 and stays at the final
    # pose through 3300. At 2600 it is halfway between the surrounding samples.
    poses = {t:(D(x),D(y),yaw) for t,x,y,yaw in ROUTE}
    poses.update({1100:poses[1000], 2600:(D('1.60'),D('1.65'),90), 3300:poses[3200]})
    write_csv(directory/'scans.csv', SCAN_FIELDS, (
        (f'S{number:03d}', t, *(first_wall(x,y,yaw+offset) for offset in (90,0,-90)))
        for number,t in enumerate(SCAN_TIMES,1) for x,y,yaw in (poses[t],)
    ))
    write_csv(directory/'simulation_truth.csv', ODOM_FIELDS, ((t,*poses[t]) for t in SCAN_TIMES))


def pair(odoms, scans):
    odoms = sorted(odoms, key=lambda row:int(row['t_ms']))
    times = [int(row['t_ms']) for row in odoms]
    if len(times) != len(set(times)):
        raise ValueError('Odometry timestamps must be unique')
    matched, audit = [], []
    scan_ids = [row['scan_id'] for row in scans]
    if len(scan_ids) != len(set(scan_ids)):
        raise ValueError('Scan IDs must be unique')
    if len({int(row['t_ms']) for row in scans}) != len(scans):
        raise ValueError('Scan timestamps must be unique')
    for scan in sorted(scans,key=lambda row:int(row['t_ms'])):
        t = int(scan['t_ms'])
        i = bisect_left(times,t)
        indexes = range(max(0,i-1),min(len(times),i+1))
        best = min(indexes,key=lambda j:(abs(times[j]-t),times[j]),default=None)
        offset = abs(times[best]-t) if best is not None else None
        reason = 'no_odometry' if best is None else 'time_limit' if offset > LIMIT_MS else 'paired'
        audit.append((scan['scan_id'],t,times[best] if best is not None else '',offset,reason))
        if reason == 'paired':
            matched.append(dict(zip(PAIR_FIELDS,(scan['scan_id'],t,times[best],offset,
                *(odoms[best][k] for k in ODOM_FIELDS[1:]),
                *(scan[k] for k in SCAN_FIELDS[2:])))))
    return matched,audit


def select_frames(rows, threshold):
    kept, decisions = [], []
    reference, reference_number = None, None
    for number,row in enumerate(rows,1):
        squared = (sum((D(row[key])-D(reference[key]))**2 for key in POSITION)
                   if reference is not None else None)
        accepted = reference is None or squared >= threshold**2
        reason = 'first' if reference is None else 'reached_threshold' if accepted else 'below_threshold'
        decisions.append((number,row['scan_id'],row['scan_t_ms'],reference_number,
                          reference['scan_id'] if reference is not None else '',
                          squared.sqrt() if squared is not None else None, int(accepted),reason))
        if accepted:
            kept.append(row)
            reference, reference_number = row, number
    return kept,decisions


def run(directory, use_existing=False):
    directory.mkdir(parents=True,exist_ok=True)
    if not use_existing:
        generate(directory)
    odoms = read_csv(directory/'odom.csv',ODOM_FIELDS)
    scans = read_csv(directory/'scans.csv',SCAN_FIELDS)
    pairs,audit = pair(odoms,scans)
    write_csv(directory/'paired_scans.csv',PAIR_FIELDS,([r[k] for k in PAIR_FIELDS] for r in pairs))
    write_csv(directory/'pair_audit.csv',('scan_id','scan_t_ms','candidate_odom_t_ms','dt_ms','result'),audit)
    print(f'SIMULATED: {len(odoms)} odometry records, {len(scans)} scans, {len(pairs)} paired, {len(scans)-len(pairs)} skipped')
    for threshold in ('0.50','0.30'):
        kept,decisions = select_frames(pairs,D(threshold))
        write_csv(directory/('keyframes.csv' if threshold=='0.30' else 'keyframes_050.csv'),
                  PAIR_FIELDS,([r[k] for k in PAIR_FIELDS] for r in kept))
        write_csv(directory/f'decisions_{threshold.replace(".","")}.csv',
                  ('paired_number','scan_id','scan_t_ms','reference_number','reference_scan_id','distance_m','keep','result'),
                  decisions)
        print(f'{threshold} m: {len(kept)} kept at scan timestamps {[r["scan_t_ms"] for r in kept]}')
    x = 1.4-1.1
    print(f'Boundary retest: float(1.4)-float(1.1)={x:.17g}; naive keep={x >= .30}; '
          f'Decimal delta={D("1.40")-D("1.10")}; corrected keep={D("1.40")-D("1.10") >= D("0.30")}')


if __name__ == '__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--data',type=Path,default=Path(__file__).with_name('data'))
    parser.add_argument('--use-existing',action='store_true',help='process existing odom.csv and scans.csv without replacing them')
    args=parser.parse_args()
    run(args.data,args.use_existing)
