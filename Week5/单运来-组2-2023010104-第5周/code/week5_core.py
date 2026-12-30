"""Dependency-light helpers shared by bag extraction and its tests."""
import bisect
import math


def wrap(a):
    return (a + math.pi) % (2.0 * math.pi) - math.pi


def nearest_index(stamps, stamp):
    k = bisect.bisect_left(stamps, stamp)
    choices = [i for i in (k - 1, k) if 0 <= i < len(stamps)]
    return min(choices, key=lambda i: (abs(stamps[i] - stamp), stamps[i])) if choices else None


def interpolate_tf(rows, stamp):
    stamps = [r[0] for r in rows]
    k = bisect.bisect_left(stamps, stamp)
    if k < len(rows) and stamps[k] == stamp:
        return rows[k][1:]
    if k == 0 or k == len(rows):
        return None
    a, b = rows[k - 1], rows[k]
    ratio = (stamp - a[0]) / float(b[0] - a[0])
    dyaw = wrap(b[4] - a[4])
    return tuple(a[i] + ratio * (b[i] - a[i]) for i in (1, 2, 3)) + (wrap(a[4] + ratio * dyaw),)


def valid_range(value, range_min, range_max):
    return math.isfinite(value) and range_min <= value <= range_max


def within_time_limit(delta_ns, limit_ns=100_000_000):
    return abs(delta_ns) <= limit_ns


def translation_at_least(x0, y0, x1, y1, threshold=0.30):
    return math.hypot(x1-x0, y1-y0) >= threshold - 1e-12
