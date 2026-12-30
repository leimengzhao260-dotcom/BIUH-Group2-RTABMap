# Week5：从关键帧到相邻扫描约束

[个人 GitHub 仓库 Week5 作业目录](https://github.com/shanyunlai123/work_2023010104/tree/main/Week5)

姓名：单运来　学号：2023010104　组别：第2组　协作分组：C组　周次：Week5　状态：draft

## 1. 实验目标与输入

本周依据用户提供的正式《Week5任务要求.md》完成三束房间投影、真实全扫描处理、相邻帧 ICP 配准和 C 组起点证据。Week4 输入沿用本人已验证的 0.30 m 档完整 `keyframes.csv`、6.00 m × 4.00 m 房间和路线，不修改 Week4。Task1 输入在本交付中只读复制为 `code/data/week4_keyframes.csv`，房间图为 `imgs/week4_room_route.png`。

Task2/3 使用用户提供的 `项目2_Week5.zip` 中真实 ROS bag `week5_laser.bag`，不是模拟数据。原始包约 1.89 MB，ROS bag v2 / LZ4，录包记录起点为 2026-12-16 11:07:52.883329（北京时间），时长约 58.17 s。原始 bag 不上传；本地放置路径为项目根目录 `Week05/Task02/input_private/week5_laser.bag`。采集人和场地没有出现在文件元数据或随包说明中，未自行推断。

实测环境：Ubuntu 20.04、Python 3.8.10、ROS Noetic、NumPy 1.17.4、Matplotlib 3.1.2。代码没有使用 ROS 在线节点或 Gazebo；提取脚本需要 ROS Noetic 的 `rosbag` Python 模块。Windows 未实际运行，故不声称跨平台通过。

## 2. Task 1：三束测距投影

从 Week4 五条关键帧原行读取位置、车头偏航和三束距离。相对束角为左 `+90°`、前 `0°`、右 `−90°`。世界角 `θ = radians(yaw_deg) + radians(relative_deg)`，端点为 `(x + r cos θ, y + r sin θ)`。房间采用 Week4 原点和坐标约定：西南角 `(0,0)`，东向为 `+x`、北向为 `+y`，固定墙 `x=0/6`、`y=0/4`。

逐束按射线正向交点的最小非负距离确定首个墙面，并记录端点、目标墙、沿墙方向范围及端点到墙的绝对偏差。检查表共 15 行，等于 5 个关键帧 × 3 束，最大墙距偏差为 0.000000000 m，15 个命中点均落在目标墙段内。

手算核对：转弯前 S001 位于 `(1.10,1.20)`、yaw `0°`，左束世界角为 `90°`，射线指向北墙 `y=4`，距离 `4−1.20=2.80 m`。转弯后 S009 位于 `(1.60,1.50)`、yaw `90°`，左束世界角为 `180°`，改为指向西墙 `x=0`，距离 `1.60−0=1.60 m`。这说明“左束”随车头旋转，不固定指向房间某一方向。

![Week4 房间尺寸、原点和路线](../imgs/week4_room_route.png)

![Week4 五个关键帧的三束射线与墙面命中点](../imgs/task1_three_beam_projection.png)

逐束行级记录：[task1_beam_check.csv](../code/results/task1_beam_check.csv)；输入关键帧：[week4_keyframes.csv](../code/data/week4_keyframes.csv)。

## 3. Task 2：真实 bag 的全扫描处理

### 3.1 Topic、时间与 TF 审核

| Topic | ROS 消息类型 | 数量 | 关键帧数据中的帧名/关系 |
| --- | --- | ---: | --- |
| `/scan` | `sensor_msgs/LaserScan` | 582 | `laser_frame` |
| `/odom` | `nav_msgs/Odometry` | 5,540 | `odom` → `base_link`，位姿取 `pose.pose` |
| `/tf` | `tf2_msgs/TFMessage` | 7,568 条 transform | `map` → `odom`、`odom` → `base_link`、`base_link` → `laser_frame` |
| `/tf_static` | `tf2_msgs/TFMessage` | 3 条 transform | `base_link` → `ul_link`、`imu_link`、`ascamera_hp60c_ln_1` |

`base_link → laser_frame` 在本包实际发布于动态 `/tf`，不是 `/tf_static`：1,446 条，时间范围覆盖大部分扫描。其平移为 `(0.19,0,0.25) m`，偏航 `0.06 rad`；实际四元数 `qx=qy=0`、`qz=0.0299955002025`、`qw=0.999550033749`。静态 TF 没有雷达边，不能把它误当静态外参。每帧在 `/scan` header 时间戳上以相邻动态 TF 做 xyz 线性插值和 yaw 最短角插值；无前后包围变换就拒绝。完整静态及动态原始变换均另存，便于复查。

扫描头字段为 `angle_min=-3.1415927410125732 rad`、`angle_increment=0.006289474666118622 rad`、`range_min=0.0010000000475 m`、`range_max=64.0 m`、每帧 1000 束。束角严格按原始 0 起始束号 `angle_min + beam_index × angle_increment` 计算。NaN、Inf 和量程之外值标无效；两个量程端点均包含。每个保留扫描文件都保留 0–999 全部束号、角度、原始距离、合法标记和转换后的车体系坐标。

### 3.2 时间匹配、筛选及实际记录

里程计按 header 时间戳排序。每帧用扫描 header 原戳选绝对差最小的 odom；同距按时间戳较早者优先。`|Δt|≤100 ms` 才通过。之后首个可用扫描保留，再与最后保留帧比较平面位移，达到 0.30 m（比较容差 1e−12 m）才更新参照。取舍审计表覆盖全部 582 帧，保存扫描/里程计双纳秒戳、毫秒时差、位姿、外参状态、合法束数、结论和原因。

- 全包：582 帧扫描、5,540 帧 odom；40 帧保留、542 帧拒绝。拒绝原因为 2 帧在扫描时刻没有可插值的 `base_link → laser_frame`，其余 540 帧距最后保留帧不足 0.30 m。
- 582 帧均找到最近 odom，时差范围为 0.013561–69.722770 ms；没有配对时差超过 100 ms。比较使用 `|Δt|≤100 ms`，平面关键帧边界用 `distance ≥0.30−1e−12 m` 处理十进制浮点边界。
- **录包起点与 0–10 s：** bag 最早 record stamp 为 11:07:52.883329；首个 `/scan` header stamp 为 11:07:52.815484（比记录起点早约 67.85 ms），该消息写入 bag 的 record stamp 在起点后约 38.51 ms。为使扫描窗口不受写盘延迟影响，0 秒按首个 scan header 定义。窗口含 101 帧，最后一帧 9.993575 s，累计 54,364 个合法量程。前两帧因动态雷达 TF 尚未覆盖而拒绝，随后数据连续可用。
- **49–58.2 s：** 91 帧，扫描时间范围 49.072249–58.066945 s，累计 50,023 个合法量程；保留 3 帧，其他帧均因距上一个保留位置小于 0.30 m 而跳过。

![C组：真实录包起点与首个 0–10 秒窗口](../imgs/c_group_start_0_10s.png)

逐帧审计：[scan_audit.csv](../code/data/scan_audit.csv)；保留关键帧和完整原束：[keyframes.csv](../code/data/keyframes.csv)、[scans/](../code/data/scans/)；所有 odom：[odom_all.csv](../code/data/odom_all.csv)；扫描时刻外参：[extrinsics_at_scans.csv](../code/data/extrinsics_at_scans.csv)；原始动态雷达 TF：[laser_tf_all.csv](../code/data/laser_tf_all.csv)；静态 TF：[tf_static.csv](../code/data/tf_static.csv)。

手算复核 B0003 的 500 号束：`angle = −3.1415927410125732 + 500×0.006289474666118622 = 0.003144592047 rad`，距离为 `4.474999905 m`。雷达到车体 yaw `0.06 rad`，原点平移 `(0.19,0)m`：

```text
x_base = 0.19 + r cos(0.06 + angle) = 4.656081421 m
y_base =      r sin(0.06 + angle) = 0.282384300 m
```

与 `scans/B0003.csv` 的计算结果 `(4.656081420, 0.282384300) m` 相差小于 1 nm（输出小数舍入）。

## 4. Task 3：相邻关键帧 ICP 与约束

对按时间保留的 40 帧依次配对，候选数为 `40−1=39`。统一估计 `T_i_j`，将新帧 j 点变换到旧帧 i。odom 初值为 `inverse(T_odom_base_i) × T_odom_base_j`。每轮对变换后的 j 点在 i 点云中做网格加速最近邻查找，只保留距离不超过 0.50 m 的对应；用对应点中心化后的 SVD 求平面刚体增量并左乘当前变换。

收敛条件：单轮平移增量 `<1e−5 m` 且角增量 `<1e−5 rad`；最多 80 轮。最终位姿下重新计算最近邻。重叠比例定义为有效对应数 / 新帧 j 的合法点数（每个 j 点最多贡献一个对应），RMSE 为有效对应欧氏距离平方均值的平方根，单位 m。接受条件为收敛、对应数 `≥30`、重叠比例 `≥0.20`、RMSE `≤0.18 m`；否则逐条记录原因。

基准 0.50 m 门限结果：39 条候选全部接受、0 条拒绝；单边有效对应数 385–574，重叠比例 0.864516–1.000000，RMSE 0.030784–0.098392 m，迭代 5–24 次（平均 11.85）。约束表每一候选一行；Week6 专用文件仅存通过边：[accepted_edges_week6.csv](../code/results/baseline/accepted_edges_week6.csv)。

![相邻帧：odom 初值与 ICP 配准叠合](../imgs/icp_initial_vs_registered.png)

### 单变量门限复测

只把最近邻距离门限从 0.50 m 改为 0.30 m，其他数据、初值、算法和接受条件不变。39 条仍全部接受；有效对应总数由 19,375 降到 19,199，平均重叠率从 0.964174 降到 0.955136，平均 RMSE 从 0.063133 降到 0.051939 m，最大迭代数从 24 增到 25。门限收紧后较远的对应被筛掉，RMSE 降低，但保留对应数也降低；边结论未变化。复测结果按目录独立保存，图中并列展示首、中、末三对代表性约束；39 对完整指标和逐对结论均在前后结果 CSV 中。

![只改最近邻门限后的配准叠合复测](../imgs/icp_gate_retest.png)

完整前后表：[基准约束](../code/results/baseline/constraints.csv)、[0.30 m 复测约束](../code/results/retest/constraints.csv)、[复测通过边](../code/results/retest/accepted_edges_week6.csv)。

原始 39 条均通过后，另对首对约束的初值副本人为增加 `+10.0 m` x 平移，原始初值及数据文件不改。扰动副本 ICP 有 41 个对应并收敛，但 RMSE 为 0.225402026 m，超过 0.18 m 接受上限，因此拒绝。此项只验证拒绝逻辑，不计入真实候选边：[人为扰动记录](../code/results/perturbed_init_rejection.csv)。

## 5. C组独立交接材料

给组长的单独说明位于本地 `Week05/C组协作/C组核对说明.md`，真实计算证据图为 `Week05/C组协作/录包起点与0-10秒证据.png`；同图也在本报告的相对路径 `../imgs/c_group_start_0_10s.png`。判断是：录包开头已出现连续扫描与里程计，前两帧因动态雷达 TF 尚未出现而跳过，之后可形成有效关键帧。

## 6. 复现、调整和验证

在 `code/` 目录按 [README.md](../code/README.md) 运行。提取真实 bag 需 ROS Noetic；只用已提取数据运行 ICP 和单元测试无需 ROS master。Python 脚本未依赖 SciPy。单位均明确写在 CSV 列名中，输入 bag 未混入交付 ZIP 或任一 GitHub 目录。

本轮排查中，第一次绘图遇到无显示器 Tk 后端；改为 Matplotlib `Agg` 后可正常生成。最初终端配色短写 `#222` 不受当前旧 Matplotlib 识别，修正为 `#222222` 后通过。束角专项测试首轮误用理想 `−π` 而非 bag 的原始 `angle_min`，发现约 `8.74e−8 rad` 差值后改为验证原始消息字段，复测通过。修正后重新生成取舍和配准输出；最终 15/15 项测试通过，覆盖最近邻平局取早、100 ms 边界及超限、量程端点和非有限值、TF 最短角插值与缺失、原始束角、三束投影、坐标刚体变换、SVD、ICP 收敛、精确 0.30 m 位移边界、扰动拒绝以及候选数核验。真实约束表有 39 行，与 40 个关键帧符合 `N−1`。

## 7. 文件索引与状态

- 程序、运行说明、数据、两组配准结果和 14 项测试均在 `../code/`。
- 可视化图片集中在 `../imgs/`，本报告均使用相对路径。
- 原 bag 未上传；可复现其提取过程时需从组内共享渠道取得 `week5_laser.bag` 并放入本地 `Week05/Task02/input_private/`。
- 采集人、实车场地未提供；Windows 环境未实测；其余列出的实验结果均由归档输入实际运行生成。

本报告按 Final 质量完成，状态保持 `draft`。Final 版本等待本人明确提交指令。
