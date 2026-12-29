# Week5 代码与数据说明

本目录是 Week5 提交材料的 `code/` 部分。三项任务共用一套 Python 3 脚本；不启动 ROS 节点，也不上传原始 bag。

## 环境与依赖

本次在 macOS 上实测：

- Python 3.13.7
- `numpy 2.6.0`
- `rosbags 0.11.11`（解析 ROS1 bag）
- `Pillow 13.0.0`（只用于画图）

安装依赖：

```bash
pip install -r requirements.txt
```

## 原始 bag 的放置

原始文件名为 `week5_laser.bag`，**不放入仓库**。本机持久副本放在：

```text
~/Documents/Week5_shared/week5_laser.bag
```

组内共享文件也保留原文件；运行时通过 `--bag` 显式指定路径即可。

本次录包覆盖时段为 0–58.169699676 s（以录包首条消息为 0），其中 0–10 s 与 49–58.2 s 是本科目要求重点观察的回访段。采集人、场地按王老师回复不填写。

## 目录结构

```text
code/
├── input/
│   └── week4_keyframes.csv          # 本人 Week4 的 0.30 m 档关键帧（4 行）
├── scripts/
│   ├── common.py                    # 公共路径、SE(2) 与几何函数
│   ├── task1_project.py             # 任务1：三束测距投影与墙面核对
│   ├── task2_scans.py               # 任务2：bag 解析、时间配对、选帧、坐标变换
│   ├── task2_figures.py             # 任务2：轨迹图与单帧车体系点云图
│   ├── task3_register.py            # 任务3：相邻关键帧 ICP、复测和异常初值测试
│   ├── groupA_evidence.py           # 小组A：墙角与相邻扫描一致性证据
│   ├── run_all.py                   # 按顺序运行全部步骤
│   └── check_results.py             # 输出自检
├── results/
│   ├── task1/                       # 三束投影逐束表
│   ├── task2/                       # 实车帧日志、关键帧、点云、原始扫描、外参、TF、元数据和小组A证据
│   └── task3/                       # 基准/复测约束表、复测对照和异常初值测试
└── README.md
```

## 运行

在仓库的 `Week5/` 目录下运行（把 `--bag` 换成你的共享 bag 路径）：

```bash
cd code
python3 scripts/run_all.py --bag ~/Documents/Week5_shared/week5_laser.bag
```

也可以逐步运行：

```bash
python3 scripts/task1_project.py
python3 scripts/task2_scans.py --bag ~/Documents/Week5_shared/week5_laser.bag
python3 scripts/task2_figures.py
python3 scripts/task3_register.py
python3 scripts/groupA_evidence.py
python3 scripts/check_results.py
```

脚本按自身路径定位 `code/`、`results/` 和 `../imgs/`，因此应从 `code/` 目录运行。`run_all.py` 的输出可作为运行日志；本次运行日志另存于 `results/run_log.txt`。

## 输出文件

### 任务1

- `results/task1/task1_beam_checks.csv`：4 个关键帧 × 3 束 = 12 行，包含扫描号、方向、方向角、起点、终点、目标墙、偏差、是否在墙段上。
- 图片：`../imgs/task1_projection.png`。

### 任务2

- `results/task2/task2_frame_log.csv`：582 帧的逐帧日志，含扫描/里程计双纳秒戳、时差、位姿、坐标系、有效束数、TF 查询、参照帧、位移、取舍与原因。
- `results/task2/task2_keyframes.csv`：40 帧实车关键帧，含关键帧编号、原始 scan_seq、双纳秒戳、时差、位姿、扫描参数、有效束数、TF 外参。
- `results/task2/task2_points.csv`：20620 条有效束在 `base_link` 下的雷达原点与命中点。
- `results/task2/task2_raw_scans.csv`：40 个保留扫描的全部 1000 束（共 40000 行），可重读原始距离、束号和角度。
- `results/task2/task2_extrinsics.csv`：40 行逐关键帧的 `base_link -> laser_frame` 外参；`task2_tf_static.csv`：3 条静态 TF。
- `results/task2/task2_metadata.json`、`task2_summary.txt`、`task2_recompute_example.csv`、`task2_revisit_nearest.csv`。
- 图片：`../imgs/task2_trajectory.png`、`../imgs/task2_scan_K001_base.png`。

### 任务3

- `results/task3/baseline_gate_030/constraints.csv`：基准门限 0.30 m 的 39 条相邻约束（含拒绝原因列）。
- `results/task3/retest_gate_015/constraints.csv`：只改最近邻距离门限为 0.15 m 的 39 条复测约束。
- `results/task3/baseline_gate_030/accepted_edges.csv`、`retest_gate_015/accepted_edges.csv`：通过质量条件的边。
- `results/task3/task3_gate_comparison.csv`：两档逐对统计对照。
- `results/task3/task3_artificial_test.csv`：人为把首对初值平移增加 100 m 的拒绝逻辑测试。
- `results/task3/task3_summary.txt`：方向、收敛条件、质量公式和计数汇总。
- 图片：`../imgs/task3_first_pair_initial.png`、`task3_first_pair_final_gate030.png`、`task3_first_pair_final_gate015.png`。

### 小组A证据

- `results/task2/groupA_corner_checks.csv` 与 `groupA_evidence.md`；
- 图片：`../imgs/groupA_corner_check.png`。

## 关键约定

- 位姿为二维 `(x, y, yaw)`，单位 m、rad；扫描束角使用 `angle_min + beam_index * angle_increment`；
- 扫描束先由 `laser_frame` 转到 `base_link`，再用于相邻帧配准；外参来自本次 bag 的 `/tf`，不是模拟值；
- 任务2关键帧方向：新帧 j 的点变换到旧帧 i，即 `j_to_i`；
- 任务3最近邻距离门限基准为 0.30 m，复测只改为 0.15 m；接受条件为收敛、内点数 >=100、重叠率 >=0.50、RMS <=0.10 m；
- 任务3重叠率分母为新帧有效点数 `n_new`，RMS 分母为有效对应点数，单位分别为无量纲和 m。
