#!/usr/bin/env python3
"""Draw the Week 4 room/route figure and the threshold comparison figure.

Requires Pillow.  The CSV pipeline (run_all.py) does not require Pillow.
The report figures are written to ../imgs so the Markdown report can use
../imgs/xxx.png relative paths as required by the submission format.
"""

import csv
import math
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont


ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT.parent / "imgs"


def font(size, bold=False):
    candidates = [
        "/System/Library/Fonts/Supplemental/Arial Bold.ttf" if bold
        else "/System/Library/Fonts/Supplemental/Arial.ttf",
        "/Library/Fonts/Arial Bold.ttf" if bold else "/Library/Fonts/Arial.ttf",
        "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf" if bold
        else "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",
    ]
    for candidate in candidates:
        if Path(candidate).exists():
            return ImageFont.truetype(candidate, size)
    return ImageFont.load_default()


def arrow(draw, start, end, color, width=4, head=14):
    draw.line([start, end], fill=color, width=width)
    angle = math.atan2(end[1] - start[1], end[0] - start[0])
    left = (end[0] - head * math.cos(angle - math.pi / 6),
            end[1] - head * math.sin(angle - math.pi / 6))
    right = (end[0] - head * math.cos(angle + math.pi / 6),
             end[1] - head * math.sin(angle + math.pi / 6))
    draw.polygon([end, left, right], fill=color)


def dotted_arrow(draw, start, end, color, width=3, dash=10, gap=7, head=12):
    x0, y0 = start
    x1, y1 = end
    length = math.hypot(x1 - x0, y1 - y0)
    if length == 0:
        return
    ux, uy = (x1 - x0) / length, (y1 - y0) / length
    pos = 0.0
    while pos < length - head:
        seg_end = min(pos + dash, length - head)
        draw.line([(x0 + ux * pos, y0 + uy * pos),
                   (x0 + ux * seg_end, y0 + uy * seg_end)],
                  fill=color, width=width)
        pos += dash + gap
    arrow(draw, (x1 - ux * head, y1 - uy * head), (x1, y1), color, width, head)


def read_csv(path):
    with open(path, newline="", encoding="utf-8") as handle:
        return list(csv.DictReader(handle))


