#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")"
export PYTHONDONTWRITEBYTECODE=1
python3 --version
printf '%s\n' '$ python3 week4.py --use-existing'
python3 week4.py --use-existing
printf '%s\n' '$ python3 -m unittest -v test_week4'
python3 -m unittest -v test_week4
printf '%s\n' '$ python3 mapping_input.py data/keyframes.csv data/mapping_endpoints.csv'
python3 mapping_input.py data/keyframes.csv data/mapping_endpoints.csv
printf '%s\n' '$ python3 plot_week4.py data ../imgs'
python3 plot_week4.py data ../imgs
