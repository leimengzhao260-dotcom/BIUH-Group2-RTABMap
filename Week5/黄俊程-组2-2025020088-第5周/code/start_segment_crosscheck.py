#!/usr/bin/env python3
"""Week 5 supplementary cross-check material for the real-bag 0-10 s start segment.

Time zero is the header stamp of the first /scan in week5_laser.bag:
1797390472.815484350 (2026-12-16 11:07:52.815484350 +08:00).
The script reads the existing Task2/Task3 tables, rereads the raw bag only for
the odometry motion-onset rows and one late stationary scan, and writes a
self-contained folder start_0_10s_crosscheck/.
"""

from __future__ import annotations

import argparse
import csv
import json
import math
from datetime import datetime, timedelta, timezone
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
from matplotlib.lines import Line2D

from bag_reader import decode_odom, decode_scan, read_bag
from week5_lib import (
    RESULT,
    ROOT,
    find_bag,
    fmt,
    nearest_neighbors,
    read_csv,
    se2,
    write_csv,
    yaw_from_quaternion,
)

CST = timezone(timedelta(hours=8))
OUT_DEFAULT = ROOT / "start_0_10s_crosscheck"

plt.rcParams["font.sans-serif"] = ["Microsoft YaHei", "SimHei", "Noto Sans CJK SC", "DejaVu Sans"]
plt.rcParams["axes.unicode_minus"] = False
plt.rcParams["font.size"] = 10


def stamp_ns(row: dict[str, str], prefix: str) -> int:
    return int(row[f"{prefix}_stamp_sec"]) * 1_000_000_000 + int(row[f"{prefix}_stamp_nsec"])


def split_ns(ns: int) -> tuple[int, int]:
    return divmod(int(ns), 1_000_000_000)


def local_time(ns: int) -> str:
    sec, nsec = split_ns(ns)
    base = datetime.fromtimestamp(sec, CST).strftime("%Y-%m-%d %H:%M:%S")
    return f"{base}.{nsec:09d} +08:00"


def overlay_panel(ax, P_i, P_j, T, title, source_color, radius=8.0, stats=None, target_color="#1f77b4"):
    R, t = T
    A = P_j @ R.T + t
    mi = np.linalg.norm(P_i, axis=1) <= radius
    mj = np.linalg.norm(A, axis=1) <= radius
    ax.scatter(A[mj, 0], A[mj, 1], s=5.0, color=source_color, alpha=0.55, linewidths=0, label="源帧变换后")
    ax.scatter(P_i[mi, 0], P_i[mi, 1], s=4.0, color=target_color, alpha=0.55, linewidths=0, label="目标帧")
    ax.set_xlim(-radius, radius)
    ax.set_ylim(-radius, radius)
    ax.set_aspect("equal")
    ax.grid(alpha=0.2, ls=":")
    ax.set_xlabel("base_i x (m)")
    ax.set_ylabel("base_i y (m)")
    ax.set_title(title, fontsize=10)
    ax.legend(loc="lower right", fontsize=7.2, markerscale=2.2, framealpha=0.85)
    if stats:
        ax.text(0.02, 0.98, stats, transform=ax.transAxes, va="top", ha="left", fontsize=8.2,
                bbox=dict(boxstyle="round", fc="white", ec="#bbbbbb", alpha=0.92))


def scan_metrics(P_i: np.ndarray, P_j: np.ndarray, T, gate: float = 0.10) -> dict:
    R, t = T
    A = P_j @ R.T + t
    _, d = nearest_neighbors(A, P_i)
    mask = d <= gate
    n = int(mask.sum())
    inl = d[mask]
    return {
        "correspondences": n,
        "new_valid_points": int(len(P_j)),
        "overlap": n / len(P_j) if len(P_j) else float("nan"),
        "rmse": float(np.sqrt(np.mean(inl ** 2))) if n else float("nan"),
        "mean": float(inl.mean()) if n else float("nan"),
        "p95": float(np.percentile(inl, 95)) if n else float("nan"),
    }


