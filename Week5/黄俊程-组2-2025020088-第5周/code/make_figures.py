#!/usr/bin/env python3
"""Generate every figure referenced by the Week 5 report."""

from __future__ import annotations

import json
import math
import shutil
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
from matplotlib.lines import Line2D
from matplotlib.patches import Circle, FancyArrowPatch, FancyBboxPatch, Rectangle

from week5_lib import (
    IMAGES,
    RESULT,
    ROOT,
    fmt,
    load_keyframe_points,
    load_keyframe_table,
    load_room,
    read_csv,
    se2,
)

plt.rcParams["font.sans-serif"] = ["Microsoft YaHei", "SimHei", "Noto Sans CJK SC", "DejaVu Sans"]
plt.rcParams["axes.unicode_minus"] = False
plt.rcParams["font.size"] = 10

COL_TARGET = "#1f77b4"
COL_INIT = "#ff7f0e"
COL_FINAL = "#2ca02c"
COL_RETEST = "#9467bd"
COL_BAD = "#d62728"


def save(fig, path: Path, dpi: int = 170) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(path, dpi=dpi, bbox_inches="tight", facecolor="white")
    plt.close(fig)


def draw_room(ax, room: dict, labels: bool = True) -> None:
    w, h = float(room["width_m"]), float(room["height_m"])
    ax.add_patch(Rectangle((0, 0), w, h, fill=False, ec="#222222", lw=2.2, zorder=2))
    ax.set_xlim(-0.45, w + 0.45)
    ax.set_ylim(-0.45, h + 0.45)
    ax.set_aspect("equal")
    ax.set_xlabel("房间 x (m)")
    ax.set_ylabel("房间 y (m)")
    ax.grid(True, alpha=0.25, ls=":")
    if labels:
        ax.text(w / 2, -0.30, "y=0 墙", ha="center", va="top", fontsize=9)
        ax.text(w / 2, h + 0.28, "y=6 墙", ha="center", va="bottom", fontsize=9)
        ax.text(-0.28, h / 2, "x=0 墙", ha="right", va="center", rotation=90, fontsize=9)
        ax.text(w + 0.28, h / 2, "x=8 墙", ha="left", va="center", rotation=270, fontsize=9)


def fig_task1_all(room: dict) -> None:
    rows = read_csv(RESULT / "task1_beams.csv")
    colors = {"left": "#1f77b4", "front": "#d62728", "right": "#2ca02c"}
    labels = {"left": "左束 +90°", "front": "前束 0°", "right": "右束 −90°"}
    fig, ax = plt.subplots(figsize=(10.2, 8.0))
    draw_room(ax, room)
    # keyframe positions and heading
    kfs = []
    seen = set()
    for r in rows:
        if r["scan_id"] not in seen:
            seen.add(r["scan_id"])
            kfs.append((r["scan_id"], float(r["start_x_m"]), float(r["start_y_m"]), float(r["yaw_deg"])))
    ax.plot([k[1] for k in kfs], [k[2] for k in kfs], color="#777777", lw=1.0, ls="--", alpha=0.5, zorder=1)
    for r in rows:
        x0, y0 = float(r["start_x_m"]), float(r["start_y_m"])
        x1, y1 = float(r["hit_x_m"]), float(r["hit_y_m"])
        c = colors[r["direction"]]
        ax.plot([x0, x1], [y0, y1], color=c, lw=0.9, alpha=0.55, zorder=3)
        ax.scatter([x1], [y1], s=14, color=c, edgecolors="white", linewidths=0.25, alpha=0.9, zorder=4)
    for scan_id, x, y, yaw in kfs:
        yaw_r = math.radians(yaw)
        ax.add_patch(FancyArrowPatch((x, y), (x + 0.24 * math.cos(yaw_r), y + 0.24 * math.sin(yaw_r)),
                                     arrowstyle="-|>", mutation_scale=9, color="black", lw=0.9, zorder=6))
    for scan_id in ("S001", "S041", "S046", "S073"):
        k = next(k for k in kfs if k[0] == scan_id)
        if scan_id == "S041":
            text_xy = (k[1] - 0.72, k[2] - 0.22)
        elif scan_id == "S046":
            text_xy = (k[1] + 0.08, k[2] + 0.02)
        elif scan_id == "S073":
            text_xy = (k[1] + 0.10, k[2] + 0.08)
        else:
            text_xy = (k[1] + 0.06, k[2] + 0.10)
        ax.annotate(scan_id, (k[1], k[2]), xytext=text_xy, fontsize=8, color="black", zorder=7)
    handles = [Line2D([0], [0], color=colors[d], lw=2, marker="o", ms=4, label=labels[d])
               for d in ("left", "front", "right")]
    handles.append(Line2D([0], [0], color="black", lw=1.2, label="车头方向（24 个关键帧）"))
    ax.legend(handles=handles, loc="upper left", bbox_to_anchor=(1.01, 1.0), frameon=True, fontsize=9)
    ax.set_title("任务1：Week4 的 24 个 0.30 m 关键帧 × 3 束测距投回 8 m × 6 m 房间\n共 72 条射线；等比例坐标，射线终点为命中点", fontsize=13)
    save(fig, IMAGES / "01_task1_room_projection.png")


