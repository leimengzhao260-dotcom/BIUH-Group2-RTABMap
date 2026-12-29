# Week5 实验报告（草稿）

> 说明：本文件为整理过程中的草稿版本，正文与终稿一致；终稿见 `team_吴巧涵_week5_final.md`。


**姓名：** 吴巧涵  
**组别：** 组2  
**学号：** 2025030003  
**个人 GitHub 仓库（Week5 直达）：** <https://github.com/wqh123187/week5/tree/main/Week5>  
**作业目录：** `code/`、`doc/`、`imgs/`

## 1. 本周任务

### 1.1 学习目标

1. 把本人 Week4 的 0.30 m 档关键帧中的三束测距投回自绘房间，检查射线先碰到的墙、命中点偏差和墙段范围。
2. 解析本组共享的实车 `week5_laser.bag`，核对 `/scan`、`/odom`、`/tf`、`/tf_static` 的类型、帧名、时间与安装外参；完成扫描—里程计时间配对和 0.30 m 关键帧选取。
3. 把相邻关键帧的扫描统一到同一车体系，用里程计提供初值做最近邻关联与刚体迭代，形成可供 Week6 位姿图使用的相邻约束，并检查质量与异常初值拒绝逻辑。
4. 同时完成小组协作 A 组的“墙角及扫描核对”证据。

### 1.2 任务要求与交付对照

| 任务 | 本周要求 | 本仓库对应内容 |
| --- | --- | --- |
| 任务1：三束投影 | 读取本人 Week4 的 0.30 m 档关键帧；按实际行数逐帧处理；左/前/右相对角 +90°/0°/−90°；画等比例房间、车体、射线和命中点；检查目标墙偏差与墙段；手算转弯前后各一束 | [`code/input/week4_keyframes.csv`](../code/input/week4_keyframes.csv)、[`code/scripts/task1_project.py`](../code/scripts/task1_project.py)、[`code/results/task1/task1_beam_checks.csv`](../code/results/task1/task1_beam_checks.csv)、[`imgs/task1_projection.png`](../imgs/task1_projection.png) |
| 任务2：实车全扫描 | 核对四类 topic 的类型、帧名、时间、静态/动态 TF；时间配对用扫描原戳；同距取早、`|dt|<=100 ms`；首个有效帧保留，其后与最后保留帧比较 0.30 m 位移；排除非有限值和量程外读数；把雷达原点与有效命中点变换到车体系；写出逐帧日志、实车关键帧表和可重读扫描/外参 | [`code/scripts/task2_scans.py`](../code/scripts/task2_scans.py)、[`code/results/task2/`](../code/results/task2/)、[`imgs/task2_trajectory.png`](../imgs/task2_trajectory.png)、[`imgs/task2_scan_K001_base.png`](../imgs/task2_scan_K001_base.png) |
| 任务3：相邻关键帧约束 | 对相邻的旧帧 i、新帧 j，统一把 j 的点变换到 i；用两帧里程计做初值；最近邻关联、距离筛选、刚体求解与迭代；最终位姿下重新计算对应数、重叠比例、RMS；每条候选留一行并说明接受/拒绝原因；只改最近邻门限复测同一对；全部通过时用异常初值副本测试拒绝 | [`code/scripts/task3_register.py`](../code/scripts/task3_register.py)、[`code/results/task3/`](../code/results/task3/)、[`imgs/task3_first_pair_initial.png`](../imgs/task3_first_pair_initial.png)、[`imgs/task3_first_pair_final_gate030.png`](../imgs/task3_first_pair_final_gate030.png)、[`imgs/task3_first_pair_final_gate015.png`](../imgs/task3_first_pair_final_gate015.png) |
| 小组协作 A 组 | 只核对共享录包，不代替个人实验；提供墙角证据图、时间和简短判断 | [`imgs/groupA_corner_check.png`](../imgs/groupA_corner_check.png)、[`doc/groupA_evidence.md`](groupA_evidence.md)、[`code/results/task2/groupA_corner_checks.csv`](../code/results/task2/groupA_corner_checks.csv) |

### 1.3 输入来源

任务1只使用本人 Week4 的 0.30 m 档 `keyframes.csv`，四行分别是 `S001, S005, S008, S017`。为便于独立复现，复制为 [`code/input/week4_keyframes.csv`](../code/input/week4_keyframes.csv)。房间仍为 Week4 的 `[0,6.00]×[0,4.00] m`，原点在左下角，雷达与车体原点、轴向重合。

任务2和任务3使用教师提供的共享 `week5_laser.bag`。原始 bag 不上传，文件名为 `week5_laser.bag`，本人本机放在 `~/Documents/Week5_shared/week5_laser.bag`；组内共享位置保留原文件。采集人和场地按王老师回复不填写。

## 2. 实现过程

### 2.1 环境、代码结构与 bag 文件

本次在 macOS 上使用 Python 3.13.7 完成，数据解析与计算使用 `numpy 2.6.0`、`rosbags 0.11.11`，绘图使用 `Pillow 13.0.0`。不需要启动 ROS 节点或实体小车；`rosbags` 直接解析 ROS1 bag。代码目录见 [`code/README.md`](../code/README.md)，依赖列在 [`code/requirements.txt`](../code/requirements.txt)。

```text
code/
├── input/week4_keyframes.csv
├── scripts/
│   ├── common.py
│   ├── task1_project.py
│   ├── task2_scans.py
│   ├── task2_figures.py
│   ├── task3_register.py
│   ├── groupA_evidence.py
│   ├── run_all.py
│   └── check_results.py
└── results/
    ├── task1/
    ├── task2/
    ├── task3/
    └── run_log.txt
```

