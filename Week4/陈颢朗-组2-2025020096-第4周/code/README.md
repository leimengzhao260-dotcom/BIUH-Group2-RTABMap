# Week4 · 从两张原表生成建图输入

在本目录使用 Python 3.9 或更新版本，无需第三方库。

```bash
python3 week4.py
python3 -B retest.py
python3 -B test_week4.py
python3 figures.py
```

- `week4.py` 读取 [odom.csv](odom.csv) 与 [scans.csv](scans.csv)，重写 `results/` 中的六张 CSV，保留输入。
- `retest.py` 用同一张配对表复现浮点边界差异，标准输出可与 [retest.txt](results/retest.txt) 对照。
- `test_week4.py` 针对本周设计的轨迹验证测距、时间平局、超限、参照更新、精度和异常输入。修改原表后应重新核对预期值。
- `figures.py` 依据固定房间设计和本次输出重画路线及逐帧对照，写到上一级的 `imgs/`。

下周读取 [keyframes.csv](results/keyframes.csv)。第一行是表头，随后共 8 行。时刻和绝对时差以毫秒计，坐标及三束距离以米计，航向以度计。每行中的 `scan_id` 对应扫描原表，`odom_t_ms` 对应里程计原表。
