"""Reproduce Week 4 acceptance checks; Python 3 standard library only."""
import csv
import math
from pathlib import Path
from week4 import ODOM, SCAN, PAIR, read_csv, pair_scans, choose_keyframes

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "results"
odom = read_csv(ROOT / "data" / "odom.csv", ODOM)
scan = read_csv(ROOT / "data" / "scans.csv", SCAN)
paired, log = pair_scans(reversed(scan), list(reversed(odom)))
ids = lambda rows: [row["scan_id"] for row in rows]


def saved(name):
    with (OUT / name).open(encoding="utf-8", newline="") as handle:
        reader = csv.DictReader(handle)
        assert reader.fieldnames == PAIR
        return list(reader)


assert len(paired) == 11 and ids(paired) == [f"S{i:02d}" for i in range(1, 12)]
assert log[5]["odom_t_ms"] == 800 and log[5]["dt_ms"] == 100
assert log[5]["tie_count"] == 2 and log[5]["reason"] == "tie_earlier"
assert log[-1]["dt_ms"] == 101 and log[-1]["status"] == "skipped"
assert [p["scan_t_ms"] for p in paired] == sorted(p["scan_t_ms"] for p in paired)
print("PASS pairing: input reversal, scan ordering, 100 ms tie, 101 ms omission")
true_pose = [0,1,2,3,4,4,5,6,7,8,9,9]
for s, idx in zip(scan, true_pose):
    x, y, yaw = map(float, (odom[idx]["x_m"], odom[idx]["y_m"], odom[idx]["yaw_deg"]))
    # Independent ray/rectangle intersection; nearest positive hit.
    for offset, column in zip((90, 0, -90), SCAN[2:]):
        a = math.radians(yaw + offset)
        dx, dy = math.cos(a), math.sin(a)
        hits = []
        if abs(dx) > 1e-10:
            hits.append(((6 if dx > 0 else 0) - x) / dx)
        if abs(dy) > 1e-10:
            hits.append(((4 if dy > 0 else 0) - y) / dy)
        assert math.isclose(min(hits), float(s[column]), abs_tol=1e-10)
print("PASS geometry: all 36 ranges independently intersect the fixed room walls")
before, before_log = choose_keyframes(paired, "0.30", naive_float=True)
high, hi_log = choose_keyframes(paired, "0.50")
low, lo_log = choose_keyframes(paired, "0.30")
assert ids(before) == ["S01", "S05", "S09", "S11"]
assert ids(high) == ["S01", "S05", "S10"]
assert ids(low) == ["S01", "S04", "S09", "S11"]
assert hi_log[4]["distance_m"] == "0.500000" and hi_log[4]["decision"] == "keep"
assert hi_log[6]["reference_scan_id"] == "S05" and hi_log[6]["distance_m"] == "0.000000"
assert lo_log[6]["reference_scan_id"] == "S04" and lo_log[6]["distance_m"] == "0.200000"
assert lo_log[2]["reference_scan_id"] == "S01" and lo_log[2]["decision"] == "skip"
assert before_log[3]["decision"] == "skip" and lo_log[3]["decision"] == "keep"
print("PASS references: accumulation, pure turn, fresh threshold runs")
print("PASS boundary retest: S04 skip -> keep at 0.30 m; S05 kept at exactly 0.50 m")
p, lo, hi = saved("paired_scans.csv"), saved("keyframes.csv"), saved("keyframes_050.csv")
assert lo == [row for row in p if row["scan_id"] in ids(low)]
assert hi == [row for row in p if row["scan_id"] in ids(high)]
assert p == [{k: str(v) for k, v in row.items()} for row in paired]
print("PASS exports: exact header, source row completeness, and ordered subset")
with (OUT / "comparison.csv").open("w", encoding="utf-8", newline="") as handle:
    writer = csv.writer(handle, lineterminator="\n")
    writer.writerow(["scan_id", "x_m", "y_m", "yaw_deg", "reference_050", "distance_050_m",
                     "decision_050", "reference_030", "distance_030_m", "decision_030"])
    for p_, hi_, lo_ in zip(paired, hi_log, lo_log):
        writer.writerow([p_["scan_id"], p_["x_m"], p_["y_m"], p_["yaw_deg"],
                         hi_["reference_scan_id"], hi_["distance_m"], hi_["decision"],
                         lo_["reference_scan_id"], lo_["distance_m"], lo_["decision"]])