def draw_floor_plan():
    width, height = 1600, 1150
    image = Image.new("RGB", (width, height), "white")
    draw = ImageDraw.Draw(image)
    scale = 190.0
    left = 270.0
    bottom = 930.0

    def point(x, y):
        return left + x * scale, bottom - y * scale

    # Title
    title_font = font(34, True)
    subtitle_font = font(20)
    label_font = font(21)
    small_font = font(18)
    draw.text((width / 2, 30), "Week 4 self-designed room and route",
              fill="#111111", font=title_font, anchor="ma")
    draw.text((width / 2, 78),
              "Room 6.00 m x 4.00 m; origin O(0,0) at lower-left; x right, y up",
              fill="#333333", font=subtitle_font, anchor="ma")

    # Grid
    for i in range(0, 13):
        x = i * 0.5
        color = "#d8d8d8" if i % 2 else "#bdbdbd"
        draw.line([point(x, 0), point(x, 4)], fill=color, width=1)
        if i <= 8:
            y = i * 0.5
            draw.line([point(0, y), point(6, y)], fill=color, width=1)

    # Room
    draw.rectangle([point(0, 4), point(6, 0)], outline="#111111", width=7)

    # Axes at origin
    axis_color = "#8b0000"
    arrow(draw, point(0, 0), point(1.6, 0), axis_color, width=5, head=16)
    arrow(draw, point(0, 0), point(0, 1.6), axis_color, width=5, head=16)
    draw.text(point(1.87, -0.29), "x (m)", fill=axis_color, font=label_font)
    draw.text(point(-0.47, 1.38), "y (m)", fill=axis_color, font=label_font)
    draw.ellipse([point(0, 0)[0] - 7, point(0, 0)[1] - 7,
                  point(0, 0)[0] + 7, point(0, 0)[1] + 7], fill=axis_color)
    draw.text(point(-0.62, -0.35), "O(0,0)", fill=axis_color, font=label_font)

    # Dimensions
    dim_color = "#444444"
    y_dim = 4.25
    arrow(draw, point(0, y_dim), point(6, y_dim), dim_color, width=3, head=12)
    arrow(draw, point(6, y_dim), point(0, y_dim), dim_color, width=3, head=12)
    draw.text(point(3.0, y_dim - 0.14), "6.00 m", fill=dim_color, font=label_font,
              anchor="mm")
    x_dim = -0.62
    arrow(draw, point(x_dim, 0), point(x_dim, 4), dim_color, width=3, head=12)
    arrow(draw, point(x_dim, 4), point(x_dim, 0), dim_color, width=3, head=12)
    draw.text(point(x_dim - 0.10, 2.0), "4.00 m", fill=dim_color, font=label_font,
              anchor="rm")

    # Planned route
    blue = "#1f77b4"
    orange = "#d9480f"
    green = "#2ca02c"
    gray = "#7a7a7a"
    r = 5

    # Step points along +x
    for index in range(0, 9):
        x = 2.0 + 0.1 * index
        px, py = point(x, 2.0)
        draw.ellipse([px - r, py - r, px + r, py + r], fill="white", outline=gray, width=2)
    arrow(draw, point(2.0, 2.0), point(2.8, 2.0), blue, width=6, head=18)
    draw.text(point(2.00, 1.82), "Stage 1: +x, 8 x 0.10 m",
              fill=blue, font=label_font)

    # In-place rotation arc (math CCW from +x to +y)
    cx, cy = point(2.8, 2.0)
    radius_px = 0.42 * scale
    draw.arc([cx - radius_px, cy - radius_px, cx + radius_px, cy + radius_px],
             start=270, end=360, fill=orange, width=6)
    # Arrowhead at the +y end, pointing in the CCW tangent direction (-x).
    tip_x = cx - 0.10 * scale
    tip_y = cy - radius_px
    draw.polygon([(tip_x, tip_y),
                  (tip_x + 0.16 * scale, tip_y - 0.09 * scale),
                  (tip_x + 0.16 * scale, tip_y + 0.09 * scale)], fill=orange)
    draw.text(point(2.98, 2.28), "Stage 2: in-place rotation\n0 deg -> 90 deg",
              fill=orange, font=label_font, anchor="lm")

    # Step points along +y
    for index in range(1, 6):
        y = 2.0 + 0.1 * index
        px, py = point(2.8, y)
        draw.ellipse([px - r, py - r, px + r, py + r], fill="white", outline=gray, width=2)
    arrow(draw, point(2.8, 2.0), point(2.8, 2.5), green, width=6, head=18)
    draw.text(point(2.98, 2.54), "Stage 3: +y, 5 x 0.10 m",
              fill=green, font=label_font, anchor="lm")

    # Start / end markers and labels
    for (x, y), label, offset, anchor in [
        ((2.0, 2.0), "Start (2.00, 2.00)\nyaw 0 deg", (-0.10, 0.0), "rm"),
        ((2.8, 2.5), "End (2.80, 2.50)\nyaw 90 deg", (-0.05, 0.32), "ma"),
    ]:
        px, py = point(x, y)
        draw.ellipse([px - 8, py - 8, px + 8, py + 8], fill="#d62728", outline="white", width=2)
        draw.text(point(x + offset[0], y + offset[1]), label, fill="#111111",
                  font=label_font, anchor=anchor)

    # Beam convention text
    legend_top = 1045
    draw.rectangle([left - 160, legend_top - 18, width - 90, height - 15],
                   outline="#999999", width=2)
    draw.text((left - 140, legend_top), "Scan beams relative to heading: left +90 deg, front 0 deg, right -90 deg",
              fill="#111111", font=small_font)
    draw.text((left - 140, legend_top + 30),
              "Radar is coincident with the body origin and axes; every 0.10 m step and the rotation endpoints are odometry poses.",
              fill="#333333", font=small_font)
    draw.text((left - 140, legend_top + 60),
              "Red dots mark the start and end poses. The rotation is recorded in odom.csv only at its start/end (t=1800/2600 ms).",
              fill="#333333", font=small_font)

    OUT.mkdir(parents=True, exist_ok=True)
    path = OUT / "01_room_route.png"
    image.save(path)
    print("wrote", path)


