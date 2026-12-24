#!/usr/bin/env python3
"""Draw the room/route, pairing and keyframe figures for the Week 4 report."""

from __future__ import annotations

from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyArrowPatch, Rectangle

from week4_lib import read_csv

ROOT = Path(__file__).resolve().parents[1]
IMAGE_DIR = ROOT / "images"

plt.rcParams["font.sans-serif"] = ["Microsoft YaHei", "SimHei", "DejaVu Sans"]
plt.rcParams["axes.unicode_minus"] = False

WIDTH, HEIGHT = 8.0, 6.0
BLUE = "#2563eb"
ORANGE = "#f97316"
GREEN = "#16a34a"
RED = "#dc2626"
GREY = "#9ca3af"


def room(ax) -> None:
    ax.set_xlim(-0.35, WIDTH + 0.35)
    ax.set_ylim(-0.35, HEIGHT + 0.35)
    ax.set_aspect("equal")
    ax.add_patch(Rectangle((0, 0), WIDTH, HEIGHT, fill=False,
                           edgecolor="black", linewidth=2.2))
    ax.plot([0], [0], "ko", markersize=5)
    ax.annotate("O(0,0)", (0, 0), xytext=(0.08, 0.10),
                textcoords="data", fontsize=10)
    ax.annotate("", xy=(0.9, 0), xytext=(0, 0),
                arrowprops=dict(arrowstyle="->", color="black", lw=1.4))
    ax.annotate("", xy=(0, 0.9), xytext=(0, 0),
                arrowprops=dict(arrowstyle="->", color="black", lw=1.4))
    ax.text(0.92, 0.10, "x", fontsize=11)
    ax.text(0.10, 0.92, "y", fontsize=11)
    ax.text(WIDTH / 2, -0.22, "8.000 m", ha="center", fontsize=11)
    ax.text(-0.20, HEIGHT / 2, "6.000 m", va="center", rotation=90, fontsize=11)
    ax.set_xlabel("x_m")
    ax.set_ylabel("y_m")
    ax.grid(True, linestyle=":", linewidth=0.7, alpha=0.7)
    ax.set_xticks(range(0, 9))
    ax.set_yticks(range(0, 7))


def route(ax, label=True) -> None:
    start, turn, end = (1.0, 1.0), (5.0, 1.0), (5.0, 4.0)
    ax.plot([start[0], turn[0]], [start[1], turn[1]],
            color=BLUE, lw=2.8, zorder=2)
    ax.plot([turn[0], end[0]], [turn[1], end[1]],
            color=GREEN, lw=2.8, zorder=2)
    ax.annotate("", xy=(3.0, 1.0), xytext=(2.91, 1.0),
                arrowprops=dict(arrowstyle="-|>", color=BLUE, lw=2.0))
    ax.annotate("", xy=(5.0, 2.6), xytext=(5.0, 2.51),
                arrowprops=dict(arrowstyle="-|>", color=GREEN, lw=2.0))
    if label:
        ax.annotate("起点 S001\n(1.000, 1.000), yaw 0°", start,
                    xytext=(0.35, 1.55), fontsize=9,
                    arrowprops=dict(arrowstyle="->", color=GREY, lw=0.8))
        ax.annotate("原地转向\n(5.000, 1.000)\n0° → 90°", turn,
                    xytext=(5.35, 1.45), fontsize=9,
                    arrowprops=dict(arrowstyle="->", color=GREY, lw=0.8))
        ax.annotate("终点 S073\n(5.000, 4.000), yaw 90°", end,
                    xytext=(5.35, 4.55), fontsize=9,
                    arrowprops=dict(arrowstyle="->", color=GREY, lw=0.8))
        ax.text(2.4, 0.62, "A：+x 方向，0.1 m/步", color=BLUE,
                fontsize=9, ha="center")
        ax.text(5.15, 2.7, "B：+y 方向，0.1 m/步", color=GREEN,
                fontsize=9, rotation=90, va="center")


def save(fig, name: str) -> None:
    fig.tight_layout()
    path = IMAGE_DIR / name
    fig.savefig(path, dpi=180, bbox_inches="tight")
    plt.close(fig)
    print("wrote", path)


