#!/usr/bin/env python3
"""Reproduce the boundary adjustment: naive float vs Decimal comparison."""

from __future__ import annotations

from pathlib import Path

from week4_lib import (
    read_csv,
    select_keyframes_decimal,
    select_keyframes_float,
    write_csv,
)

ROOT = Path(__file__).resolve().parents[1]
THRESHOLD = "0.30"


def main() -> None:
    paired = read_csv(ROOT / "result" / "paired_scans.csv")
    float_kept, float_log = select_keyframes_float(paired, THRESHOLD)
    decimal_kept, decimal_log = select_keyframes_decimal(paired, THRESHOLD)

    float_by_id = {row["scan_id"]: row for row in float_log}
    decimal_by_id = {row["scan_id"]: row for row in decimal_log}
    diff_rows = []
    for row in decimal_log:
        sid = row["scan_id"]
        f = float_by_id[sid]
        if f["keep"] != decimal_by_id[sid]["keep"]:
            diff_rows.append({
                "scan_id": sid,
                "scan_t_ms": row["scan_t_ms"],
                "float_ref": f["ref_scan_id"],
                "float_dist_m": f["dist_m"],
                "float_keep": f["keep"],
                "decimal_ref": row["ref_scan_id"],
                "decimal_dist_m": row["dist_m"],
                "decimal_keep": row["keep"],
            })

    write_csv(ROOT / "result" / "retest_changed_rows.csv",
              ["scan_id", "scan_t_ms", "float_ref", "float_dist_m", "float_keep",
               "decimal_ref", "decimal_dist_m", "decimal_keep"],
              diff_rows)

    text = [
        "Week4 0.30 m threshold: float >= threshold vs Decimal 1e-6 m",
        f"paired scans: {len(paired)}",
        f"before (float): keyframes={len(float_kept)}",
        f"after  (Decimal): keyframes={len(decimal_kept)}",
        f"changed decision rows: {len(diff_rows)}",
        "",
        "changed scan_id  scan_t_ms  float_ref  float_dist_m       float_keep  "
        "decimal_ref  decimal_dist_m     decimal_keep",
    ]
    for row in diff_rows:
        text.append(
            f"{row['scan_id']:14s} {row['scan_t_ms']:>10s}  "
            f"{row['float_ref']:9s}  {row['float_dist_m']:>18s}  "
            f"{row['float_keep']:>10s}  {row['decimal_ref']:11s}  "
            f"{row['decimal_dist_m']:>17s}  {row['decimal_keep']:>12s}"
        )
    text += [
        "",
        "float keyframe ids:   " + ", ".join(r["scan_id"] for r in float_kept),
        "Decimal keyframe ids: " + ", ".join(r["scan_id"] for r in decimal_kept),
        "",
    ]
    out = ROOT / "result" / "retest_summary.txt"
    out.write_text("\n".join(text), encoding="utf-8", newline="\n")
    print("\n".join(text))


if __name__ == "__main__":
    main()