def fig_task1_turn(room: dict) -> None:
    rows = read_csv(RESULT / "task1_handcheck.csv")
    fig, axes = plt.subplots(1, 2, figsize=(13.2, 5.8))
    for ax, r in zip(axes, rows):
        draw_room(ax, room, labels=True)
        x0, y0 = float(r["start_x_m"]), float(r["start_y_m"])
        x1, y1 = float(r["hit_x_m"]), float(r["hit_y_m"])
        yaw = math.radians(float(r["yaw_deg"]))
        if r["target_wall"] == "y=6":
            ax.plot([0, 8], [6, 6], color="#f0ad4e", lw=6, alpha=0.55, zorder=1, solid_capstyle="butt")
            ax.text(5.6, 6.18, "目标墙 y=6", color="#a66100", fontsize=9, ha="center")
        else:
            ax.plot([0, 0], [0, 6], color="#f0ad4e", lw=6, alpha=0.55, zorder=1, solid_capstyle="butt")
            ax.text(0.17, 4.65, "目标墙 x=0", color="#a66100", fontsize=9, ha="left")
        ax.plot([x0, x1], [y0, y1], color="#1f77b4", lw=2.4, zorder=4)
        ax.scatter([x0], [y0], s=55, color="#d62728", zorder=7, label="车体位置")
        ax.scatter([x1], [y1], s=60, color="#1f77b4", marker="X", zorder=7, label="左束命中点")
        ax.add_patch(FancyArrowPatch((x0, y0), (x0 + 0.55 * math.cos(yaw), y0 + 0.55 * math.sin(yaw)),
                                     arrowstyle="-|>", mutation_scale=15, color="black", lw=1.8, zorder=8))
        ax.annotate("车头", (x0 + 0.60 * math.cos(yaw), y0 + 0.60 * math.sin(yaw)),
                    fontsize=9, ha="left" if abs(math.cos(yaw)) > 0.5 else "center",
                    va="bottom" if math.sin(yaw) >= 0 else "top")
        if r["scan_id"] == "S041":
            ax.set_title("转弯前 S041（yaw=0°，朝 +x）\n左束：0°+90°=90° → +y → 命中 y=6 墙", fontsize=11)
            ax.annotate(f"r_left = {float(r['range_m']):.3f} m\n终点 ({x1:.3f}, {y1:.3f})", (2.25, 3.55), fontsize=9,
                        bbox=dict(boxstyle="round", fc="#eef5ff", ec="#1f77b4"))
        else:
            ax.set_title("转弯后 S046（yaw=90°，朝 +y）\n左束：90°+90°=180° → −x → 命中 x=0 墙", fontsize=11)
            ax.annotate(f"r_left = {float(r['range_m']):.3f} m\n终点 ({x1:.3f}, {y1:.3f})", (1.35, 3.75), fontsize=9,
                        bbox=dict(boxstyle="round", fc="#eef5ff", ec="#1f77b4"))
        ax.legend(loc="lower right", fontsize=8, framealpha=0.9)
    fig.suptitle("任务1 手算示例：车头改变后，“左侧”指向的墙也变了", fontsize=14)
    save(fig, IMAGES / "02_task1_turn_handcheck.png")