`rosbags` 读取时，`/scan` 为 `sensor_msgs/msg/LaserScan`，`/odom` 为 `nav_msgs/msg/Odometry`，`/tf` 与 `/tf_static` 为 `tf2_msgs/msg/TFMessage`。`TFMessage` 的 message 定义在 `rosbags` 的 ROS1 Noetic 类型集中不直接提供，因此脚本用 `get_types_from_msg("geometry_msgs/TransformStamped[] transforms", "tf2_msgs/msg/TFMessage")` 注册后再解析；这是本次脚本能够读全 TF 消息的必要处理。

以录包首条消息时刻为 0，录包覆盖 0–58.169699676 s。扫描原戳相对录包首条消息的范围为 −0.067844780–57.999100070 s；其中前两条扫描（`scan_seq=18931、18932`）在扫描时刻没有可用的 `base_link→laser_frame` 动态 TF，其余扫描的 TF 查询均成功。按有效条件筛选后的处理时段为 **0.131729512–57.999100070 s**。回访段按 0–10 s 和 49–58.2 s 记录和核查。

### 2.2 任务1：三束测距投影

命令行/脚本读取四行关键帧，每行计算：

```text
global_angle = yaw_deg + relative_deg
direction = (cos(global_angle), sin(global_angle))
```

其中左束 `relative_deg=+90`，前束 `=0`，右束 `=−90`。射线与房间四面墙 `x=0`、`x=6.00`、`y=0`、`y=4.00` 求最小正交点距离，得到按方向判断的“应先碰到的墙”及预期距离；再由实测距离得到命中点。检查：

- 命中点到目标墙的垂直偏差；
- 命中点沿墙方向是否在墙段范围内；
- 若偏差小于 0.001 m 且落在墙段内，则记 `PASS`。

脚本为 [`code/scripts/task1_project.py`](../code/scripts/task1_project.py)，逐束表为 [`code/results/task1/task1_beam_checks.csv`](../code/results/task1/task1_beam_checks.csv)。

![任务1 房间、车体和三束射线](../imgs/task1_projection.png)

图1：4 个关键帧的 12 条射线和命中点；房间为 6.00 m × 4.00 m，黑色圆点为 Week4 关键帧车体位置。图中射线为等比例绘制，目标墙和命中点用于人工核对。

**转弯前后手算一束：**

- 转弯前 `S001`（`x=2.00, y=2.00, yaw=0°`）取左束：`global=0+90=90°`，方向 `(0,1)`，所以应先碰到 `y=4.00 m` 的墙；预期距离 `(4.00−2.00)/1=2.00 m`，实测 `r_left=2.000 m`，命中 `(2.00,4.00)`，在 `x∈[0,6]` 内，偏差为 0。
- 转弯后 `S017`（`x=2.80, y=2.30, yaw=90°`）取左束：`global=90+90=180°`，方向 `(−1,0)`，所以应先碰到 `x=0.00 m` 的墙；预期距离 `(2.80−0)/1=2.80 m`，实测 `r_left=2.800 m`，命中 `(0,2.30)`，在 `y∈[0,4]` 内，偏差为 0。

因此，车头由 `yaw=0°` 变为 `yaw=90°` 后，**左侧从指向 `y=4` 的墙变为指向 `x=0` 的墙**。这一结论也在 `S001` 和 `S017` 的左束行中直接体现。转弯前 `S001` 的前束指向 `x=6`、右束指向 `y=0`；转弯后 `S017` 的前束指向 `y=4`、右束指向 `x=6`。

### 2.3 任务2：实车扫描的时空关联与关键帧

#### 2.3.1 四个话题的核对

`code/scripts/task2_scans.py` 一次读取 bag，统计和检查如下：

| 话题 | 消息类型 | 条数 | 发布者 | 消息中的关键帧名/关系 |
| --- | --- | ---: | --- | --- |
| `/scan` | `sensor_msgs/msg/LaserScan` | 582 | `/nvilidar_node` | `header.frame_id=laser_frame`；1000 束 |
| `/odom` | `nav_msgs/msg/Odometry` | 5540 | `/yhs_can_control_node` | `header.frame_id=odom`，`child_frame_id=base_link` |
| `/tf` | `tf2_msgs/msg/TFMessage` | 7568 条变换 | 三个发布者 | 含 `odom→base_link`、`base_link→laser_frame`、`map→odom` 动态链 |
| `/tf_static` | `tf2_msgs/msg/TFMessage` | 3 条变换 | 三个发布者 | 均为 latched；父帧均为 `base_link` |

`/scan` 参数为 `angle_min≈−π`、`angle_max≈+π`、`angle_increment≈0.006289474666 rad`、`range_min≈0.001 m`、`range_max=64.0 m`，即 360°、1000 束。

以录包首条消息为 0 的相对时间表示，/scan 原戳范围为 −0.067844780–57.999100070 s，/odom 为 0.001877990–58.157853035 s，`base_link→laser_frame` 动态 TF 为 0.072615329–58.208704525 s；`/tf_static` 原戳早于录包开始并以 latched 方式发布。

静态变换的父子关系为：

| 父帧 | 子帧 | 平移 (m) | 旋转四元数 (x,y,z,w) |
| --- | --- | --- | --- |
| `base_link` | `ul_link` | (0, 0, 0.57) | (0, 0, 0, 1) |
| `base_link` | `imu_link` | (0, 0, 0) | (0, 0, 0, 1) |
| `base_link` | `ascamera_hp60c_ln_1` | (0.28, 0, 0.20) | (0, 0, 0, 1) |

