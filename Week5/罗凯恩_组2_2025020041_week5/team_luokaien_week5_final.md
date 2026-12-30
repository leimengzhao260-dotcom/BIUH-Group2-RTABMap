# Week 5 实训报告（正式版）

- 项目：项目 2 · 基于小车的 RTAB-Map 建图与自主导航
- 姓名：罗凯恩
- 小组：第 2 组
- 主题：从关键帧得到相邻扫描约束
- 个人仓库：[Week5 实验成果](https://github.com/undoe4862kkkrzt/work_2025020041/tree/main/%E7%BD%97%E5%87%AF%E6%81%A9_%E7%BB%842_2025020041_week5)

## 一、本周目标与输入

本周承接 Week 4 的时间配对和位移选帧工作，将激光测距转换成带有空间坐标的点；再利用实车完整扫描、里程计和安装外参，建立相邻关键帧之间的相对位姿约束，为 Week 6 位姿图提供可追溯的输入。

本次在 Windows、VS Code、Python 中完成离线数据处理，不需要启动 ROS 节点，不向车辆发送控制命令。程序编写与调试使用 AI 辅助，实际运行、结果查看和截图核对在本机完成。

| 输入 | 来源与用途 |
|---|---|
| `keyframes.csv` | 本人 Week 4 的 0.30 m 档关键帧，S01、S03、S08，供任务 1 使用 |
| 理想房间 | Week 4 自绘 6 m × 4 m 房间，墙为 x=0、x=6、y=0、y=4 |
| `week5_laser.bag` | 教师统一提供的实车 ROS1 录包，1,886,850 字节，供任务 2、3 使用 |
| 外参 | 从该录包的 /tf、/tf_static 获取，不套用模拟房间外参 |

### 1.1 数据来源与时段

根据王老师最新说明，采集人和具体场地无需填写。

- 录包文件：week5_laser.bag
- 录包总时长：58.170 s
- 原始扫描数量：582 帧
- 有效扫描数量：580 帧
- 有效扫描时段：0.243–58.109 s（录包相对时间）
- 回访重点观察时段：0–10 s 和 49–58.2 s
- 最终保留关键帧：40 帧

### 1.2 B 组协作任务

本人负责通道及行驶轨迹核对。根据激光点与里程计轨迹叠合结果，约10–16 s沿x轴负方向行驶，约18–25 s沿y轴正方向行驶，最终回到起始区域附近。

里程计估算路径长度约12.37 m，起终点距离约0.65 m，不能据此认定完全闭环。

![B组通道及行驶轨迹核对](images/group_b_trajectory.svg)
## 二、任务 1：三束激光投影与墙距检查

### 2.1 坐标约定和算法

建立平面房间坐标系，左下角为 (0,0)，x 轴向右，y 轴向上。偏航以 x 正方向为零、逆时针为正。模拟雷达原点与车体原点重合，左、前、右三束相对车头的角度分别为 +90°、0°、−90°。

对车体位置 (x,y)、偏航 ψ（度）和测距 r、相对束角 β（度），先计算：

```text
θ = (ψ + β) × π / 180
dx = cos(θ), dy = sin(θ)
x_hit = x + r × dx
y_hit = y + r × dy
```

使用射线方向计算与对应 x、y 墙的正向相交距离，取最先相交的墙。对 x=常数的墙检查 |x_hit−x_wall| 及 y_hit 是否位于 [0,4]；对 y=常数的墙检查 |y_hit−y_wall| 及 x_hit 是否位于 [0,6]。偏差和墙段检查采用 1e−6 m 容差。

### 2.2 运行结果

| 扫描号 | 汽车位置 (m) | 偏航 | 左/前/右测距 (m) |
|---|---|---:|---|
| S01 | (1.00, 1.00) | 0° | 3.00 / 5.00 / 1.00 |
| S03 | (1.30, 1.00) | 0° | 3.00 / 4.70 / 1.00 |
| S08 | (1.50, 1.30) | 90° | 1.50 / 2.70 / 4.50 |

| 扫描号 | 束方向 | 命中坐标 (m) | 目标墙 | 偏差 (m) | 墙段/结论 |
|---|---|---|---|---:|---|
| S01 | 左 | (1,4) | y=4 | 0.000000 | PASS |
| S01 | 前 | (6,1) | x=6 | 0.000000 | PASS |
| S01 | 右 | (1,0) | y=0 | 0.000000 | PASS |
| S03 | 左 | (1.3,4) | y=4 | 0.000000 | PASS |
| S03 | 前 | (6,1) | x=6 | 0.000000 | PASS |
| S03 | 右 | (1.3,0) | y=0 | 0.000000 | PASS |
| S08 | 左 | (0,1.3) | x=0 | 0.000000 | PASS |
| S08 | 前 | (1.5,4) | y=4 | 0.000000 | PASS |
| S08 | 右 | (6,1.3) | x=6 | 0.000000 | PASS |

程序输出 Keyframes=3、Beams=9、Passed=9。逐束表 [projection_check.csv](projection_check.csv) 共 9 行数据（不含表头），满足关键帧数的三倍。该表保留扫描号、方向、起终点、实测及预计距离、目标墙、偏差和判定。

![图 1：等比例房间内三束激光投影](images/beam_projection.svg)

图中黑色点与箭头表示车体位置和朝向，蓝、红、绿分别表示左、前、右束，彩色端点表示命中位置。

### 2.3 转向前后人工复算

**转弯前 S01 左束：**

ψ=0°，β=90°，θ=π/2，r=3 m。

x_hit=1+3cos(π/2)=1 m；y_hit=1+3sin(π/2)=4 m。

命中上侧墙 y=4，x=1 位于 [0,6]，偏差为零。

**转弯后 S08 左束：**

ψ=90°，β=90°，θ=π，r=1.5 m。

x_hit=1.5+1.5cos(π)=0 m；y_hit=1.3+1.5sin(π)=1.3 m。

命中左侧墙 x=0，y=1.3 位于 [0,4]，偏差为零。车头转过 90° 后，车体左侧从房间 y 正方向变为 x 负方向，说明束角必须与车头偏航合成，而非固定指向房间同一方向。

## 三、任务 2：实车全扫描时间与空间关联

### 3.1 录包实读与调试

使用 rosbags 的 ROS1 Reader 离线读取原始消息。通过录包保存的消息定义注册实际类型，再进行反序列化。检查记录见 [bag_inspection.txt](bag_inspection.txt)，可复现程序见 [inspect_ros1_v2.py](inspect_ros1_v2.py)。

| 话题 | 消息类型（rosbags 标准化名称） | 消息数量 |
|---|---|---:|
| /scan | sensor_msgs/msg/LaserScan | 582 |
| /odom | nav_msgs/msg/Odometry | 5540 |
| /tf | tf2_msgs/msg/TFMessage | 7568 |
| /tf_static | tf2_msgs/msg/TFMessage | 3 |

关键坐标关系：

- /scan 的原始帧名为 laser_frame。
- /odom 的参考系为 odom，子帧为 base_link。
- /tf 包含 odom→base_link、map→odom 及原始名称 /base_link→/laser_frame；后者为实际使用的雷达安装变换，有 1446 条变换记录。
- /tf_static 中检查 base_link→imu_link、base_link→ul_link、base_link→ascamera_hp60c_ln_1 的父子关系；静态记录保存在外参表，但本次雷达变换直接采用动态链。
- 原始帧名存在前导斜杠差异。仅在查找时统一前导斜杠，日志保留原始雷达和 TF 帧名。相邻扫描初值使用里程计，不额外混入 map→odom 校正。

| 原始 header 时间范围 | 起始 (ns) | 结束 (ns) |
|---|---:|---:|
| /scan | 1797390472815484350 | 1797390530882429200 |
| /odom | 1797390472885207120 | 1797390531041182165 |
| /base_link→/laser_frame | 1797390472955944459 | 1797390531092033655 |

首个扫描包含 1000 束，角度起始值约 −3.1415927410 rad，角度增量约 0.006289474666 rad，原始量程下界约 0.001000000047 m，上界 64 m。计算使用每帧实际记录的角度和量程，而非写死近似值。

### 3.2 时间配对和选帧

扫描按原始 header 时间排序；里程计同样排序后，对每次扫描寻找时间戳绝对差最小的里程计消息，时差相同时选较早的记录。纳秒差值不大于 100,000,000 ns，即 100 ms，才允许继续处理。Bag 写入时间另存，用于追溯而不替代 header 时间。

一帧必须有合规的里程计关联、有效测距束及扫描时刻可用的外参；第一帧满足条件时保留。后续选择与**上一次保留的关键帧**计算平面位移：

```text
d = sqrt((x_current − x_last)² + (y_current − y_last)²)
```

达到 0.30 m 时保留并更新参考帧；不足则跳过。实现对恰好达到门限附近的浮点误差使用 1e−9 m 绝对容差。

### 3.3 有效束与坐标变换

筛除 NaN、无穷大以及不在 [range_min, range_max] 内的读数，两个量程端点均允许。束号 k 为原始从零开始的数组索引，不能用过滤后的连续索引代替。

```text
θ_k = angle_min + k × angle_increment
p_laser = (r_k cos θ_k, r_k sin θ_k, 0)
p_base = R(q) p_laser + t
origin_base = t
```

以扫描原始时间查询 base_link←laser_frame；精确时间记录直接使用，否则在相邻动态记录之间线性插值平移、按四元数最短弧插值旋转。接近相同的旋转采用归一化线性插值，不进行超出记录范围的外推。缺少变换记为 TF_MISSING_AT_SCAN_TIME。

第一个被保留的 R0003 的安装平移为 (0.19,0,0.25) m，四元数约为 (0,0,0.0299955002,0.9995500337)，相当于绕 z 轴旋转 0.06 rad。该外参取自实车记录，不是模拟设定。全部动态雷达外参与静态记录、原始时间戳见 [extrinsics.csv](task2/extrinsics.csv)。

### 3.4 逐帧取舍结果

| 分类 | 数量 | 处理 |
|---|---:|---|
| FIRST_VALID | 1 | 保留首个合规帧 |
| DISTANCE_MET | 39 | 保留达到位移门限的帧 |
| BELOW_DISTANCE | 540 | 跳过位移不足的帧 |
| TF_MISSING_AT_SCAN_TIME | 2 | 跳过缺少时刻外参的帧 |
| 合计 | 582 | 40 保留、542 跳过 |

原始扫描最开始的两帧早于首条动态雷达 TF，故没有可用的双端插值区间；不是通过假设外参补齐。本次无超时或无有效束导致的额外跳过。40 个保留帧合计 20620 条有效束数据。

可追溯结果：

- [real_frame_log.csv](task2/real_frame_log.csv)：582 条数据行，包含原始纳秒戳、配对里程计纳秒戳、时差、位姿、坐标系、量程及角度参数、原始/有效/无效束数、TF 查询记录、参考帧、位移、取舍与原因。
- [real_keyframes.csv](task2/real_keyframes.csv)：40 条保留帧及安装外参、雷达原点。
- [real_scan_points.csv](task2/real_scan_points.csv)：20620 条有效束，保留扫描编号、双纳秒戳、原束号、距离、角度、雷达及车体系坐标。
- [extrinsics.csv](task2/extrinsics.csv)：动态雷达外参及静态 TF。
- [task2_summary.txt](task2/task2_summary.txt)：运行汇总和人工复算样例。

### 3.5 实车单束人工复算

取 R0003 首个导出的有效束。扫描时间 1797390473015058642 ns，关联里程计时间 1797390473011225760 ns，时差 3832882 ns（3.832882 ms），满足 100 ms 门限。

原始束号 k=103，测距 r=11.88599967956543 m。

```text
θ = −3.1415927410125732 + 103 × 0.006289474666118622
  ≈ −2.493776850402355 rad

p_laser ≈ (−9.477940655, −7.172560862, 0) m

φ = 0.06 rad
x_base = 0.19 + r cos(θ + φ) ≈ −8.840789993 m
y_base =        r sin(θ + φ) ≈ −7.727989420 m
z_base = 0.25 m
```

与实车点云表的对应记录吻合。该检查验证了原束号、弧度、安装旋转与平移的共同作用。

## 四、任务 3：相邻关键帧 ICP 约束

### 4.1 配准方向与初值

以保留顺序取相邻旧帧 i、新帧 j，目标点云来自 i，源点云来自 j。统一变换方向为 j→i，不混用逆方向。读取每条有效束的 base_x_m、base_y_m，进行二维点到点 ICP；z 坐标仍保存在任务 2 的原始输出中。

以里程计位姿 T_odom←i 与 T_odom←j 构造初值：

```text
T_i←j = inverse(T_odom←i) × T_odom←j
R0 = R(ψ_j − ψ_i)
t0 = R(ψ_i)^T × ([x_j,y_j] − [x_i,y_i])
```

偏航差归一化到主值区间。由此先将新帧点云变换到旧帧参考系。

### 4.2 最近邻、刚体求解和终止条件

1. 根据当前 R、t 变换新帧点云。
2. 每个变换后的源点在旧帧点云中选最近邻，保留距离不超过门限的对应；允许不同源点对应同一目标点。
3. 若有效对应不足 3 个，终止迭代并记录失败。
4. 对有效点对计算质心和去中心化协方差矩阵 H，通过 NumPy SVD 得到 H=UΣVᵀ，求旋转 ΔR=VUᵀ；如出现反射，修正使 det(ΔR)=+1。
5. 平移增量 Δt=目标质心−ΔR×源质心。更新 R←ΔR×R，t←ΔR×t+Δt。
6. 连续两次更新同时满足平移增量范数 ≤0.0001 m、旋转增量绝对值 ≤0.0001 rad 时认为收敛；最多 80 次迭代。

在最终位姿下重新计算最近邻与门限内有效对应，而非直接使用上一次迭代中产生的对应。

### 4.3 质量与接受条件

- 匹配数 M：最终位姿下门限内的源点对应数。
- 重叠率：M/N_j，分母 N_j 为新帧 j 的全部有效源点数。
- RMSE：sqrt(sum(d_k²)/M)，d_k 为最终门限内最近邻距离，单位 m；M=0 时残差未定义，不记作零。
- 接受条件：已收敛、M≥50、重叠率≥0.50、RMSE≤0.12 m 四项同时满足，否则保留拒绝原因。

上述数值属于教学实验自行设定的筛选规则，并非教师规定值或实际定位精度的真值标准。基准组的最近邻距离门限为 0.30 m，与选帧位移门限虽数值相同，但含义不同。

### 4.4 基准结果和取舍

| 项目 | 结果 |
|---|---:|
| 关键帧 | 40 |
| 相邻候选 | 40−1=39 |
| 基准 ACCEPT | 39 |
| 基准 REJECT | 0 |

[基准约束表](task3/baseline/constraints.csv) 为每对相邻帧保留一行，记录两端编号及扫描/里程计纳秒戳、j_to_i 方向、初值、最终相对 x/y/偏航、迭代数、收敛状态、匹配数、重叠率、RMSE、决策及原因。相对平移单位 m，偏航单位 rad。

### 4.5 单变量复测

选择首个相邻帧对 R0003 ← R0086 作固定对照。基准使用 0.30 m，复测只将**最近邻匹配距离门限**减小到 0.15 m；原始扫描、关键帧、里程计初值、迭代与质量接受规则全部不变。目的在于观察更严格的距离筛选对对应数量与残差的影响。

同一帧对的里程计初值为 (0.302622 m, 0.000069 m, 0.000227 rad)。

| 指标 | 0.30 m 基准 | 0.15 m 复测 |
|---|---:|---:|
| 初始对应数 | 526 | 508 |
| 最终对应数 | 528 | 512 |
| 最终重叠率 | 97.5970% | 94.6396% |
| 最终 RMSE (m) | 0.053065 | 0.036350 |
| 相对 x (m) | 0.304535 | 0.306152 |
| 相对 y (m) | 0.035303 | 0.027436 |
| 相对 yaw (rad) | −0.000593 | −0.000618 |
| 迭代数 | 13 | 13 |
| 决策 | ACCEPT | ACCEPT |
| 全部 39 对中 ACCEPT 数 | 39 | 39 |

![图 2：基准门限下，里程计初值与 ICP 最终位姿叠合](task3/baseline/first_pair_overlay.svg)

![图 3：复测门限下，同一对扫描的初值与最终位姿叠合](task3/retest/first_pair_overlay.svg)

两图均为蓝色旧帧、橙色新帧变换到旧帧参考系，使用一致的坐标范围与等比例坐标轴，便于对照。初值已较好，最终位姿调整相对总视野很小，图形变化不明显，需结合数值分析。

复测匹配数由 528 减至 512，重叠率下降约 2.96 个百分点，RMSE 从约 5.31 cm 降至 3.64 cm。因为有效对应集合也改变，较小 RMSE 只说明该门限下留下的对应残差较小，不能直接判定实际位姿更准确。两组均达到自定质量条件，39 个候选均通过。将基准结果作为 Week 6 的统一输入；0.15 m 结果独立保留用于对照，不混合两组边。

复测详表：[threshold_comparison.csv](task3/threshold_comparison.csv)、[复测候选表](task3/retest/constraints.csv)、[复测有效边](task3/retest/accepted_edges.csv)。

### 4.6 人为异常初值与拒绝机制

由于正常相邻帧的所有基准约束均通过，另外复制首个相邻帧对的初值，在副本 x、y 平移量分别增加 100 m，故意构造非真实的大偏移。仍使用基准门限和原质量规则，不更改源扫描、里程计原始记录或正常基准结果。

异常测试对应数 0、重叠率 0、RMSE 未定义、未收敛，结果为 REJECT。日志标明 ARTIFICIAL_INITIAL_PLUS_100M_XY，并记录 INSUFFICIENT_CORRESPONDENCES、LOW_MATCH_COUNT、LOW_OVERLAP、HIGH_OR_UNDEFINED_RMSE。异常记录单独保存在 [constraint.csv](task3/artificial_test/constraint.csv)，不得混入正常的有效边。

### 4.7 Week 6 接口

下一周的指定约束输入为 [task3/baseline/accepted_edges.csv](task3/baseline/accepted_edges.csv)，节点来源为 [task2/real_keyframes.csv](task2/real_keyframes.csv)。本次基准表共有 39 条有效边。保留全候选表，以后若出现拒绝边，可凭原扫描号、纳秒戳和失败原因定位断开位置，而不将拒绝边强行加入位姿图。

## 五、调试记录与局限性

1. 初次在默认清华镜像安装 rosbags 时，pip 返回未找到匹配发行版；改用 PyPI 官方索引后成功安装。
2. 通用 bag 读取途径加载 ROS2 SQLite 相关依赖时遭 Windows 安全保护拦截。未关闭安全保护，改用 ROS1 专用读取器，避免不需要的 ROS2 读取途径。并非证明被阻止文件存在恶意。
3. ROS1 预定义类型库缺少实际 TFMessage 类型时出现 KeyError；最终按录包内的消息定义注册类型，成功读取扫描、里程计和 TF。
4. 模拟投影用于验证基础坐标关系，不代表实车环境。本次对实车完整扫描采用扫描时刻的安装变换，而非逐束运动畸变补偿；二维 ICP 未进行退化方向、闭环和全局优化验证。所有接受结果仅说明本次定义的局部质量检查通过，没有独立真值可证明绝对位姿误差。
5. 根据王老师最新说明，采集人和场地无需填写。经实际数据核查，有效扫描时段为录包相对时间0.243–58.109 s，回访重点观察时段为0–10 s和49–58.2 s。

## 六、项目结构与复现方式

### 6.1 本地目录

在 Windows 桌面建立两个同级目录：`week5`（提交内容）及 `week5_data`（共享原始数据和本地虚拟环境，不上传）。

```text
Desktop/
├─ week5_data/
│  ├─ week5_laser.bag
│  └─ venv/
└─ week5/
   ├─ keyframes.csv
   ├─ projection.py
   ├─ draw_projection.py
   ├─ projection_check.csv
   ├─ inspect_bag.py          （早期调试版本）
   ├─ inspect_ros1.py         （早期调试版本）
   ├─ inspect_ros1_v2.py       （正式运行版本）
   ├─ bag_inspection.txt
   ├─ process_real_scans.py
   ├─ icp_constraints.py
   ├─ images/beam_projection.svg
   ├─ task2/
   │  ├─ real_frame_log.csv
   │  ├─ real_keyframes.csv
   │  ├─ real_scan_points.csv
   │  ├─ extrinsics.csv
   │  └─ task2_summary.txt
   ├─ task3/
   │  ├─ baseline/
   │  │  ├─ constraints.csv
   │  │  ├─ accepted_edges.csv
   │  │  └─ first_pair_overlay.svg
   │  ├─ retest/              （同名三份输出）
   │  ├─ artificial_test/constraint.csv
   │  ├─ threshold_comparison.csv
   │  └─ task3_summary.txt
   ├─ team_luokaien_week5_draft.md
   └─ team_luokaien_week5_final.md
```

### 6.2 运行说明

环境：Windows、VS Code、Python 3.14，本机安装 rosbags 0.11.11、NumPy 2.5.5；必要的门限与迭代配置记录在源码顶部。以下命令从 week5 项目目录的 PowerShell 运行；已有虚拟环境时无需重新创建或安装。

```powershell
python -m venv ..\week5_data\venv
..\week5_data\venv\Scripts\python.exe -m pip install rosbags==0.11.11 numpy==2.5.5 -i https://pypi.org/simple
python projection.py
python draw_projection.py
..\week5_data\venv\Scripts\python.exe inspect_ros1_v2.py
..\week5_data\venv\Scripts\python.exe process_real_scans.py
..\week5_data\venv\Scripts\python.exe icp_constraints.py
```

前两个读取脚本早期版本仅保留调试记录，不作为正式复现步骤。

运行后核查：

```powershell
Get-Content task2\task2_summary.txt
Get-Content task3\task3_summary.txt
Start-Process images\beam_projection.svg
Start-Process task3\baseline\first_pair_overlay.svg
Start-Process task3\retest\first_pair_overlay.svg
```

自查预期：任务 1 的 9 束均 PASS；任务 2 共 582 条扫描、40 关键帧、20620 有效束；任务 3 两组均为 39 条相邻候选、39 条 ACCEPT，另有独立的人为异常 REJECT。图表与程序输出均以项目相对路径组织。

### 6.3 提交说明

1. 在个人 GitHub 仓库的 Week5/ 目录上传完整源码、运行说明、实验结果、日志、截图及报告。
2. 将同一份作业上传到第2组公共仓库的 Week5/ 目录，建立个人专属文件夹。
3. 原始录包及 Python 虚拟环境不上传。
4. B组通道与行驶轨迹核对证据图、对应时间及判断另行提交组长汇总。

B组证据图可通过以下命令重新生成：`python group_b_trajectory.py`。

## 七、实训总结

本周将上周离散的位姿和三束测距扩展到实车完整扫描，建立了“原始时间戳配对—有效束筛选—安装坐标变换—关键帧筛选—相邻 ICP—质量检验”的处理链。最重要的收获是：不同参考系的测量必须先统一转换方向，匹配质量需要保留明确分母、单位和失败理由。对照实验也说明残差下降可能来自有效匹配集合改变，而不等价于全局定位精度提高。

后续将使用基准有效边和关键帧节点建立教学位姿图，同时保留原始观测与异常检查记录，便于分析局部约束及后续优化的效果。