def fig_task2_timeline() -> None:
    rows = read_csv(RESULT / "task2_frame_log.csv")
    t0 = int(rows[0]["scan_stamp_sec"]) * 10**9 + int(rows[0]["scan_stamp_nsec"])
    t = np.array([(int(r["scan_stamp_sec"]) * 10**9 + int(r["scan_stamp_nsec"]) - t0) / 1e9 for r in rows])
    dt = np.array([float(r["dt_ms"]) for r in rows])
    vb = np.array([int(r["valid_beams"]) for r in rows])
    kept = [i for i, r in enumerate(rows) if r["decision"] == "keep"]
    missing = [i for i, r in enumerate(rows) if r["reason_code"] == "skip_missing_transform"]
    fig, (ax1, ax2) = plt.subplots(2, 1, figsize=(12.0, 7.2), sharex=True, gridspec_kw={"height_ratios": [1, 1.05]})
    ax1.axhline(100, color="#d62728", ls="--", lw=1.2, label="100 ms 上限")
    ax1.plot(t, dt, color="#1f77b4", lw=0.8, marker=".", ms=3, label="最近里程计 |Δt|")
    ax1.scatter(t[missing], dt[missing], color="#d62728", marker="x", s=45, zorder=5, label="缺激光外参（前 2 帧）")
    imax = int(np.argmax(dt))
    ax1.annotate(f"最大 |Δt|={dt[imax]:.3f} ms（第1帧，仍≤100 ms）", (t[imax], dt[imax]), xytext=(3.2, 78),
                 fontsize=9, arrowprops=dict(arrowstyle="->", lw=0.8))
    ax1.set_ylim(0, 112)
    ax1.set_ylabel("|t_odom − t_scan| (ms)")
    ax1.legend(loc="upper right", ncol=3, fontsize=8.5)
    ax1.set_title("任务2：582 帧实车扫描的原始时间配对、有效束与 keyframes 选取", fontsize=13)
    ax1.grid(alpha=0.25)
    ax2.plot(t, vb, color="#7f7f7f", lw=0.7, alpha=0.8, label="每帧有效束数（range_min≤r≤range_max）")
    ax2.scatter(t[kept], vb[kept], color="#ff7f0e", s=22, zorder=4, label=f"保留关键帧（{len(kept)} 帧）")
    ax2.axhline(vb.mean(), color="#1f77b4", ls=":", lw=1.1, label=f"平均 {vb.mean():.1f} 束")
    ax2.set_xlabel("扫描头时间戳相对首帧 (s)")
    ax2.set_ylabel("有效束数 / 1000 束")
    ax2.set_ylim(0, 650)
    ax2.legend(loc="lower right", ncol=3, fontsize=8.5)
    ax2.grid(alpha=0.25)
    fig.tight_layout()
    save(fig, IMAGES / "03_task2_time_and_ranges.png")


