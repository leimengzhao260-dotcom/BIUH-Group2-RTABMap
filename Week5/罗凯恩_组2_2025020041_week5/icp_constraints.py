"""Offline 2-D point-to-point ICP for adjacent recorded keyframes.

Direction: transform points in later frame j into earlier frame i.
No vehicle commands are generated. All recorded inputs remain unchanged.
"""
import csv
import math
from collections import Counter, defaultdict
from pathlib import Path
from html import escape

import numpy as np

ROOT = Path(__file__).resolve().parent
INPUT = ROOT / "task2"
OUTPUT = ROOT / "task3"

# Only GATE changes between baseline and retest.
GATE_BASELINE = 0.30
GATE_RETEST = 0.15
MAX_ITER = 80
STEP_TRANS_TOL = 1e-4  # m
STEP_YAW_TOL = 1e-4    # rad
MIN_MATCHES = 50
MIN_OVERLAP = 0.50
MAX_RMSE = 0.12        # m


def wrap(angle):
    return math.atan2(math.sin(angle), math.cos(angle))


def rot(angle):
    c, s = math.cos(angle), math.sin(angle)
    return np.array([[c, -s], [s, c]])


def angle_of(r):
    return math.atan2(r[1, 0], r[0, 0])


def apply(points, r, t):
    # Each row represents a 2D column vector; j -> i.
    return points @ r.T + t


def initial_pose(old, new):
    xi, yi, ai = (float(old[k]) for k in ("x_m", "y_m", "yaw_rad"))
    xj, yj, aj = (float(new[k]) for k in ("x_m", "y_m", "yaw_rad"))
    # T_i<-j = inverse(T_odom<-i) * T_odom<-j
    r = rot(wrap(aj-ai))
    t = rot(ai).T @ np.array([xj-xi, yj-yi])
    return r, t


def associate(source, target, gate):
    if not len(source) or not len(target):
        return np.array([], dtype=int), np.array([], dtype=int), np.array([])
    # One nearest old-frame point per transformed new-frame point.
    # Explicit 2-D distances avoid requiring scipy or a separate solver.
    dx = source[:, 0, None] - target[None, :, 0]
    dy = source[:, 1, None] - target[None, :, 1]
    squared = dx*dx + dy*dy
    nearest = np.argmin(squared, axis=1)
    distance = np.sqrt(squared[np.arange(len(source)), nearest])
    valid = np.flatnonzero(distance <= gate)
    return valid, nearest[valid], distance[valid]


def quality(source, target, r, t, gate):
    _, _, dist = associate(apply(source, r, t), target, gate)
    count = len(dist)
    ratio = count / len(source) if len(source) else 0.0
    rmse = math.sqrt(float(np.mean(dist*dist))) if count else None
    return count, ratio, rmse


def rigid_fit(source, target):
    cs, ct = source.mean(axis=0), target.mean(axis=0)
    h = (source-cs).T @ (target-ct)
    u, singular, vt = np.linalg.svd(h)
    r = vt.T @ u.T
    if np.linalg.det(r) < 0:
        vt[-1, :] *= -1
        r = vt.T @ u.T
    t = ct - r @ cs
    return r, t


def icp(source, target, r0, t0, gate):
    r, t = r0.copy(), t0.copy()
    initial = quality(source, target, r, t, gate)
    converged = False
    updates = 0
    stable = 0
    stop = "MAX_ITERATIONS"

    for _ in range(MAX_ITER):
        moved = apply(source, r, t)
        si, ti, _ = associate(moved, target, gate)
        if len(si) < 3:
            stop = "INSUFFICIENT_CORRESPONDENCES"
            break

        dr, dt = rigid_fit(moved[si], target[ti])
        r, t = dr @ r, dr @ t + dt
        updates += 1

        small = (np.linalg.norm(dt) <= STEP_TRANS_TOL and
                 abs(angle_of(dr)) <= STEP_YAW_TOL)
        stable = stable + 1 if small else 0
        if stable >= 2:
            converged, stop = True, "SMALL_UPDATE"
            break

    # Recompute matches under the FINAL pose, not a stale iteration.
    count, overlap, rmse = quality(source, target, r, t, gate)
    failures = []
    if not converged:
        failures.append(stop)
    if count < MIN_MATCHES:
        failures.append("LOW_MATCH_COUNT")
    if overlap < MIN_OVERLAP:
        failures.append("LOW_OVERLAP")
    if rmse is None or rmse > MAX_RMSE:
        failures.append("HIGH_OR_UNDEFINED_RMSE")
    return {
        "r": r, "t": t, "initial": initial,
        "iterations": updates, "converged": converged, "stop": stop,
        "count": count, "overlap": overlap, "rmse": rmse,
        "decision": "REJECT" if failures else "ACCEPT",
        "reason": ";".join(failures) if failures else "QUALITY_PASS"
    }


