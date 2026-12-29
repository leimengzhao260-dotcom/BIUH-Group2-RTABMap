#!/usr/bin/env python3
"""Draw the real-scan trajectory, one base-frame scan, and the Task2 hand-check beam."""
import csv
import math
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

from common import IMGS_DIR, TASK2_DIR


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


def read_csv(path):
    with open(path, newline="", encoding="utf-8") as handle:
        return list(csv.DictReader(handle))


def trajectory_figure():
    frames = read_csv(TASK2_DIR / "task2_frame_log.csv")
    keyframes = read_csv(TASK2_DIR / "task2_keyframes.csv")
    points = [(float(r["odom_x_m"]), float(r["odom_y_m"]), float(r["scan_record_rel_s"])) for r in frames]
    xs = [p[0] for p in points]
    ys = [p[1] for p in points]
    xmin, xmax = min(xs) - 0.35, max(xs) + 0.35
    ymin, ymax = min(ys) - 0.35, max(ys) + 0.35
    width, height = 1600, 1100
    image = Image.new("RGB", (width, height), "white")
    draw = ImageDraw.Draw(image)
    title = font(32, True)
    small = font(18)
    label = font(20)
    draw.text((width / 2, 28), "Real-vehicle scan trajectory (odom frame) and 40 keyframes",
              fill="#111111", font=title, anchor="ma")
    draw.text((width / 2, 76),
              "All 582 scan frames; red segments: bag-relative 0-10 s and 49-58.2 s; blue dots: selected 0.30 m keyframes.",
              fill="#333333", font=small, anchor="ma")
    left, top, right, bottom = 130, 130, width - 100, height - 150
    scale = min((right - left) / (xmax - xmin), (bottom - top) / (ymax - ymin))
    def pt(x, y):
        return (left + (x - xmin) * scale + ((right - left) - (xmax - xmin) * scale) / 2.0,
                bottom - (y - ymin) * scale - ((bottom - top) - (ymax - ymin) * scale) / 2.0)
    # grid at 0.5 m
    gx = math.ceil(xmin * 2) / 2
    while gx <= xmax:
        draw.line([pt(gx, ymin), pt(gx, ymax)], fill="#e8e8e8", width=1)
        px, py = pt(gx, ymin)
        draw.text((px, py + 8), f"{gx:.1f}", fill="#444444", font=small, anchor="ma")
        gx += 0.5
    gy = math.ceil(ymin * 2) / 2
    while gy <= ymax:
        draw.line([pt(xmin, gy), pt(xmax, gy)], fill="#e8e8e8", width=1)
        px, py = pt(xmin, gy)
        draw.text((px - 10, py), f"{gy:.1f}", fill="#444444", font=small, anchor="rm")
        gy += 0.5
    draw.rectangle([pt(xmin, ymax), pt(xmax, ymin)], outline="#444444", width=2)
    # draw path in blue-grey; red for revisit windows
    for (x1, y1, t1), (x2, y2, t2) in zip(points[:-1], points[1:]):
        red = (t1 <= 10.0 or t1 >= 49.0) and (t2 <= 10.0 or t2 >= 49.0)
        draw.line([pt(x1, y1), pt(x2, y2)], fill="#d62728" if red else "#9e9e9e",
                  width=4 if red else 2)
    for row in keyframes:
        px, py = pt(float(row["x_m"]), float(row["y_m"]))
        draw.ellipse([px - 5, py - 5, px + 5, py + 5], fill="#1565c0", outline="white")
        if row["keyframe_id"] in ("K001", "K002", "K039", "K040"):
            draw.text((px + 8, py + 4), row["keyframe_id"], fill="#111111", font=small)
    draw.text((pt((xmin + xmax) / 2, ymin)[0], bottom + 45), "x (m)", fill="#222222", font=label, anchor="ma")
    draw.text((pt(xmin, (ymin + ymax) / 2)[0] - 75, pt(xmin, (ymin + ymax) / 2)[1]), "y (m)",
              fill="#222222", font=label, anchor="rm")
    # legend
    ly = height - 58
    draw.line([(left, ly), (left + 55, ly)], fill="#d62728", width=5)
    draw.text((left + 68, ly - 12), "revisit windows 0-10 s / 49-58.2 s", fill="#222222", font=small)
    draw.line([(left + 470, ly), (left + 525, ly)], fill="#9e9e9e", width=3)
    draw.text((left + 538, ly - 12), "other scan segments", fill="#222222", font=small)
    draw.ellipse([left + 800, ly - 6, left + 812, ly + 6], fill="#1565c0")
    draw.text((left + 824, ly - 12), "keyframe positions", fill="#222222", font=small)
    image.save(IMGS_DIR / "task2_trajectory.png")
    print("wrote", IMGS_DIR / "task2_trajectory.png")


