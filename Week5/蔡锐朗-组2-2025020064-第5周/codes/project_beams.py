#!/usr/bin/env python3
"""Task 1: project 3-beam ranges back to the room."""
import csv
import json
import math
import os

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

HERE = os.path.dirname(os.path.abspath(__file__))
TASK1 = os.path.dirname(HERE)
DATA = os.path.join(TASK1, "data")
RESULTS = os.path.join(TASK1, "results")

BEAMS = [
    ("left", 90.0),
    ("front", 0.0),
    ("right", -90.0),
]


def load_room():
    with open(os.path.join(DATA, "room.json"), "r", encoding="utf-8") as f:
        return json.load(f)


def load_keyframes():
    rows = []
    with open(os.path.join(DATA, "keyframes.csv"), "r", encoding="utf-8") as f:
        reader = csv.DictReader(f)
        for r in reader:
            rows.append({
                "frame_id": int(r["frame_id"]),
                "scan_id": r["scan_id"],
                "x": float(r["x"]),
                "y": float(r["y"]),
                "yaw_deg": float(r["yaw_deg"]),
                "left": float(r["range_left"]),
                "front": float(r["range_front"]),
                "right": float(r["range_right"]),
            })
    return rows


def walls_from_room(room):
    w = float(room["width"])
    h = float(room["height"])
    return [
        {"name": "west",  "type": "v", "pos": 0.0, "lo": 0.0, "hi": h},
        {"name": "east",  "type": "v", "pos": w,   "lo": 0.0, "hi": h},
        {"name": "south", "type": "h", "pos": 0.0, "lo": 0.0, "hi": w},
        {"name": "north", "type": "h", "pos": h,   "lo": 0.0, "hi": w},
    ]


def ray_wall_intersection(x0, y0, ang_rad, wall):
    dx, dy = math.cos(ang_rad), math.sin(ang_rad)
    if wall["type"] == "v":
        if abs(dx) < 1e-12:
            return None
        t = (wall["pos"] - x0) / dx
        if t <= 0:
            return None
        y_hit = y0 + t * dy
        if y_hit < wall["lo"] - 1e-9 or y_hit > wall["hi"] + 1e-9:
            return None
        return t, x0 + t * dx, y_hit
    else:
        if abs(dy) < 1e-12:
            return None
        t = (wall["pos"] - y0) / dy
        if t <= 0:
            return None
        x_hit = x0 + t * dx
        if x_hit < wall["lo"] - 1e-9 or x_hit > wall["hi"] + 1e-9:
            return None
        return t, x_hit, y0 + t * dy


def expected_first_wall(x0, y0, ang_rad, walls):
    best = None
    for w in walls:
        res = ray_wall_intersection(x0, y0, ang_rad, w)
        if res is None:
            continue
        t, xh, yh = res
        if best is None or t < best[0]:
            best = (t, w, xh, yh)
    return best


def point_wall_deviation(xh, yh, wall):
    if wall["type"] == "v":
        return abs(xh - wall["pos"])
    return abs(yh - wall["pos"])


def on_wall_segment(xh, yh, wall, tol=1e-6):
    if wall["type"] == "v":
        return wall["lo"] - tol <= yh <= wall["hi"] + tol
    return wall["lo"] - tol <= xh <= wall["hi"] + tol


def main():
    room = load_room()
    frames = load_keyframes()
    walls = walls_from_room(room)

    check_rows = []
    for fr in frames:
        x0, y0 = fr["x"], fr["y"]
        yaw_rad = math.radians(fr["yaw_deg"])
        for beam_name, rel_deg in BEAMS:
            ang = yaw_rad + math.radians(rel_deg)
            rng = fr[beam_name]
            xh = x0 + rng * math.cos(ang)
            yh = y0 + rng * math.sin(ang)

            exp = expected_first_wall(x0, y0, ang, walls)
            if exp is None:
                target_wall = "none"
                dev = ""
                on_seg = ""
            else:
                _, wall, _, _ = exp
                target_wall = wall["name"]
                dev = round(point_wall_deviation(xh, yh, wall), 6)
                on_seg = str(on_wall_segment(xh, yh, wall))

            check_rows.append({
                "frame_id": fr["frame_id"],
                "scan_id": fr["scan_id"],
                "beam": beam_name,
                "start_x": round(x0, 6),
                "start_y": round(y0, 6),
                "end_x": round(xh, 6),
                "end_y": round(yh, 6),
                "target_wall": target_wall,
                "deviation_m": dev,
                "on_segment": on_seg,
                "range_m": round(rng, 6),
                "angle_deg": round(math.degrees(ang), 3),
            })

    os.makedirs(RESULTS, exist_ok=True)
    out_csv = os.path.join(RESULTS, "beam_check.csv")
    fieldnames = list(check_rows[0].keys())
    with open(out_csv, "w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(check_rows)

    fig, ax = plt.subplots(figsize=(8, 6))
    w = float(room["width"])
    h = float(room["height"])
    ax.plot([0, w, w, 0, 0], [0, 0, h, h, 0], "k-", linewidth=2)
    ax.set_aspect("equal")
    ax.set_xlim(-0.5, w + 0.5)
    ax.set_ylim(-0.5, h + 0.5)
    ax.set_xlabel("x (m)")
    ax.set_ylabel("y (m)")
    ax.set_title("Task1: room, vehicle poses, rays and hits")
    ax.grid(True, linestyle=":", alpha=0.5)

    for fr in frames:
        x0, y0 = fr["x"], fr["y"]
        yaw_rad = math.radians(fr["yaw_deg"])
        ax.plot(x0, y0, "bo", markersize=4)
        ax.arrow(x0, y0,
                 0.15 * math.cos(yaw_rad),
                 0.15 * math.sin(yaw_rad),
                 head_width=0.06, head_length=0.08,
                 fc="b", ec="b")
        for beam_name, rel_deg in BEAMS:
            ang = yaw_rad + math.radians(rel_deg)
            rng = fr[beam_name]
            xh = x0 + rng * math.cos(ang)
            yh = y0 + rng * math.sin(ang)
            ax.plot([x0, xh], [y0, yh], "r-", linewidth=0.8, alpha=0.7)
            ax.plot(xh, yh, "rx", markersize=4)

    out_png = os.path.join(RESULTS, "room_projection.png")
    fig.savefig(out_png, dpi=150, bbox_inches="tight")
    plt.close(fig)

    print("Wrote", out_csv)
    print("Wrote", out_png)
    print("Frames:", len(frames), "check rows:", len(check_rows))


if __name__ == "__main__":
    main()
