#!/usr/bin/env python3
"""Create the Week 4 input tables from the designed room, route and scan schedule.

The room is a 6.00 m x 4.00 m rectangle with the origin at its lower-left
corner.  The car starts at (2.00, 2.00) m facing +x and performs:
  1. small-step translation along +x,
  2. an in-place rotation from 0 deg to 90 deg,
  3. small-step translation along +y.
Only the start and end poses of the in-place rotation are written to
odom.csv, which is allowed by the task sheet.
"""

import argparse
import csv
import math
from pathlib import Path


ROOM_WIDTH = 6.0
ROOM_HEIGHT = 4.0
ROUTE_Y0 = 2.0
ROUTE_X0 = 2.0


def wall_range(x_m, y_m, yaw_deg, relative_deg):
    """Distance from (x_m, y_m) to the first rectangle wall along a beam."""
    angle = math.radians(yaw_deg + relative_deg)
    dx = math.cos(angle)
    dy = math.sin(angle)
    candidates = []
    eps = 1e-12
    if dx > eps:
        candidates.append((ROOM_WIDTH - x_m) / dx)
    elif dx < -eps:
        candidates.append((0.0 - x_m) / dx)
    if dy > eps:
        candidates.append((ROOM_HEIGHT - y_m) / dy)
    elif dy < -eps:
        candidates.append((0.0 - y_m) / dy)
    positive = [value for value in candidates if value > 1e-9]
    if not positive:
        raise ValueError("beam does not meet a wall: pose={}, yaw={}, rel={}".format(
            (x_m, y_m), yaw_deg, relative_deg))
    return min(positive)


def scan_ranges(x_m, y_m, yaw_deg):
    """Return (left, front, right) ranges in metres for one scan pose."""
    left = wall_range(x_m, y_m, yaw_deg, 90.0)
    front = wall_range(x_m, y_m, yaw_deg, 0.0)
    right = wall_range(x_m, y_m, yaw_deg, -90.0)
    return round(left, 3), round(front, 3), round(right, 3)


def build_odom(with_rotation_samples=False):
    """Return odometry rows as (t_ms, x_m, y_m, yaw_deg)."""
    rows = [
        (0, 2.0, 2.0, 0.0),
        (200, 2.0, 2.0, 0.0),  # stationary dwell; makes scan S002 a tie
    ]
    for index in range(1, 9):
        rows.append((200 + index * 200, round(2.0 + 0.1 * index, 1), 2.0, 0.0))

    if with_rotation_samples:
        # Initial data design: odom samples were kept through the rotation.
        for index in range(1, 4):
            yaw = round(90.0 * index / 4.0, 3)
            rows.append((1800 + index * 200, 2.8, 2.0, yaw))

    rows.append((2600, 2.8, 2.0, 90.0))
    for index in range(1, 6):
        rows.append((2600 + index * 200, 2.8, round(2.0 + 0.1 * index, 1), 90.0))
    return rows


def build_scans():
    """Return scan rows as (scan_id, t_ms, actual_x, actual_y, actual_yaw_deg)."""
    scans = [
        ("S001", 0, 2.0, 2.0, 0.0),
        ("S002", 100, 2.0, 2.0, 0.0),  # 100 ms from both odom t=0 and t=200
    ]
    for index in range(1, 9):
        scans.append(("S{:03d}".format(index + 2), 200 + index * 200,
                      round(2.0 + 0.1 * index, 1), 2.0, 0.0))
    # In-place rotation, 0 -> 90 deg over 800 ms at (2.8, 2.0).
    scans.extend([
        ("S011", 1900, 2.8, 2.0, 11.25),
        ("S012", 2150, 2.8, 2.0, 39.375),
        ("S013", 2400, 2.8, 2.0, 67.5),
        ("S014", 2600, 2.8, 2.0, 90.0),
    ])
    for index in range(1, 6):
        scans.append(("S{:03d}".format(index + 14), 2600 + index * 200,
                      2.8, round(2.0 + 0.1 * index, 1), 90.0))
    return scans


def write_odom(path, rows):
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", newline="", encoding="utf-8") as handle:
        writer = csv.writer(handle)
        writer.writerow(["t_ms", "x_m", "y_m", "yaw_deg"])
        for t_ms, x_m, y_m, yaw_deg in rows:
            writer.writerow([t_ms, "{:.2f}".format(x_m), "{:.2f}".format(y_m),
                             "{:.2f}".format(yaw_deg)])


def write_scans(path, scans):
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", newline="", encoding="utf-8") as handle:
        writer = csv.writer(handle)
        writer.writerow(["scan_id", "t_ms", "r_left_m", "r_front_m", "r_right_m"])
        for scan_id, t_ms, x_m, y_m, yaw_deg in scans:
            left, front, right = scan_ranges(x_m, y_m, yaw_deg)
            writer.writerow([scan_id, t_ms, "{:.3f}".format(left),
                             "{:.3f}".format(front), "{:.3f}".format(right)])


def main():
    parser = argparse.ArgumentParser()
    root = Path(__file__).resolve().parent.parent
    parser.add_argument("--odom", default=str(root / "data" / "odom.csv"))
    parser.add_argument("--scans", default=str(root / "data" / "scans.csv"))
    parser.add_argument("--initial-odom", default=str(root / "experiments" / "initial_odom.csv"))
    args = parser.parse_args()

    write_odom(Path(args.odom), build_odom())
    write_scans(Path(args.scans), build_scans())
    write_odom(Path(args.initial_odom), build_odom(with_rotation_samples=True))
    print("wrote", args.odom)
    print("wrote", args.scans)
    print("wrote", args.initial_odom)


if __name__ == "__main__":
    main()
