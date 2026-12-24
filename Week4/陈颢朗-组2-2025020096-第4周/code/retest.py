"""复现直接比较浮点距离时的漏选，并对同一张表重跑正式算法。"""
import math
from decimal import Decimal
from week4 import ROOT, POSE, RANGES, read_input, pair, select


def float_trial(rows, limit):
    old = []
    for row in rows:
        if old:
            last = old[-1]
            dx = float(row['x_m']) - float(last['x_m'])
            dy = float(row['y_m']) - float(last['y_m'])
            if math.hypot(dx, dy) < limit:
                continue
        old.append(row)
    return old


if __name__ == '__main__':
    scans = read_input(ROOT / 'scans.csv', ['scan_id', 't_ms'] + RANGES)
    odom = read_input(ROOT / 'odom.csv', ['t_ms'] + POSE)
    rows, _ = pair(scans, odom)
    for limit in ['0.50', '0.30']:
        before = float_trial(rows, float(limit))
        after, _ = select(rows, Decimal(limit))
        for label, result in [('float', before), ('decimal', after)]:
            print(limit, label, len(result), ' '.join(r['scan_id'] for r in result))
    print('S04 - S01:', float(rows[3]['x_m']) - float(rows[0]['x_m']))
