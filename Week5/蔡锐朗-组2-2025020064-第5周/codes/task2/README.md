# Week5 Task2：切换到本组实采全扫描

本目录为仓库归档副本；虚拟机中的运行布局为 `task2/convert_bag_to_inputs.py` 与 `task2/src/process_real_scan.py`，输入在 `task2/data/`，输出在 `task2/results/`。

## 输入

`data/` 中已放入本组实车录包：

- `week5_laser.bag`：58.2 s，13693 条消息（`/scan` 582、`/odom` 5540、`/tf` 7568、`/tf_static` 3）

在 ROS Noetic 环境中用 `convert_bag_to_inputs.py` 把录包转换为：

- `scans.json`：`/scan` 原始戳、`frame_id`、角度与量程参数、`ranges`
- `odom.json`：`/odom` 双纳秒戳、`frame_id`、`child_frame_id`、x、y、z、yaw
- `extrinsic.json`：tx、ty、tyaw、`laser_frame`、`vehicle_frame`、`odom_frame`
- `tf_static.json`、`tf_dynamic.json`：静态/动态变换及扫描时刻可用性统计

## 运行

```bash
source /opt/ros/noetic/setup.bash
cd ~/Desktop/Week5/task2
python3 convert_bag_to_inputs.py
python3 src/process_real_scan.py
```

## 输出

- `results/frame_selection_log.csv`
- `results/time_coord_check.csv`
- `results/tf_check.csv`
- `results/real_keyframes.csv`
- `results/valid_scans.json`
- `results/external_params_used.json`
- `results/recompute_example.json`
- `results/revisit_segment_check.csv`（回访段核对摘要）
- `results/revisit_segment_scans.csv`（49.0–58.2 s 的逐帧清单）
- `results/revisit_segment_trajectory.png`（回访段轨迹高亮图）
- `results/revisit_scan_overlay.png`（帧 2 与帧 40 的 odom 系叠合，未做 ICP）

## 规则

- 最近里程计配对，同距取早，时差 <= 100 ms
- 首个有效帧保留，其后与最后保留帧比较，平面位移 >= 0.30 m 才保留
- 排除非有限值和量程外读数，保留至少两个合法端点
- 外参来自录包常量 `/tf /base_link→/laser_frame`：tx=0.19、ty=0、tyaw=0.06 rad

## 实车结果（2026-12-28）

- 582 帧扫描、5540 条里程计 → **40 个关键帧**（按 0.30 m 位移筛选；丢弃 542 帧）
- 582/582 帧在 100 ms 内找到最近里程计（最大 69.723 ms）
- 全部帧有效束数 409–613（中位数 538）；`valid_scans.json` 含 40 帧
- 复算示例：帧 1 原始束 105，`(-8.677485, -7.783580) m`

## 回访段核对（2026-12-29）

- 在虚拟机中运行（脚本位于 `~/Desktop/Week5/check_revisit_segment.py`）：

```bash
cd ~/Desktop/Week5
python3 check_revisit_segment.py
```

- 回访段：49.0–58.2 s；参照段：0–9.2 s
- 段内 `/scan` 91 帧；段内关键帧 38（50.008 s）、39（51.106 s）、40（52.806 s）；帧 37 在 48.907 s，略早于 49 s
- 参照段最近位姿：回访段 55.526 s 与参照段 8.594 s 相距 0.557 m，航向差 -2.97°；终点距起点 0.651 m
- 判据：位置差 ≤1.0 m 且航向差 ≤10°，支持判为回到起点附近区域
- 报告图片：`../imgs/revisit_segment_trajectory.png`
