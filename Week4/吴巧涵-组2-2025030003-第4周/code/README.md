# Week4 扫描配对与关键帧选取（代码与数据说明）

本目录是 Week4 提交材料的 `code/` 部分，包含自设计的房间/路线、输入表生成、配对与选帧代码、结果、调整前后对照数据和运行说明。实验报告位于 [`../doc/吴巧涵-组2-2025030003-第4周.md`](../doc/吴巧涵-组2-2025030003-第4周.md)，图片位于 [`../imgs/`](../imgs/)。

## 目录结构

```text
code/
├── data/
│   ├── odom.csv                    # 里程计表：t_ms,x_m,y_m,yaw_deg
│   └── scans.csv                   # 扫描表：scan_id,t_ms,r_left_m,r_front_m,r_right_m
├── scripts/
│   ├── generate_data.py            # 按房间、路线和扫描时刻生成两张输入表
│   ├── pair_scans.py               # 最近时间配对（平局取较早，|dt|<=100 ms）
│   ├── select_keyframes.py         # 按最后保留帧的平面距离选关键帧
│   ├── run_all.py                  # 依次运行生成、配对和两档选帧
│   ├── check_results.py            # 对小规模输入/结果的自检
│   └── plot_diagrams.py            # 生成报告插图到 ../imgs（需 Pillow）
├── results/
│   ├── paired_scans.csv            # 任务1的配对结果（17 行）
│   ├── pairing_decisions.csv       # 全部 19 帧的配对选择/跳过原因
│   ├── selection_050.csv           # 0.50 m 档逐帧记录
│   ├── keyframes_050.csv           # 0.50 m 档关键帧
│   ├── selection_030.csv           # 0.30 m 档逐帧记录
│   └── keyframes.csv               # 0.30 m 档关键帧（本周最终建图输入，4 行）
├── experiments/                    # 调整前后的复测数据
└── README.md
```

## 运行方法

主数据流程只使用 Python 3 标准库（本次实测 Python 3.12.14，代码兼容 Python 3.8+）：

```bash
cd code
python3 scripts/run_all.py
python3 scripts/check_results.py
```

`run_all.py` 会依次：

1. 从房间尺寸、路线和扫描时刻构造 `data/odom.csv`、`data/scans.csv`；
2. 按时间最近（平局取较早项，绝对时差不超过 100 ms）写出 `results/paired_scans.csv` 和 `results/pairing_decisions.csv`；
3. 从同一份配对表的首行重新开始，分别按 0.50 m 和 0.30 m 选择关键帧，写出逐帧记录和关键帧文件。

也可以单独运行：

```bash
python3 scripts/pair_scans.py
python3 scripts/select_keyframes.py --threshold 0.50 \
  --selection results/selection_050.csv --keyframes results/keyframes_050.csv
python3 scripts/select_keyframes.py --threshold 0.30 \
  --selection results/selection_030.csv --keyframes results/keyframes.csv
```

报告插图已包含在仓库的 `imgs/` 中；如需重新绘制，额外安装 Pillow 后在 `code/` 目录运行：

```bash
python3 scripts/plot_diagrams.py
```

该命令会写到 `../imgs/01_room_route.png` 和 `../imgs/02_keyframes_compare.png`。

## 输入数据设计摘要

- 房间：`[0, 6.00] × [0, 4.00] m` 的矩形，原点在下左角，x 向右、y 向上。
- 路线：从 `(2.00, 2.00)`、航向 `0°` 出发，沿 `+x` 以 `0.10 m` 小步走到 `(2.80, 2.00)`；在 `(2.80, 2.00)` 原地转向到 `90°`；再沿 `+y` 以 `0.10 m` 小步走到 `(2.80, 2.50)`。
- 扫描光束：相对车头左 `+90°`、前 `0°`、右 `−90°`；雷达与车体原点、轴向重合。
- 原地转向段的 `odom.csv` 只记录起点 `t=1800 ms` 和终点 `t=2600 ms`（任务书允许起止姿态）。

## 关键结果

- `scans.csv`：19 帧，时间互异，编号 `S001`–`S019`。
- 配对：接受 17 帧；`S012`（`t=2150 ms`，最近时差 350 ms）与 `S013`（`t=2400 ms`，最近时差 200 ms）因超过 100 ms 跳过。
- 等时差：`S002`（`t=100 ms`）到 `odom t=0` 和 `t=200` 的绝对时差都为 100 ms，取较早的 `odom_t_ms=0`。
- 0.50 m 档保留 3 帧：`S001, S007, S018`。
- 0.30 m 档保留 4 帧：`S001, S005, S008, S017`；完整记录写在 `results/keyframes.csv`，下周投影使用这 4 行。
- 位移边界在比较前按 `1e-6 m`（6 位小数）四舍五入，`round(distance, 6) >= threshold` 才保留；两档中恰好达到阈值的帧见报告第 4、5 节。
