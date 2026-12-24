#!/usr/bin/env python3
"""Run the complete Week 4 pipeline in order."""

from __future__ import annotations

import subprocess
import sys
from pathlib import Path

CODE = Path(__file__).resolve().parent
ROOT = CODE.parent


def run(script: str, *args: str) -> None:
    cmd = [sys.executable, str(CODE / script), *args]
    print("\n$", " ".join(cmd))
    subprocess.run(cmd, check=True, cwd=ROOT)


def main() -> None:
    run("make_data.py")
    run("pair_scans.py")
    run("select_keyframes.py", "--threshold", "0.50",
        "--out", str(ROOT / "result" / "keyframes_050.csv"),
        "--log", str(ROOT / "result" / "keyframe_log_050.csv"))
    run("select_keyframes.py", "--threshold", "0.30",
        "--out", str(ROOT / "result" / "keyframes.csv"),
        "--log", str(ROOT / "result" / "keyframe_log_030.csv"))
    run("retest_float_vs_decimal.py")
    run("make_figures.py")
    run("verify_outputs.py")


if __name__ == "__main__":
    main()
