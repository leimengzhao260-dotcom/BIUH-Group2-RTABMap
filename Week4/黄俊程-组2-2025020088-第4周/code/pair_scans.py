#!/usr/bin/env python3
"""Task 1: pair scans with the nearest odometry row."""

from __future__ import annotations

import argparse
from pathlib import Path

from week4_lib import (
    PAIRED_FIELDS,
    pair_scans,
    read_csv,
    write_csv,
)

ROOT = Path(__file__).resolve().parents[1]


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--odom", type=Path, default=ROOT / "data" / "odom.csv")
    parser.add_argument("--scans", type=Path, default=ROOT / "data" / "scans.csv")
    parser.add_argument("--max-dt-ms", type=int, default=100)
    parser.add_argument("--out", type=Path,
                        default=ROOT / "result" / "paired_scans.csv")
    args = parser.parse_args()

    odom = read_csv(args.odom)
    scans = read_csv(args.scans)
    paired, skipped, audit = pair_scans(odom, scans, args.max_dt_ms)

    write_csv(args.out, PAIRED_FIELDS, paired)
    write_csv(args.out.parent / "skipped_scans.csv",
              ["scan_id", "scan_t_ms", "nearest_odom_t_ms", "dt_ms", "reason"],
              skipped)
    write_csv(args.out.parent / "pairing_audit.csv",
              ["scan_id", "scan_t_ms", "best_odom_t_ms", "dt_ms",
               "tie_count", "decision"],
              audit)

    print(f"scans={len(scans)} paired={len(paired)} skipped={len(skipped)}")
    print(f"wrote {args.out}")
    for row in skipped:
        print(f"  skipped {row['scan_id']}: t={row['scan_t_ms']} ms, "
              f"nearest odom={row['nearest_odom_t_ms']} ms, dt={row['dt_ms']} ms")


if __name__ == "__main__":
    main()
