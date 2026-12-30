
# Week5 实验报告：从关键帧得到相邻扫描约束

- 项目：基于小车的 RTAB-Map 建图与自主导航（项目 2）
- 团队：Team 2
- 姓名：Yu Zhang
- 学号：2023010219
- 日期：2026-12-30
- 工作目录：`~/cpp_test/Week5`
- 输入来源：
  - 任务 1：本人 Week4 `~/cpp_test/Week4/results/keyframes.csv`（0.30 m 档，5 行）与自绘 `6 m × 4 m` 房间
  - 任务 2/3：教师统一提供的 DT-mini 实车录包 `week5_laser.bag`，约 58.2 s

---

## 一、实验准备与复现命令

### 1.1 目录结构

```text
Week5/
├── data/
│   └── week5_laser.bag
├── scripts/
│   ├── task1_project_beams.py
│   ├── task2_real_scans.py
│   └── task3_icp_constraints.py
├── results/
│   ├── task1_beam_check.csv
│   ├── task2_frame_log.csv
│   ├── task2_real_keyframes.csv
│   ├── task2_extrinsics.json
│   ├── task2_scan_points/kf_XXX_scan_YYY.npz
│   └── task3_constraints.csv
├── results_retest/
│   └── task3_constraints_nn035.csv
├── results_corrupted/
│   └── task3_constraints_corrupted.csv
└── images/
    ├── task1_run.png
    ├── task1_room_projection.png
    ├── task1_beam_table.png
    ├── task2_run.png
    ├── task2_extrinsics.png
    ├── task2_log.png
    ├── task2_kf.png
    ├── task2_recompute_beam.png
    ├── task3_run.png
    ├── task3_constraints.png
    ├── task3_pair_0_1.png
    ├── task3_pair_1_2.png
    ├── task3_retest_compare.png
    └── task3_corrupted.png
```

### 1.2 复现命令

```bash
cd ~/cpp_test/Week5

# 任务 1：三束测距投影到房间
python3 scripts/task1_project_beams.py

# 任务 2：实车全扫描时间配对、0.30m 选帧、有效束与车体系变换
source /opt/ros/noetic/setup.bash
python3 scripts/task2_real_scans.py --bag ~/cpp_test/Week5/data/week5_laser.bag

# 任务 3：相邻关键帧 ICP 约束
python3 scripts/task3_icp_constraints.py --nn-thresh 0.25 \
  --out-csv results/task3_constraints.csv

# 单变量复测：只改最近邻门限为 0.35m
python3 scripts/task3_icp_constraints.py --nn-thresh 0.35 \
  --out-csv results_retest/task3_constraints_nn035.csv

# 初值异常扰动副本：第 0 对加 0.5m、20°
python3 scripts/task3_icp_constraints.py --nn-thresh 0.25 --corrupt-idx 0 \
  --corrupt-dx 0.5 --corrupt-dyaw-deg 20 \
  --out-csv results_corrupted/task3_constraints_corrupted.csv
```

---

## 二、任务 1：把三束测距投回自绘房间

### 2.1 房间、束角与投影方法

矩形房间尺寸：

- `x ∈ [0, 6] m`，向右为 `+x`
- `y ∈ [0, 4] m`，向上为 `+y`
- 原点 `O(0, 0)` 在左下角
- 雷达与车体原点、轴向重合
- 左、前、右三束相对车头分别为 `+90°、0°、-90°`
- 车头偏航 `yaw_deg` 从 `+x` 逆时针为正，单位度

车头偏航与束角合成后的世界角：

```text
theta = radians(yaw_deg + beam_deg)
起点 = (x, y)
终点 = (x + r * cos(theta), y + r * sin(theta))
```

沿射线与四面墙求最小正参数 `t` 确定先碰到的墙，再检查命中点是否落在墙段内并计算偏差。

### 2.2 投影图与逐束检查表

![房间投影图](../images/task1_room_projection.png)

![任务1运行结果](../images/task1_run.png)

