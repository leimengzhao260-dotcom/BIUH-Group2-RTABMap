#!/usr/bin/env python3
"""Run all Week5 tasks in order. The original bag is not part of the repository."""
import argparse
import subprocess
import sys
from importlib.metadata import version
from pathlib import Path

CODE_ROOT = Path(__file__).resolve().parent.parent
SCRIPTS = CODE_ROOT / "scripts"


def run(args):
    print("\n$", " ".join(str(a) for a in args), flush=True)
    subprocess.run(args, check=True)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--bag", required=True, help="Path to the shared week5_laser.bag (not uploaded).")
    args = parser.parse_args()
    print("Python:", sys.version.replace("\n", " "))
    for package in ("numpy", "rosbags", "Pillow"):
        try:
            print(f"{package}: {version(package)}")
        except Exception:
            print(f"{package}: version unknown")
    run([sys.executable, str(SCRIPTS / "task1_project.py")])
    run([sys.executable, str(SCRIPTS / "task2_scans.py"), "--bag", args.bag])
    run([sys.executable, str(SCRIPTS / "task2_figures.py")])
    run([sys.executable, str(SCRIPTS / "task3_register.py")])
    run([sys.executable, str(SCRIPTS / "groupA_evidence.py")])
    run([sys.executable, str(SCRIPTS / "check_results.py")])


if __name__ == "__main__":
    main()
