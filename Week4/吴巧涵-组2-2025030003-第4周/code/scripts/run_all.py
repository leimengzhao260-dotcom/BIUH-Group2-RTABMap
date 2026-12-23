#!/usr/bin/env python3
"""Run the Week 4 data pipeline: generate inputs, pair, select both thresholds."""

import subprocess
import sys
from pathlib import Path


ROOT = Path(__file__).resolve().parent.parent
PYTHON = sys.executable


def run(script, *args):
    command = [PYTHON, str(ROOT / "scripts" / script), *args]
    print("$", " ".join(command))
    subprocess.run(command, check=True, cwd=str(ROOT))


def main():
    run("generate_data.py")
    run("pair_scans.py")
    run("select_keyframes.py", "--threshold", "0.50",
        "--selection", str(ROOT / "results" / "selection_050.csv"),
        "--keyframes", str(ROOT / "results" / "keyframes_050.csv"))
    run("select_keyframes.py", "--threshold", "0.30",
        "--selection", str(ROOT / "results" / "selection_030.csv"),
        "--keyframes", str(ROOT / "results" / "keyframes.csv"))


if __name__ == "__main__":
    main()