def draw_zoom_panel(draw, box, title, kept_rows, color, marker):
    x0, y0, x1, y1 = box
    x_min, x_max = 1.88, 3.04
    y_min, y_max = 1.86, 2.64
    scale = min((x1 - x0 - 80) / (x_max - x_min),
                (y1 - y0 - 150) / (y_max - y_min))
    origin_x = x0 + 58
    origin_y = y1 - 78

    def point(x, y):
        return origin_x + (x - x_min) * scale, origin_y - (y - y_min) * scale

    title_font = font(25, True)
    label_font = font(19)
    small_font = font(17)
    draw.text(((x0 + x1) / 2, y0), title, fill="#111111", font=title_font, anchor="ma")

    # Grid at 0.1 m
    for i in range(0, 13):
        x = x_min + 0.1 * i
        if x <= x_max:
            draw.line([point(x, y_min), point(x, y_max)], fill="#e5e5e5", width=1)
    for i in range(0, 9):
        y = y_min + 0.1 * i
        if y <= y_max:
            draw.line([point(x_min, y), point(x_max, y)], fill="#e5e5e5", width=1)
    # Frame / ticks
    draw.rectangle([point(x_min, y_max), point(x_max, y_min)], outline="#a0a0a0", width=2)
    for x in [2.0, 2.2, 2.4, 2.6, 2.8, 3.0]:
        px, py = point(x, y_min)
        draw.line([(px, py), (px, py + 6)], fill="#444444", width=2)
        draw.text((px, py + 10), "{:.1f}".format(x), fill="#444444", font=small_font, anchor="ma")
    for y in [2.0, 2.2, 2.4, 2.6]:
        px, py = point(x_min, y)
        draw.line([(px - 6, py), (px, py)], fill="#444444", width=2)
        draw.text((px - 12, py), "{:.1f}".format(y), fill="#444444", font=small_font, anchor="rm")
    draw.text((x1 - 12, y1 - 42), "x (m) / y (m)", fill="#444444", font=small_font, anchor="ra")

    # Route geometry
    route_color = "#666666"
    arrow(draw, point(2.0, 2.0), point(2.8, 2.0), route_color, width=3, head=10)
    cx, cy = point(2.8, 2.0)
    radius_px = 0.22 * scale
    draw.arc([cx - radius_px, cy - radius_px, cx + radius_px, cy + radius_px],
             start=270, end=360, fill=route_color, width=3)
    arrow(draw, point(2.8, 2.0), point(2.8, 2.5), route_color, width=3, head=10)

    # All candidate positions as light dots
    x_positions = [round(2.0 + 0.1 * i, 1) for i in range(9)]
    y_positions = [round(2.0 + 0.1 * i, 1) for i in range(6)]
    for x in x_positions:
        px, py = point(x, 2.0)
        draw.ellipse([px - 3, py - 3, px + 3, py + 3], fill="#b0b0b0")
    for y in y_positions[1:]:
        px, py = point(2.8, y)
        draw.ellipse([px - 3, py - 3, px + 3, py + 3], fill="#b0b0b0")

    # Kept frame markers and reference chain
    points = [point(float(row["x_m"]), float(row["y_m"])) for row in kept_rows]
    for index in range(len(points) - 1):
        dotted_arrow(draw, points[index], points[index + 1], color, width=2, dash=7, gap=5, head=9)
    for row, (px, py) in zip(kept_rows, points):
        if marker == "circle":
            draw.ellipse([px - 11, py - 11, px + 11, py + 11], fill=color, outline="white", width=2)
        else:
            draw.rectangle([px - 11, py - 11, px + 11, py + 11], fill=color, outline="white", width=2)
        label = "{} ({},{})".format(row["scan_id"], row["x_m"], row["y_m"])
        # Place labels close to the marker and alternate above/below the
        # horizontal leg, avoiding long leader lines.
        x_val = float(row["x_m"])
        y_val = float(row["y_m"])
        if abs(y_val - 2.0) < 1e-9:
            if row["scan_id"] == "S005":
                draw.text((px, py - 16), label, fill=color, font=small_font, anchor="mb")
            else:
                draw.text((px, py + 14), label, fill=color, font=small_font, anchor="ma")
        else:
            if x_val > 2.6:
                draw.text((px - 16, py - 8), label, fill=color, font=small_font, anchor="rm")
            else:
                draw.text((px + 16, py - 8), label, fill=color, font=small_font, anchor="lm")

    # Reference chain explanation at the bottom of each panel
    chain_parts = []
    distances = []
    for index in range(1, len(kept_rows)):
        dx = float(kept_rows[index]["x_m"]) - float(kept_rows[index - 1]["x_m"])
        dy = float(kept_rows[index]["y_m"]) - float(kept_rows[index - 1]["y_m"])
        distances.append(math.hypot(dx, dy))
        chain_parts.append("{} -> {}".format(kept_rows[index - 1]["scan_id"], kept_rows[index]["scan_id"]))
    draw.text((x0 + 18, y1 + 8),
              "Reference chain: " + ", ".join(chain_parts),
              fill="#222222", font=small_font)
    draw.text((x0 + 18, y1 + 30),
              "Distances: " + ", ".join("{:.3f} m".format(d) for d in distances),
              fill="#222222", font=small_font)


def draw_keyframe_comparison():
    width, height = 1600, 860
    image = Image.new("RGB", (width, height), "white")
    draw = ImageDraw.Draw(image)
    draw.text((width / 2, 28),
              "Keyframe positions for the two displacement thresholds",
              fill="#111111", font=font(32, True), anchor="ma")
    draw.text((width / 2, 72),
              "Both selections start from the same first row S001 of paired_scans.csv; only the threshold changes",
              fill="#333333", font=font(19), anchor="ma")

    left_box = (50, 125, 780, 740)
    right_box = (820, 125, 1550, 740)
    kept_050 = read_csv(ROOT / "results" / "keyframes_050.csv")
    kept_030 = read_csv(ROOT / "results" / "keyframes.csv")
    draw_zoom_panel(
        draw, left_box,
        "Threshold 0.50 m: 3 keyframes",
        kept_050, "#1f77b4", "circle",
    )
    draw_zoom_panel(
        draw, right_box,
        "Threshold 0.30 m: 4 keyframes",
        kept_030, "#d62728", "square",
    )

    draw.text((width / 2, height - 32),
              "Grey dots are the candidate paired positions; coloured markers are the kept keyframes; dotted arrows follow the reference chain.",
              fill="#333333", font=font(18), anchor="ma")
    OUT.mkdir(parents=True, exist_ok=True)
    path = OUT / "02_keyframes_compare.png"
    image.save(path)
    print("wrote", path)


def main():
    draw_floor_plan()
    draw_keyframe_comparison()


if __name__ == "__main__":
    main()