def figure_room() -> None:
    fig, ax = plt.subplots(figsize=(11, 8))
    room(ax)
    route(ax)
    # Three laser beams at the start pose (heading +x).
    for dx, dy, color, text, tx, ty in (
        (0.75, 0.0, RED, "front 0° (7.000 m)", 1.78, 1.08),
        (0.0, 0.75, BLUE, "left +90° (5.000 m)", 1.05, 1.80),
        (0.0, -0.65, GREEN, "right −90° (1.000 m)", 1.05, 0.25),
    ):
        ax.add_patch(FancyArrowPatch((1.0, 1.0), (1.0 + dx, 1.0 + dy),
                                     arrowstyle="->", color=color,
                                     mutation_scale=12, lw=1.6, zorder=4))
        ax.text(tx, ty, text, color=color, fontsize=8)
    ax.set_title("Week4 场地图与路线（激光/车体原点轴向重合，逆时针为正）", fontsize=14)
    save(fig, "01_room_route.png")


def figure_pairing() -> None:
    audit = read_csv(ROOT / "result" / "pairing_audit.csv")
    t = [int(r["scan_t_ms"]) for r in audit]
    dt = [int(r["dt_ms"]) for r in audit]
    accepted = [r["decision"] == "accept" for r in audit]
    tie = [int(r["tie_count"]) > 1 for r in audit]

    fig, ax = plt.subplots(figsize=(11, 5))
    ax.scatter([x for x, ok, _ in zip(t, accepted, tie) if ok],
               [y for y, ok in zip(dt, accepted) if ok],
               s=22, color=BLUE, label="接受（|Δt| ≤ 100 ms）", zorder=3)
    ax.scatter([x for x, ok in zip(t, accepted) if not ok],
               [y for y, ok in zip(dt, accepted) if not ok],
               s=55, marker="x", color=RED, label="拒绝（|Δt| > 100 ms）", zorder=4)
    ax.scatter([x for x, is_tie in zip(t, tie) if is_tie],
               [y for y, is_tie in zip(dt, tie) if is_tie],
               s=95, marker="D", facecolors="none", edgecolors=ORANGE,
               linewidths=1.8, label="等时差（取较早里程计）", zorder=5)
    ax.axhline(100, color=RED, linestyle="--", lw=1.2, label="100 ms 门限")
    ax.annotate("S007：t=550 ms，500/600 均为 50 ms\n取较早的 500 ms",
                (550, 50), xytext=(1300, 112), fontsize=9,
                arrowprops=dict(arrowstyle="->", color=ORANGE))
    ax.annotate("S074：t=7400 ms，|Δt|=100 ms，接受",
                (7400, 100), xytext=(5200, 126), fontsize=9,
                arrowprops=dict(arrowstyle="->", color=BLUE))
    ax.annotate("S075：t=7450 ms，|Δt|=150 ms，拒绝",
                (7450, 150), xytext=(4700, 158), fontsize=9,
                arrowprops=dict(arrowstyle="->", color=RED))
    ax.set_xlabel("scan_t_ms")
    ax.set_ylabel("与最近里程计的 |Δt| / ms")
    ax.set_ylim(-8, 182)
    ax.grid(True, linestyle=":", alpha=0.6)
    ax.legend(loc="upper left", fontsize=9)
    ax.set_title("任务 1：75 帧扫描按时间配对（1 帧超限被跳过）", fontsize=13)
    save(fig, "02_pairing_dt.png")


def figure_keyframes(name: str, keyframe_file: str, title: str,
                     color: str) -> None:
    paired = read_csv(ROOT / "result" / "paired_scans.csv")
    keyframes = read_csv(ROOT / "result" / keyframe_file)
    fig, ax = plt.subplots(figsize=(11, 8))
    room(ax)
    route(ax, label=False)
    ax.scatter([float(r["x_m"]) for r in paired],
               [float(r["y_m"]) for r in paired],
               s=18, color=GREY, alpha=0.65, label="已配对扫描（74）", zorder=3)
    ax.scatter([float(r["x_m"]) for r in keyframes],
               [float(r["y_m"]) for r in keyframes],
               s=55, color=color, edgecolors="white", linewidths=0.7,
               label=f"保留的关键帧（{len(keyframes)}）", zorder=4)
    for idx, row in enumerate(keyframes):
        x, y = float(row["x_m"]), float(row["y_m"])
        if abs(x - 5.0) < 1e-6 and y > 1.05:
            # Segment B labels go to the right of the vertical path, so the
            # 0.3 m keyframes do not overprint each other.
            ax.annotate(row["scan_id"], (x + 0.16, y),
                        ha="left", va="center", fontsize=7, color=color, zorder=5)
        else:
            above = (idx % 2 == 0)
            ax.annotate(row["scan_id"], (x, y),
                        xytext=(0, 10 if above else -14),
                        textcoords="offset points",
                        ha="center", fontsize=7, color=color, zorder=5)
    ax.set_title(title, fontsize=13)
    ax.legend(loc="upper right", fontsize=9)
    save(fig, name)


