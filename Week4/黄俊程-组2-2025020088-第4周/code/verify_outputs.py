#!/usr/bin/env python3
"""Check the Week 4 inputs, headers, ordering and edge cases."""

from __future__ import annotations

import csv
from pathlib import Path

from week4_lib import PAIRED_FIELDS, read_csv

ROOT = Path(__file__).resolve().parents[1]


def header(path: Path) -> list[str]:
    with path.open("r", encoding="utf-8", newline="") as f:
        return next(csv.reader(f))


def main() -> None:
    odom = read_csv(ROOT / "data" / "odom.csv")
    scans = read_csv(ROOT / "data" / "scans.csv")
    paired = read_csv(ROOT / "result" / "paired_scans.csv")
    kf_050 = read_csv(ROOT / "result" / "keyframes_050.csv")
    kf_030 = read_csv(ROOT / "result" / "keyframes.csv")
    audit = read_csv(ROOT / "result" / "pairing_audit.csv")

    checks: list[str] = []

    assert header(ROOT / "data" / "odom.csv") == [
        "t_ms", "x_m", "y_m", "yaw_deg"]
    assert header(ROOT / "data" / "scans.csv") == [
        "scan_id", "t_ms", "r_left_m", "r_front_m", "r_right_m"]
    assert header(ROOT / "result" / "paired_scans.csv") == PAIRED_FIELDS
    assert header(ROOT / "result" / "keyframes.csv") == PAIRED_FIELDS
    checks.append("CSV headers match the task description")

    assert len({r["scan_id"] for r in scans}) == len(scans)
    assert len({r["t_ms"] for r in scans}) == len(scans)
    assert len({r["t_ms"] for r in odom}) == len(odom)
    checks.append(f"unique ids/times: {len(scans)} scans, {len(odom)} odom rows")

    assert len(paired) == 74
    assert [int(r["scan_t_ms"]) for r in paired] == sorted(
        int(r["scan_t_ms"]) for r in paired)
    assert all(int(r["dt_ms"]) <= 100 for r in paired)
    assert all(int(r["dt_ms"]) == abs(
        int(r["odom_t_ms"]) - int(r["scan_t_ms"])) for r in paired)
    checks.append(f"paired rows={len(paired)}, sorted, all |dt|<=100 ms")

    tie = next(r for r in audit if r["scan_id"] == "S007")
    assert (tie["best_odom_t_ms"], tie["dt_ms"], tie["tie_count"]) == (
        "500", "50", "2")
    assert any(r["scan_id"] == "S075" and r["decision"] == "skip"
               for r in audit)
    boundary = next(r for r in audit if r["scan_id"] == "S074")
    assert (boundary["dt_ms"], boundary["decision"]) == ("100", "accept")
    checks.append("tie S007 -> 500 ms; S074 |dt|=100 accepted; S075 skipped")

    assert len(kf_050) == 15
    assert len(kf_030) == 24
    assert any(r["scan_id"] == "S006" and r["scan_t_ms"] == "500"
               for r in kf_050)
    assert any(r["scan_id"] == "S004" and r["scan_t_ms"] == "300"
               for r in kf_030)
    checks.append("keyframes: 0.50 m -> 15, 0.30 m -> 24; exact boundary rows kept")

    summary = (ROOT / "result" / "retest_summary.txt").read_text(encoding="utf-8")
    assert "before (float): keyframes=20" in summary
    assert "after  (Decimal): keyframes=24" in summary
    checks.append("retest: float 20 -> Decimal 24 keyframes")

    out = ROOT / "result" / "validation.txt"
    out.write_text("\n".join(checks) + "\n", encoding="utf-8", newline="\n")
    print("\n".join(checks))
    print(f"wrote {out}")


if __name__ == "__main__":
    main()