脚本输出 `results/task1_beam_check.csv`，关键帧 5 行，每帧 3 束，共 `15` 行，满足“表行数应为本人关键帧数的三倍”。

字段包括：`scan_id, direction, beam_deg, start_xy, end_xy, target_wall, hit_xy, deviation_m, in_wall_segment`。

![逐束检查表](../images/task1_beam_table.png)

实测所有束命中点偏差为 0（浮点误差量级），且全部落在对应墙段内。

### 2.3 转弯前后手算

#### 转弯前：`scan_id = 5`，位姿 `(0.8, 0.5)`，`yaw = 0°`

左束 `+90°`：

```text
theta = 0° + 90° = 90°
cos(90°) = 0, sin(90°) = 1
方向为 +y，先碰顶墙 y = 4
r_left = 3.5
终点 = (0.8, 0.5 + 3.5) = (0.8, 4.0)
偏差 = 0
```

车头朝 `+x` 时，“左侧”指向 `+y`，即顶墙 `y = 4`。

#### 转弯后：`scan_id = 18`，位姿 `(1.6, 0.8)`，`yaw = 90°`

左束 `+90°`：

```text
theta = 90° + 90° = 180°
cos(180°) = -1, sin(180°) = 0
方向为 -x，先碰左墙 x = 0
r_left = 1.6
终点 = (1.6 - 1.6, 0.8) = (0, 0.8)
偏差 = 0
```

车头朝 `+y` 时，“左侧”指向 `-x`，即左墙 `x = 0`。

结论：左束始终表示车体左侧，但车头朝向变化后，车体左侧在世界坐标中对应的墙面随之改变。

---

## 三、任务 2：切换到本组实采全扫描

### 3.1 录包与时空核验

- 录包文件：`week5_laser.bag`（教师统一提供）
- 采集人/场地：采用统一录包，不单独填写
- 有效时段：录包总时长约 `58.2 s`，以录包起始为零点，使用 `0 ~ 58.2 s`
- 回访段：重点观察 `0~10 s` 与 `49~58.2 s`

回访段判断依据：

- 脚本统计 `0~10 s` 与 `49~58.2 s` 两段里程计轨迹的最小距离为 `0.5567017972141202 m`；
- 两段扫描墙体距离分布相近；
- 据此判断末尾回到开头经过区域，存在回访段。

消息与帧名核验：

| 项目 | 实测结果 |
|---|---|
| `/scan` | `sensor_msgs/LaserScan`，共 `582` 帧，`scan_frame` 原始为 `laser_frame`（含前导斜杠情况在脚本内规范化） |
| `/odom` | `nav_msgs/Odometry`，`header.frame_id = odom`，`child_frame_id = base_link` |
| `/tf` | 动态变换，含 `/base_link -> /laser_frame` 等 |
| `/tf_static` | 静态变换，保存到 `results/task2_extrinsics.json` |

实车外参（规范化帧名后）：

| 父坐标系 | 子坐标系 | 平移 (m) | 旋转 xyzw |
|---|---|---|---|
| `base_link` | `laser_frame` | `0.19, 0.0, 0.25` | `0, 0, 0, 1` |
| `base_link` | `ul_link` | `0, 0, 0.57` | `0, 0, 0, 1` |
| `base_link` | `imu_link` | `0, 0, 0` | `0, 0, 0, 1` |
| `base_link` | `ascamera_hp60c_ln_1` | `0.28, 0, 0.20` | `0, 0, 0, 1` |

### 3.2 配对与关键帧选取

规则：

- 用扫描原时间戳找最近里程计；
- 等时差取较早项；
- `|dt| <= 100 ms` 才接受；
- 首个有效帧保留；
- 其后与最后保留帧比较平面位移，达到 `0.30 m` 才保留；
- 排除非有限值和量程外读数，保留有效束；
- 在扫描时刻借助 `base_link -> laser_frame` 外参把雷达原点与有效命中点变换到车体系。

实车运行输出：