def figure_compare() -> None:
    paired = read_csv(ROOT / "result" / "paired_scans.csv")

    def counts(file: str) -> dict[str, int]:
        rows = read_csv(ROOT / "result" / file)
        out = {"A": 0, "转向": 0, "B": 0, "终点": 0}
        for row in rows:
            t = int(row["scan_t_ms"])
            if t <= 4000:
                out["A"] += 1
            elif t == 4300:
                out["转向"] += 1
            elif t <= 7300:
                out["B"] += 1
            else:
                out["终点"] += 1
        return out

    c05 = counts("keyframes_050.csv")
    c03 = counts("keyframes.csv")
    labels = ["A 段", "原地转向", "B 段", "终点"]
    keys = ["A", "转向", "B", "终点"]
    x = range(len(keys))
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(11, 4.2))

    ax1.bar([i - 0.18 for i in x], [c05[k] for k in keys], width=0.36,
            color=BLUE, label="0.50 m")
    ax1.bar([i + 0.18 for i in x], [c03[k] for k in keys], width=0.36,
            color=ORANGE, label="0.30 m")
    ax1.set_xticks(list(x))
    ax1.set_xticklabels(labels)
    ax1.set_ylabel("关键帧数量")
    ax1.set_title("各路段保留数量")
    ax1.legend()
    ax1.grid(True, axis="y", linestyle=":", alpha=0.6)

    totals = [len(read_csv(ROOT / "result" / "keyframes_050.csv")),
              len(read_csv(ROOT / "result" / "keyframes.csv"))]
    ax2.bar(["0.50 m", "0.30 m"], totals, color=[BLUE, ORANGE], width=0.55)
    for i, v in enumerate(totals):
        ax2.text(i, v + 0.3, str(v), ha="center", fontsize=11)
    ax2.set_ylim(0, max(totals) + 3)
    ax2.set_ylabel("关键帧总数")
    ax2.set_title(f"总体数量（已配对 {len(paired)} 帧）")
    ax2.grid(True, axis="y", linestyle=":", alpha=0.6)
    save(fig, "05_threshold_compare.png")


def figure_retest() -> None:
    text = (ROOT / "result" / "retest_summary.txt").read_text(encoding="utf-8")
    before = int([line for line in text.splitlines()
                  if line.startswith("before")][0].split("=")[1])
    after = int([line for line in text.splitlines()
                 if line.startswith("after")][0].split("=")[1])
    fig, ax = plt.subplots(figsize=(6.5, 4.2))
    bars = ax.bar(["float 直接比较", "Decimal 1e-6 m"], [before, after],
                  color=[RED, GREEN], width=0.5)
    for bar, value in zip(bars, [before, after]):
        ax.text(bar.get_x() + bar.get_width() / 2, value + 0.3, str(value),
                ha="center", fontsize=12)
    ax.set_ylim(0, max(before, after) + 4)
    ax.set_ylabel("0.30 m 档关键帧数量")
    ax.set_title("边界比较调整前后的复测结果")
    ax.grid(True, axis="y", linestyle=":", alpha=0.6)
    save(fig, "06_retest_counts.png")


def main() -> None:
    IMAGE_DIR.mkdir(parents=True, exist_ok=True)
    figure_room()
    figure_pairing()
    figure_keyframes("03_keyframes_050.png", "keyframes_050.csv",
                     "任务 2：0.50 m 阈值关键帧（15 / 74）", BLUE)
    figure_keyframes("04_keyframes_030.png", "keyframes.csv",
                     "任务 3：0.30 m 阈值关键帧（24 / 74）", ORANGE)
    figure_compare()
    figure_retest()


if __name__ == "__main__":
    main()
