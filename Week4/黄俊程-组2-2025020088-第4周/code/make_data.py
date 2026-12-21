#!/usr/bin/env python3
"""Generate the two raw tables for Week 4.

The room is [0, 8] x [0, 6] m, the origin is the lower-left corner.
The car starts at (1, 1), drives +x for 4 m, turns in place from
heading 0 deg to 90 deg, then drives +y for 3 m.

Scan ranges are computed from the true position at scan time:
heading 0 deg : front = 8 - x, left = 6 - y, right = y
heading 90 deg: front = 6 - y, left = x,     right = 8 - x
"""

from __future__ import annotations

import csv
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DATA_DIR = ROOT / "data"

STEP = 100          # odometry period, ms
STEP_M = 0.1        # translation per step, m


def range_at(x: float, y: float, yaw: float) -> tuple[float, float, float]:
    """Return (left, front, right) ranges to the four walls."""
    if abs(yaw % 360.0) < 1e-9:
        return 6.0 - y, 8.0 - x, y
    if abs(yaw % 360.0 - 90.0) < 1e-9:
        return x, 6.0 - y, 8.0 - x
    raise ValueError(f"only axis-aligned headings are used here: {yaw}")


def build_odom() -> list[dict[str, str]]:
    rows: list[dict[str, str]] = []

    # Segment A: +x, 1.0 -> 5.0 m, heading 0 deg.
    for k in range(41):
        rows.append({
            "t_ms": 100 * k,
            "x_m": f"{1.0 + STEP_M * k:.3f}",
            "y_m": "1.000",
            "yaw_deg": "0",
        })

    # In-place rotation at (5, 1): 0 -> 30 -> 60 -> 90 deg.
    for t_ms, yaw in ((4100, 30), (4200, 60), (4300, 90)):
        rows.append({
            "t_ms": t_ms,
            "x_m": "5.000",
            "y_m": "1.000",
            "yaw_deg": str(yaw),
        })

    # Segment B: +y, 1.0 -> 4.0 m, heading 90 deg.
    for k in range(1, 31):
        rows.append({
            "t_ms": 4300 + STEP * k,
            "x_m": "5.000",
            "y_m": f"{1.0 + STEP_M * k:.3f}",
            "yaw_deg": "90",
        })
    return rows


def build_scans() -> list[dict[str, str]]:
    poses: list[tuple[int, float, float, float]] = []

    # Segment A: one scan per odometry step.
    for k in range(41):
        poses.append((100 * k, 1.0 + STEP_M * k, 1.0, 0.0))

    # Deliberate tie: 550 ms is 50 ms from both 500 and 600 ms.
    # The true scan position is halfway between the two odometry rows.
    poses.append((550, 1.55, 1.0, 0.0))

    # End of the in-place rotation (start is the t=4000 scan above).
    poses.append((4300, 5.0, 1.0, 90.0))

    # Segment B: one scan per odometry step.
    for k in range(1, 31):
        poses.append((4300 + STEP * k, 5.0, 1.0 + STEP_M * k, 90.0))

    # Deliberate boundary / over-limit scans after the vehicle has stopped.
    poses.append((7400, 5.0, 4.0, 90.0))   # exactly 100 ms from last odom
    poses.append((7450, 5.0, 4.0, 90.0))   # 150 ms, must be rejected

    poses.sort(key=lambda p: p[0])

    rows: list[dict[str, str]] = []
    for idx, (t_ms, x, y, yaw) in enumerate(poses, start=1):
        left, front, right = range_at(x, y, yaw)
        rows.append({
            "scan_id": f"S{idx:03d}",
            "t_ms": str(t_ms),
            "r_left_m": f"{left:.3f}",
            "r_front_m": f"{front:.3f}",
            "r_right_m": f"{right:.3f}",
        })
    return rows


def write_csv(path: Path, fieldnames: list[str], rows: list[dict[str, str]]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", encoding="utf-8", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=fieldnames, lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)


def main() -> None:
    odom = build_odom()
    scans = build_scans()
    write_csv(DATA_DIR / "odom.csv",
              ["t_ms", "x_m", "y_m", "yaw_deg"], odom)
    write_csv(DATA_DIR / "scans.csv",
              ["scan_id", "t_ms", "r_left_m", "r_front_m", "r_right_m"], scans)
    print(f"wrote {len(odom)} odom rows and {len(scans)} scan rows")


if __name__ == "__main__":
    main()
