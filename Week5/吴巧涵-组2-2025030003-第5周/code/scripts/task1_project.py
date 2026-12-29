#!/usr/bin/env python3
"""Task 1: project Week4 three-beam keyframe ranges into the 6m x 4m room."""
import csv
import math
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

CODE_ROOT = Path(__file__).resolve().parent.parent
PROJECT_ROOT = CODE_ROOT.parent
INPUT_CSV = CODE_ROOT / "input" / "week4_keyframes.csv"
OUT_CSV = CODE_ROOT / "results" / "task1" / "task1_beam_checks.csv"
OUT_IMG = PROJECT_ROOT / "imgs" / "task1_projection.png"

ROOM_W = 6.0
ROOM_H = 4.0
BEAMS = (("left", 90.0), ("front", 0.0), ("right", -90.0))
EPS = 1e-9


def font(size, bold=False):
    for candidate in (
        "/System/Library/Fonts/Supplemental/Arial Bold.ttf" if bold
        else "/System/Library/Fonts/Supplemental/Arial.ttf",
        "DejaVuSans-Bold.ttf" if bold else "DejaVuSans.ttf",
    ):
        try:
            return ImageFont.truetype(candidate, size)
        except OSError:
            continue
    return ImageFont.load_default()


def ray_cast(origin, direction):
    """Return (wall_name, expected_distance) for the first room wall hit."""
    ox, oy = origin
    dx, dy = direction
    candidates = []
    if dx > EPS:
        candidates.append(((ROOM_W - ox) / dx, "x=6"))
    elif dx < -EPS:
        candidates.append(((0.0 - ox) / dx, "x=0"))
    if dy > EPS:
        candidates.append(((ROOM_H - oy) / dy, "y=4"))
    elif dy < -EPS:
        candidates.append(((0.0 - oy) / dy, "y=0"))
    distance, wall = min(candidates, key=lambda item: item[0])
    return wall, distance


def deviation_and_segment(hit, wall):
    x, y = hit
    if wall == "x=0":
        return abs(x), (-EPS <= y <= ROOM_H + EPS)
    if wall == "x=6":
        return abs(x - ROOM_W), (-EPS <= y <= ROOM_H + EPS)
    if wall == "y=0":
        return abs(y), (-EPS <= x <= ROOM_W + EPS)
    return abs(y - ROOM_H), (-EPS <= x <= ROOM_W + EPS)


def plot(rows, keyframes):
    width, height = 1600, 1100
    image = Image.new("RGB", (width, height), "white")
    draw = ImageDraw.Draw(image)
    title = font(34, True)
    label = font(22)
    small = font(18)
    draw.text((width / 2, 30), "Task 1: Week4 0.30 m keyframe beams projected into the room",
              fill="#111111", font=title, anchor="ma")
    draw.text((width / 2, 78),
              "Room 6.00 m x 4.00 m; origin O(0,0) lower-left; x right, y up; beams: left +90 deg, front 0 deg, right -90 deg",
              fill="#333333", font=small, anchor="ma")
    left, top, right, bottom = 140, 150, 1550, 930
    scale = min((right - left) / ROOM_W, (bottom - top) / ROOM_H)
    ox = left + ((right - left) - ROOM_W * scale) / 2
    oy = bottom
    def pt(x, y):
        return (ox + x * scale, oy - y * scale)
    # grid and room
    for x in range(0, 7):
        draw.line([pt(x, 0), pt(x, ROOM_H)], fill="#dddddd", width=1)
    for y in range(0, 5):
        draw.line([pt(0, y), pt(ROOM_W, y)], fill="#dddddd", width=1)
    draw.rectangle([pt(0, ROOM_H), pt(ROOM_W, 0)], outline="#111111", width=5)
    for x in range(0, 7):
        px, py = pt(x, 0)
        draw.text((px, py + 10), str(x), fill="#444444", font=small, anchor="ma")
    for y in range(0, 5):
        px, py = pt(0, y)
        draw.text((px - 14, py), str(y), fill="#444444", font=small, anchor="rm")
    draw.text((pt(ROOM_W / 2, 0)[0], oy + 48), "x (m)", fill="#333333", font=label, anchor="ma")
    draw.text((pt(0, ROOM_H / 2)[0] - 60, pt(0, ROOM_H / 2)[1]), "y (m)", fill="#333333", font=label, anchor="rm")
    # rays and markers
    beam_colors = {"left": "#2ca02c", "front": "#1f77b4", "right": "#d62728"}
    dash_colors = {"left": "#7fc97f", "front": "#9ecae1", "right": "#fc9272"}
    for row in rows:
        color = beam_colors[row["beam"]]
        draw.line([pt(float(row["start_x_m"]), float(row["start_y_m"])),
                   pt(float(row["end_x_m"]), float(row["end_y_m"]))], fill=color, width=3)
        ex, ey = pt(float(row["end_x_m"]), float(row["end_y_m"]))
        draw.ellipse([ex - 4, ey - 4, ex + 4, ey + 4], fill=color, outline="white")
    # origins / labels
    offsets = {"S001": (-16, 22), "S005": (-16, 22), "S008": (-16, 22), "S017": (14, -16)}
    for scan_id, x, y in keyframes:
        px, py = pt(x, y)
        draw.ellipse([px - 8, py - 8, px + 8, py + 8], fill="#111111", outline="white", width=2)
        dx, dy = offsets.get(scan_id, (10, 16))
        draw.text((px + dx, py + dy), scan_id, fill="#111111", font=small)
    # legend
    lx, ly = 160, 1025
    for i, (name, color) in enumerate([("left (+90 deg)", beam_colors["left"]),
                                       ("front (0 deg)", beam_colors["front"]),
                                       ("right (-90 deg)", beam_colors["right"])]):
        draw.line([(lx + i * 330, ly), (lx + i * 330 + 46, ly)], fill=color, width=5)
        draw.text((lx + i * 330 + 56, ly - 12), name, fill="#111111", font=small)
    draw.text((lx, ly + 40),
              "Black dots are the four Week4 keyframe origins; coloured dots are the beam hit points on the intended wall.",
              fill="#333333", font=small)
    image.save(OUT_IMG)
    print("wrote", OUT_IMG)