def fig_task2_trajectory() -> None:
    rows = read_csv(RESULT / "task2_frame_log.csv")
    xs = np.array([float(r["odom_x_m"]) for r in rows])
    ys = np.array([float(r["odom_y_m"]) for r in rows])
    t0 = int(rows[0]["scan_stamp_sec"]) * 10**9 + int(rows[0]["scan_stamp_nsec"])
    t = np.array([(int(r["scan_stamp_sec"]) * 10**9 + int(r["scan_stamp_nsec"]) - t0) / 1e9 for r in rows])
    start = np.array([xs[0], ys[0]])
    dist = np.hypot(xs - start[0], ys - start[1])
    # trajectory-inferred revisit: first false->true transition back inside 1 m
    # after the vehicle has already left the start neighbourhood.
    near = dist < 1.0
    left_initial = int(np.where(~near)[0][0])
    revisit_idx = None
    for i in range(left_initial + 1, len(near)):
        if near[i] and not near[i - 1]:
            revisit_idx = i
            break
    if revisit_idx is None:
        raise RuntimeError("no revisit segment detected")
    revisit_start_time = float(t[revisit_idx])
    revisit_end_time = float(t[-1])
    fig, ax = plt.subplots(figsize=(8.8, 7.8))
    ax.plot(xs, ys, color="#8c8c8c", lw=1.4, label="里程计轨迹（582 个扫描时刻的最近位姿）", zorder=1)
    ax.add_patch(Circle(start, 1.0, fill=False, ec="#2ca02c", ls="--", lw=1.2, alpha=0.8))
    ax.text(start[0] + 0.12, start[1] + 1.05, "距起点 1 m 圆", color="#1b7a1b", fontsize=8.5)
    kfs = read_csv(RESULT / "task2_keyframes.csv")
    kx = np.array([float(r["x_m"]) for r in kfs])
    ky = np.array([float(r["y_m"]) for r in kfs])
    kt = np.array([(int(r["scan_stamp_sec"]) * 10**9 + int(r["scan_stamp_nsec"]) - t0) / 1e9 for r in kfs])
    revisit_k = kt >= revisit_start_time
    n_before_revisit = int((~revisit_k).sum())
    ax.scatter(kx[~revisit_k], ky[~revisit_k], s=28, color="#1f77b4", zorder=4,
               label=f"回访前关键帧（{n_before_revisit} 个，K001–K{n_before_revisit:03d}）")
    ax.scatter(kx[revisit_k], ky[revisit_k], s=46, color="#ff7f0e", marker="s", zorder=5,
               label=f"回访段内关键帧（{int(revisit_k.sum())} 个，K{n_before_revisit + 1:03d}–K{len(kfs):03d}）")
    ax.scatter([start[0]], [start[1]], marker="*", s=190, color="#2ca02c", edgecolor="black", linewidths=0.5, zorder=7, label="起点")
    ax.scatter([xs[-1]], [ys[-1]], marker="s", s=55, color="#d62728", zorder=7, label="终点")
    for k in kfs:
        kid = k["keyframe_id"]
        if kid in ("K001", "K005", "K010", "K015", "K020", "K025", "K030", "K035", "K037", "K038", "K039", "K040"):
            ax.annotate(kid, (float(k["x_m"]), float(k["y_m"])), xytext=(4, 4), textcoords="offset points", fontsize=8)
    ax.annotate("回访段由轨迹推断：\n"
                f"t+{revisit_start_time:.2f} s 起再次进入起点 1 m 内，持续到采集结束 t+{revisit_end_time:.2f} s\n"
                "（非录包人工标注）", xy=(start[0] - 0.15, start[1] - 1.75), fontsize=9,
                bbox=dict(boxstyle="round", fc="#fff7e6", ec="#ff7f0e"))
    ax.set_aspect("equal")
    ax.set_xlabel("odom 系 x (m)")
    ax.set_ylabel("odom 系 y (m)")
    ax.grid(alpha=0.25, ls=":")
    ax.legend(loc="upper left", bbox_to_anchor=(1.01, 1.0), fontsize=8.5)
    ax.set_title("任务2：实车里程计轨迹、40 个关键帧与回访时段", fontsize=13)
    save(fig, IMAGES / "04_task2_trajectory_keyframes.png")


