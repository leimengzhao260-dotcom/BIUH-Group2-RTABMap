import csv
import math
from pathlib import Path

ROOT = Path(__file__).resolve().parent
W, H = 6.0, 4.0
EPS = 1e-6
BEAMS = [
    ("left", 90, "r_left_m"),
    ("front", 0, "r_front_m"),
    ("right", -90, "r_right_m"),
]

def first_wall(x, y, dx, dy):
    candidates = []
    if dx > EPS:
        candidates.append(((W-x)/dx, "x=6", "x", W))
    elif dx < -EPS:
        candidates.append((-x/dx, "x=0", "x", 0.0))
    if dy > EPS:
        candidates.append(((H-y)/dy, "y=4", "y", H))
    elif dy < -EPS:
        candidates.append((-y/dy, "y=0", "y", 0.0))
    return min(candidates, key=lambda item: item[0])

with open(ROOT / "keyframes.csv", encoding="utf-8-sig") as f:
    frames = list(csv.DictReader(f))

rows = []
for frame in frames:
    x = float(frame["x_m"])
    y = float(frame["y_m"])
    yaw = float(frame["yaw_deg"])
    for beam, offset, field in BEAMS:
        r = float(frame[field])
        angle = yaw + offset
        a = math.radians(angle)
        dx, dy = math.cos(a), math.sin(a)
        end_x = x + r * dx
        end_y = y + r * dy

        expected, wall, axis, coord = first_wall(x, y, dx, dy)
        if axis == "x":
            error = abs(end_x - coord)
            on_segment = -EPS <= end_y <= H + EPS
        else:
            error = abs(end_y - coord)
            on_segment = -EPS <= end_x <= W + EPS

        passed = error <= EPS and on_segment
        row = {
            "scan_id": frame["scan_id"],
            "beam": beam,
            "angle_deg": angle,
            "start_x_m": round(x, 6),
            "start_y_m": round(y, 6),
            "end_x_m": round(end_x, 6),
            "end_y_m": round(end_y, 6),
            "range_m": r,
            "expected_range_m": round(expected, 6),
            "target_wall": wall,
            "deviation_m": round(error, 6),
            "on_wall_segment": on_segment,
            "result": "PASS" if passed else "FAIL",
        }
        rows.append(row)
        print(row["scan_id"], beam, wall,
              f"error={error:.6f} m", row["result"])

with open(ROOT / "projection_check.csv", "w",
          newline="", encoding="utf-8") as f:
    writer = csv.DictWriter(f, fieldnames=list(rows[0]))
    writer.writeheader()
    writer.writerows(rows)

print("Keyframes:", len(frames))
print("Beams:", len(rows))
print("Passed:", sum(r["result"] == "PASS" for r in rows))
print("Saved: projection_check.csv")