def load_inputs(folder):
    with (folder / "real_keyframes.csv").open(encoding="utf-8-sig") as f:
        frames = list(csv.DictReader(f))
    groups = defaultdict(list)
    with (folder / "real_scan_points.csv").open(encoding="utf-8-sig") as f:
        for row in csv.DictReader(f):
            groups[row["scan_id"]].append(
                (float(row["base_x_m"]), float(row["base_y_m"])))
    points = {}
    for fr in frames:
        sid = fr["scan_id"]
        points[sid] = np.asarray(groups[sid], dtype=float).reshape(-1, 2)
        if len(points[sid]) != int(fr["valid_beams"]):
            raise ValueError(f"Beam count mismatch: {sid}")
        if not np.isfinite(points[sid]).all():
            raise ValueError(f"Nonfinite point: {sid}")
    return frames, points


FIELDS = [
    "i_id", "j_id", "i_scan_ns", "j_scan_ns", "i_odom_ns", "j_odom_ns",
    "direction", "gate_m", "source_points_j", "target_points_i",
    "initial_x_m", "initial_y_m", "initial_yaw_rad",
    "initial_matches", "initial_overlap", "initial_rmse_m",
    "relative_x_m", "relative_y_m", "relative_yaw_rad",
    "iterations", "converged", "stop",
    "matches", "overlap", "rmse_m", "decision", "reason"
]


def make_row(old, new, source, target, r0, t0, gate, result):
    n0, o0, e0 = result["initial"]
    t = result["t"]
    return dict(zip(FIELDS, [
        old["scan_id"], new["scan_id"], old["scan_ns"], new["scan_ns"],
        old["odom_ns"], new["odom_ns"], "j_to_i", gate, len(source), len(target),
        float(t0[0]), float(t0[1]), angle_of(r0), n0, o0, e0,
        float(t[0]), float(t[1]), angle_of(result["r"]),
        result["iterations"], result["converged"], result["stop"],
        result["count"], result["overlap"], result["rmse"],
        result["decision"], result["reason"]
    ]))


def write_csv(path, fields, rows):
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=fields)
        w.writeheader()
        w.writerows(rows)


def run(frames, points, gate, directory):
    rows = []
    details = {}
    for old, new in zip(frames, frames[1:]):
        i, j = old["scan_id"], new["scan_id"]
        target, source = points[i], points[j]
        r0, t0 = initial_pose(old, new)
        res = icp(source, target, r0, t0, gate)
        row = make_row(old, new, source, target, r0, t0, gate, res)
        rows.append(row)
        details[(i, j)] = (target, apply(source, r0, t0),
                           apply(source, res["r"], res["t"]), row)
    write_csv(directory / "constraints.csv", FIELDS, rows)
    write_csv(directory / "accepted_edges.csv", FIELDS,
              [r for r in rows if r["decision"] == "ACCEPT"])
    return rows, details


def fmt(value, digits=4):
    return "N/A" if value is None else f"{value:.{digits}f}"


def common_bounds(*details):
    cloud = np.vstack([p for d in details for p in d[:3]])
    low, high = cloud.min(axis=0), cloud.max(axis=0)
    span = max(float((high-low).max()), 1.0) * 1.08
    center = (low+high)/2
    return center[0]-span/2, center[1]-span/2, span