def fig_task2_tf_chain() -> None:
    fig, ax = plt.subplots(figsize=(13.2, 6.4))
    ax.set_xlim(0, 1)
    ax.set_ylim(0, 1)
    ax.axis("off")

    def box(x, y, text, w=0.135, h=0.085, fc="#eef4fb", ec="#2c5d8f"):
        ax.add_patch(FancyBboxPatch((x - w / 2, y - h / 2), w, h, boxstyle="round,pad=0.012,rounding_size=0.02",
                                    fc=fc, ec=ec, lw=1.4, zorder=3))
        ax.text(x, y, text, ha="center", va="center", fontsize=10, zorder=4, family="DejaVu Sans")

    def arrow(p1, p2, color="#1f77b4", style="-", lw=1.8, rad=0.0):
        ax.add_patch(FancyArrowPatch(p1, p2, arrowstyle="-|>", mutation_scale=15, color=color, lw=lw,
                                     linestyle=style, connectionstyle=f"arc3,rad={rad}", zorder=2,
                                     shrinkA=2, shrinkB=2))

    ym = 0.72
    box(0.12, ym, "map", fc="#f2f2f2", ec="#888888")
    box(0.36, ym, "odom")
    box(0.60, ym, "base_link", w=0.15)
    box(0.86, ym, "laser_frame", w=0.15, fc="#e8f6e8", ec="#2ca02c")
    arrow((0.19, ym), (0.29, ym), color="#777777", style="--")
    arrow((0.43, ym), (0.525, ym), color="#1f77b4")
    arrow((0.675, ym), (0.785, ym), color="#1f77b4")
    ax.text(0.24, ym + 0.055, "动态 /amcl\n582 条；stamp=scan+1 s\n未用于本任务", ha="center", va="bottom", fontsize=8.2, color="#555555")
    ax.text(0.48, ym + 0.055, "动态 /tf\n/ yhs_can_control_node\n5540 条；与 /odom 同戳同值", ha="center", va="bottom", fontsize=8.2)
    ax.text(0.735, ym + 0.055, "动态 /tf  /base_link_to_laser\n1446 条；t=(0.19, 0, 0.25) m\nyaw=0.060000 rad (3.4377°)", ha="center", va="bottom", fontsize=8.2, color="#1b6b1b")
    yb = 0.30
    box(0.24, yb, "ul_link", w=0.12, h=0.08, fc="#f0f8f0", ec="#2ca02c")
    box(0.45, yb, "imu_link", w=0.12, h=0.08, fc="#f0f8f0", ec="#2ca02c")
    box(0.72, yb, "ascamera_hp60c_ln_1", w=0.21, h=0.08, fc="#f0f8f0", ec="#2ca02c")
    for x in (0.24, 0.45, 0.72):
        arrow((0.60, ym - 0.05), (x, yb + 0.05), color="#2ca02c", style=":", lw=1.5, rad=0.0)
    ax.text(0.24, yb - 0.075, "静态 z=0.57 m", ha="center", va="top", fontsize=8.2)
    ax.text(0.45, yb - 0.075, "静态 恒等", ha="center", va="top", fontsize=8.2)
    ax.text(0.72, yb - 0.075, "静态 (0.28, 0, 0.20) m", ha="center", va="top", fontsize=8.2)
    ax.text(0.5, 0.08,
            "原始帧名核对：/odom 为 odom→base_link，/scan.frame_id=laser_frame；/tf 的激光外参原始父子名却写作 /base_link→/laser_frame（带前导斜杠）。\n"
            "按 ROS 帧名规范只去掉一个前导“/”后，链路 odom→base_link→laser_frame 首尾相接；按字节严格匹配则 582 帧全部查不到外参。\n"
            "上式中 base_link→laser_frame 的数值完全取自录包 /tf；静态分支（绿）不在这条链上，也未用来替代真实外参。",
            ha="center", va="center", fontsize=9.2, bbox=dict(boxstyle="round", fc="#fffbe8", ec="#c9a227"))
    handles = [Line2D([0], [0], color="#1f77b4", lw=2, label="本任务使用的动态 TF 链"),
               Line2D([0], [0], color="#2ca02c", lw=1.5, ls=":", label="静态 /tf_static 分支"),
               Line2D([0], [0], color="#777777", lw=1.5, ls="--", label="AMCL 分支（未使用）")]
    ax.legend(handles=handles, loc="upper left", bbox_to_anchor=(0.0, 1.0), fontsize=8.5, frameon=False)
    ax.set_title("任务2：实车 TF 树、消息数量与从录包读出的激光外参", fontsize=13.5, pad=12)
    save(fig, IMAGES / "05_task2_tf_chain.png")


def overlay_panel(ax, P_i, P_j, T, title, source_color, radius=12.0, stats=None):
    R, t = T
    A = P_j @ R.T + t
    mi = np.linalg.norm(P_i, axis=1) <= radius
    mj = np.linalg.norm(A, axis=1) <= radius
    ax.scatter(A[mj, 0], A[mj, 1], s=4.5, color=source_color, alpha=0.55, linewidths=0, label="源帧 j 变换后")
    ax.scatter(P_i[mi, 0], P_i[mi, 1], s=3.6, color=COL_TARGET, alpha=0.55, linewidths=0, label="目标帧 i")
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


