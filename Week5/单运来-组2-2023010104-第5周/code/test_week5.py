import csv
import math
from pathlib import Path
import unittest
import numpy as np
from week5_core import interpolate_tf, nearest_index, translation_at_least, valid_range, within_time_limit
from analyze_week5 import icp, project_three_beams, ray_box, rigid_delta, transform


ROOT = Path(__file__).resolve().parent


class Week5Tests(unittest.TestCase):
    def test_nearest_tie_chooses_earlier_stamp(self):
        self.assertEqual(nearest_index([900, 1100], 1000), 0)

    def test_nearest_scan_odom_100ms_boundary_acceptance(self):
        chosen = nearest_index([900, 1200], 1000)
        delta = abs([900, 1200][chosen] - 1000)
        self.assertEqual(delta, 100)
        self.assertTrue(within_time_limit(delta * 1_000_000))

    def test_over_100ms_is_over_limit(self):
        chosen = nearest_index([0, 1101], 1000)
        delta = abs([0, 1101][chosen] - 1000)
        self.assertGreater(delta, 100)
        self.assertFalse(within_time_limit(delta * 1_000_000))

    def test_exact_translation_threshold_is_retained(self):
        self.assertTrue(translation_at_least(0, 0, .3, 0, .3))
        self.assertFalse(translation_at_least(0, 0, .299, 0, .3))

    def test_range_endpoints_are_inclusive(self):
        self.assertTrue(valid_range(0.1, 0.1, 10.0))
        self.assertTrue(valid_range(10.0, 0.1, 10.0))

    def test_nonfinite_and_outside_range_rejected(self):
        for value in (float('nan'), float('inf'), 0.099, 10.001):
            self.assertFalse(valid_range(value, 0.1, 10.0))

    def test_tf_interpolation_and_yaw_shortest_arc(self):
        rows = [(0, 0, 0, 0, math.radians(179)), (10, 10, 4, 2, math.radians(-179))]
        got = interpolate_tf(rows, 5)
        self.assertAlmostEqual(got[0], 5)
        self.assertAlmostEqual(got[1], 2)
        self.assertAlmostEqual(abs(got[3]), math.pi)

    def test_tf_outside_bracket_is_missing(self):
        self.assertIsNone(interpolate_tf([(10, 1, 2, 3, 0), (20, 2, 3, 4, 0)], 9))

    def test_original_beam_index_angle_uses_radian_increment(self):
        angle_min, increment, index = -3.1415927410125732, 0.006289474666118622, 500
        self.assertAlmostEqual(angle_min + index * increment, 0.003144592047, places=10)

    def test_week4_project_has_three_rows_per_keyframe_and_zero_wall_error(self):
        with open(ROOT / 'data/week4_keyframes.csv', newline='', encoding='utf-8') as f:
            rows = list(csv.DictReader(f))
        checks = []
        for r in rows:
            for direction, rel in (('left', 90), ('front', 0), ('right', -90)):
                yaw = math.radians(float(r['yaw_deg'])) + math.radians(rel)
                checks.append(ray_box(float(r['x_m']), float(r['y_m']), yaw, float(r['r_'+direction+'_m'])))
        self.assertEqual(len(checks), 3 * len(rows))
        self.assertLess(max(x[3] for x in checks), 1e-9)
        self.assertTrue(all(x[4] for x in checks))

    def test_transform_then_inverse_round_trip(self):
        p = np.array([[1.2, -0.3], [0.0, 4.1]])
        q = transform(p, [0.19, 0.0, 0.06])
        back = transform(q, [-0.19*math.cos(.06), 0.19*math.sin(.06), -.06])
        np.testing.assert_allclose(back, p, atol=1e-12)

    def test_rigid_svd_recovers_known_transform(self):
        source = np.array([[0.,0.],[1.,0.],[0.,1.],[2.,3.]])
        expected = np.array([.3,-.2,.25])
        target = transform(source, expected)
        got = rigid_delta(source, target)
        np.testing.assert_allclose(got, expected, atol=1e-12)

    def test_icp_converges_for_identical_cloud(self):
        points = np.array([[0.,0.],[1.,0.],[0.,1.],[2.,3.],[3.,1.]])
        result = icp(points, points.copy(), [0.,0.,0.], .5)
        self.assertTrue(result['converged'])
        self.assertEqual(result['matches'], len(points))
        self.assertAlmostEqual(result['rmse'], 0.0, places=10)

    def test_icp_perturbed_copy_has_no_matches_and_is_rejectable(self):
        points = np.array([[0.,0.],[1.,0.],[0.,1.],[2.,3.],[3.,1.]])
        result = icp(points, points.copy(), [20.,20.,0.], .5)
        self.assertFalse(result['converged'])
        self.assertEqual(result['matches'], 0)
        self.assertTrue(math.isinf(result['rmse']))

    def test_real_candidate_count_is_keyframe_count_minus_one(self):
        with open(ROOT / 'data/keyframes.csv', newline='', encoding='utf-8') as f:
            frames = list(csv.DictReader(f))
        with open(ROOT / 'results/baseline/constraints.csv', newline='', encoding='utf-8') as f:
            edges = list(csv.DictReader(f))
        self.assertEqual(len(edges), len(frames)-1)


if __name__ == '__main__':
    unittest.main(verbosity=2)