def scan_figure():
    points = read_csv(TASK2_DIR / "task2_points.csv")
    example = read_csv(TASK2_DIR / "task2_recompute_example.csv")[0]
    keyframe = next(r for r in read_csv(TASK2_DIR / "task2_keyframes.csv") if r["keyframe_id"] == "K001")
    arr = [(float(r["hit_base_x_m"]), float(r["hit_base_y_m"])) for r in points if r["keyframe_id"] == "K001"]
    limit = 6.0
    arr = [(x, y) for x, y in arr if abs(x) <= limit and abs(y) <= limit]
    width, height = 1300, 1100
    image = Image.new("RGB", (width, height), "white")
    draw = ImageDraw.Draw(image)
    title = font(31, True)
    small = font(18)
    label = font(20)
    draw.text((width / 2, 28), "Task 2: K001 real scan in base_link frame (crop +/-6 m)",
              fill="#111111", font=title, anchor="ma")
    draw.text((width / 2, 76),
              f"t={float(keyframe['scan_rel_s']):.3f} s (bag-relative scan stamp); scan_seq={keyframe['scan_seq']}; valid beams={keyframe['valid_beams']}/1000",
              fill="#333333", font=small, anchor="ma")
    left, top, right, bottom = 120, 140, width - 80, height - 110
    scale = min((right - left) / (2 * limit), (bottom - top) / (2 * limit))
    cx, cy = (left + right) / 2, (top + bottom) / 2
    def pt(x, y):
        return cx + x * scale, cy - y * scale
    for k in range(-6, 7):
        draw.line([pt(k, -limit), pt(k, limit)], fill="#e8e8e8", width=1)
        draw.line([pt(-limit, k), pt(limit, k)], fill="#e8e8e8", width=1)
        px, py = pt(k, -limit)
        draw.text((px, py + 8), str(k), fill="#444444", font=small, anchor="ma")
        px, py = pt(-limit, k)
        draw.text((px - 10, py), str(k), fill="#444444", font=small, anchor="rm")
    draw.rectangle([pt(-limit, limit), pt(limit, -limit)], outline="#444444", width=2)
    draw.line([pt(-limit, 0), pt(limit, 0)], fill="#bbbbbb", width=1)
    draw.line([pt(0, -limit), pt(0, limit)], fill="#bbbbbb", width=1)
    for x, y in arr:
        px, py = pt(x, y)
        draw.ellipse([px - 2, py - 2, px + 2, py + 2], fill="#1565c0")
    # highlight beam 500: origin is the sensor origin in base frame.
    ox, oy = float(example["origin_base_x_m"]), float(example["origin_base_y_m"])
    hx, hy = float(example["hit_base_x_m"]), float(example["hit_base_y_m"])
    draw.line([pt(ox, oy), pt(hx, hy)], fill="#d62728", width=3)
    draw.ellipse([pt(ox, oy)[0] - 5, pt(ox, oy)[1] - 5, pt(ox, oy)[0] + 5, pt(ox, oy)[1] + 5],
                 fill="#111111", outline="white")
    draw.ellipse([pt(hx, hy)[0] - 7, pt(hx, hy)[1] - 7, pt(hx, hy)[0] + 7, pt(hx, hy)[1] + 7],
                 fill="#d62728", outline="white")
    bx, by = pt(hx, hy)
    draw.text((bx + 12, by - 10), "beam 500 hit", fill="#d62728", font=small)
    draw.text((pt(ox, oy)[0] - 10, pt(ox, oy)[1] - 30), "lidar origin", fill="#111111", font=small, anchor="rm")
    draw.text((width / 2, height - 65),
              "Blue: all valid hits in base_link within +/-6 m. Red: beam 500, range=" + example["range_m"] + " m, base hit=(" + example["hit_base_x_m"] + ", " + example["hit_base_y_m"] + ") m.",
              fill="#333333", font=small, anchor="ma")
    image.save(IMGS_DIR / "task2_scan_K001_base.png")
    print("wrote", IMGS_DIR / "task2_scan_K001_base.png")


if __name__ == "__main__":
    trajectory_figure()
    scan_figure()