def fig_task3_pair_overlays() -> None:
    kfs = load_keyframe_table(RESULT)
    points = {k["keyframe_id"]: load_keyframe_points(RESULT, k["keyframe_id"]) for k in kfs}
    baseline = read_csv(RESULT / "icp_before_gate_0.10" / "constraints.csv")
    out_dir = IMAGES / "icp_pairs"
    out_dir.mkdir(parents=True, exist_ok=True)
    for r in baseline:
        old, new = r["old_keyframe"], r["new_keyframe"]
        T_init = se2(float(r["init_x_m"]), float(r["init_y_m"]), float(r["init_yaw_rad"]))
        T_final = se2(float(r["final_x_m"]), float(r["final_y_m"]), float(r["final_yaw_rad"]))
        fig, axes = plt.subplots(1, 2, figsize=(11.6, 5.3))
        radius = 8.0
        overlay_panel(axes[0], points[old], points[new], T_init, "① 里程计初值", COL_INIT, radius=radius,
                      stats=f"初值相对位姿\nx={float(r['init_x_m']):.4f} m\ny={float(r['init_y_m']):.4f} m\nyaw={float(r['init_yaw_deg']):.3f}°")
        overlay_panel(axes[1], points[old], points[new], T_final, "② ICP 配准后（最终位姿）", COL_FINAL, radius=radius,
                      stats=f"最终相对位姿\nx={float(r['final_x_m']):.4f} m, y={float(r['final_y_m']):.4f} m\nyaw={float(r['final_yaw_deg']):.3f}°\n"
                            f"iter={r['iterations']}, 对应={r['correspondences']}/{r['overlap_denominator']}\n"
                            f"overlap={float(r['overlap_ratio']):.4f}, RMSE={float(r['rmse_m']):.4f} m\n"
                            f"门限={float(r['gate_m']):.2f} m, 结论={r['decision']}")
        fig.suptitle(f"任务3 叠合图 {old}→{new}（scan {r['old_scan_seq']}→{r['new_scan_seq']}，基线最近邻门限 0.10 m；显示 |p|≤{radius:.0f} m）", fontsize=12)
        fig.tight_layout(rect=(0, 0, 1, 0.95))
        save(fig, out_dir / f"{old}_{new}.png", dpi=135)
        if old == "K001" and new == "K002":
            shutil.copyfile(out_dir / f"{old}_{new}.png", IMAGES / "07_task3_pair_K001_K002_overlay.png")


def fig_task3_quality_overview() -> None:
    rows = read_csv(RESULT / "icp_before_gate_0.10" / "constraints.csv")
    idx = np.array([int(r["pair_index"]) for r in rows])
    ov = np.array([float(r["overlap_ratio"]) for r in rows])
    rm = np.array([float(r["rmse_m"]) for r in rows])
    fig, (ax1, ax2) = plt.subplots(2, 1, figsize=(12.0, 6.8), sharex=True)
    ax1.axhline(0.60, color="#d62728", ls="--", lw=1.2, label="接受下限 overlap=0.60")
    ax1.plot(idx, ov, color="#1f77b4", marker="o", ms=3.6, lw=1.0, label="最终位姿下对应数 / 新帧有效点数")
    i_min = int(np.argmin(ov))
    ax1.annotate(f"最低 {rows[i_min]['edge_label']}: {ov[i_min]:.4f}", (idx[i_min], ov[i_min]), xytext=(idx[i_min] + 3.0, ov[i_min] - 0.10),
                 fontsize=8.5, arrowprops=dict(arrowstyle="->", lw=0.8))
    ax1.set_ylim(0.55, 1.02)
    ax1.set_ylabel("overlap 比例")
    ax1.legend(loc="lower right", fontsize=8.5)
    ax1.grid(alpha=0.25)
    ax1.set_title("任务3 基线（最近邻门限 0.10 m）：39 条相邻边全部通过质量检查", fontsize=13)
    ax2.axhline(0.06, color="#d62728", ls="--", lw=1.2, label="接受上限 RMSE=0.06 m")
    ax2.plot(idx, rm, color="#2ca02c", marker="s", ms=3.4, lw=1.0, label="对应点距离 RMSE")
    i_max = int(np.argmax(rm))
    ax2.annotate(f"最高 {rows[i_max]['edge_label']}: {rm[i_max]:.4f} m", (idx[i_max], rm[i_max]), xytext=(idx[i_max] - 10.0, rm[i_max] + 0.006),
                 fontsize=8.5, arrowprops=dict(arrowstyle="->", lw=0.8))
    ax2.set_ylim(0.015, 0.070)
    ax2.set_ylabel("RMSE (m)")
    ax2.set_xlabel("相邻边（按旧帧 K001…K039 的顺序）")
    ax2.set_xticks([1] + list(range(5, 40, 5)) + [39])
    ax2.set_xticklabels([f"K{i:03d}" for i in [1] + list(range(5, 40, 5)) + [39]])
    ax2.legend(loc="lower right", fontsize=8.5)
    ax2.grid(alpha=0.25)
    fig.tight_layout()
    save(fig, IMAGES / "06_task3_baseline_quality.png")