静态变换中没有 `base_link→laser_frame`。激光到车体的动态链由 `/tf` 的 `/base_link_to_laser` 提供，共 1446 条；其外参在整段录包内保持不变：平移 `(0.19, 0.00, 0.25) m`，四元数 `(0, 0, 0.029995500202, 0.999550033749)`，对应平面偏航 `0.06 rad`。`/tf` 中另有 `odom→base_link` 5540 条（与 `/odom` 条数相同）和 `map→odom` 582 条；本次扫描点到车体系的变换使用 `base_link→laser_frame`，扫描位姿使用 `/odom` 的 `odom→base_link`。

动态查询规则为：对每帧扫描的 `header.stamp`，取时间戳不大于扫描时刻且最新的一条 `base_link→laser_frame`，并要求其年龄不超过 100 ms；不向前外推。结果：

- 582 帧中 **580 帧**有可用的激光动态 TF，最大使用年龄 **40.489 ms**；
- 前两帧 `scan_seq=18931、18932` 分别位于扫描相对时间 −0.067844780 s 和 0.031420615 s，而首条激光 TF 出现在相对时间 0.072615329 s，因此这两帧没有早于扫描时刻的变换，记录为 `missing_laser_tf_at_scan_time`，跳过；
- 第一帧有效扫描为 `scan_seq=18933`，相对时间 0.131729512 s，成为首个关键帧 `K001`。

这些查询结果逐帧保存在 [`code/results/task2/task2_frame_log.csv`](../code/results/task2/task2_frame_log.csv)，静态/动态外参分别保存在 [`code/results/task2/task2_tf_static.csv`](../code/results/task2/task2_tf_static.csv) 和 [`code/results/task2/task2_extrinsics.csv`](../code/results/task2/task2_extrinsics.csv)。

#### 2.3.2 时间配对与 0.30 m 关键帧

对 582 帧扫描逐帧执行：

1. 用扫描 `header.stamp` 在 5540 条 `/odom` 的 `header.stamp` 中找绝对时间差最小的行；若等距则取较早的 odom；
2. 只保留 `|dt|<=100 ms` 的行；本次实际最大 `|dt|` 为 **69.722770 ms**，等时差 **0 次**；
3. 检查扫描有效束（有限且 `range_min<=r<=range_max`）；582 帧都有合法回波，最少 409 束、最多 613 束，没有“无有效束”的帧；
4. 检查扫描时刻激光 TF；缺少 TF 的前两帧跳过；
5. 首个有效帧保留，之后只与**最后保留帧**比较平面位移，达到 0.30 m 才保留；低于 0.30 m 的帧记录为跳过，参照帧不更新。

实际统计：

| 项目 | 数值 |
| --- | ---: |
| 扫描帧数 | 582 |
| 里程计消息数 | 5540 |
| 配对失败（`|dt|>100 ms`） | 0 |
| 无有效束帧数 | 0 |
| 缺少扫描时刻激光 TF | 2（scan_seq 18931、18932） |
| 首个有效帧 | scan_seq 18933，相对时间 0.131729512 s |
| 关键帧数 | 40 |
| 因位移小于 0.30 m 跳过 | 540 |
| 因位移达到 0.30 m 保留（含首个） | 40 |
| 最后关键帧 | K040，scan_seq 19460，相对时间 52.802827597 s |
| 有效处理时段 | 0.131729512–57.999100070 s |
| 相邻候选对数 | 39 |

关键帧编号按保留顺序记为 `K001`–`K040`；每行保留原始 `scan_seq`、扫描与里程计双纳秒时间戳、`dt_ms`、位姿、坐标系、扫描角度/量程参数、有效束数、参照帧和 TF 外参。第一个关键帧 `K001`、最后一个关键帧 `K040` 以及 39 对相邻关键帧的候选关系均满足“候选行数 = 关键帧数 − 1”。

#### 2.3.3 束角、有效端点与车体系坐标

对每个保留扫描的每一束：

```text
beam_angle = angle_min + beam_index * angle_increment
valid = isfinite(range) and range_min <= range <= range_max
p_laser = (range*cos(beam_angle), range*sin(beam_angle))
p_base = [tx, ty] + R(laser_yaw) * p_laser
```

其中 `tx=0.19 m, ty=0.00 m, laser_yaw=0.06 rad` 均来自本次 bag 的动态 `/tf`。每个有效束保留两个端点：雷达原点在车体系中的 `(0.19,0.00)`，以及命中点在车体系中的 `p_base`；此外还保存原始激光坐标、原束号和双纳秒戳。共保留 **40 个扫描 × 1000 束 = 40000** 条原始束记录，其中有效束 **20620** 条；40 个保留扫描的原始距离均为有限值，有效束数量为 409–595。

以 `K001` 的 `beam 500` 为例：

| 项目 | 数值/算式 |
| --- | --- |
| 扫描 | K001，`scan_seq=18933`，`t=0.131729512 s` |
| 束号/束角 | `beam_index=500`，`−π + 500×0.006289474666118622 = 0.003144592047 rad` |
| 原始距离 | `r=4.474999905 m` |
| 激光系命中点 | `(r cos θ, r sin θ) = (4.474977779, 0.014072026) m` |
| 车体系命中点 | `[0.19,0] + R(0.06)·(4.474977779,0.014072026) = (4.656081420, 0.282384300) m` |
| 雷达原点（车体系） | `(0.19, 0.00) m` |

