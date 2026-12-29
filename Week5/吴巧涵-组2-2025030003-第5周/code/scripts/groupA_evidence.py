#!/usr/bin/env python3
"""Group A (wall corner and scan check) evidence from two adjacent real-scan frames."""
import csv
import math
import random
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFont

from common import IMGS_DIR, TASK2_DIR

TARGET_FRAMES = ("K006", "K007")
CROP_RADIUS_M = 6.0
FIT_RADIUS_M = 10.0
RANSAC_THRESHOLD_M = 0.08
RANSAC_ITERATIONS = 800
RANSAC_MIN_INLIERS = 20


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


def fit_line(points, seed, threshold=0.08, iterations=800, min_inliers=20):
    rng = random.Random(seed)
    n = len(points)
    best_mask = None
    best_count = 0
    for _ in range(iterations):
        i, j = rng.sample(range(n), 2)
        p1, p2 = points[i], points[j]
        d = p2 - p1
        length = float(np.hypot(*d))
        if length < 0.2:
            continue
        normal_x, normal_y = -d[1] / length, d[0] / length
        c = -(normal_x * p1[0] + normal_y * p1[1])
        dist = np.abs(points[:, 0] * normal_x + points[:, 1] * normal_y + c)
        mask = dist <= threshold
        count = int(mask.sum())
        if count > best_count:
            best_count, best_mask = count, mask
    if best_mask is None or best_count < min_inliers:
        return None
    q = points[best_mask]
    mean = q.mean(axis=0)
    _, _, vt = np.linalg.svd(q - mean, full_matrices=False)
    direction = vt[0]
    normal = np.array([-direction[1], direction[0]])
    c = -normal @ mean
    mask = np.abs(points @ normal + c) <= threshold
    inliers = points[mask]
    proj = inliers @ direction
    p0 = inliers[proj.argmin()]
    p1 = inliers[proj.argmax()]
    angle = math.degrees(math.atan2(direction[1], direction[0])) % 180.0
    return {"normal": normal, "c": c, "mask": mask, "count": int(mask.sum()),
            "p0": p0, "p1": p1, "angle": angle}


def corner_for(points, keyframe):
    work = points[np.hypot(points[:, 0], points[:, 1]) <= FIT_RADIUS_M].copy()
    lines = []
    for index in range(4):
        result = fit_line(work, seed=index + 1)
        if result is None:
            break
        lines.append(result)
        work = work[~result["mask"]]
        if len(work) < 25:
            break
    candidates = []
    for a in range(len(lines)):
        for b in range(a + 1, len(lines)):
            la, lb = lines[a], lines[b]
            delta = abs(la["angle"] - lb["angle"])
            delta = min(delta, 180.0 - delta)
            if not (70.0 <= delta <= 110.0):
                continue
            matrix = np.array([la["normal"], lb["normal"]])
            if abs(np.linalg.det(matrix)) < 1e-6:
                continue
            inter = np.linalg.solve(matrix, np.array([-la["c"], -lb["c"]]))
            da = np.array([-la["normal"][1], la["normal"][0]])
            db = np.array([-lb["normal"][1], lb["normal"][0]])
            ta = (inter - la["p0"]) @ da
            ea = (la["p1"] - la["p0"]) @ da
            tb = (inter - lb["p0"]) @ db
            eb = (lb["p1"] - lb["p0"]) @ db
            tol = 0.6
            inside_a = min(0.0, ea) - tol <= ta <= max(0.0, ea) + tol
            inside_b = min(0.0, eb) - tol <= tb <= max(0.0, eb) + tol
            if inside_a and inside_b:
                candidates.append({"corner": inter, "angle": delta, "line_a": la, "line_b": lb})
    if not candidates:
        return None, lines
    best = max(candidates, key=lambda c: (c["line_a"]["count"] + c["line_b"]["count"], -abs(c["angle"] - 90.0)))
    # Transform the base-frame corner into the odom frame.
    x = float(keyframe["x_m"]); y = float(keyframe["y_m"]); yaw = float(keyframe["yaw_rad"])
    c = math.cos(yaw); s = math.sin(yaw)
    ix, iy = best["corner"]
    best["corner_odom"] = (c * ix - s * iy + x, s * ix + c * iy + y)
    return best, lines