def base_points_from_scan(scan: dict, ex: dict) -> np.ndarray:
    yaw = ex["planar_yaw_rad"]
    tx, ty = ex["translation_m"]["x"], ex["translation_m"]["y"]
    idx = [i for i, v in enumerate(scan["ranges"])
           if math.isfinite(v) and scan["range_min"] <= v <= scan["range_max"]]
    r = np.array([scan["ranges"][i] for i in idx], dtype=float)
    a = scan["angle_min"] + np.array(idx, dtype=float) * scan["angle_increment"]
    xl, yl = r * np.cos(a), r * np.sin(a)
    c, s = math.cos(yaw), math.sin(yaw)
    return np.column_stack([c * xl - s * yl + tx, s * xl + c * yl + ty])


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--out-dir", default=str(OUT_DEFAULT))
    parser.add_argument("--bag", default=None)
    args = parser.parse_args()
    out = Path(args.out_dir)
    img_dir = out / "images"
    img_dir.mkdir(parents=True, exist_ok=True)

    frames = read_csv(RESULT / "task2_frame_log.csv")
    kfs = read_csv(RESULT / "task2_keyframes.csv")
    baseline = {r["edge_label"]: r for r in read_csv(RESULT / "icp_before_gate_0.10" / "constraints.csv")}
    ex = json.loads((RESULT / "extrinsics.json").read_text(encoding="utf-8"))
    t0 = stamp_ns(frames[0], "scan")
    t_end = t0 + 10_000_000_000
    k001 = next(k for k in kfs if k["keyframe_id"] == "K001")
    kx0, ky0 = float(k001["x_m"]), float(k001["y_m"])

    # ---------------- 1. scan ledger for [0, 10] s ----------------
    ledger_fields = [
        "scan_no", "scan_seq", "scan_stamp_sec", "scan_stamp_nsec", "t_rel_s", "local_time",
        "nearest_odom_seq", "odom_stamp_sec", "odom_stamp_nsec", "dt_ms",
        "odom_x_m", "odom_y_m", "odom_yaw_rad", "odom_yaw_deg",
        "displacement_from_K001_m", "displacement_from_last_kept_m",
        "decision", "reason_code", "keyframe_id", "ref_keyframe_id", "valid_beams",
        "tf_lookup_ok", "scan_frame_id",
    ]
    ledger = []
    seg_rows = []
    for r in frames:
        ns = stamp_ns(r, "scan")
        if not (t0 <= ns <= t_end):
            continue
        seg_rows.append(r)
        x, y, yaw = float(r["odom_x_m"]), float(r["odom_y_m"]), float(r["odom_yaw_rad"])
        cum = math.hypot(x - kx0, y - ky0)
        ledger.append({
            "scan_no": r["scan_no"], "scan_seq": r["scan_seq"],
            "scan_stamp_sec": r["scan_stamp_sec"], "scan_stamp_nsec": r["scan_stamp_nsec"],
            "t_rel_s": fmt((ns - t0) / 1e9, 9), "local_time": local_time(ns),
            "nearest_odom_seq": r["nearest_odom_seq"],
            "odom_stamp_sec": r["odom_stamp_sec"], "odom_stamp_nsec": r["odom_stamp_nsec"],
            "dt_ms": r["dt_ms"], "odom_x_m": r["odom_x_m"], "odom_y_m": r["odom_y_m"],
            "odom_yaw_rad": r["odom_yaw_rad"], "odom_yaw_deg": fmt(math.degrees(yaw), 9),
            "displacement_from_K001_m": fmt(cum, 9),
            "displacement_from_last_kept_m": r["displacement_m"],
            "decision": r["decision"], "reason_code": r["reason_code"],
            "keyframe_id": r["keyframe_id"], "ref_keyframe_id": r["ref_keyframe_id"],
            "valid_beams": r["valid_beams"], "tf_lookup_ok": r["tf_lookup_ok"],
            "scan_frame_id": r["scan_frame_id"],
        })
    write_csv(out / "start_0_10s_scan_log.csv", ledger_fields, ledger)

    # ---------------- 2. raw odometry onset ----------------
    bag = read_bag(find_bag(args.bag))
    odoms = []
    raw_scans = {}
    for msg in bag.messages:
        if msg.topic == "/odom":
            o = decode_odom(msg.data)
            o["bag_time_ns"] = msg.bag_time_ns
            odoms.append(o)
        elif msg.topic == "/scan":
            s = decode_scan(msg.data)
            if s["seq"] in (18933, 18981, 18985):
                raw_scans[s["seq"]] = s
    odoms.sort(key=lambda o: o["stamp_ns"])
    p0 = odoms[0]["position"]
    odom_seg = [o for o in odoms if t0 <= o["stamp_ns"] <= t_end]
    first_moved = next(o for o in odom_seg
                       if math.hypot(o["position"][0] - p0[0], o["position"][1] - p0[1]) > 1e-9)
    first_twist = next(o for o in odom_seg
                       if abs(o["twist_linear"][0]) > 1e-9 or abs(o["twist_angular"][2]) > 1e-9)
    last_zero = odoms[odoms.index(first_moved) - 1]
    first_moved_idx = odoms.index(first_moved)
    onset_rows = []
    for o in odoms[first_moved_idx - 8:first_moved_idx + 14]:
        disp = math.hypot(o["position"][0] - p0[0], o["position"][1] - p0[1])
        onset_rows.append({
            "t_rel_s": fmt((o["stamp_ns"] - t0) / 1e9, 9),
            "local_time": local_time(o["stamp_ns"]),
            "odom_seq": o["seq"], "stamp_sec": o["stamp_sec"], "stamp_nsec": o["stamp_nsec"],
            "x_m": repr(o["position"][0]), "y_m": repr(o["position"][1]),
            "displacement_from_start_m": fmt(disp, 9),
            "twist_linear_x_mps": repr(o["twist_linear"][0]),
            "twist_angular_z_radps": repr(o["twist_angular"][2]),
        })
    write_csv(out / "start_0_10s_odom_onset.csv", list(onset_rows[0].keys()), onset_rows)

    # ---------------- 3. key-event table ----------------
    def frame_by_seq(seq: str) -> dict:
        return next(r for r in frames if r["scan_seq"] == seq)

    k002 = next(k for k in kfs if k["keyframe_id"] == "K002")
    k003 = next(k for k in kfs if k["keyframe_id"] == "K003")
    last_scan = seg_rows[-1]
    events = [
        ("窗口起点 / 首帧扫描", "scan", frames[0],
         "t=0；0≤t≤10.000 s 的起点段开始；第1帧缺扫描时刻外参"),
        ("K001：首个有效帧保留", "scan", frame_by_seq("18933"),
         "静止起点位姿；设为后续位移参照"),
        ("最后一帧仍等于起点位姿的扫描", "scan", frame_by_seq("18985"),
         "t+5.396392 s 时最近里程计位姿仍与 K001 相同"),
        ("最后一个零位移里程计位姿", "odom", None, "t+5.392447 s，平移仍为起点"),
        ("首次非零位移里程计", "odom", None, "t+5.403572 s，位移 0.000100 m，车辆开始缓慢起步"),
        ("K002：首个位移达到 0.30 m", "scan", frame_by_seq("19016"),
         "相对最后保留帧 K001 位移 0.302622 m，保留"),
        ("K003：再次达到 0.30 m", "scan", frame_by_seq("19030"),
         "相对最后保留帧 K002 位移 0.308468 m；相对 K001 累计 0.611089 m，保留"),
        ("窗口内最后一帧扫描", "scan", last_scan,
         "t+9.993575 s；相对 K003 仅 0.020846 m，跳过"),
        ("窗口终点 t=10.000 s", "boundary", None, "边界；窗口内没有恰好位于 t=10.000 s 的扫描"),
    ]
    ev_rows = []
    for name, kind, row, note in events:
        if kind == "scan":
            ns = stamp_ns(row, "scan")
            tr = (ns - t0) / 1e9
            x, y = float(row["odom_x_m"]), float(row["odom_y_m"])
            yaw = float(row["odom_yaw_rad"])
            ev_rows.append({
                "event": name, "kind": kind, "time_rel_s": fmt(tr, 9),
                "local_time": local_time(ns), "source_seq": row["scan_seq"],
                "stamp_sec": row["scan_stamp_sec"], "stamp_nsec": row["scan_stamp_nsec"],
                "odom_x_m": fmt(x, 9), "odom_y_m": fmt(y, 9),
                "odom_yaw_rad": fmt(yaw, 12),
                "displacement_from_K001_m": fmt(math.hypot(x - kx0, y - ky0), 9),
                "displacement_from_last_kept_m": row["displacement_m"],
                "decision": row["decision"], "note": note,
            })
        elif kind == "odom":
            o = first_moved if name.startswith("首次非零") else last_zero
            ns = o["stamp_ns"]
            tr = (ns - t0) / 1e9
            x, y = o["position"][0], o["position"][1]
            ev_rows.append({
                "event": name, "kind": kind, "time_rel_s": fmt(tr, 9),
                "local_time": local_time(ns), "source_seq": o["seq"],
                "stamp_sec": o["stamp_sec"], "stamp_nsec": o["stamp_nsec"],
                "odom_x_m": repr(x), "odom_y_m": repr(y),
                "odom_yaw_rad": repr(yaw_from_quaternion(o["orientation"])),
                "displacement_from_K001_m": fmt(math.hypot(x - p0[0], y - p0[1]), 9),
                "displacement_from_last_kept_m": "", "decision": "", "note": note,
            })
        else:
            ev_rows.append({
                "event": name, "kind": kind, "time_rel_s": "10.000000000",
                "local_time": local_time(t_end), "source_seq": "", "stamp_sec": split_ns(t_end)[0],
                "stamp_nsec": split_ns(t_end)[1], "odom_x_m": "", "odom_y_m": "", "odom_yaw_rad": "",
                "displacement_from_K001_m": "", "displacement_from_last_kept_m": "",
                "decision": "", "note": note,
            })
    write_csv(out / "start_0_10s_events.csv", list(ev_rows[0].keys()), ev_rows)

    # ---------------- 4. scan-vs-odom cross-check metrics ----------------
    def saved_points(kid: str) -> np.ndarray:
        return np.array([[float(r["x_base_m"]), float(r["y_base_m"])]
                         for r in read_csv(RESULT / "scans" / f"{kid}.csv")], dtype=float)

    P1, P2, P3 = saved_points("K001"), saved_points("K002"), saved_points("K003")
    P_late = base_points_from_scan(raw_scans[18985], ex)
    r12, r23 = baseline["K001->K002"], baseline["K002->K003"]

    def T_init(r):
        return se2(float(r["init_x_m"]), float(r["init_y_m"]), float(r["init_yaw_rad"]))

    def T_final(r):
        return se2(float(r["final_x_m"]), float(r["final_y_m"]), float(r["final_yaw_rad"]))

    checks = [
        ("stationary_control", "静止对照", "K001", "scan18985", "18933", "18985",
         0.199574292, 5.396392190, "identity：两者最近里程计位姿相同", se2(0, 0, 0), P1, P_late,
         "间隔约5.20 s 位姿完全不变，场景仍高度重合"),
        ("moving_no_compensation", "未补偿对照", "K001", "K002", "18933", "19016",
         0.199574292, 8.494445777, "none：直接把 base_K002 点当 base_K001", se2(0, 0, 0), P1, P2,
         "未做运动补偿时明显错位，说明扫描确实随车移动"),
        ("moving_odom_init_K001_K002", "里程计初值补偿", "K001", "K002", "18933", "19016",
         0.199574292, 8.494445777, "odom initial：两帧最近里程计相对位姿", T_init(r12), P1, P2,
         "只用车载里程计补偿后恢复到高重叠，轨迹与扫描一致"),
        ("moving_icp_final_K001_K002", "ICP最终位姿", "K001", "K002", "18933", "19016",
         0.199574292, 8.494445777, "ICP final (gate 0.10 m)：Task3 K001->K002", T_final(r12), P1, P2,
         "扫描配准把相对位移细化为约0.305 m，与里程计0.303 m相符"),
        ("moving_odom_init_K002_K003", "里程计初值补偿", "K002", "K003", "19016", "19030",
         8.494445777, 9.894464696, "odom initial：两帧最近里程计相对位姿", T_init(r23), P2, P3,
         "第二段相邻运动同样与里程计一致"),
        ("moving_icp_final_K002_K003", "ICP最终位姿", "K002", "K003", "19016", "19030",
         8.494445777, 9.894464696, "ICP final (gate 0.10 m)：Task3 K002->K003", T_final(r23), P2, P3,
         "ICP再次得到高重叠低残差"),
    ]
    metric_rows = []
    metric_map = {}
    for cid, kind_cn, old, new, old_seq, new_seq, t_old, t_new, source, T, Pi, Pj, note in checks:
        m = scan_metrics(Pi, Pj, T, gate=0.10)
        R, t = T
        row = {
            "check_id": cid, "check_type_cn": kind_cn, "old_frame": old, "new_frame": new,
            "old_scan_seq": old_seq, "new_scan_seq": new_seq,
            "old_t_rel_s": fmt(t_old, 9), "new_t_rel_s": fmt(t_new, 9),
            "transform_source": source,
            "relative_x_m": fmt(float(t[0]), 9), "relative_y_m": fmt(float(t[1]), 9),
            "relative_yaw_rad": fmt(math.atan2(R[1, 0], R[0, 0]), 12),
            "gate_m": "0.100000", "correspondences": m["correspondences"],
            "new_valid_points": m["new_valid_points"], "overlap_ratio": fmt(m["overlap"], 6),
            "rmse_m": fmt(m["rmse"], 9), "mean_residual_m": fmt(m["mean"], 9),
            "p95_residual_m": fmt(m["p95"], 9), "conclusion": note,
        }
        metric_rows.append(row)
        metric_map[cid] = m
    write_csv(out / "start_0_10s_scan_crosscheck.csv", list(metric_rows[0].keys()), metric_rows)

    # ---------------- 5. figures ----------------
    t = np.array([(stamp_ns(r, "scan") - t0) / 1e9 for r in seg_rows])
    cum = np.array([math.hypot(float(r["odom_x_m"]) - kx0, float(r["odom_y_m"]) - ky0) for r in seg_rows])
    rel = np.array([float(r["displacement_m"]) if r["displacement_m"] else np.nan for r in seg_rows])
    motion_t = (first_moved["stamp_ns"] - t0) / 1e9
    k_times = {k["keyframe_id"]: (stamp_ns(k, "scan") - t0) / 1e9 for k in (k001, k002, k003)}
    k_cum = {
        "K001": 0.0,
        "K002": float(k002["displacement_from_ref_m"]),
        "K003": math.hypot(float(k003["x_m"]) - kx0, float(k003["y_m"]) - ky0),
    }
    fig, (ax1, ax2) = plt.subplots(2, 1, figsize=(12.2, 7.4), sharex=True, gridspec_kw={"height_ratios": [1.05, 1]})
    ax1.axvspan(0, motion_t, color="#bbbbbb", alpha=0.18)
    ax1.plot(t, cum, color="#1f77b4", lw=1.5, label="相对起点 K001 的累计位移")
    ax1.axvline(motion_t, color="#d62728", ls="--", lw=1.2, label=f"首次非零位移 t+{motion_t:.6f} s")
    for kid, color in (("K001", "#2ca02c"), ("K002", "#ff7f0e"), ("K003", "#9467bd")):
        ax1.scatter([k_times[kid]], [k_cum[kid]], s=55, color=color, zorder=5, edgecolor="black", linewidth=0.5)
        if kid == "K003":
            ax1.annotate(f"{kid}  t+{k_times[kid]:.3f} s  {k_cum[kid]:.4f} m", (k_times[kid], k_cum[kid]),
                         xytext=(-10, 12), textcoords="offset points", fontsize=8.2, color=color, ha="right")
        elif kid == "K001":
            ax1.annotate(f"{kid}\nt+{k_times[kid]:.3f} s\n{k_cum[kid]:.4f} m", (k_times[kid], k_cum[kid]),
                         xytext=(8, -34), textcoords="offset points", fontsize=8.2, color=color)
        else:
            ax1.annotate(f"{kid}\nt+{k_times[kid]:.3f} s\n{k_cum[kid]:.4f} m", (k_times[kid], k_cum[kid]),
                         xytext=(8, 8), textcoords="offset points", fontsize=8.2, color=color)
    ax1.text(2.6, 0.50, "静止段\n0–5.40 s", ha="center", fontsize=11, color="#555555")
    ax1.set_ylabel("相对起点累计位移 (m)")
    ax1.set_ylim(-0.08, 0.72)
    ax1.grid(alpha=0.25)
    ax1.legend(loc="upper left", fontsize=8.5)
    ax1.set_title("起点段 0–10 s：扫描/里程计的位移—时间关系与关键帧", fontsize=13.5)
    ax2.axhline(0.30, color="#d62728", ls="--", lw=1.2, label="0.30 m 保留阈值")
    ax2.plot(t, rel, color="#1f77b4", lw=1.2, marker=".", ms=3.5, label="相对最后保留关键帧的位移")
    for kid, color in (("K002", "#ff7f0e"), ("K003", "#9467bd")):
        ax2.scatter([k_times[kid]], [k_cum[kid] if kid == "K002" else float(k003["displacement_from_ref_m"])],
                    s=55, color=color, zorder=5, edgecolor="black", linewidth=0.5)
        val = k_cum[kid] if kid == "K002" else float(k003["displacement_from_ref_m"])
        ax2.annotate(f"{kid} 保留：{val:.6f} m", (k_times[kid], val),
                     xytext=(-115, 14 if kid == "K002" else -26),
                     textcoords="offset points", fontsize=8.5, color=color,
                     arrowprops=dict(arrowstyle="->", lw=0.8, color=color))
    ax2.set_xlabel("扫描头时间戳相对首帧 t (s)")
    ax2.set_ylabel("相对最后保留帧位移 (m)")
    ax2.set_xlim(-0.15, 10.15)
    ax2.set_ylim(-0.06, 0.38)
    ax2.grid(alpha=0.25)
    ax2.legend(loc="upper left", fontsize=8.5)
    fig.tight_layout()
    fig.savefig(img_dir / "01_time_displacement_0_10s.png", dpi=170, bbox_inches="tight", facecolor="white")
    plt.close(fig)

    # trajectory in start-relative odom coordinates
    ox = np.array([o["position"][0] - p0[0] for o in odom_seg])
    oy = np.array([o["position"][1] - p0[1] for o in odom_seg])
    ot = np.array([(o["stamp_ns"] - t0) / 1e9 for o in odom_seg])
    fig, ax = plt.subplots(figsize=(12.2, 3.7))
    sc = ax.scatter(ox, oy, c=ot, cmap="viridis", s=9, zorder=3)
    ax.plot(ox, oy, color="#bbbbbb", lw=0.8, zorder=1)
    ax.scatter([0], [0], marker="*", s=220, color="#2ca02c", edgecolor="black", linewidth=0.5, zorder=8)
    ax.annotate("K001 / 静止段\n(0, 0)，t+0.20–5.40 s", (0, 0), xytext=(-0.12, -0.047), textcoords="data",
                fontsize=8.5, ha="center",
                arrowprops=dict(arrowstyle="->", lw=0.8))
    rel2 = (float(k002["x_m"]) - kx0, float(k002["y_m"]) - ky0)
    rel3 = (float(k003["x_m"]) - kx0, float(k003["y_m"]) - ky0)
    for label, (px, py), color, offset in (
        ("K002  t+8.494 s", rel2, "#ff7f0e", (-92, 26)),
        ("K003  t+9.894 s", rel3, "#9467bd", (-105, 26)),
    ):
        ax.scatter([px], [py], s=70, color=color, marker="D", edgecolor="black", linewidth=0.5, zorder=7)
        ax.annotate(label, (px, py), xytext=offset, textcoords="offset points", fontsize=8.5, color=color,
                    arrowprops=dict(arrowstyle="->", lw=0.8, color=color))
    # one marker per second in the moving phase (nearest odom row)
    for mark_s in (6, 7, 8, 9, 10):
        i = int(np.argmin(np.abs(ot - mark_s)))
        ax.scatter([ox[i]], [oy[i]], s=22, color="white", edgecolor="black", linewidth=0.7, zorder=6)
        ax.annotate(f"t+{mark_s}", (ox[i], oy[i]), xytext=(4, 9), textcoords="offset points", fontsize=7.5)
    ax.set_aspect("equal", adjustable="box")
    ax.set_xlim(-0.72, 0.10)
    ax.set_ylim(-0.055, 0.048)
    ax.set_xlabel("相对起点的 odom Δx (m)")
    ax.set_ylabel("相对起点的 odom Δy (m)")
    ax.grid(alpha=0.25, ls=":")
    ax.set_title("起点段 0–10 s 实车轨迹：坐标平移到 K001 起点；颜色为相对首帧时间", fontsize=13)
    cb = fig.colorbar(sc, ax=ax, pad=0.015)
    cb.set_label("t (s)")
    fig.tight_layout()
    fig.savefig(img_dir / "02_trajectory_0_10s.png", dpi=170, bbox_inches="tight", facecolor="white")
    plt.close(fig)

    # three scan snapshots in their own base frames
    fig, axes = plt.subplots(1, 3, figsize=(16.0, 5.5))
    radius = 8.0
    for ax, kid, tsec, disp, color, P in (
        (axes[0], "K001", k_times["K001"], 0.0, "#1f77b4", P1),
        (axes[1], "K002", k_times["K002"], k_cum["K002"], "#ff7f0e", P2),
        (axes[2], "K003", k_times["K003"], k_cum["K003"], "#2ca02c", P3),
    ):
        m = np.linalg.norm(P, axis=1) <= radius
        ax.scatter(P[m, 0], P[m, 1], s=6, color=color, alpha=0.7, linewidths=0)
        ax.set_xlim(-radius, radius)
        ax.set_ylim(-radius, radius)
        ax.set_aspect("equal")
        ax.grid(alpha=0.22, ls=":")
        ax.set_xlabel("base_link x (m)")
        ax.set_ylabel("base_link y (m)")
        ax.set_title(f"{kid}｜t+{tsec:.3f} s｜累计位移 {disp:.4f} m\n有效束 {len(P)}，图中显示 |p|≤{radius:.0f} m", fontsize=10.5)
    fig.suptitle("起点段 0–10 s 扫描快照（各自车体系；已用录包真实外参把激光点转到 base_link）", fontsize=13.5)
    fig.tight_layout(rect=(0, 0, 1, 0.94))
    fig.savefig(img_dir / "03_scan_snapshots_K001_K002_K003.png", dpi=165, bbox_inches="tight", facecolor="white")
    plt.close(fig)

    # 2x2 scan cross-check overlays
    m_stat = metric_map["stationary_control"]
    m_no = metric_map["moving_no_compensation"]
    m_init = metric_map["moving_odom_init_K001_K002"]
    m_icp = metric_map["moving_icp_final_K001_K002"]
    fig, axes = plt.subplots(2, 2, figsize=(12.8, 10.6))
    overlay_panel(axes[0, 0], P1, P_late, se2(0, 0, 0),
                  "A 静止对照：K001 vs t+5.396 s 的 seq18985", "#2ca02c", radius=radius,
                  stats=f"位姿相同（恒等变换）\noverlap={m_stat['overlap']:.4f}\nRMSE={m_stat['rmse']:.4f} m")
    overlay_panel(axes[0, 1], P1, P2, se2(0, 0, 0),
                  "B K001→K002：未做运动补偿", "#d62728", radius=radius,
                  stats=f"直接把 K002 放在 K001 系\noverlap={m_no['overlap']:.4f}\nRMSE(门限内)={m_no['rmse']:.4f} m")
    overlay_panel(axes[1, 0], P1, P2, T_init(r12),
                  "C K001→K002：用两帧里程计初值补偿", "#ff7f0e", radius=radius,
                  stats=f"初值 ({float(r12['init_x_m']):.4f}, {float(r12['init_y_m']):.4f}) m\n"
                        f"yaw={float(r12['init_yaw_rad']):.5f} rad\noverlap={m_init['overlap']:.4f}\nRMSE={m_init['rmse']:.4f} m")
    overlay_panel(axes[1, 1], P1, P2, T_final(r12),
                  "D K001→K002：Task3 ICP 最终位姿", "#2ca02c", radius=radius,
                  stats=f"最终 ({float(r12['final_x_m']):.4f}, {float(r12['final_y_m']):.4f}) m\n"
                        f"yaw={float(r12['final_yaw_rad']):.5f} rad\noverlap={m_icp['overlap']:.4f}\nRMSE={m_icp['rmse']:.4f} m")
    fig.suptitle("起点段扫描交叉核对（|p|≤8 m；门限 0.10 m）：静止基准 → 未补偿错位 → 里程计补偿 → ICP", fontsize=13.2)
    fig.tight_layout(rect=(0, 0, 1, 0.95))
    fig.savefig(img_dir / "04_scan_crosscheck_overlays.png", dpi=160, bbox_inches="tight", facecolor="white")
    plt.close(fig)

    # ---------------- 6. compact text summary for the author/report ----------------
    yaw_vals = [float(k["yaw_deg"]) for k in (k001, k002, k003)]
    last_x, last_y = float(last_scan["odom_x_m"]), float(last_scan["odom_y_m"])
    last_cum = math.hypot(last_x - kx0, last_y - ky0)
    summary = [
        "Week5 real-bag start segment cross-check, t=0 at first /scan stamp",
        f"t0={split_ns(t0)[0]}.{split_ns(t0)[1]:09d} ({local_time(t0)})",
        f"window t=0..10.000 s -> absolute {local_time(t_end)}",
        f"scans in window={len(seg_rows)} (seq {seg_rows[0]['scan_seq']}..{seg_rows[-1]['scan_seq']}), "
        f"first t_rel={t[0]:.9f}s, last t_rel={t[-1]:.9f}s",
        f"odom rows in window={len(odom_seg)} (seq {odom_seg[0]['seq']}..{odom_seg[-1]['seq']})",
        f"last exact-zero-pose odom: t+{(last_zero['stamp_ns']-t0)/1e9:.9f}s seq{last_zero['seq']}",
        f"first nonzero-displacement odom: t+{(first_moved['stamp_ns']-t0)/1e9:.9f}s seq{first_moved['seq']} "
        f"disp={math.hypot(first_moved['position'][0]-p0[0], first_moved['position'][1]-p0[1]):.9f}m",
        f"first nonzero-twist odom: t+{(first_twist['stamp_ns']-t0)/1e9:.9f}s seq{first_twist['seq']}",
        f"last stationary-pose scan: t+{(stamp_ns(frame_by_seq('18985'),'scan')-t0)/1e9:.9f}s seq18985",
        f"K001 scan18933 t+{k_times['K001']:.9f}s cum=0.000000000m yaw={yaw_vals[0]:.6f}deg",
        f"K002 scan19016 t+{k_times['K002']:.9f}s cum={k_cum['K002']:.9f}m from_last={float(k002['displacement_from_ref_m']):.9f}m yaw={yaw_vals[1]:.6f}deg",
        f"K003 scan19030 t+{k_times['K003']:.9f}s cum={k_cum['K003']:.9f}m from_last={float(k003['displacement_from_ref_m']):.9f}m yaw={yaw_vals[2]:.6f}deg",
        f"last scan in window scan{last_scan['scan_seq']} t+{t[-1]:.9f}s cum={last_cum:.9f}m from_last={float(last_scan['displacement_m']):.9f}m decision={last_scan['decision']}",
        f"keyframe yaw range K001..K003 = {min(yaw_vals):.6f}..{max(yaw_vals):.6f} deg (span {max(yaw_vals)-min(yaw_vals):.6f} deg)",
    ]
    for row in metric_rows:
        summary.append(
            f"{row['check_id']:<24} old={row['old_frame']} new={row['new_frame']} "
            f"corr={row['correspondences']}/{row['new_valid_points']} overlap={row['overlap_ratio']} "
            f"rmse={row['rmse_m']} transform_source={row['transform_source']}"
        )
    (out / "summary.txt").write_text("\n".join(summary) + "\n", encoding="utf-8", newline="\n")
    print("\n".join(summary))
    print("written to", out)


if __name__ == "__main__":
    main()