手算过程：先由原束号和角度增量求出该束的局部方向，再乘以原始扫描距离得到激光系命中点；最后加上雷达安装平移并绕 z 轴旋转 0.06 rad。结果与 [`code/results/task2/task2_points.csv`](../code/results/task2/task2_points.csv) 的 `K001/beam 500` 行和 [`code/results/task2/task2_recompute_example.csv`](../code/results/task2/task2_recompute_example.csv) 一致。

![实车扫描轨迹和关键帧](../imgs/task2_trajectory.png)

图2：582 帧扫描的 odom 轨迹和 40 个关键帧；红色段为录包相对时间 0–10 s 和 49–58.2 s 的回访段。机器人围绕一个近似矩形的路线行驶，最后回到起点附近。

![K001 实车扫描在 base_link 下的有效命中点](../imgs/task2_scan_K001_base.png)

图3：K001 的有效命中点在 `base_link` 下的点云（裁剪到 ±6 m），红线标出 `beam 500` 的雷达原点到命中点；原始数据保存了全部 1000 束。

#### 2.3.4 有效时段、回访段与数据文件

- **有效处理时段**：0.131729512–57.999100070 s（扫描原戳相对录包首条消息；首个有效帧到最后一帧）。
- **关键帧时段**：0.131729512–52.802827597 s（K001–K040）。
- **回访段**：0–10 s 和 49–58.2 s；窗口内关键帧为 K001、K002、K003（0.132、8.427、9.827 s）和 K038、K039、K040（50.004、51.103、52.803 s）。关键帧层面的最近回访距离约 0.560–0.645 m（例如 K001→K039 为 0.600668 m，K002→K040 为 0.559792 m，K003→K040 为 0.645092 m）。
- 采集人、场地：按王老师回复留空。
- 原始 bag 不放入仓库；本地放置方法和运行参数见 [`code/README.md`](../code/README.md)。

### 2.4 任务3：相邻关键帧配准

#### 2.4.1 方向、初值与距离门限

对按顺序保留的相邻关键帧 `K001→K002`、…、`K039→K040`，固定方向为 **j_to_i**：把新帧 j 的点变换到旧帧 i 的 `base_link` 坐标系。设旧帧 i、新帧 j 的里程计位姿分别为 `(p_i, yaw_i)`、`(p_j, yaw_j)`，则两帧相对初值取：

```text
init_yaw = wrap(yaw_j − yaw_i)
init_xy  = R(−yaw_i) · (p_j − p_i)
```

之后对每个候选对重复：

1. 用当前相对位姿把新帧点变换到旧帧；
2. 对每个新帧点，在旧帧点中找欧氏距离最近的对应点；距离大于最近邻门限的对应被剔除；
3. 用剩余对应点做二维刚体最小二乘（SVD 求解旋转和平移）；
4. 更新相对位姿并迭代；当平移变化量不超过 `1e-5 m` 且偏航变化量不超过 `1e-5 rad` 时认为收敛，最多 50 次迭代。

初始候选门限取 **0.30 m**；复测只把最近邻距离门限改为 **0.15 m**，初值、扫描点、刚体求解、迭代和接受条件全部不变。脚本把前后结果分别保存到 `code/results/task3/baseline_gate_030/` 和 `code/results/task3/retest_gate_015/`。

#### 2.4.2 接受条件与质量分母

接受条件：

- 已收敛（`converged=1`）；
- 最终位姿下有效对应数 `inliers >= 100`；
- 重叠比例 `overlap >= 0.50`；
- 均方根残差 `rms_m <= 0.10 m`。

重叠比例的分母是**新帧 j 的有效点数 `n_new`**，RMS 的分母是**有效对应点数**，单位分别为无量纲和米。`inliers` 是最终位姿下距离门限内的对应数；对应关系是每个新帧点到旧帧的最近邻，不强制一对一。每条约束行保留 `old_keyframe_id`、`new_keyframe_id`、两端原始扫描序号和时间戳、初值、最终相对 `x/y/yaw`、迭代数、是否收敛、停止原因、对应数、分母、重叠率、RMS、结论和原因。

由于 39 条正常基准约束全部通过，另复制首对 `K001→K002` 的初值，**人为把初始平移 x 增加 100 m**，其余数据和规则不变，用于检查拒绝逻辑；测试行写入 [`code/results/task3/task3_artificial_test.csv`](../code/results/task3/task3_artificial_test.csv)，不改动原始约束表。

### 2.5 运行方法与本次运行日志

在仓库 `Week5/` 目录下运行（把 bag 路径替换为本地共享路径）：

```bash
cd code
python3 scripts/run_all.py --bag ~/Documents/Week5_shared/week5_laser.bag
```

也可以分步执行：

```bash
python3 scripts/task1_project.py
python3 scripts/task2_scans.py --bag ~/Documents/Week5_shared/week5_laser.bag
python3 scripts/task2_figures.py
python3 scripts/task3_register.py
python3 scripts/groupA_evidence.py
python3 scripts/check_results.py
```

本次实际运行日志保存在 [`code/results/run_log.txt`](../code/results/run_log.txt)，其中包含 Python 版本、依赖版本、各脚本命令、文件行数和自检输出。运行日志中显示 Python 3.13.7、numpy 2.6.0、rosbags 0.11.11、Pillow 13.0.0。

### 2.6 实现中遇到的问题与处理

