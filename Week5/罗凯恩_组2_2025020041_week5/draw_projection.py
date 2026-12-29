import csv
from pathlib import Path

ROOT = Path(__file__).resolve().parent
W, H, SCALE = 6, 4, 50
COLORS = {"left": "#2563eb", "front": "#dc2626", "right": "#16a34a"}

with open(ROOT / "projection_check.csv", encoding="utf-8-sig") as f:
    rows = list(csv.DictReader(f))

groups = {}
for row in rows:
    groups.setdefault(row["scan_id"], []).append(row)

width = 370 * len(groups) + 20
svg = [
    f'<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="340" viewBox="0 0 {width} 340">',
    f'<rect width="{width}" height="340" fill="white"/>',
    '<g font-family="Arial,sans-serif" fill="#172033">',
    '<text x="20" y="22" font-size="16" font-weight="bold">Week 5 - Beam projection | Room 6 m x 4 m</text>',
    '<defs><marker id="arrow" markerWidth="6" markerHeight="6" refX="5" refY="3" orient="auto"><path d="M0 0 L6 3 L0 6 Z" fill="#172033"/></marker></defs>',
]

for j, (sid, beams) in enumerate(groups.items()):
    ox, oy = 45 + j * 370, 267

    def px(x):
        return ox + float(x) * SCALE

    def py(y):
        return oy - float(y) * SCALE

    front = next(b for b in beams if b["beam"] == "front")
    x, y = float(front["start_x_m"]), float(front["start_y_m"])
    yaw = float(front["angle_deg"])
    svg.append(f'<text x="{ox}" y="45" font-size="13" font-weight="bold">{sid} | ({x:.2f}, {y:.2f}) m | yaw={yaw:g} deg</text>')

    for gx in range(W + 1):
        svg.append(f'<line x1="{px(gx)}" y1="{py(0)}" x2="{px(gx)}" y2="{py(H)}" stroke="#d8dce3"/>')
        svg.append(f'<text x="{px(gx)}" y="{oy+17}" text-anchor="middle" font-size="11">{gx}</text>')
    for gy in range(H + 1):
        svg.append(f'<line x1="{px(0)}" y1="{py(gy)}" x2="{px(W)}" y2="{py(gy)}" stroke="#d8dce3"/>')
        svg.append(f'<text x="{ox-10}" y="{py(gy)+4}" text-anchor="end" font-size="11">{gy}</text>')

    svg.append(f'<rect x="{px(0)}" y="{py(H)}" width="{W*SCALE}" height="{H*SCALE}" fill="none" stroke="#172033" stroke-width="2"/>')
    svg.append(f'<text x="{ox+W*SCALE-5}" y="{oy+32}" text-anchor="end" font-size="12">+X / m</text>')
    svg.append(f'<text x="{ox}" y="{py(H)-8}" font-size="12">+Y / m</text>')

    for b in beams:
        color = COLORS[b["beam"]]
        ex, ey = b["end_x_m"], b["end_y_m"]
        svg.append(f'<line x1="{px(x)}" y1="{py(y)}" x2="{px(ex)}" y2="{py(ey)}" stroke="{color}" stroke-width="2.5"/>')
        svg.append(f'<circle cx="{px(ex)}" cy="{py(ey)}" r="4.5" fill="{color}" stroke="white" stroke-width="1"/>')

    fx, fy = float(front["end_x_m"]), float(front["end_y_m"])
    r = float(front["range_m"])
    hx, hy = x + 0.28*(fx-x)/r, y + 0.28*(fy-y)/r
    svg.append(f'<line x1="{px(x)}" y1="{py(y)}" x2="{px(hx)}" y2="{py(hy)}" stroke="#172033" stroke-width="2" marker-end="url(#arrow)"/>')
    svg.append(f'<circle cx="{px(x)}" cy="{py(y)}" r="4" fill="#172033"/>')

for i, (beam, color) in enumerate(COLORS.items()):
    lx = 25 + i*110
    svg.append(f'<line x1="{lx}" y1="320" x2="{lx+24}" y2="320" stroke="{color}" stroke-width="3"/>')
    svg.append(f'<text x="{lx+30}" y="324" font-size="12">{beam}</text>')
svg.append('<text x="365" y="324" font-size="12">Black dot/arrow: car and heading. Colored dots: hits.</text>')
svg.append('</g></svg>')

out = ROOT / "images" / "beam_projection.svg"
out.parent.mkdir(exist_ok=True)
out.write_text("\n".join(svg), encoding="utf-8")
print("Frames:", len(groups))
print("Saved:", out)
