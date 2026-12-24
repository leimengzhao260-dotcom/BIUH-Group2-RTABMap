#!/usr/bin/env python3
"""Task 2/3: keep a scan when its planar displacement reaches a threshold."""

from __future__ import annotations

import argparse
from pathlib import Path

from week4_lib import (
    PAIRED_FIELDS,
    read_csv,
    select_keyframes_decimal,
    write_csv,
)

ROOT = Path(__file__).resolve().parents[1]
LOG_FIELDS = [
    "scan_id", "scan_t_ms", "ref_scan_id", "ref_scan_t_ms",
    "dist_m", "threshold_m", "keep", "judgement",
]


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--paired", type=Path,
                        default=ROOT / "result" / "paired_scans.csv")
    parser.add_argument("--threshold", default="0.50",
                        help="displacement threshold in metres, e.g. 0.50")
    parser.add_argument("--out", type=Path, required=True)
    parser.add_argument("--log", type=Path, required=True)
    args = parser.parse_args()

    paired = read_csv(args.paired)
    kept, log = select_keyframes_decimal(paired, args.threshold)

    write_csv(args.out, PAIRED_FIELDS, kept)
    write_csv(args.log, LOG_FIELDS, log)

    reaches = [r for r in log if r["judgement"] == "keep"]
    print(f"threshold={args.threshold} m: keyframes={len(kept)} "
          f"of {len(paired)} paired scans")
    for row in reaches:
        print(f"  {row['scan_id']} t={row['scan_t_ms']} ms "
              f"ref={row['ref_scan_id'] or '-'} dist={row['dist_m'] or '-'} m")
    print(f"wrote {args.out}")
    print(f"wrote {args.log}")


if __name__ == "__main__":
    main()
