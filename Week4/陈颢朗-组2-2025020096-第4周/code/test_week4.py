"""复核本周手工数据、配对规则和选帧结果。"""
import csv
from decimal import Decimal
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest

from week4 import ROOT, POSE, RANGES, pair, read_input, select


def read(name):
    with (ROOT / name).open(encoding='utf-8', newline='') as f:
        return list(csv.DictReader(f))


class Week4(unittest.TestCase):
    def test_pairing(self):
        scans = read_input(ROOT / 'scans.csv', ['scan_id', 't_ms'] + RANGES)
        odom = read_input(ROOT / 'odom.csv', ['t_ms'] + POSE)
        rows, audit = pair(scans, odom[::-1])  # 较晚项在前，仍应选较早项
        self.assertEqual((len(scans), len(odom), len(rows)), (18, 20, 17))
        self.assertEqual((audit[2]['odom_t_ms'], audit[2]['dt_ms']), (1950, 50))
        self.assertEqual((audit[3]['dt_ms'], audit[3]['reason']), (100, 'accepted'))
        self.assertEqual((audit[6]['dt_ms'], audit[6]['reason']), (101, 'dt_over_100_ms'))
        self.assertNotIn('S07', [r['scan_id'] for r in rows])

    def test_raw_walls(self):
        # 手绘路线的 18 个扫描位置，单位 cm，包含未配对的 S07。
        poses = [(x, 100, 0) for x in (110,120,130,140,160,170,180,190,210)]
        poses += [(210, y, 90) for y in (100,110,130,150,160,180,200,210,230)]
        scans = read('scans.csv')
        self.assertEqual(len(scans), len(poses))
        for scan, (x,y,yaw) in zip(scans, poses):
            ranges = (400-y,600-x,y) if yaw == 0 else (x,400-y,600-x)
            self.assertEqual(tuple(Decimal(scan[k])*100 for k in RANGES), ranges)

    def test_outputs(self):
        odom = {int(r['t_ms']): r for r in read('odom.csv')}
        rows = read('results/paired_scans.csv')
        fields = 'scan_id,scan_t_ms,odom_t_ms,dt_ms,x_m,y_m,yaw_deg,r_left_m,r_front_m,r_right_m'
        self.assertEqual(','.join(rows[0]), fields)
        expected = []
        for scan in read('scans.csv'):
            t = int(scan['t_ms'])
            dt, u = sorted((abs(t-v), v) for v in odom)[0]
            if dt <= 100:
                expected.append([scan['scan_id'], str(t), str(u), str(dt)]
                                + [odom[u][k] for k in POSE] + [scan[k] for k in RANGES])
        self.assertEqual([list(r.values()) for r in rows], expected)
        for limit, name, indices in [(50,'keyframes_050',[1,5,9,13,16]),
                                     (30,'keyframes',[1,4,6,9,12,14,16,18])]:
            kept = read('results/' + name + '.csv')
            self.assertEqual(','.join(kept[0]), fields)
            self.assertEqual([r['scan_id'] for r in kept], [f'S{i:02}' for i in indices])
            log = read(f'results/decisions_{limit:03}.csv')
            self.assertEqual(len(log), len(rows))
            ref = None
            for row, entry in zip(rows, log):
                self.assertEqual(entry['scan_id'], row['scan_id'])
                self.assertEqual(entry['ref_id'], ref['scan_id'] if ref else '')
                if ref:
                    dx,dy = [int(Decimal(row[k])*100)-int(Decimal(ref[k])*100)
                             for k in ('x_m','y_m')]
                    dist_cm = (dx*dx+dy*dy)**0.5
                    self.assertAlmostEqual(float(entry['distance_m']), dist_cm/100, places=6)
                    self.assertEqual(entry['decision'], 'keep' if dist_cm >= limit else 'skip')
                if entry['decision'] == 'keep':
                    self.assertEqual(row, kept.pop(0))
                    ref = row
            self.assertFalse(kept)

    def test_euclidean_and_rounding(self):
        rows = [dict(scan_id=i, x_m=x, y_m=y) for i,x,y in
                [('A','0','0'),('B','0.4999999','0'),('C','0.30','0.40')]]
        kept, log = select(rows, Decimal('0.50'))
        self.assertEqual([r['scan_id'] for r in kept], ['A','C'])
        self.assertEqual(log[2]['ref_id'], 'A')
        self.assertEqual(select([], Decimal('0.30')), ([], []))

    def test_bad_inputs_and_sorting(self):
        with TemporaryDirectory() as folder:
            path = Path(folder) / 'sample.csv'
            fields = ['scan_id','t_ms'] + RANGES
            header = ','.join(fields) + '\n'
            line = 'A,3,1,2,3\n'
            for data in ['', header, header + line + 'A,4,1,2,3', header + line + 'B,3,1,2,3',
                         header + 'B,2.5,1,2,3', header + 'B,2,1,-1,3', header + 'B,2,1,2',
                         header + 'B,2,NaN,1,2', header + 'B,2,abc,1,2']:
                path.write_text(data)
                with self.assertRaises(ValueError):
                    read_input(path, fields)
            path.write_text(header + line + 'B,2,1,2,3')
            self.assertEqual([s['scan_id'] for s in read_input(path, fields)], ['B','A'])


if __name__ == '__main__':
    unittest.main(verbosity=2)
