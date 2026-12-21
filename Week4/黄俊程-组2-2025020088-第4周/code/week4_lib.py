#!/usr/bin/env python3
"""Shared CSV helpers and Week 4 algorithms."""

from __future__ import annotations

import csv
import math
from decimal import Decimal, ROUND_HALF_UP, localcontext
from pathlib import Path
from typing import Iterable

ODOM_FIELDS = ["t_ms", "x_m", "y_m", "yaw_deg"]
SCAN_FIELDS = ["scan_id", "t_ms", "r_left_m", "r_front_m", "r_right_m"]
PAIRED_FIELDS = [
    "scan_id", "scan_t_ms", "odom_t_ms", "dt_ms",
    "x_m", "y_m", "yaw_deg",
    "r_left_m", "r_front_m", "r_right_m",
]
DIST_QUANTUM = Decimal("0.000001")   # compare displacement at 1 micrometre
CALC_PRECISION = 28


def read_csv(path: Path) -> list[dict[str, str]]:
    with Path(path).open("r", encoding="utf-8-sig", newline="") as f:
        return list(csv.DictReader(f))


def write_csv(path: Path, fieldnames: Iterable[str],
              rows: Iterable[dict[str, str]]) -> None:
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", encoding="utf-8", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=list(fieldnames), lineterminator="\n")
        writer.writeheader()
        for row in rows:
            writer.writerow({name: row.get(name, "") for name in fieldnames})


def pair_scans(odom_rows: list[dict[str, str]],
               scan_rows: list[dict[str, str]],
               max_dt_ms: int = 100) -> tuple[list[dict[str, str]],
                                               list[dict[str, str]],
                                               list[dict[str, str]]]:
    """Pair every scan with the nearest odometry time.

    Key order is (absolute time difference, odometry timestamp).  Therefore a
    tie in |dt| is resolved in favour of the *earlier* odometry row.
    """
    odom = sorted(odom_rows, key=lambda r: int(r["t_ms"]))
    scans = sorted(scan_rows, key=lambda r: int(r["t_ms"]))

    paired: list[dict[str, str]] = []
    skipped: list[dict[str, str]] = []
    audit: list[dict[str, str]] = []

    for scan in scans:
        scan_t = int(scan["t_ms"])
        best = min(
            odom,
            key=lambda row: (abs(int(row["t_ms"]) - scan_t), int(row["t_ms"])),
        )
        dt = abs(int(best["t_ms"]) - scan_t)
        tie_count = sum(
            1 for row in odom if abs(int(row["t_ms"]) - scan_t) == dt
        )
        decision = "accept" if dt <= max_dt_ms else "skip"

        audit.append({
            "scan_id": scan["scan_id"],
            "scan_t_ms": str(scan_t),
            "best_odom_t_ms": best["t_ms"],
            "dt_ms": str(dt),
            "tie_count": str(tie_count),
            "decision": decision,
        })

        if decision == "accept":
            paired.append({
                "scan_id": scan["scan_id"],
                "scan_t_ms": str(scan_t),
                "odom_t_ms": best["t_ms"],
                "dt_ms": str(dt),
                "x_m": best["x_m"],
                "y_m": best["y_m"],
                "yaw_deg": best["yaw_deg"],
                "r_left_m": scan["r_left_m"],
                "r_front_m": scan["r_front_m"],
                "r_right_m": scan["r_right_m"],
            })
        else:
            skipped.append({
                "scan_id": scan["scan_id"],
                "scan_t_ms": str(scan_t),
                "nearest_odom_t_ms": best["t_ms"],
                "dt_ms": str(dt),
                "reason": f"nearest |dt|={dt} ms > {max_dt_ms} ms",
            })

    return paired, skipped, audit


def planar_distance_m(a: dict[str, str], b: dict[str, str]) -> Decimal:
    """Euclidean distance in the xy plane, with Decimal input parsing."""
    ax, ay = Decimal(a["x_m"]), Decimal(a["y_m"])
    bx, by = Decimal(b["x_m"]), Decimal(b["y_m"])
    with localcontext() as ctx:
        ctx.prec = CALC_PRECISION
        return ((ax - bx) ** 2 + (ay - by) ** 2).sqrt()


def select_keyframes_decimal(
    paired_rows: list[dict[str, str]],
    threshold: str = "0.50",
) -> tuple[list[dict[str, str]], list[dict[str, str]]]:
    """Select keyframes using Decimal and a 1e-6 m comparison resolution."""
    threshold_q = Decimal(threshold).quantize(DIST_QUANTUM)
    kept: list[dict[str, str]] = []
    log: list[dict[str, str]] = []
    ref: dict[str, str] | None = None

    for row in paired_rows:
        if ref is None:
            keep = True
            distance: Decimal | None = None
            ref_id = ""
            ref_t = ""
            judgement = "keep(initial)"
        else:
            raw_distance = planar_distance_m(row, ref)
            distance = raw_distance.quantize(DIST_QUANTUM, rounding=ROUND_HALF_UP)
            keep = distance >= threshold_q
            ref_id = ref["scan_id"]
            ref_t = ref["scan_t_ms"]
            judgement = "keep" if keep else "skip"

        log.append({
            "scan_id": row["scan_id"],
            "scan_t_ms": row["scan_t_ms"],
            "ref_scan_id": ref_id,
            "ref_scan_t_ms": ref_t,
            "dist_m": "" if distance is None else f"{distance:.6f}",
            "threshold_m": f"{threshold_q:.2f}",
            "keep": "1" if keep else "0",
            "judgement": judgement,
        })

        if keep:
            ref = row
            kept.append(row)

    return kept, log


def select_keyframes_float(
    paired_rows: list[dict[str, str]],
    threshold: str = "0.30",
) -> tuple[list[dict[str, str]], list[dict[str, str]]]:
    """The earlier, naive float version, kept only for the before/after retest."""
    threshold_f = float(threshold)
    kept: list[dict[str, str]] = []
    log: list[dict[str, str]] = []
    ref: dict[str, str] | None = None

    for row in paired_rows:
        if ref is None:
            keep = True
            distance = None
            ref_id = ""
            ref_t = ""
        else:
            distance = math.hypot(
                float(row["x_m"]) - float(ref["x_m"]),
                float(row["y_m"]) - float(ref["y_m"]),
            )
            keep = distance >= threshold_f
            ref_id = ref["scan_id"]
            ref_t = ref["scan_t_ms"]

        log.append({
            "scan_id": row["scan_id"],
            "scan_t_ms": row["scan_t_ms"],
            "ref_scan_id": ref_id,
            "ref_scan_t_ms": ref_t,
            "dist_m": "" if distance is None else f"{distance:.9f}",
            "keep": "1" if keep else "0",
        })

        if keep:
            ref = row
            kept.append(row)

    return kept, log
