#!/usr/bin/env python3
"""Week 5 Task 1: project the three Week-4 ranges back into the 8 m x 6 m room."""

from __future__ import annotations

import argparse
import math
from pathlib import Path

from week5_lib import INPUT_KEYFRAMES, RESULT, load_room, read_csv, write_csv

DIRECTIONS = [
    ("left", 90.0, "r_left_m"),
    ("front", 0.0, "r_front_m"),
    ("right", -90.0, "r_right_m"),
]

FIELDS = [
    "row_no", "scan_id", "direction", "offset_deg", "yaw_deg",
    "composite_angle_rad", "start_x_m", "start_y_m", "range_m",
    "hit_x_m", "hit_y_m", "target_wall", "wall_u_m",
    "predicted_wall_range_m", "deviation_m", "on_wall_segment",
]


def project_beam(x: float, y: float, yaw_deg: float, offset_deg: float,
                 distance: float, room: dict) -> dict:
    width = float(room["width_m"])
    height = float(room["height_m"])
    theta = math.radians(yaw_deg + offset_deg)
    dx, dy = math.cos(theta), math.sin(theta)
    candidates = []  # (ray parameter t, wall id, wall coordinate value, along-wall coordinate)
    eps = 1e-12
    if abs(dx) > eps:
        wall_x = width if dx > 0 else 0.0
        t = (wall_x - x) / dx
        if t > 0:
            candidates.append((t, f"x={int(wall_x)}" if wall_x == int(wall_x) else f"x={wall_x}", "x", wall_x, y + t * dy))
    if abs(dy) > eps:
        wall_y = height if dy > 0 else 0.0
        t = (wall_y - y) / dy
        if t > 0:
            candidates.append((t, f"y={int(wall_y)}" if wall_y == int(wall_y) else f"y={wall_y}", "y", wall_y, x + t * dx))
    if not candidates:
        raise ValueError(f"ray from ({x},{y}) with angle {theta} hits no wall")
    t_wall, wall_id, axis, wall_value, u = min(candidates, key=lambda c: c[0])
    hit_x = x + distance * dx
    hit_y = y + distance * dy
    deviation = abs(hit_x - wall_value) if axis == "x" else abs(hit_y - wall_value)
    if axis == "x":
        on_segment = -1e-9 <= hit_y <= height + 1e-9
        u_hit = hit_y
    else:
        on_segment = -1e-9 <= hit_x <= width + 1e-9
        u_hit = hit_x
    return {
        "composite_angle_rad": theta,
        "hit_x": hit_x,
        "hit_y": hit_y,
        "target_wall": wall_id,
        "wall_u": u_hit,
        "predicted_wall_range": t_wall,
        "deviation": deviation,
        "on_segment": "1" if on_segment else "0",
        "on_segment_bool": bool(on_segment),
    }


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--input", default=str(INPUT_KEYFRAMES))
    parser.add_argument("--out-dir", default=str(RESULT))
    args = parser.parse_args()
    out_dir = Path(args.out_dir)
    room = load_room()
    keyframes = read_csv(Path(args.input))
    rows: list[dict] = []
    serial = 0
    for kf in keyframes:
        x = float(kf["x_m"])
        y = float(kf["y_m"])
        yaw_deg = float(kf["yaw_deg"])
        for direction, offset_deg, column in DIRECTIONS:
            serial += 1
            distance = float(kf[column])
            p = project_beam(x, y, yaw_deg, offset_deg, distance, room)
            rows.append({
                "row_no": serial,
                "scan_id": kf["scan_id"],
                "direction": direction,
                "offset_deg": f"{offset_deg:g}",
                "yaw_deg": f"{yaw_deg:g}",
                "composite_angle_rad": f"{p['composite_angle_rad']:.9f}",
                "start_x_m": f"{x:.6f}",
                "start_y_m": f"{y:.6f}",
                "range_m": f"{distance:.6f}",
                "hit_x_m": f"{p['hit_x']:.6f}",
                "hit_y_m": f"{p['hit_y']:.6f}",
                "target_wall": p["target_wall"],
                "wall_u_m": f"{p['wall_u']:.6f}",
                "predicted_wall_range_m": f"{p['predicted_wall_range']:.6f}",
                "deviation_m": f"{p['deviation']:.9f}",
                "on_wall_segment": p["on_segment"],
            })

    write_csv(out_dir / "task1_beams.csv", FIELDS, rows)
    # The two hand-calculation examples: left beam before and after the turn.
    hand = [r for r in rows if r["direction"] == "left" and r["scan_id"] in ("S041", "S046")]
    write_csv(out_dir / "task1_handcheck.csv", FIELDS, hand)

    max_dev = max(float(r["deviation_m"]) for r in rows)
    all_on = all(r["on_wall_segment"] == "1" for r in rows)
    from collections import Counter
    wall_counts = Counter(r["target_wall"] for r in rows)
    dir_counts = Counter(r["direction"] for r in rows)
    lines = [
        "Week5 Task1 projection summary",
        f"room: {room['width_m']:.3f} m x {room['height_m']:.3f} m, +x right, +y up",
        f"input keyframes: {len(keyframes)} rows ({Path(args.input).name})",
        f"output beams: {len(rows)} rows = {len(keyframes)} keyframes x 3 beams",
        f"max |deviation| = {max_dev:.9f} m; all hits on wall segment = {all_on}",
        "wall hit counts: " + ", ".join(f"{k}={v}" for k, v in sorted(wall_counts.items())),
        "direction counts: " + ", ".join(f"{k}={v}" for k, v in dir_counts.items()),
        "hand-check rows: S041-left (before turn), S046-left (after turn)",
    ]
    (out_dir / "task1_summary.txt").write_text("\n".join(lines) + "\n", encoding="utf-8", newline="\n")
    print("\n".join(lines))


if __name__ == "__main__":
    main()