1. **前两条扫描没有激光 TF。** 首条激光 TF 出现得比首条扫描晚 0.0726 s，因此前两条扫描如果向前外推会“看起来有解”，但扫描时刻并没有已经到达的变换。实现中选择“取不大于扫描时刻的最新 TF，并限定年龄 100 ms”，将这两帧明确记为 `missing_laser_tf_at_scan_time`，从第一帧有效扫描 `scan_seq=18933` 开始保留关键帧。
2. **扫描帧名与 TF 子帧名的斜杠格式不同。** `/scan` 的 `frame_id` 是 `laser_frame`，`/tf` 中子帧名是 `/laser_frame`，父帧是 `/base_link`。脚本统一 `lstrip('/')` 后匹配，同时在外参文件中记录父帧、子帧和外参数值。
3. **`/tf` 的 `TFMessage` 类型缺失。** `rosbags` 的 ROS1 Noetic 类型集未预置 `tf2_msgs/msg/TFMessage`，脚本显式注册后解析；否则无法读取静态/动态 TF。
4. **刚体变换方向容易写反。** 采用 `j_to_i` 的明确命名：新帧 j 的点先变换到旧帧 i 再与旧帧点比较；初值用 `T_i^{-1}T_j`，避免把 `i_to_j` 和 `j_to_i` 混用。约束表中保留 `direction=j_to_i` 让读者可核对。
5. **质量检查的分母要固定。** 重叠率固定用新帧有效点数 `n_new` 作分母，RMS 固定用有效对应数作分母；否则门限变化时不同定义会混在一起。复测只改最近邻距离门限，因此可以用来观察“更严格筛选对应点”对统计量的影响。

## 3. 结果展示

### 3.1 任务1：逐束投影结果

[`code/results/task1/task1_beam_checks.csv`](../code/results/task1/task1_beam_checks.csv) 共 12 行，全部 `PASS`，偏差均为 0.000000 m。表中 `yaw`/`global` 单位为度，位置和距离单位为米；最后一列 `on_wall_segment` 表示命中点是否落在目标墙段内。

| scan | 束 | yaw | global | 起点 (m) | 实测距离 (m) | 终点 (m) | 目标墙 | 偏差 (m) | 墙段内 | 结论 |
| --- | --- | ---: | ---: | --- | ---: | --- | --- | ---: | --- | --- |
| S001 | left | 0.00 | 90.00 | (2.000, 2.000) | 2.000 | (2.000000, 4.000000) | y=4 | 0.000000 | yes | PASS |
| S001 | front | 0.00 | 0.00 | (2.000, 2.000) | 4.000 | (6.000000, 2.000000) | x=6 | 0.000000 | yes | PASS |
| S001 | right | 0.00 | -90.00 | (2.000, 2.000) | 2.000 | (2.000000, 0.000000) | y=0 | 0.000000 | yes | PASS |
| S005 | left | 0.00 | 90.00 | (2.300, 2.000) | 2.000 | (2.300000, 4.000000) | y=4 | 0.000000 | yes | PASS |
| S005 | front | 0.00 | 0.00 | (2.300, 2.000) | 3.700 | (6.000000, 2.000000) | x=6 | 0.000000 | yes | PASS |
| S005 | right | 0.00 | -90.00 | (2.300, 2.000) | 2.000 | (2.300000, 0.000000) | y=0 | 0.000000 | yes | PASS |
| S008 | left | 0.00 | 90.00 | (2.600, 2.000) | 2.000 | (2.600000, 4.000000) | y=4 | 0.000000 | yes | PASS |
| S008 | front | 0.00 | 0.00 | (2.600, 2.000) | 3.400 | (6.000000, 2.000000) | x=6 | 0.000000 | yes | PASS |
| S008 | right | 0.00 | -90.00 | (2.600, 2.000) | 2.000 | (2.600000, 0.000000) | y=0 | 0.000000 | yes | PASS |
| S017 | left | 90.00 | 180.00 | (2.800, 2.300) | 2.800 | (0.000000, 2.300000) | x=0 | 0.000000 | yes | PASS |
| S017 | front | 90.00 | 90.00 | (2.800, 2.300) | 1.700 | (2.800000, 4.000000) | y=4 | 0.000000 | yes | PASS |
| S017 | right | 90.00 | 0.00 | (2.800, 2.300) | 3.200 | (6.000000, 2.300000) | x=6 | 0.000000 | yes | PASS |

从表中可直接核对：（1）`S001` 的左束指向 `y=4`，`S017` 的左束指向 `x=0`，即车头改变后左侧指向的墙发生变化；（2）每个关键帧的三束目标墙互不相同，覆盖三面/不同方向；（3）所有端点都在墙段内，偏差为 0.000000 m。

### 3.2 任务2：实车处理结果

#### 3.2.1 逐帧日志与关键帧表

- 逐帧日志：[`task2_frame_log.csv`](../code/results/task2/task2_frame_log.csv)，582 行；原因计数为 `missing_laser_tf_at_scan_time=2`、`first_valid_frame=1`、`displacement_ge_0.30m=39`、`displacement_lt_0.30m=540`。
- 实车关键帧表：[`task2_keyframes.csv`](../code/results/task2/task2_keyframes.csv)，40 行；首行 K001，末行 K040。示例：

