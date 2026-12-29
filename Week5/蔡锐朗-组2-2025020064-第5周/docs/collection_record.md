# 任务 2 实车采集与输入记录

- 采集人：未提供（待补）
- 场地：未提供（待补）
- 有效时段：2026-12-15 19:07:52.88 — 19:08:51.05（ROS 时间 1797390472.88 — 1797390531.05，时长 58.2 s）
- 回访段：49.0–58.2 s（已核对，见报告 5.7 节）
- 录包文件：`week5_laser.bag`（1,886,850 B，lz4 压缩，13693 条消息）
- 外参记录来源：录包内常量 `/tf /base_link→/laser_frame`：tx=0.19 m、ty=0 m、tz=0.25 m、yaw=0.06 rad；平面模型只用 tx、ty、tyaw

## 消息类型、帧名与原始时间

| 话题 | 类型 | 条数 | frame / 子帧 | 原始时间戳（nsec） |
|---|---|---:|---|---|
| `/scan` | `sensor_msgs/LaserScan` | 582 | `frame_id=laser_frame` | 1797390472.815484350 — 1797390530.882429100 |
| `/odom` | `nav_msgs/Odometry` | 5540 | `header.frame_id=odom`，`child_frame_id=base_link` | 1797390472.885207120 — 1797390531.041182165 |
| `/tf_static` | `tf2_msgs/TFMessage` | 3 | 父 `base_link` | 静态 |
| `/tf` | `tf2_msgs/TFMessage` | 7568 | `/base_link→/laser_frame` 1446、`map→odom` 582、`odom→base_link` 5540 | 各条自带时间戳 |

- `/scan`：1000 束，`angle_min=-3.1415927410`，`angle_max=3.1415927410`，`angle_increment=0.006289474666118622`，`range_min=0.001`，`range_max=64.0`。
- `/tf_static`：`base_link→ul_link` (0, 0, 0.57, yaw 0)、`base_link→imu_link` (0, 0, 0)、`base_link→ascamera_hp60c_ln_1` (0.28, 0, 0.20, yaw 0)。
- 帧名说明：`/tf` 消息中的帧名带前导斜杠（`/base_link`、`/laser_frame`），`/scan` 与 `/odom` 中为 `laser_frame`、`base_link`、`odom`，指同一组坐标系。

## 动态变换可用性（每个 `/scan` 戳找最近一条变换）

| 变换 | 消息数 | 最近时差 ≤100 ms 的扫描数 | 起止时间覆盖的扫描数 | 最大 / 中位最近时差 |
|---|---:|---:|---:|---:|
| `/base_link→/laser_frame` | 1446 | 581/582 | 580/582 | 140.46 ms / 10.154 ms |
| `map→odom` | 582 | 572/582 | 571/582 | 1000.0 ms / 0.639 ms |
| `odom→base_link` | 5540 | 582/582 | 581/582 | 69.723 ms / 2.701 ms |

`/base_link→/laser_frame` 的 1446 条数值完全一致，故作为常量外参使用。

## 转换与运行

```bash
source /opt/ros/noetic/setup.bash
cd ~/Desktop/Week5/task2
python3 convert_bag_to_inputs.py   # 生成 scans.json / odom.json / extrinsic.json / tf_static.json / tf_dynamic.json
python3 src/process_real_scan.py
```

实车结果：582 帧 `/scan`、5540 条 `/odom` → 保留 40 个关键帧；582/582 帧均在 100 ms 内找到最近里程计（最大 69.723 ms）；542 帧因位移不足 0.30 m 被丢弃；全部帧有效束数 409–613（中位数 538）。详见 `../codes/task2/results/` 与本报告 5.4 节。

## 回访段核对（49.0–58.2 s）

- 参照段：0–9.2 s（起点附近）
- 段内 `/scan`：91 帧；段内关键帧：38（50.008 s）、39（51.106 s）、40（52.806 s）
- 最近位姿：回访段 55.526 s 与参照段 8.594 s 相距 0.557 m，航向差 -2.97°；终点距起点 0.651 m
- 判据：位置差 ≤1.0 m 且航向差 ≤10°，支持判为回到起点附近区域的回访段
- 输出：`../imgs/revisit_segment_trajectory.png`、`../codes/task2/results/revisit_segment_check.csv`、`revisit_segment_scans.csv`

## 未提供项

采集人、场地两项未随录包或文档提供，如实标注为“未提供（待补）”，未编造；回访段 49.0–58.2 s 已按上述结果核对。
