# Week4 code

Requirement: Python 3.8+; the data-processing scripts only use the standard
library. `make_figures.py` additionally needs matplotlib.

Run everything from `week4_report/`:

```bash
python code/run_all.py
```

Individual steps:

```bash
python code/make_data.py
python code/pair_scans.py
python code/select_keyframes.py --threshold 0.50 \
  --out result/keyframes_050.csv --log result/keyframe_log_050.csv
python code/select_keyframes.py --threshold 0.30 \
  --out result/keyframes.csv --log result/keyframe_log_030.csv
python code/retest_float_vs_decimal.py
python code/make_figures.py
python code/verify_outputs.py
```

- `make_data.py` writes the two raw tables `data/odom.csv` and
  `data/scans.csv` for the 8 m x 6 m room.
- `pair_scans.py` implements task 1 (nearest odometry time; earlier row wins a
  tie in |dt|; accept only |dt| <= 100 ms).
- `select_keyframes.py` implements tasks 2 and 3. The threshold is in metres.
  Coordinates are parsed as Decimal and distance is compared at 1e-6 m.
- `retest_float_vs_decimal.py` reproduces the adjustment from a naive float
  comparison to Decimal.
- `verify_outputs.py` checks headers, ordering, counts and the three edge
  cases.