| keyframe | scan_seq | scan 相对时间 (s) | 双纳秒戳 (scan/odom) | dt (ms) | x (m) | y (m) | yaw (rad) | 有效束 |
| --- | ---: | ---: | --- | ---: | ---: | ---: | ---: | ---: |
| K001 | 18933 | 0.131729512 | 1797390473015058642 / 1797390473011225760 | 3.832882 | -10.146176338 | -5.192731597 | -3.113889188519 | 542 |
| K002 | 19016 | 8.426600997 | 1797390481309930127 / 1797390481306022634 | 3.907493 | -10.448679999 | -5.201182786 | -3.113662050310 | 541 |
| K039 | 19443 | 51.102655296 | 1797390523985984426 / 1797390523985647074 | 0.337352 | -10.105254108 | -5.792003733 | 2.994930934136 | 548 |
| K040 | 19460 | 52.802827597 | 1797390525686156727 / 1797390525686511076 | 0.354349 | -10.420765147 | -5.760278195 | 3.081233449122 | 545 |

- 可重读文件：[`task2_points.csv`](../code/results/task2/task2_points.csv) 20620 行；[`task2_raw_scans.csv`](../code/results/task2/task2_raw_scans.csv) 40000 行；[`task2_extrinsics.csv`](../code/results/task2/task2_extrinsics.csv) 40 行；[`task2_tf_static.csv`](../code/results/task2/task2_tf_static.csv) 3 行。元数据见 [`task2_metadata.json`](../code/results/task2/task2_metadata.json)，摘要见 [`task2_summary.txt`](../code/results/task2/task2_summary.txt)。

#### 3.2.2 时间配对与跳过原因

- 所有 582 帧扫描的最近 odom 时差都不超过 100 ms；最大绝对时差 69.722770 ms，0 次等时差。
- 前两条扫描（18931、18932）各有合法有效束和 odom 配对，但扫描时刻没有可用的激光 TF，因此跳过；原因是 `missing_laser_tf_at_scan_time`。
- 没有配对超时帧、没有无有效束帧。
- 完成前两条的剔除后，第一帧有效扫描为 18933，后续帧中 39 帧达到 0.30 m 位移并保留，540 帧因小于 0.30 m 而跳过；关键帧总数为 40。`K002` 距 `K001` 为 0.302621691 m，说明首段起步较慢，但满足 0.30 m 门限。

#### 3.2.3 坐标与 TF 核验

- `/scan` header 帧：`laser_frame`；`/odom` header 帧：`odom`，child：`base_link`。
- 激光外参来自扫描时刻之前最新的 `/base_link_to_laser`：1446 条消息中的外参全部相同，实际被扫描使用的外参是 `(tx,ty,tz)=(0.19,0,0.25) m`、yaw=0.06 rad。
- 动态 TF：`base_link→laser_frame` 1446 条；`odom→base_link` 5540 条；`map→odom` 582 条。静态 TF 三条均以 `base_link` 为父帧。
- 本报告采用“取扫描时刻之前最新 TF，年龄 ≤100 ms”的规则。最大使用年龄 40.489 ms；前两帧无可用的历史 TF；没有使用未来变换外推。

#### 3.2.4 有效时段与回访段

- 有效处理时段采用扫描原戳相对录包首条消息的时间表示：**0.131729512–57.999100070 s**；关键帧时段为 **0.131729512–52.802827597 s**。
- 回访重点观察时段为 0–10 s 和 49–58.2 s。前段关键帧 K001（0.132 s）、K002（8.427 s）、K003（9.827 s），后段关键帧 K038（50.004 s）、K039（51.103 s）、K040（52.803 s）。关键帧之间最近回访距离见 [`task2_revisit_nearest.csv`](../code/results/task2/task2_revisit_nearest.csv)：K001→K039 0.600668 m，K002→K040 0.559792 m，K003→K040 0.645092 m。
- 轨迹图（图2）显示车辆绕行一圈后在起点附近回到同一区域；图2中的红色段是录包相对时间 0–10 s 和 49–58.2 s。

### 3.3 任务3：相邻约束与复测

#### 3.3.1 候选数与接受情况

40 个关键帧形成 39 条相邻候选；基准表与复测表的行数均为 39，满足“候选行数 = 关键帧数 − 1”。在基准门限 0.30 m 和复测门限 0.15 m 下，正常约束均 **39/39 接受**；没有正常边因质量条件被拒绝。拒绝分支由独立的人工异常初值测试验证。

#### 3.3.2 首对约束与叠合图

首对 `K001←K002` 的初值和最终结果：

| 门限 | 初值 (x,y,yaw) | 最终 (x,y,yaw) | 迭代 | 有效对应 | 重叠率 (`inliers/n_new`) | RMS (m) | 结论 |
| --- | --- | --- | ---: | ---: | ---: | ---: | --- |
| 0.30 m（基准） | (0.302622, 0.000069, 0.000227) | (0.304535, 0.035303, -0.000593) | 12 | 528 | 528/541 = 0.975970 | 0.053065 | accept |
| 0.15 m（复测） | 同上 | (0.306152, 0.027436, -0.000618) | 12 | 512 | 512/541 = 0.946396 | 0.036350 | accept |

初值叠合图和 ICP 最终叠合图如下。灰色空心点为旧帧 i 的点，彩色点为新帧 j 按相应变换后的点；图中黑点为 j 的原点。

![K001 到 K002 的里程计初值叠合](../imgs/task3_first_pair_initial.png)

图4：`K001←K002` 的里程计初值叠合；初值为 `x=0.3026 m, y=0.0001 m, yaw=0.0002 rad`。

![K001 到 K002 的基准 ICP 最终叠合](../imgs/task3_first_pair_final_gate030.png)

图5：基准门限 0.30 m 的 ICP 最终叠合；528 个有效对应、重叠率 0.9760、RMS 0.0531 m。

![K001 到 K002 的复测 ICP 最终叠合](../imgs/task3_first_pair_final_gate015.png)