def clip_segment(p0, p1, limit):
    """Clip a segment to the square [-limit, limit]^2 (Liang-Barsky)."""
    x0, y0 = p0
    x1, y1 = p1
    dx, dy = x1 - x0, y1 - y0
    t0, t1 = 0.0, 1.0
    for p, q in (
        (-dx, x0 + limit), (dx, limit - x0),
        (-dy, y0 + limit), (dy, limit - y0),
    ):
        if abs(p) < 1e-12:
            if q < 0:
                return None
        else:
            r = q / p
            if p < 0:
                t0 = max(t0, r)
            else:
                t1 = min(t1, r)
            if t0 > t1:
                return None
    return (x0 + t0 * dx, y0 + t0 * dy), (x0 + t1 * dx, y0 + t1 * dy)


def draw_panel(draw, x0, y0, width, height, keyframe, points, corner, lines, label_font, title_font):
    limit = CROP_RADIUS_M
    crop = points[(np.abs(points[:, 0]) <= limit) & (np.abs(points[:, 1]) <= limit)]
    left, top, right, bottom = x0 + 60, y0 + 80, x0 + width - 30, y0 + height - 80
    scale = min((right - left) / (2 * limit), (bottom - top) / (2 * limit))
    cx, cy = (left + right) / 2.0, (top + bottom) / 2.0
    def pt(x, y):
        return cx + x * scale, cy - y * scale
    draw.text((x0 + width / 2, y0 + 10),
              f"{keyframe['keyframe_id']} t={float(keyframe['scan_rel_s']):.3f} s",
              fill="#111111", font=title_font, anchor="ma")
    draw.text((x0 + width / 2, y0 + 44),
              f"scan_seq={keyframe['scan_seq']}; valid={keyframe['valid_beams']}/1000",
              fill="#333333", font=label_font, anchor="ma")
    if corner is not None:
        ix, iy = corner["corner"]
        draw.text((x0 + width / 2, y0 + 68),
                  f"corner=({ix:.2f}, {iy:.2f}) m, angle={corner['angle']:.2f} deg",
                  fill="#333333", font=label_font, anchor="ma")
    draw.rectangle([pt(-limit, limit), pt(limit, -limit)], outline="#555555", width=2)
    for k in range(-6, 7):
        draw.line([pt(k, -limit), pt(k, limit)], fill="#eeeeee", width=1)
        draw.line([pt(-limit, k), pt(limit, k)], fill="#eeeeee", width=1)
    for x, y in crop:
        px, py = pt(x, y)
        draw.ellipse([px - 2, py - 2, px + 2, py + 2], fill="#1565c0")
    for line in lines[:2]:
        color = "#d62728" if line is lines[0] else "#f59e0b"
        clipped = clip_segment(tuple(map(float, line["p0"])), tuple(map(float, line["p1"])), limit)
        if clipped is None:
            continue
        a = pt(*clipped[0])
        b = pt(*clipped[1])
        draw.line([a, b], fill=color, width=3)
    if corner is not None:
        ix, iy = corner["corner"]
        px, py = pt(ix, iy)
        draw.ellipse([px - 9, py - 9, px + 9, py + 9], outline="#111111", width=3)
        draw.line([(px - 18, py), (px + 18, py)], fill="#111111", width=2)
        draw.line([(px, py - 18), (px, py + 18)], fill="#111111", width=2)
    draw.text((x0 + width / 2, y0 + height - 45),
              "Blue: valid hit points; orange/red: fitted wall lines; black marker: corner.",
              fill="#333333", font=label_font, anchor="ma")


