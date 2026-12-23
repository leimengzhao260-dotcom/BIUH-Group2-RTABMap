#!/usr/bin/env python3
"""Small deterministic checks for the Week 4 inputs and outputs."""

import csv
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
PAIRED_HEADER = ("scan_id,scan_t_ms,odom_t_ms,dt_ms,x_m,y_m,yaw_deg,"
                 "r_left_m,r_front_m,r_right_m")


def rows(path):
    with open(path, newline="", encoding="utf-8") as handle:
        return list(csv.DictReader(handle))


def check():
    odom = rows(ROOT / "data" / "odom.csv")
    scans = rows(ROOT / "data" / "scans.csv")
    paired = rows(ROOT / "results" / "paired_scans.csv")
    decisions = rows(ROOT / "results" / "pairing_decisions.csv")
    keyframes_050 = rows(ROOT / "results" / "keyframes_050.csv")
    keyframes_030 = rows(ROOT / "results" / "keyframes.csv")

    assert len(odom) == 16 and len({r["t_ms"] for r in odom}) == 16
    assert len(scans) == 19 and len({r["scan_id"] for r in scans}) == 19
    assert len({r["t_ms"] for r in scans}) == 19
    assert len(paired) == 17 and len(decisions) == 19
    skipped = [r["scan_id"] for r in decisions if r["decision"] == "skipped"]
    assert skipped == ["S012", "S013"], skipped
    by_id = {r["scan_id"]: r for r in paired}
    assert by_id["S002"]["odom_t_ms"] == "0" and by_id["S002"]["dt_ms"] == "100"
    assert by_id["S011"]["odom_t_ms"] == "1800" and by_id["S011"]["dt_ms"] == "100"
    assert "S012" not in by_id and "S013" not in by_id
    assert [r["scan_id"] for r in keyframes_050] == ["S001", "S007", "S018"]
    assert [r["scan_id"] for r in keyframes_030] == ["S001", "S005", "S008", "S017"]
    with open(ROOT / "results" / "paired_scans.csv", encoding="utf-8") as handle:
        assert handle.readline().strip() == PAIRED_HEADER
    with open(ROOT / "results" / "keyframes.csv", encoding="utf-8") as handle:
        assert handle.readline().strip() == PAIRED_HEADER
    paired_times = [int(r["scan_t_ms"]) for r in paired]
    assert paired_times == sorted(paired_times)
    print("PASS: 16 unique odom rows; 19 unique scan ids/times")
    print("PASS: 17 accepted pairs; S001/S002 tie; S011 dt=100; S012/S013 rejected")
    print("PASS: 0.50 m kept S001,S007,S018; 0.30 m kept S001,S005,S008,S017")
    print("PASS: paired_scans.csv and keyframes.csv have the required header")


if __name__ == "__main__":
    check()