图6：只把最近邻距离门限降到 0.15 m 的复测最终叠合；有效对应 512、重叠率 0.9464、RMS 0.0364 m。

#### 3.3.3 全量统计与门限复测

基准门限 0.30 m 与复测门限 0.15 m 的 39 条候选统计如下：

| 统计项 | 基准 0.30 m | 复测 0.15 m |
| --- | ---: | ---: |
| 候选行数/接受数 | 39/39 | 39/39 |
| 有效对应数范围 | 376–568 | 349–559 |
| 重叠率范围 | 0.8516–1.0000 | 0.7505–0.9843 |
| RMS 中位数 (m) | 0.051597 | 0.038469 |
| RMS 平均值 (m) | 0.051939 | 0.037616 |
| RMS 最大值 (m) | 0.089154 | 0.054681 |
| 最大迭代数 | 25 | 29 |
| RMS 比基准降低的候选数 | — | 39/39 |

逐对对照见 [`task3_gate_comparison.csv`](../code/results/task3/task3_gate_comparison.csv)：39 对中所有对的 RMS 都下降，平均下降约 0.01432 m；同时有效对应数和重叠率因门限变严格而下降。接受数不变的原因：更严格门限剔除了较远的对应点，剩余对应点仍足以满足 `inliers>=100`、`overlap>=0.50`、`RMS<=0.10 m`；因此这一复测说明的是“匹配点集变严格后的残差变化”，而不是全局定位精度提升。

完整基准/复测约束表：

- [`baseline_gate_030/constraints.csv`](../code/results/task3/baseline_gate_030/constraints.csv)（含 39 条全部候选、每个候选的接受/拒绝列和原因列）；
- [`retest_gate_015/constraints.csv`](../code/results/task3/retest_gate_015/constraints.csv)；
- 通过门限的边：[`baseline_gate_030/accepted_edges.csv`](../code/results/task3/baseline_gate_030/accepted_edges.csv)（39 行）；Week6 只把通过的边交给位姿图，若后续出现拒绝边可从完整表保留候选和原因排查。

#### 3.3.4 异常初值拒绝测试

对首对 `K001←K002` 复制初值，把 `init_x` 人为增加 100 m，仍使用基准门限和原接受条件。结果：

| 测试 | init_x (m) | 有效对应 | 迭代 | 收敛 | 结论 | 原因 |
| --- | ---: | ---: | ---: | --- | --- | --- |
| 异常初值副本 | 100.302622 | 0 | 1 | 否 | reject | 初始点云在 0.30 m 门限下没有对应，停止原因 `too_few_correspondences` |

该测试没有修改源扫描、里程计和正常基准约束；异常行单独保存于 [`task3_artificial_test.csv`](../code/results/task3/task3_artificial_test.csv)。正常 39 条边全部通过，异常副本被拒绝，说明质量与拒绝逻辑能区分正常初始化和显著异常的初始化。

### 3.4 小组 A：墙角及扫描核对

小组 A 负责“墙角及扫描核对”。我从共享录包选择相邻的 `K006`（t=13.824032 s，scan_seq 19070）和 `K007`（t=15.022487 s，scan_seq 19082）两帧，使用两帧扫描点各自拟合两条主墙线，求交点作为墙角。两帧拟合的墙角角分别约 86.18° 和 86.72°，odom 坐标系中的墙角估计分别为 `(-14.590063,-8.111002) m` 和 `(-14.586713,-8.069545) m`，相差约 **0.041592 m**；两帧有效束分别为 573/1000 和 561/1000，点云在墙角附近连续、有限且在量程内。

![小组A 墙角及相邻扫描核对](../imgs/groupA_corner_check.png)

图7：K006、K007 两帧相邻扫描的墙角拟合与扫描一致性命中。蓝色为有效命中点，橙色/红色为拟合墙线，黑色标记为墙角交点。

简短判断：两帧相邻扫描在工作空间中看到同一墙角，墙角位置在 odom 系中一致到约 0.042 m；该墙角扫描点有效，可作为 Week5 实车扫描处理链中“墙角处扫描可用”的证据。详细数据见 [`groupA_corner_checks.csv`](../code/results/task2/groupA_corner_checks.csv) 与 [`groupA_evidence.md`](groupA_evidence.md)。

### 3.5 自检与预期对照

`code/scripts/check_results.py` 通过：

```text
PASS: Task1 beams=12, all on target walls, max deviation = 0 m
PASS: Task2 frames=582, keyframes=40, points=20620, raw beams=40000; first two frames missing TF
PASS: Task2 max |scan-odom dt| <= 100 ms; keyframe IDs K001-K040
PASS: Task3 candidate rows=39=40-1; baseline and retest accept 39; artificial test rejects
PASS: Group A adjacent scans share the same wall corner; image files exist; no bag in repo
```

与任务预期的对照：

| 项目 | 预期 | 实际 | 差距/说明 |
| --- | --- | --- | --- |
| 任务1投影行数 | 关键帧数 × 3 = 12 | 12 | 一致 |
| 任务1目标墙检查 | 12 束均由方向确定目标墙 | 12 束 PASS，最大偏差 0 m | 一致 |
| 实车扫描帧数 | 读取全部 bag 扫描 | 582 | 与 bag 一致 |
| 关键帧数 | 首个有效帧 + 0.30 m 位移保留 | 40 | 一致 |
| 配对超时 | `|dt|>100 ms` 需记录 | 0 | 一致 |
| 缺少 TF | 缺变换需写明原因 | 2 帧（18931、18932） | 一致，已记录 |
| 相邻候选数 | 关键帧数 − 1 = 39 | 39 | 一致 |
| 基准/复测接受数 | 正常边通过质量条件 | 39/39 与 39/39 | 一致 |
| 异常初值测试 | 应被拒绝 | reject，`too_few_correspondences` | 符合 |
| 小组A证据 | 两帧墙角一致 | 相差 0.041592 m | 一致 |