def overlap_svg(path, detail, bounds):
    target, before, after, row = detail
    xmin, ymin, span = bounds
    size = 410
    scale = size/span
    width, height = 1000, 555
    lines = [
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{height}" viewBox="0 0 {width} {height}">',
        '<rect width="100%" height="100%" fill="white"/>',
        '<g font-family="Arial,sans-serif" fill="#172033">',
        f'<text x="25" y="25" font-size="18" font-weight="bold">ICP {row["i_id"]} &lt;- {row["j_id"]} | gate {row["gate_m"]:.2f} m</text>',
        '<circle cx="30" cy="49" r="4" fill="#2563eb"/><text x="41" y="53" font-size="13">Old frame i (target)</text>',
        '<circle cx="225" cy="49" r="4" fill="#e97320"/><text x="236" y="53" font-size="13">New frame j, in frame i</text>',
        '<text x="540" y="53" font-size="12">Equal axes and identical limits for both panels</text>'
    ]
    for k, (label, cloud, matches, overlap, rmse) in enumerate([
        ("Odometry initial pose", before, row["initial_matches"], row["initial_overlap"], row["initial_rmse_m"]),
        ("ICP final pose", after, row["matches"], row["overlap"], row["rmse_m"])
    ]):
        ox, oy = 48+k*500, 510
        def px(x): return ox + (x-xmin)*scale
        def py(y): return oy - (y-ymin)*scale
        lines.append(f'<text x="{ox}" y="74" font-weight="bold" font-size="15">{label}</text>')
        lines.append(f'<text x="{ox}" y="91" font-size="11">Matches={matches}, overlap={overlap:.1%}, RMSE={fmt(rmse)} m</text>')
        lines.append(f'<rect x="{ox}" y="{oy-size}" width="{size}" height="{size}" fill="#f8fafc" stroke="#a4adba"/>')
        for z in np.linspace(0, 1, 5):
            xg, yg = xmin+z*span, ymin+z*span
            lines.append(f'<path d="M{px(xg)} {oy-size}V{oy} M{ox} {py(yg)}H{ox+size}" stroke="#dce1e9" stroke-width="0.8"/>')
            lines.append(f'<text x="{px(xg)}" y="{oy+14}" text-anchor="middle" font-size="10">{xg:.1f}</text>')
            lines.append(f'<text x="{ox-6}" y="{py(yg)+3}" text-anchor="end" font-size="10">{yg:.1f}</text>')
        if xmin<=0<=xmin+span and ymin<=0<=ymin+span:
            lines.append(f'<path d="M{px(0)-4} {py(0)}h8 M{px(0)} {py(0)-4}v8" stroke="#172033" stroke-width="1.5"/>')
        for pts, color in [(target, "#2563eb"), (cloud, "#e97320")]:
            lines.append(f'<g fill="{color}" opacity="0.66">')
            for x, y in pts:
                lines.append(f'<circle cx="{px(x):.2f}" cy="{py(y):.2f}" r="1.65"/>')
            lines.append('</g>')
        lines.append(f'<text x="{ox+size/2}" y="{oy+29}" text-anchor="middle" font-size="11">X in frame i (m)</text>')
        lines.append(f'<text x="{ox}" y="{oy-size-2}" font-size="10">Y (m)</text>')
    lines.append(f'<text x="545" y="548" font-size="11">{escape(row["decision"] + ": " + row["reason"])}</text>')
    lines.append('</g></svg>')
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text("\n".join(lines), encoding="utf-8")


