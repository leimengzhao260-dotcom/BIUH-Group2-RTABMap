import csv
from decimal import Decimal as D
import math
from pathlib import Path
import tempfile
import unittest

import week4 as w
from mapping_input import endpoints


class Week4Test(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.temp = tempfile.TemporaryDirectory()
        cls.addClassCleanup(cls.temp.cleanup)
        cls.path = Path(cls.temp.name)
        w.generate(cls.path)
        cls.pairs, trace = w.pair(w.read_csv(cls.path/'odom.csv',w.ODOM_FIELDS),
                                  w.read_csv(cls.path/'scans.csv',w.SCAN_FIELDS))
        cls.audit = {r[0]:r[1:] for r in trace}

    def test_official_csv_headers_and_identifiers(self):
        self.assertEqual(w.ODOM_FIELDS,('t_ms','x_m','y_m','yaw_deg'))
        self.assertEqual(w.SCAN_FIELDS,('scan_id','t_ms','r_left_m','r_front_m','r_right_m'))
        self.assertEqual(w.PAIR_FIELDS,('scan_id','scan_t_ms','odom_t_ms','dt_ms','x_m','y_m',
                                        'yaw_deg','r_left_m','r_front_m','r_right_m'))
        odoms=w.read_csv(self.path/'odom.csv',w.ODOM_FIELDS)
        scans=w.read_csv(self.path/'scans.csv',w.SCAN_FIELDS)
        self.assertEqual(len({r['scan_id'] for r in scans}),len(scans))
        self.assertEqual(len({r['t_ms'] for r in odoms}),len(odoms))
        self.assertEqual(len({r['t_ms'] for r in scans}),len(scans))

    def test_tie_selects_earlier(self):
        self.assertEqual(self.audit['S002'],(1100,1000,100,'paired'))
        self.assertEqual(self.audit['S010'],(2600,2400,200,'time_limit'))

    def test_exact_limit_is_inclusive_without_tie(self):
        self.assertEqual(self.audit['S014'],(3300,3200,100,'paired'))

    def test_cutoff_and_empty_odom(self):
        rows = [{'scan_id':f'S{i:03d}','t_ms':str(t),'r_left_m':'1','r_front_m':'2','r_right_m':'3'} for i,t in enumerate((899,900,901,1100,1101),1)]
        odom = [{'t_ms':'1000','x_m':'1','y_m':'1','yaw_deg':'0'}]
        pairs, _ = w.pair(odom,rows)
        self.assertEqual([p['scan_t_ms'] for p in pairs],[900,901,1100])
        self.assertTrue(all(a[-1]=='no_odometry' for a in w.pair([],rows)[1]))

    def test_nearest_can_be_later(self):
        scan = {'scan_id':'S000','t_ms':'1199','r_left_m':'1','r_front_m':'2','r_right_m':'3'}
        odoms = w.read_csv(self.path/'odom.csv',w.ODOM_FIELDS)
        self.assertEqual(w.pair(reversed(odoms),[scan])[0][0]['odom_t_ms'],1200)

    def test_rays_before_and_after_turn(self):
        self.assertEqual([w.first_wall(D('1.60'),D('1.20'),a) for a in (90,0,270)],
                         [D('2.80'),D('4.40'),D('1.20')])
        self.assertEqual([w.first_wall(D('1.60'),D('1.20'),a) for a in (180,90,0)],
                         [D('1.60'),D('2.80'),D('4.40')])

    def test_small_steps_accumulate_against_retained_frame(self):
        _,logs = w.select_frames(self.pairs,D('0.50'))
        self.assertEqual([(x[3],x[5],x[6]) for x in logs[2:6]],
                         [(1,D('.10'),0),(1,D('.20'),0),(1,D('.30'),0),(1,D('.50'),1)])

    def test_turn_does_not_update_reference(self):
        _,logs = w.select_frames(self.pairs,D('0.50'))
        self.assertEqual((logs[6][3],logs[6][5],logs[6][6]),(6,D('0'),0))
        self.assertEqual(logs[7][3],6)

    def test_independent_threshold_runs(self):
        def marks(threshold):
            return [x['scan_t_ms'] for x in w.select_frames(self.pairs,D(threshold))[0]]
        self.assertEqual(marks('.50'),[1000,1800,2800,3200])
        self.assertEqual(marks('.30'),[1000,1600,2400,2800,3200])

    def test_decimal_corrects_binary_boundary(self):
        self.assertLess(1.4-1.1,.30)
        _,trace = w.select_frames(self.pairs,D('.30'))
        self.assertEqual((trace[4][5],trace[4][6]),(D('.30'),1))

    def test_mapping_reader_and_complete_rows(self):
        kept,_ = w.select_frames(self.pairs,D('.30'))
        path = self.path/'keyframes.csv'
        w.write_csv(path,w.PAIR_FIELDS,([row[k] for k in w.PAIR_FIELDS] for row in kept))
        with path.open(newline='') as stream:
            self.assertEqual(list(csv.reader(stream))[1:],[[str(row[k]) for k in w.PAIR_FIELDS] for row in kept])
        points = list(endpoints(path))
        self.assertEqual(len(points),15)
        for _,_,x,y in points:
            self.assertTrue(any(math.isclose(v,wall,abs_tol=1e-9) for v,wall in ((x,0),(x,6),(y,0),(y,4))))


if __name__ == '__main__':
    unittest.main(verbosity=2)