def main():
    with open(INPUT_CSV, newline="", encoding="utf-8") as handle:
        keyframes = list(csv.DictReader(handle))
    rows = []
    for kf in keyframes:
        scan_id = kf["scan_id"]
        x = float(kf["x_m"])
        y = float(kf["y_m"])
        yaw_deg = float(kf["yaw_deg"])
        yaw = math.radians(yaw_deg)
        for beam, rel_deg in BEAMS:
            global_deg = yaw_deg + rel_deg
            angle = math.radians(global_deg)
            direction = (math.cos(angle), math.sin(angle))
            wall, expected_distance = ray_cast((x, y), direction)
            measured = float(kf[f"r_{beam}_m"])
            end_x = x + measured * direction[0]
            end_y = y + measured * direction[1]
            deviation, on_segment = deviation_and_segment((end_x, end_y), wall)
            rows.append({
                "scan_id": scan_id,
                "beam": beam,
                "relative_deg": f"{rel_deg:+.0f}",
                "yaw_deg": f"{yaw_deg:.2f}",
                "global_angle_deg": f"{global_deg:.2f}",
                "dir_x": f"{direction[0]:.12f}",
                "dir_y": f"{direction[1]:.12f}",
                "start_x_m": f"{x:.3f}",
                "start_y_m": f"{y:.3f}",
                "range_m": f"{measured:.3f}",
                "end_x_m": f"{end_x:.6f}",
                "end_y_m": f"{end_y:.6f}",
                "target_wall": wall,
                "expected_wall_distance_m": f"{expected_distance:.6f}",
                "range_error_m": f"{measured - expected_distance:.6f}",
                "deviation_m": f"{deviation:.6f}",
                "on_wall_segment": "yes" if on_segment else "no",
                "check_result": "PASS" if on_segment and abs(deviation) < 0.001 + 1e-9 else "FAIL",
            })
    OUT_CSV.parent.mkdir(parents=True, exist_ok=True)
    with open(OUT_CSV, "w", newline="", encoding="utf-8") as handle:
        writer = csv.DictWriter(handle, fieldnames=list(rows[0]))
        writer.writeheader()
        writer.writerows(rows)
    print("rows", len(rows), "expected", 3 * len(keyframes))
    print("wrote", OUT_CSV)
    print("pass count", sum(1 for r in rows if r["check_result"] == "PASS"))
    plot(rows, [(k["scan_id"], float(k["x_m"]), float(k["y_m"])) for k in keyframes])


if __name__ == "__main__":
    main()
