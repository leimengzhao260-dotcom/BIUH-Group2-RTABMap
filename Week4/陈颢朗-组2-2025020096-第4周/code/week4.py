"""用两张手工记录表生成配对表、逐帧判断和建图输入。"""
import csv
from decimal import Decimal, InvalidOperation
from pathlib import Path

ROOT = Path(__file__).resolve().parent
POSE = ['x_m', 'y_m', 'yaw_deg']
RANGES = ['r_left_m', 'r_front_m', 'r_right_m']
TIMES = ['scan_id', 'scan_t_ms', 'odom_t_ms', 'dt_ms']
FIELDS = TIMES + POSE + RANGES
LIMIT_MS = 100


def read_input(path, fields):
    with path.open(encoding='utf-8-sig', newline='') as f:
        reader = csv.DictReader(f)
        if reader.fieldnames != fields:
            raise ValueError(f'{path.name} 表头不匹配')
        rows = list(reader)
    if not rows:
        raise ValueError(f'{path.name} 为空')
    for number, row in enumerate(rows, 2):
        if None in row or not all(v and v.strip() for v in row.values()):
            raise ValueError(f'{path.name} 第 {number} 行字段缺失或多余')
        row['t_ms'] = int(row['t_ms'])
        for key in fields:
            if key in POSE + RANGES:
                try:
                    value = Decimal(row[key])
                except InvalidOperation as exc:
                    raise ValueError(f'{path.name} 第 {number} 行 {key} 无效') from exc
                if not value.is_finite() or (key in RANGES and value < 0):
                    raise ValueError(f'{path.name} 第 {number} 行 {key} 无效')
    for key in ('t_ms', 'scan_id'):
        if key in fields and len({r[key] for r in rows}) != len(rows):
            raise ValueError(f'{path.name} 的 {key} 重复')
    return sorted(rows, key=lambda r: r['t_ms'])


def pair(scans, odom):
    paired, audit = [], []
    for scan in scans:
        t = scan['t_ms']
        pose = min(odom, key=lambda p: (abs(p['t_ms'] - t), p['t_ms']))
        dt = abs(pose['t_ms'] - t)
        times = dict(zip(TIMES, (scan['scan_id'], t, pose['t_ms'], dt)))
        accepted = dt <= LIMIT_MS
        audit.append(dict(times, reason='accepted' if accepted else 'dt_over_100_ms'))
        if accepted:
            paired.append({**times, **{k: pose[k] for k in POSE},
                           **{k: scan[k] for k in RANGES}})
    return paired, audit


def select(rows, threshold):
    kept, decisions = [], []
    ref = None
    for row in rows:
        if ref is None:
            distance, keep = '', True
        else:
            dx = Decimal(row['x_m']) - Decimal(ref['x_m'])
            dy = Decimal(row['y_m']) - Decimal(ref['y_m'])
            squared = dx * dx + dy * dy
            distance = format(squared.sqrt(), '.6f')
            keep = squared >= threshold * threshold
        decisions.append(dict(scan_id=row['scan_id'], ref_id=ref['scan_id'] if ref else '',
                              distance_m=distance, decision='keep' if keep else 'skip'))
        if keep:
            kept.append(row)
            ref = row
    return kept, decisions


def write(path, fields, rows):
    with path.open('w', encoding='utf-8', newline='') as f:
        writer = csv.DictWriter(f, fieldnames=fields, lineterminator='\n')
        writer.writeheader()
        writer.writerows(rows)


def run(folder=ROOT):
    scans = read_input(folder / 'scans.csv', ['scan_id', 't_ms'] + RANGES)
    odom = read_input(folder / 'odom.csv', ['t_ms'] + POSE)
    paired, audit = pair(scans, odom)
    out = folder / 'results'
    out.mkdir(exist_ok=True)
    write(out / 'pair_log.csv', TIMES + ['reason'], audit)
    write(out / 'paired_scans.csv', FIELDS, paired)
    print(f"odom={len(odom)} scans={len(scans)} paired={len(paired)}")
    for event in audit:
        if event['reason'] != 'accepted':
            print(f"reject {event['scan_id']}: {event['dt_ms']} ms > {LIMIT_MS} ms")
    for limit, filename in [('0.50', 'keyframes_050.csv'), ('0.30', 'keyframes.csv')]:
        kept, decisions = select(paired, Decimal(limit))
        write(out / filename, FIELDS, kept)
        write(out / ('decisions_' + limit.replace('.', '') + '.csv'),
              ['scan_id', 'ref_id', 'distance_m', 'decision'], decisions)
        print(limit, 'm:', len(kept), ' '.join(r['scan_id'] for r in kept))


if __name__ == '__main__':
    run()
