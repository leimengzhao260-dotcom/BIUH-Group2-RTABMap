import csv
import math
from pathlib import Path
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle

ROOM_W = 6.0
ROOM_H = 4.0
BEAMS = [
    ("left", 90.0, "r_left_m"),
    ("front", 0.0, "r_front_m"),
    ("right", -90.0, "r_right_m"),
]

def ray_wall_hit(x0, y0, theta):
    dx, dy = math.cos(theta), math.sin(theta)
    candidates = []
    if abs(dx) > 1e-12:
        for wall, xw in [("x=0", 0.0), (f"x={ROOM_W:g}", ROOM_W)]:
            t = (xw - x0) / dx
            if t > 1e-9:
                y = y0 + t * dy
                if -1e-9 <= y <= ROOM_H + 1e-9:
                    candidates.append((t, wall, xw, min(max(y, 0.0), ROOM_H)))
    if abs(dy) > 1e-12:
        for wall, yw in [("y=0", 0.0), (f"y={ROOM_H:g}", ROOM_H)]:
            t = (yw - y0) / dy
            if t > 1e-9:
                x = x0 + t * dx
                if -1e-9 <= x <= ROOM_W + 1e-9:
                    candidates.append((t, wall, min(max(x, 0.0), ROOM_W), yw))
    if not candidates:
        return None
    candidates.sort(key=lambda c: c[0])
    t, wall, hx, hy = candidates[0]
    return t, wall, hx, hy

def main():
    base = Path(__file__).resolve().parent.parent
    kf_path = base.parent / "Week4" / "results" / "keyframes.csv"
    with open(kf_path, newline="", encoding="utf-8") as f:
        rows = list(csv.DictReader(f))
    rows.sort(key=lambda r: int(r["scan_id"]))

    out_rows = []
    fig, ax = plt.subplots(figsize=(8, 6))
    ax.add_patch(Rectangle((0, 0), ROOM_W, ROOM_H, fill=False, edgecolor="black", linewidth=2))
    ax.set_xlim(-0.3, ROOM_W + 0.5)
    ax.set_ylim(-0.3, ROOM_H + 0.5)
    ax.set_aspect("equal")
    ax.grid(True, linestyle=":")
    ax.set_xlabel("x (m)")
    ax.set_ylabel("y (m)")
    ax.set_title("Week4 Keyframes Projected into 6m x 4m Room")

    colors = {"left": "green", "front": "red", "right": "blue"}

    for row in rows:
        sid = row["scan_id"]
        x = float(row["x_m"])
        y = float(row["y_m"])
        yaw = float(row["yaw_deg"])
        ax.plot(x, y, "ko", markersize=5)
        ax.text(x + 0.05, y + 0.05, f"#{sid}", fontsize=8)

        for name, beam_deg, col in BEAMS:
            r = float(row[col])
            theta = math.radians(yaw + beam_deg)
            ex = x + r * math.cos(theta)
            ey = y + r * math.sin(theta)
            hit = ray_wall_hit(x, y, theta)

            if hit is None:
                wall, hx, hy, dev, in_seg = "none", float("nan"), float("nan"), float("nan"), False
            else:
                t, wall, hx, hy = hit
                dev = math.hypot(ex - hx, ey - hy)
                in_seg = (0 <= hx <= ROOM_W + 1e-9) and (0 <= hy <= ROOM_H + 1e-9)

            out_rows.append({
                "scan_id": sid,
                "direction": name,
                "beam_deg": f"{beam_deg:g}",
                "start_xy": f"({x:.3f},{y:.3f})",
                "end_xy": f"({ex:.6f},{ey:.6f})",
                "target_wall": wall,
                "hit_xy": f"({hx:.6f},{hy:.6f})",
                "deviation_m": f"{dev:.9f}",
                "in_wall_segment": str(bool(in_seg)),
            })

            ax.plot([x, ex], [y, ey], color=colors[name], linewidth=1.2, alpha=0.8)
            ax.plot(ex, ey, "x", color=colors[name], markersize=5)

    fig.tight_layout()
    fig.savefig(base / "images" / "task1_room_projection.png", dpi=150)
    plt.close(fig)

    out_csv = base / "results" / "task1_beam_check.csv"
    fields = ["scan_id", "direction", "beam_deg", "start_xy", "end_xy",
              "target_wall", "hit_xy", "deviation_m", "in_wall_segment"]
    with open(out_csv, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=fields)
        w.writeheader()
        w.writerows(out_rows)

    print(f"keyframes={len(rows)}, beam_rows={len(out_rows)} (expect {len(rows)*3})")

if __name__ == "__main__":
    main()