def fig_task3_retest_pair() -> None:
    kfs = load_keyframe_table(RESULT)
    points = {k["keyframe_id"]: load_keyframe_points(RESULT, k["keyframe_id"]) for k in kfs}
    before = {r["edge_label"]: r for r in read_csv(RESULT / "icp_before_gate_0.10" / "constraints.csv")}
    after = {r["edge_label"]: r for r in read_csv(RESULT / "icp_retest_gate_0.20" / "constraints.csv")}
    cmp_rows = read_csv(RESULT / "retest_compare.csv")
    chosen = max(cmp_rows, key=lambda r: float(r["d_rmse_m"]))["edge_label"]
    b, a = before[chosen], after[chosen]
    old, new = b["old_keyframe"], b["new_keyframe"]
    radius = 10.0
    fig, axes = plt.subplots(1, 3, figsize=(17.0, 5.8))
    T0 = se2(float(b["init_x_m"]), float(b["init_y_m"]), float(b["init_yaw_rad"]))
    overlay_panel(axes[0], points[old], points[new], T0, "① 里程计初值（两门限共用）", COL_INIT, radius=radius,
                  stats=f"init x={float(b['init_x_m']):.4f} m\ny={float(b['init_y_m']):.4f} m\nyaw={float(b['init_yaw_deg']):.3f}°")
    Tb = se2(float(b["final_x_m"]), float(b["final_y_m"]), float(b["final_yaw_rad"]))
    overlay_panel(axes[1], points[old], points[new], Tb, "② 基线：最近邻门限 0.10 m", COL_FINAL, radius=radius,
                  stats=f"结论：{b['decision']}（接受）\niter={b['iterations']}\n对应={b['correspondences']}/{b['overlap_denominator']}\n"
                        f"overlap={float(b['overlap_ratio']):.4f}\nRMSE={float(b['rmse_m']):.4f} m")
    Ta = se2(float(a["final_x_m"]), float(a["final_y_m"]), float(a["final_yaw_rad"]))
    overlay_panel(axes[2], points[old], points[new], Ta, "③ 复测：只改门限为 0.20 m", COL_RETEST, radius=radius,
                  stats=f"结论：{a['decision']}（拒绝：RMSE 超限）\niter={a['iterations']}\n对应={a['correspondences']}/{a['overlap_denominator']}\n"
                        f"overlap={float(a['overlap_ratio']):.4f}\nRMSE={float(a['rmse_m']):.4f} m > 0.06 m")
    fig.suptitle(f"单变量复测：同一对 {chosen}（scan {b['old_scan_seq']}→{b['new_scan_seq']}），只把最近邻距离门限 0.10 m 改为 0.20 m（显示 |p|≤{radius:.0f} m）", fontsize=13)
    fig.tight_layout(rect=(0, 0, 1, 0.94))
    save(fig, IMAGES / "08_task3_retest_pair_K024_K025.png", dpi=160)