def process(folder=INPUT, out=OUTPUT):
    frames, points = load_inputs(folder)
    if len(frames) < 2:
        raise ValueError("Need at least two keyframes")
    b_rows, b_det = run(frames, points, GATE_BASELINE, out/"baseline")
    r_rows, r_det = run(frames, points, GATE_RETEST, out/"retest")
    pair = (frames[0]["scan_id"], frames[1]["scan_id"])
    # Choose the first adjacent pair before looking at the outcome.
    bounds = common_bounds(b_det[pair], r_det[pair])
    overlap_svg(out/"baseline"/"first_pair_overlay.svg", b_det[pair], bounds)
    overlap_svg(out/"retest"/"first_pair_overlay.svg", r_det[pair], bounds)

    compare = []
    for a, b in zip(b_rows, r_rows):
        assert (a["i_id"], a["j_id"]) == (b["i_id"], b["j_id"])
        compare.append({
            "i_id": a["i_id"], "j_id": a["j_id"],
            "baseline_gate_m": GATE_BASELINE, "retest_gate_m": GATE_RETEST,
            "baseline_matches": a["matches"], "retest_matches": b["matches"],
            "baseline_overlap": a["overlap"], "retest_overlap": b["overlap"],
            "baseline_rmse_m": a["rmse_m"], "retest_rmse_m": b["rmse_m"],
            "baseline_decision": a["decision"], "retest_decision": b["decision"]
        })
    write_csv(out/"threshold_comparison.csv", list(compare[0]), compare)

    rejected = next((row for row in b_rows if row["decision"]=="REJECT"), None)
    if rejected:
        key = (rejected["i_id"], rejected["j_id"])
        bounds2 = common_bounds(b_det[key], r_det[key])
        overlap_svg(out/"baseline"/"first_rejected_overlay.svg", b_det[key], bounds2)
        overlap_svg(out/"retest"/"same_rejected_pair_overlay.svg", r_det[key], bounds2)

    # If the baseline accepts every pair, test rejection on a separate,
    # explicitly artificial copy of the first initial pose.
    artificial = None
    if rejected is None:
        old, new = frames[:2]
        target, source = points[pair[0]], points[pair[1]]
        r0, t0 = initial_pose(old, new)
        t_bad = t0 + np.array([100., 100.])
        res = icp(source, target, r0, t_bad, GATE_BASELINE)
        artificial = make_row(old, new, source, target, r0, t_bad, GATE_BASELINE, res)
        artificial["reason"] = "ARTIFICIAL_INITIAL_PLUS_100M_XY;" + artificial["reason"]
        write_csv(out/"artificial_test"/"constraint.csv", FIELDS, [artificial])

    summary = [
        f"Keyframes: {len(frames)}",
        f"Candidate pairs per run: {len(b_rows)} (N-1)",
        "Direction: j -> i; source=newer j; target=older i.",
        f"Baseline gate: {GATE_BASELINE:.2f} m",
        f"Baseline: {dict(Counter(r['decision'] for r in b_rows))}",
        f"Retest gate: {GATE_RETEST:.2f} m",
        f"Retest: {dict(Counter(r['decision'] for r in r_rows))}",
        f"Accept only if converged, matches >= {MIN_MATCHES}, overlap >= {MIN_OVERLAP:.2f}, RMSE <= {MAX_RMSE} m.",
        f"Convergence: translation <= {STEP_TRANS_TOL} m and rotation <= {STEP_YAW_TOL} rad for 2 updates; max {MAX_ITER}.",
        "Overlap = final in-gate source correspondences / number of source j points.",
        "RMSE = sqrt(mean(squared final in-gate distances)), unit m.",
        f"First pair: {pair[0]} <- {pair[1]}"
    ]
    for name, data in [("baseline", b_rows[0]), ("retest", r_rows[0])]:
        summary.append(f"{name}: matches={data['matches']}, overlap={data['overlap']:.6f}, RMSE={fmt(data['rmse_m'],6)} m, {data['decision']}")
        summary.append(f"  initial (x,y,yaw)=({data['initial_x_m']:.6f},{data['initial_y_m']:.6f},{data['initial_yaw_rad']:.6f})")
        summary.append(f"  final (x,y,yaw)=({data['relative_x_m']:.6f},{data['relative_y_m']:.6f},{data['relative_yaw_rad']:.6f}), iterations={data['iterations']}")
    if rejected:
        summary += [f"First rejected baseline pair: {rejected['i_id']} <- {rejected['j_id']}; {rejected['reason']}"]
    if artificial:
        summary += [f"Separate artificial initial pose test: {artificial['decision']}; {artificial['reason']}"]
    summary.append("Only baseline accepted_edges.csv is the designated Week6 input; rejected candidates remain in constraints.csv.")
    summary.append("Saved: task3/baseline, task3/retest, task3/threshold_comparison.csv")
    report = "\n".join(summary)
    (out/"task3_summary.txt").write_text(report+"\n", encoding="utf-8")
    print(report)
    return b_rows, r_rows


if __name__ == "__main__":
    process()