```text
base_frame=base_link, odom_frame=odom
total_scans=582, kept_keyframes=40, frame_log=582
scan_frames={'laser_frame': 582}
revisit_min_dist_0_10_vs_49_58=0.5567017972141202
```

![任务2运行结果](../images/task2_run.png)

输出文件：

- `results/task2_frame_log.csv`：逐帧日志，含扫描编号、双纳秒戳、时差、位姿、坐标系、有效束数、取舍和原因
- `results/task2_real_keyframes.csv`：实车关键帧表，共 `40` 行
- `results/task2_scan_points/kf_XXX_scan_YYY.npz`：每帧有效点在车体系下的坐标和原束号
- `results/task2_extrinsics.json`：实车静态与激光外参

![逐帧日志](../images/task2_log.png)

![实车关键帧表](../images/task2_kf.png)

### 3.3 单束复算示例

取 `kf_id=0` 对应扫描帧的一束有效读数，读取原 `range` 和 `angle = angle_min + k * angle_increment`：

```text
lx = r * cos(angle)
ly = r * sin(angle)
bx = lx + 0.19
by = ly + 0.0
```

其中 `(0.19, 0.0, 0.25)` 来自 `base_link -> laser_frame` 外参，平面内取 `tx=0.19, ty=0`。手算结果与 `task2_scan_points/kf_000_*.npz` 中对应束号点一致。


---

## 四、任务 3：建立相邻关键帧约束

### 4.1 配准方法

按保留顺序取相邻旧帧 `i`、新帧 `j`：

1. 用两帧里程计构造初值：

```text
T_init = T_i^-1 * T_j
```

2. 把 `j` 中点云变换到 `i` 系；
3. 用 `cKDTree` 找最近邻，按距离门限筛选对应点；
4. 用 2D SVD 求解刚体变换，迭代更新；
5. 收敛条件：平移变化 `< 1e-4 m` 且角度变化 `< 1e-4 rad`，或达到最大迭代 `50` 次；
6. 最终统计有效对应数、重叠比例与均方根残差。

接受条件：

- 收敛；
- 有效对应数 `>= 15`；
- 重叠比例 `>= 0.25`，分母为 `min(N_i, N_j)`；
- RMSE `<= 0.20 m`；
- 非人为扰动数据。

### 4.2 正常版约束表

运行：

```bash
python3 scripts/task3_icp_constraints.py --nn-thresh 0.25 \
  --out-csv results/task3_constraints.csv
```

输出：

```text
candidate_pairs=39 (expect 39), nn_thresh=0.25
```

核对：

- 关键帧 40 行，候选相邻约束 `40 - 1 = 39` 对；
- 正常版 `ACCEPT = 39`，`REJECT = 0`；
- 每对记录含两端编号、初值、相对 `x, y, yaw`（米、弧度）、迭代数、对应数、重叠比例、RMSE、结论与原因。

![任务3运行结果](../images/task3_run.png)

![约束表](../images/task3_constraints.png)

配准前后叠合图：

![配准叠合图0-1](../images/task3_pair_0_1.png)

![配准叠合图1-2](../images/task3_pair_1_2.png)

Week6 只将 `ACCEPT` 的边交给位姿图，保留断开位置供排查。

### 4.3 单变量复测：只改最近邻距离门限

复测命令：

```bash
python3 scripts/task3_icp_constraints.py --nn-thresh 0.35 \
  --out-csv results_retest/task3_constraints_nn035.csv
```

结果对比：

- 两版均为 `39` 对候选；
- 正常版 `ACCEPT 39`，复测版 `ACCEPT 39`；
- `total diff pairs: 38`；
- 门限从 `0.25 m` 放宽到 `0.35 m` 后，38 对纳入了更远的边缘对应点，RMSE 统计值增大（例如从约 `0.0437 m` 增至约 `0.0558 m`）；
- 位姿与接受结论保持稳定；
- 有 1 对统计无变化，说明该对在 `0.25 m` 门限下对应关系已完整，放宽门限未引入新的远处点。


