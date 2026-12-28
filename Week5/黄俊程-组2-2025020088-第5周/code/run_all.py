#!/usr/bin/env python3
"""Run the complete Week 5 pipeline in order (from any working directory)."""

from __future__ import annotations

import shutil
import subprocess
import sys
from pathlib import Path

CODE = Path(__file__).resolve().parent
ROOT = CODE.parent


def run(script: str, *args: str) -> None:
    cmd = [sys.executable, str(CODE / script), *args]
    print("\n$", " ".join(cmd), flush=True)
    subprocess.run(cmd, check=True, cwd=ROOT)


def main() -> None:
    run("task1_project.py", "--out-dir", "result")
    run("task2_keyframes.py", "--out-dir", "result")
    run("task3_register.py", "--gate", "0.10",
        "--out-dir", "result/icp_before_gate_0.10", "--write-trace",
        "--title", "Week5 Task3 baseline ICP (gate 0.10 m)")
    shutil.copyfile(ROOT / "result" / "icp_before_gate_0.10" / "constraints.csv",
                    ROOT / "result" / "constraints.csv")
    run("task3_register.py", "--gate", "0.20",
        "--out-dir", "result/icp_retest_gate_0.20",
        "--title", "Week5 Task3 retest ICP (only gate changed to 0.20 m)")
    run("retest_compare.py")
    run("perturb_test.py")
    run("make_figures.py")
    run("verify_outputs.py")
    print("\nWeek 5 pipeline finished. See result/validation.txt")


if __name__ == "__main__":
    main()