def fig_task3_retest_overview() -> None:
    before = read_csv(RESULT / "icp_before_gate_0.10" / "constraints.csv")
    after = read_csv(RESULT / "icp_retest_gate_0.20" / "constraints.csv")
    idx = np.array([int(r["pair_index"]) for r in before])
    ov_b = np.array([float(r["overlap_ratio"]) for r in before])
    ov_a = np.array([float(r["overlap_ratio"]) for r in after])
    rm_b = np.array([float(r["rmse_m"]) for r in before])
    rm_a = np.array([float(r["rmse_m"]) for r in after])
    rejected = [i for i, r in enumerate(after) if r["decision"] == "reject"]
    fig, (ax1, ax2) = plt.subplots(2, 1, figsize=(12.0, 7.0), sharex=True)
    for ax in (ax1, ax2):
        for i in rejected:
            ax.axvspan(idx[i] - 0.45, idx[i] + 0.45, color="#d62728", alpha=0.08)
    ax1.axhline(0.60, color="#d62728", ls="--", lw=1.1, label="overlap 下限 0.60")
    ax1.plot(idx, ov_b, color="#1f77b4", marker="o", ms=3.4, lw=1.0, label="门限 0.10 m（基线）")
    ax1.plot(idx, ov_a, color="#9467bd", marker="^", ms=4.0, lw=1.0, label="门限 0.20 m（复测）")
    ax1.set_ylabel("overlap 比例")
    ax1.set_ylim(0.55, 1.01)
    ax1.legend(loc="lower right", ncol=3, fontsize=8.3)
    ax1.grid(alpha=0.25)
    ax1.set_title("单变量复测总览：门限放宽后 39/39 对 overlap 都升高，但 RMSE 也都升高", fontsize=12.5)
    ax2.axhline(0.06, color="#d62728", ls="--", lw=1.1, label="RMSE 上限 0.06 m")
    ax2.plot(idx, rm_b, color="#1f77b4", marker="o", ms=3.4, lw=1.0, label="门限 0.10 m（基线）")
    ax2.plot(idx, rm_a, color="#9467bd", marker="^", ms=4.0, lw=1.0, label="门限 0.20 m（复测）")
    ax2.scatter(idx[rejected], rm_a[rejected], marker="X", s=70, color="#d62728", zorder=6, label="复测被拒绝（RMSE 超限）")
    ax2.set_ylabel("RMSE (m)")
    ax2.set_ylim(0.015, 0.080)
    ax2.set_xlabel("相邻边（按旧帧 K001…K039 的顺序）")
    ax2.set_xticks([1] + list(range(5, 40, 5)) + [39])
    ax2.set_xticklabels([f"K{i:03d}" for i in [1] + list(range(5, 40, 5)) + [39]])
    ax2.legend(loc="upper left", ncol=4, fontsize=8.0)
    ax2.grid(alpha=0.25)
    fig.tight_layout()
    save(fig, IMAGES / "09_task3_retest_overview.png")


def fig_task3_perturb_example() -> None:
    kfs = load_keyframe_table(RESULT)
    points = {k["keyframe_id"]: load_keyframe_points(RESULT, k["keyframe_id"]) for k in kfs}
    baseline = {r["edge_label"]: r for r in read_csv(RESULT / "icp_before_gate_0.10" / "constraints.csv")}
    bad_rows = read_csv(RESULT / "perturb_test" / "constraints_perturbed_initial.csv")
    bad = bad_rows[0]
    label = bad["edge_label"]
    b = baseline[label]
    old, new = bad["old_keyframe"], bad["new_keyframe"]
    radius = 12.0
    fig, axes = plt.subplots(1, 2, figsize=(12.2, 5.5))
    Tb = se2(float(b["final_x_m"]), float(b["final_y_m"]), float(b["final_yaw_rad"]))
    overlay_panel(axes[0], points[old], points[new], Tb, "① 原始数据：里程计初值配准后（接受）", COL_FINAL, radius=radius,
                  stats=f"{label} 基线\ndecision={b['decision']}\noverlap={float(b['overlap_ratio']):.4f}\nRMSE={float(b['rmse_m']):.4f} m")
    Tbad = se2(float(bad["final_x_m"]), float(bad["final_y_m"]), float(bad["final_yaw_rad"]))
    overlay_panel(axes[1], points[old], points[new], Tbad, "② 人为扰动初值的副本（拒绝，不可用于 Week6）", COL_BAD, radius=radius,
                  stats=f"SYNTHETIC: init x+0.60 m, yaw+0.30 rad\n{bad['reason'].split(';')[0]}\noverlap={float(bad['overlap_ratio']):.4f}\n"
                        f"对应={bad['correspondences']}/{bad['overlap_denominator']}; RMSE={float(bad['rmse_m']):.4f} m")
    fig.suptitle(f"任务3 拒绝逻辑测试：同一对 {label}，点云数据不变，只把人为扰动的初值交给同一套 ICP", fontsize=12.5)
    fig.tight_layout(rect=(0, 0, 1, 0.94))
    save(fig, IMAGES / "10_task3_perturb_reject_example.png")


def main() -> None:
    IMAGES.mkdir(parents=True, exist_ok=True)
    room = load_room()
    fig_task1_all(room)
    fig_task1_turn(room)
    fig_task2_timeline()
    fig_task2_trajectory()
    fig_task2_tf_chain()
    fig_task3_quality_overview()
    fig_task3_pair_overlays()
    fig_task3_retest_pair()
    fig_task3_retest_overview()
    fig_task3_perturb_example()
    print("figures written to", IMAGES)


if __name__ == "__main__":
    main()