### 4.4 初值异常扰动测试

在副本中人为对第 0 对初值加 `0.5 m` 平移和 `20°` 偏航扰动，保留原始数据不变：

```bash
python3 scripts/task3_icp_constraints.py --nn-thresh 0.25 --corrupt-idx 0 \
  --corrupt-dx 0.5 --corrupt-dyaw-deg 20 \
  --out-csv results_corrupted/task3_constraints_corrupted.csv
```

第 0 对结果：

```text
init_x=0.802622, init_y=0.000068, init_yaw=0.349292
rel_x=0.185689, rel_y=0.026203, rel_yaw=0.124960
iterations=50
correspondences=303
overlap=0.560074
rmse_m=0.127370
converged=False
decision=REJECT
reason=artificial init perturbation; not converged
```

说明：人为扰动导致 ICP 在最大迭代 50 次内未满足收敛条件，且被标记为人工扰动，因此拒绝该边；原始正常数据结果不受影响。

![扰动拒绝结果](../images/task3_corrupted.png)

---

## 五、遇到的问题与处理

1. **任务 2 运行报 `KeyError: 'x'`**
   - 原因：里程计记录键名为 `x`，而关键帧记录键名为 `x_m`、`y_m`；
   - 处理：比较位移时改为 `last_kept["x_m"]`、`last_kept["y_m"]`。

2. **实车激光外参未进入结果**
   - 现象：`task2_extrinsics.json` 初版没有 `laser_frame`；
   - 原因：录包中帧名带前导 `/`（`/base_link`、`/laser_frame`），且雷达变换发布在 `/tf`，原脚本只导出 `/tf_static`，方向处理也不完整；
   - 处理：增加 `norm_frame()` 去前导斜杠；把 `/tf` 与 `/tf_static` 合并写入外参；修正 `base_link -> laser_frame` 方向为直接应用平移，重跑任务 2 与任务 3；
   - 结果：得到 `base_link -> laser_frame` 平移 `(0.19, 0.0, 0.25)`，单束复算与保存点一致。

3. **`python3-scipy` 安装与验证**
   - 现象：直接执行 `python3-scipy` 提示命令不存在；
   - 处理：使用 `sudo apt install -y python3-scipy python3-matplotlib`，再用 `python3 -c "import numpy, scipy, matplotlib"` 验证。

---

## 六、提交文件清单

```text
Week5/
├── data/week5_laser.bag（原始录包保留组内共享，仓库可只写文件名与放置说明）
├── scripts/task1_project_beams.py
├── scripts/task2_real_scans.py
├── scripts/task3_icp_constraints.py
├── results/task1_beam_check.csv
├── results/task2_frame_log.csv
├── results/task2_real_keyframes.csv
├── results/task2_extrinsics.json
├── results/task2_scan_points/kf_*.npz
├── results/task3_constraints.csv
├── results_retest/task3_constraints_nn035.csv
├── results_corrupted/task3_constraints_corrupted.csv
├── images/（上述各截图）
```

---

## 七、总结

本周完成了三项任务：

1. 将 Week4 的 5 个关键帧三束测距投影回 `6 m × 4 m` 房间，15 行逐束检查全部命中目标墙且偏差为 0；手算说明了转弯前后车体“左侧”对应的墙面由顶墙变为左墙。
2. 对 `week5_laser.bag` 全 582 帧扫描完成时间配对和 `0.30 m` 关键帧筛选，得到 40 个关键帧；读取并应用了实车外参 `base_link -> laser_frame (0.19, 0, 0.25)`，保留每帧有效点与原束号，完成单束复算。
3. 对 40 个关键帧的 39 对相邻关系完成 2D ICP 约束求解；正常版 39 对全部通过；只改最近邻门限的复测显示 RMSE 随门限放宽而增大但结论稳定；人为扰动副本第 0 对被正确拒绝并保留原因。Week6 将使用通过检查的边进入教学版位姿图。
```