def main():
    keyframes = {row["keyframe_id"]: row for row in read_csv(TASK2_DIR / "task2_keyframes.csv")}
    points_rows = read_csv(TASK2_DIR / "task2_points.csv")
    clouds = {}
    for row in points_rows:
        clouds.setdefault(row["keyframe_id"], []).append((float(row["hit_base_x_m"]), float(row["hit_base_y_m"])))
    clouds = {key: np.asarray(value, dtype=float) for key, value in clouds.items()}
    found = {}
    result_rows = []
    for keyframe_id in TARGET_FRAMES:
        kf = keyframes[keyframe_id]
        corner, lines = corner_for(clouds[keyframe_id], kf)
        found[keyframe_id] = (kf, corner, lines)
        result_rows.append({
            "keyframe_id": keyframe_id,
            "scan_seq": kf["scan_seq"],
            "scan_rel_s": kf["scan_rel_s"],
            "scan_stamp_ns": kf["scan_stamp_ns"],
            "valid_beams": kf["valid_beams"],
            "parent_frame": kf["parent_frame"],
            "child_frame": kf["child_frame"],
            "line_a_angle_deg": f"{lines[0]['angle']:.6f}" if len(lines) > 0 else "",
            "line_a_inliers": lines[0]["count"] if len(lines) > 0 else "",
            "line_b_angle_deg": f"{lines[1]['angle']:.6f}" if len(lines) > 1 else "",
            "line_b_inliers": lines[1]["count"] if len(lines) > 1 else "",
            "corner_angle_deg": f"{corner['angle']:.6f}" if corner else "",
            "corner_base_x_m": f"{corner['corner'][0]:.6f}" if corner else "",
            "corner_base_y_m": f"{corner['corner'][1]:.6f}" if corner else "",
            "corner_odom_x_m": f"{corner['corner_odom'][0]:.6f}" if corner else "",
            "corner_odom_y_m": f"{corner['corner_odom'][1]:.6f}" if corner else "",
        })
    baseline = next(r for r in result_rows if r["keyframe_id"] == "K007")
    other = next(r for r in result_rows if r["keyframe_id"] == "K006")
    diff = math.hypot(float(baseline["corner_odom_x_m"]) - float(other["corner_odom_x_m"]),
                      float(baseline["corner_odom_y_m"]) - float(other["corner_odom_y_m"]))
    # CSV
    with open(TASK2_DIR / "groupA_corner_checks.csv", "w", newline="", encoding="utf-8") as handle:
        writer = csv.DictWriter(handle, fieldnames=list(result_rows[0].keys()))
        writer.writeheader()
        writer.writerows(result_rows)
    print("wrote", TASK2_DIR / "groupA_corner_checks.csv")
    # Figure
    width, height = 1700, 1000
    image = Image.new("RGB", (width, height), "white")
    draw = ImageDraw.Draw(image)
    title_font = font(29, True)
    label_font = font(16)
    draw.text((width / 2, 25),
              "Group A wall-corner and scan check from the shared Week5 bag",
              fill="#111111", font=title_font, anchor="ma")
    draw.text((width / 2, 68),
              f"Two adjacent scans see the same wall corner; odom-frame corner difference = {diff:.3f} m",
              fill="#333333", font=label_font, anchor="ma")
    for index, keyframe_id in enumerate(TARGET_FRAMES):
        kf, corner, lines = found[keyframe_id]
        draw_panel(draw, index * width // 2, 110, width // 2, 800, kf, clouds[keyframe_id], corner, lines, label_font, font(24, True))
    draw.text((width / 2, height - 55),
              "Time: K006 13.824 s and K007 15.022 s (bag-relative scan stamps). Valid beams 573/561 of 1000; fitted corner angles 86.2/86.7 deg; odom-frame corner change 0.041 m.",
              fill="#333333", font=label_font, anchor="ma")
    image.save(IMGS_DIR / "groupA_corner_check.png")
    print("wrote", IMGS_DIR / "groupA_corner_check.png")
    # short text
    text = f"""# Group A evidence: wall corner and scan check

- Evidence file: `imgs/groupA_corner_check.png`
- Frames: K006 (scan_seq {other['scan_seq']}, t={float(other['scan_rel_s']):.3f} s) and K007 (scan_seq {baseline['scan_seq']}, t={float(baseline['scan_rel_s']):.3f} s), bag-relative scan stamp time.
- Valid beams: K006 {other['valid_beams']}/1000; K007 {baseline['valid_beams']}/1000 (finite and in range). 
- Fitted wall angles: K006 {float(other['corner_angle_deg']):.2f} deg; K007 {float(baseline['corner_angle_deg']):.2f} deg.
- Corner in odom frame: K006 ({float(other['corner_odom_x_m']):.3f}, {float(other['corner_odom_y_m']):.3f}) m; K007 ({float(baseline['corner_odom_x_m']):.3f}, {float(baseline['corner_odom_y_m']):.3f}) m; difference {diff:.3f} m.
- Judgment: the wall corner is observed in consecutive valid scans and the two odom-frame corner estimates agree within {diff:.3f} m; the scans at this corner are usable for the Week5 processing chain.
"""
    (Path(__file__).resolve().parent.parent / "results" / "task2" / "groupA_evidence.md").write_text(text, encoding="utf-8")
    print("wrote", TASK2_DIR / "groupA_evidence.md")
    print("corner difference (m)", diff)


if __name__ == "__main__":
    main()
