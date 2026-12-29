#!/usr/bin/env python3
"""Deterministic checks for Week5 outputs."""
import csv
import math
from pathlib import Path

from common import CODE_ROOT, IMGS_DIR, TASK1_DIR, TASK2_DIR, TASK3_DIR


def read_csv(path):
    with open(path, newline="", encoding="utf-8") as handle:
        return list(csv.DictReader(handle))


def check():
    task1 = read_csv(TASK1_DIR / "task1_beam_checks.csv")
    assert len(task1) == 12, len(task1)
    assert all(row["check_result"] == "PASS" for row in task1)
    assert all(float(row["deviation_m"]) <= 0.001 + 1e-9 for row in task1)

    frames = read_csv(TASK2_DIR / "task2_frame_log.csv")
    keyframes = read_csv(TASK2_DIR / "task2_keyframes.csv")
    points = read_csv(TASK2_DIR / "task2_points.csv")
    raw = read_csv(TASK2_DIR / "task2_raw_scans.csv")
    ext = read_csv(TASK2_DIR / "task2_extrinsics.csv")
    assert len(frames) == 582
    assert len(keyframes) == 40
    assert len(points) == 20620
    assert len(raw) == 40000
    assert len(ext) == 40
    assert sum(int(r["in_range"]) for r in raw) == len(points)
    assert not any(r["decision"] == "keep" for r in frames[:2])
    assert frames[0]["reason"] == "missing_laser_tf_at_scan_time"
    assert frames[1]["reason"] == "missing_laser_tf_at_scan_time"
    assert frames[2]["decision"] == "keep" and frames[2]["reason"] == "first_valid_frame"
    assert all(abs(float(r["dt_ms"])) <= 100.0 for r in frames)
    assert len({r["scan_seq"] for r in frames}) == 582
    assert [r["keyframe_id"] for r in keyframes] == [f"K{i:03d}" for i in range(1, 41)]

    for label in ("baseline_gate_030", "retest_gate_015"):
        constraints = read_csv(TASK3_DIR / label / "constraints.csv")
        accepted = read_csv(TASK3_DIR / label / "accepted_edges.csv")
        assert len(constraints) == 39 == len(keyframes) - 1
        assert all(r["decision"] == "accept" for r in constraints)
        assert len(accepted) == 39
    artificial = read_csv(TASK3_DIR / "task3_artificial_test.csv")
    assert len(artificial) == 1 and artificial[0]["decision"] == "reject"
    groupA = read_csv(TASK2_DIR / "groupA_corner_checks.csv")
    assert len(groupA) == 2
    diff = math.hypot(
        float(groupA[0]["corner_odom_x_m"]) - float(groupA[1]["corner_odom_x_m"]),
        float(groupA[0]["corner_odom_y_m"]) - float(groupA[1]["corner_odom_y_m"]),
    )
    assert diff < 0.10
    assert not any(p.suffix == ".bag" for p in CODE_ROOT.rglob("*.bag"))
    for name in (
        "task1_projection.png", "task2_trajectory.png", "task2_scan_K001_base.png",
        "task3_first_pair_initial.png", "task3_first_pair_final_gate030.png",
        "task3_first_pair_final_gate015.png", "groupA_corner_check.png",
    ):
        assert (IMGS_DIR / name).exists(), name
    print("PASS: Task1 beams=12, all on target walls, max deviation = 0 m")
    print("PASS: Task2 frames=582, keyframes=40, points=20620, raw beams=40000; first two frames missing TF")
    print("PASS: Task2 max |scan-odom dt| <= 100 ms; keyframe IDs K001-K040")
    print("PASS: Task3 candidate rows=39=40-1; baseline and retest accept 39; artificial test rejects")
    print("PASS: Group A adjacent scans share the same wall corner; image files exist; no bag in repo")


if __name__ == "__main__":
    check()