没有发现与预期不一致的结果。需要说明的边界是：前两帧因缺少扫描时刻 TF 被剔除；关键帧选取只比较平面位移，朝向未参与选择；这些行为均已在日志和报告中明确记录。

### 3.6 提交文件与运行日志

| 内容 | 文件 |
| --- | --- |
| 任务1逐束表/图 | [`code/results/task1/task1_beam_checks.csv`](../code/results/task1/task1_beam_checks.csv)、[`imgs/task1_projection.png`](../imgs/task1_projection.png) |
| 任务2逐帧日志 | [`code/results/task2/task2_frame_log.csv`](../code/results/task2/task2_frame_log.csv) |
| 任务2实车关键帧表 | [`code/results/task2/task2_keyframes.csv`](../code/results/task2/task2_keyframes.csv) |
| 任务2车体系点云/原始扫描/外参 | [`task2_points.csv`](../code/results/task2/task2_points.csv)、[`task2_raw_scans.csv`](../code/results/task2/task2_raw_scans.csv)、[`task2_extrinsics.csv`](../code/results/task2/task2_extrinsics.csv) |
| 任务2 TF/元数据/摘要 | [`task2_tf_static.csv`](../code/results/task2/task2_tf_static.csv)、[`task2_metadata.json`](../code/results/task2/task2_metadata.json)、[`task2_summary.txt`](../code/results/task2/task2_summary.txt) |
| 任务2轨迹图/扫描图 | [`task2_trajectory.png`](../imgs/task2_trajectory.png)、[`task2_scan_K001_base.png`](../imgs/task2_scan_K001_base.png) |
| 任务3基准/复测约束表 | [`baseline_gate_030/constraints.csv`](../code/results/task3/baseline_gate_030/constraints.csv)、[`retest_gate_015/constraints.csv`](../code/results/task3/retest_gate_015/constraints.csv) |
| 任务3复测对照/异常测试 | [`task3_gate_comparison.csv`](../code/results/task3/task3_gate_comparison.csv)、[`task3_artificial_test.csv`](../code/results/task3/task3_artificial_test.csv) |
| 任务3叠合图 | [`task3_first_pair_initial.png`](../imgs/task3_first_pair_initial.png)、[`task3_first_pair_final_gate030.png`](../imgs/task3_first_pair_final_gate030.png)、[`task3_first_pair_final_gate015.png`](../imgs/task3_first_pair_final_gate015.png) |
| 小组A证据 | [`imgs/groupA_corner_check.png`](../imgs/groupA_corner_check.png)、[`code/results/task2/groupA_corner_checks.csv`](../code/results/task2/groupA_corner_checks.csv)、[`doc/groupA_evidence.md`](groupA_evidence.md) |
| 完整代码/运行说明/要求 | [`code/scripts/`](../code/scripts/)、[`code/README.md`](../code/README.md)、[`code/requirements.txt`](../code/requirements.txt) |
| 运行日志/自检 | [`code/results/run_log.txt`](../code/results/run_log.txt)、[`code/scripts/check_results.py`](../code/scripts/check_results.py) |

原始 bag 文件名 `week5_laser.bag`，没有上传；本机路径为 `~/Documents/Week5_shared/week5_laser.bag`。采集人、场地按王老师回复留空。

## 4. 感悟心得

1. **坐标变换要同时检查“帧名、方向、时间”。** 本周最容易出错的是扫描帧名 `laser_frame` 与 TF 子帧 `/laser_frame` 的斜杠差异，以及 `base_link→laser_frame` 是动态广播、前两条扫描还没有可用的历史变换。把“扫描时刻之前最新 TF”和“不向前外推”写进程序后，缺变换的帧被如实记录，而不会悄悄用未来数据补齐。
2. **选帧的参照永远只能是最后保留帧。** 实车路线中有大量重复位置和静止帧，如果误用“上一帧”作参照，会在静止或慢速时错误地积累位移；本次逐帧记录 `reference_keyframe_id` 和 `displacement_m`，在日志里能直接检查每个参照链。
3. **ICP 的质量指标必须固定分母。** 只改最近邻门限时，有效对应数会减少，RMS 也可能因为剔除了远处的点而降低；这不等价于“全局定位精度提高”。因此我把重叠率分母固定为新帧有效点数、RMS 分母固定为有效对应数，并在报告中把“对应数下降、RMS 下降、接受数不变”分开解释。
4. **异常初值测试要用副本。** 正常 39 条边全部通过时，拒绝分支没法从正常数据中看到；用首对初值平移 +100 m 的副本测试，既保留了原数据，又能验证程序在无对应时给出拒绝原因，而不是继续迭代出无意义的解。
5. **下周计划和不足。** 本周 39 条相邻约束都通过质量条件，下一周可以把这些边和 40 个关键帧节点交给教学版位姿图。当前仍未解决/需要继续观察的是：仅用里程计初值在长走廊中可能受局部结构影响；门限复测只验证了对应筛选的影响，还没有全局位姿图优化后的真值对比。下周会保留完整候选表、拒绝原因和基准/复测两套统计，便于分析优化前后的约束作用。
