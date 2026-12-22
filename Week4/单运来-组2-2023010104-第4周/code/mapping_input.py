"""Read the provisional Week4 keyframe contract and project planar ray endpoints."""
import argparse
from math import cos, isfinite, radians, sin
from pathlib import Path

from week4 import LIMIT_MS, PAIR_FIELDS, read_csv, write_csv


def endpoints(path):
    previous = None
    for row in read_csv(path, PAIR_FIELDS):
        scan, odom, dt = (int(row[key]) for key in ('scan_t_ms','odom_t_ms','dt_ms'))
        if (previous is not None and scan <= previous) or not 0 <= dt <= LIMIT_MS or dt != abs(scan-odom):
            raise ValueError(f'Invalid time order or pairing at scan {scan}')
        x, y, yaw = (float(row[key]) for key in ('x_m','y_m','yaw_deg'))
        ranges = [float(row[key]) for key in ('r_left_m','r_front_m','r_right_m')]
        if not all(map(isfinite,(x,y,yaw,*ranges))) or min(ranges) <= 0:
            raise ValueError(f'Invalid geometry at scan {scan}')
        previous = scan
        for label, delta, distance in zip(('left','front','right'),(90,0,-90),ranges):
            angle = radians(yaw+delta)
            yield scan,label,x+distance*cos(angle),y+distance*sin(angle)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('keyframes',type=Path)
    parser.add_argument('output',type=Path)
    args = parser.parse_args()
    points = list(endpoints(args.keyframes))
    if not points:
        parser.error('no keyframes')
    write_csv(args.output,('scan_t_ms','beam','x_m','y_m'),
              ((scan,beam,f'{x:.6f}',f'{y:.6f}') for scan,beam,x,y in points))
    print(f'Read {len(points)//3} keyframes and projected {len(points)} beam endpoints without CSV conversion.')
