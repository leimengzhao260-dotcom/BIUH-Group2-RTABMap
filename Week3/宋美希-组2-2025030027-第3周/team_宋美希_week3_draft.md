# Week 3 实验报告（草稿）：ROS 服务、TF、RViz 与四轮车仿真

**GitHub 目录导航：** [第 2 组 Week3](https://github.com/leimengzhao260-dotcom/BIUH-Group2-RTABMap/tree/main/Week3) · [宋美希 · Week 3 提交目录](https://github.com/leimengzhao260-dotcom/BIUH-Group2-RTABMap/tree/main/Week3/%E5%AE%8B%E7%BE%8E%E5%B8%8C-%E7%BB%842-2025030027-%E7%AC%AC3%E5%91%A8)

**材料直达：** [截图](images/) · [TF 树 PDF](frames.pdf) · [服务定义](srv/) · [Python 源码](scripts/) · [启动及 RViz 配置](launch/) · [车模](urdf/) · [仿真场景](worlds/) · [实录 bag](bags/)

**宋美希｜第 2 组｜2025030027**
**项目**：基于小车的 RTAB-Map 建图与自主导航
**任务依据**：《Week3任务要求.pdf》（共 5 页）
**实测环境**：VirtualBox 虚拟机 Ubuntu 20.04.6 LTS，ROS 1 Noetic，Python 3.8.10，Gazebo Classic 11.15.1；沿用 Week 2 的 `~/catkin_ws` 里的 `beginner_tutorials` 包。
**实测日期**：2026-12-18（任务 1–3、保存场景）、2026-12-22（任务 4 录制与回放）。

## 任务一：ROS 服务

在 [srv/AddTwoInts.srv](srv/AddTwoInts.srv) 里定义请求 `int64 a`、`int64 b` 和响应 `int64 sum`。在 [CMakeLists.txt](CMakeLists.txt) 里加 `add_service_files`、`generate_messages`、`message_runtime`，在 [package.xml](package.xml) 里加 `message_generation`（编译）和 `message_runtime`（运行），`catkin_make` 通过，`rossrv show beginner_tutorials/AddTwoInts` 能看到三个字段。

![编译和服务类型](images/01a_build.png)

- **谁发送**：客户端 [add_two_ints_client.py](scripts/add_two_ints_client.py) 从命令行读两个整数，用 `ServiceProxy` 调用 `/add_two_ints`，把 `a`、`b` 发给服务端。
- **谁计算**：服务端 [add_two_ints_server.py](scripts/add_two_ints_server.py) 的回调函数里算 `req.a + req.b`。
- **谁返回**：服务端把结果放进 `AddTwoIntsResponse` 返回，客户端收到后打印 `sum`；服务端 `rospy.spin()` 保持运行，可以连续处理多次请求。`roscore` 只负责注册和牵线。

```bash
roscore
rosrun beginner_tutorials add_two_ints_server.py
rosservice type /add_two_ints
rosrun beginner_tutorials add_two_ints_client.py 12 30
rosrun beginner_tutorials add_two_ints_client.py -8 3
```

![服务运行截图](images/01_ros_service.png)

| 测试 | 结果 |
| --- | --- |
| `rosservice type /add_two_ints` | `beginner_tutorials/AddTwoInts` |
| 客户端 `12 30` | `收到响应: sum=42` |
| 客户端 `-8 3` | `收到响应: sum=-5` |

服务端日志同时打印 `收到请求: a=12, b=30 -> 计算 sum=42 并返回` 和 `a=-8, b=3 -> 计算 sum=-5 并返回`。

## 任务二：三维 TF 树

### 动态边

[scripts/pose_to_tf.py](scripts/pose_to_tf.py) 订阅 `/turtle1/pose`，第一帧的 X、Y 记作原点（实测 `x0=5.5444, y0=5.5444`），之后每帧发布 `odom → base_link`：平移 `(x−x0, y−y0, 0)`，旋转为绕 Z 轴转 `theta` 的四元数 `(0, 0, sin(θ/2), cos(θ/2))`，时间戳取 `rospy.Time.now()`。

### 静态边

[launch/tf_static.launch](launch/tf_static.launch) 用 `static_transform_publisher` 发布四条静态变换（四元数顺序 x, y, z, w）：

| 父 → 子 | 平移 (m) | 旋转 | 说明 |
| --- | --- | --- | --- |
| `base_link → laser` | (0.12, 0, 0.24) | (0, 0, 0, 1) | 自选：前方 0.12 m、上方 0.24 m 的激光雷达 |
| `base_link → imu_link` | (0, 0, 0.08) | (0, 0, 0, 1) | 自选：车体中心正上方 0.08 m 的 IMU |
| `base_link → camera_link` | (0.20, 0, 0.30) | (0, 0, 0, 1) | 题目要求：前方 0.20 m、上方 0.30 m，姿态同车体 |
| `camera_link → camera_optical_frame` | (0, 0, 0) | (−0.5, 0.5, −0.5, 0.5) | REP 103 光学坐标系 |

坐标轴方向：`base_link` 为 X 前、Y 左、Z 上；`laser`、`imu_link`、`camera_link` 与车体同向；`camera_optical_frame` 按 REP 103 为 Z 前（光轴）、X 右、Y 下，相对 `camera_link` 的 RPY 是 (−90°, 0, −90°)。

### 读数

```bash
rosparam set /use_sim_time false
rosrun turtlesim turtlesim_node
rosrun beginner_tutorials pose_to_tf.py
roslaunch ~/catkin_ws/src/beginner_tutorials/launch/tf_static.launch
rosrun tf tf_echo odom base_link            # 运动前
rostopic pub -1 /turtle1/cmd_vel geometry_msgs/Twist '{linear: {x: 1.5}, angular: {z: 0.0}}'; sleep 2; rostopic pub -1 /turtle1/cmd_vel geometry_msgs/Twist '{}'
rostopic pub -1 /turtle1/cmd_vel geometry_msgs/Twist '{linear: {x: 0.0}, angular: {z: 1.0}}'; sleep 1.2; rostopic pub -1 /turtle1/cmd_vel geometry_msgs/Twist '{}'
rosrun tf tf_echo odom base_link            # 运动后
rosrun tf tf_echo odom camera_optical_frame
rosrun tf tf_echo base_link camera_link
rosrun tf tf_echo camera_link camera_optical_frame
rosrun tf tf_echo base_link laser
rosrun tf tf_echo base_link imu_link
rosrun tf2_tools view_frames.py
```

另用键盘控制节点 `rosrun turtlesim turtle_teleop_key` 的方向键复测键控（按键由脚本送出，不是手工按键）：按 ↑ 后 `odom → base_link` 平移到 (2.016, 0.000)，再按 ← 后偏航 2.016 rad（115.508°）。

![键盘控制节点实测](images/02h_teleop_key.png)

| 读数 | 运动前 | 运动后 |
| --- | --- | --- |
| `odom → base_link` 平移 (m) | (0, 0, 0) | (1.464, 0.000, 0.000) |
| `odom → base_link` 偏航 | 0° | 55.921°（0.976 rad，四元数 (0, 0, 0.469, 0.883)） |
| `odom → camera_optical_frame` 平移 (m) | — | (1.576, 0.166, 0.300)，RPY (−90°, 0°, −34.079°) |

![运动前](images/02b_tf_before.png)
![运动后 odom → base_link](images/02c_tf_after_base.png)
![odom → camera_optical_frame](images/02d_tf_after_camera.png)
![camera_link → camera_optical_frame](images/02e_tf_after_optical_camera.png)
![base_link → laser](images/02f_tf_after_laser.png)
![base_link → imu_link](images/02g_tf_after_imu.png)

直接父子关系实测：`base_link → camera_link` 平移 (0.200, 0.000, 0.300)、旋转 0；`camera_link → camera_optical_frame` 平移 0、RPY (−90°, 0°, −90°)；`base_link → laser` (0.120, 0.000, 0.240)；`base_link → imu_link` (0.000, 0.000, 0.080)。

### frames.pdf

![TF 树](images/02a_tf_tree.png)

[frames.pdf](frames.pdf) 以 `odom` 为根：`odom → base_link` 由 `/pose_to_tf` 动态发布（约 29.5 Hz）；`base_link` 下挂 `laser`、`imu_link`、`camera_link` 三条静态边（`/laser_tf`、`/imu_tf`、`/camera_tf`，10000 Hz），`camera_link` 下再挂 `camera_optical_frame`（`/camera_optical_tf`）。每个子坐标系只有一个父级，没有断链。

### 哪些变、哪些不变

- **变**：`odom → base_link`，以及 `odom` 到各传感器的变换（相机、雷达、IMU 相对 odom 的位置和方向都随车体动）。
- **不变**：`base_link → laser`、`base_link → imu_link`、`base_link → camera_link`、`camera_link → camera_optical_frame`，它们是安装常数。

## 任务三：RViz 参考系

保留任务二的 TF，在 RViz 里加 Grid、TF 和一个 Axes 显示（`Camera Axes`，Reference Frame 设为 `camera_link`）。先加载 [odom.rviz](launch/rviz/odom.rviz)（Fixed Frame = `odom`），再加载 [base_link.rviz](launch/rviz/base_link.rviz)（Fixed Frame = `base_link`）。

![Fixed Frame = odom](images/03_rviz_odom.png)

![Fixed Frame = base_link](images/03_rviz_base_link.png)

- **图 1 Fixed Frame = `odom`**：观察基准是不动的 odom。`odom` 标签在网格远端，`base_link` 和相机坐标轴在乌龟当前位置（画面左下）。
- **图 2 Fixed Frame = `base_link`**：观察基准换成车体。`base_link` 和相机等坐标轴聚在中间不动，`odom` 被甩到右下角。
- **Camera Axes 的 Reference Frame** 两张图都是 `camera_link`，画的是相机自己的坐标轴（X 右、Y 下、Z 前）。
- **为什么相机相对车体不变**：`base_link → camera_link` 是静态变换，固定在车体前方 0.20 m、上方 0.30 m，不随运动改变；切换 Fixed Frame 只是换观察基准，不改变 TF 数值。所以在 `base_link` 基准下相机始终在同一个安装位置；在 `odom` 基准下相机跟着车体动。

## 任务四：Gazebo 与 rosbag

### 场景与车模

在 Gazebo Classic 11 里把空场景保存为 [worlds/week3.world](worlds/week3.world)，再用 [launch/gazebo_week3.launch](launch/gazebo_week3.launch) 的 `world_name` 参数重载并生成车模：

```bash
roslaunch beginner_tutorials gazebo_week3.launch world_name:=$HOME/catkin_ws/src/beginner_tutorials/worlds/week3.world
```

[urdf/week3_four_wheels.urdf](urdf/week3_four_wheels.urdf)：底盘 `base_link` 是 0.48 × 0.34 × 0.10 m 的长方体（3.0 kg），四个圆柱轮半径 0.08 m、宽 0.04 m（各 0.3 kg），每个 link 都有 visual、collision 和惯性；四个车轮关节都是 `continuous`，转轴 `0 1 0`。插件 `libgazebo_ros_skid_steer_drive.so` 接管四个轮关节，订阅 `/cmd_vel`，发布 `/odom` 和 `odom → base_link` 的 TF。

![Gazebo 中的四轮车](images/04a_gazebo.png)

### 控制与录制

用 `rosrun teleop_twist_keyboard teleop_twist_keyboard.py` 键盘控制（按键由脚本送出：`i` 前进 0.5 m/s、`,` 后退 −0.5 m/s、`k` 停、`j` 左转 1.0 rad/s、`l` 右转 −1.0 rad/s，顺序 `i k , k j k i k l k i k`，共 12 次），同时：

```bash
rosbag record -O ~/w3out/bag/week3_trajectory.bag /cmd_vel /odom /tf
```

没有录 `/tf_static`，因为车模没有静态 TF 发布节点，录制时也没有别的节点在发 `/tf_static`。

![rosbag info](images/04b_rosbag_info.png)

| 话题 | 消息数 | 类型 | 内容 |
| --- | --- | --- | --- |
| `/cmd_vel` | 12 | `geometry_msgs/Twist` | 键盘发出的线速度、角速度指令 |
| `/odom` | 3260 | `nav_msgs/Odometry` | 里程计位姿和速度（约 50 Hz） |
| `/tf` | 3264 | `tf2_msgs/TFMessage` | `odom → base_link` 的变换（约 50 Hz） |

bag 时长 1:05（65 s），共 6536 条消息，2.9 MB。因为录制时用仿真时间，起始时间显示为 1970-01-01 08:06:49（即仿真时间 409.64 s）。读包得到的轨迹：从 (−0.209, 0) 出发，先前进到 (1.073, 0)，倒车到 (−0.178, 0)，左转到偏航 2.046 rad，再前进到 (−0.678, 1.054)，右转到 1.312 rad，最后前进到 (−0.537, 1.983)，偏航 1.348 rad。

### 关闭 Gazebo 回放

关掉 Gazebo 后，在 RViz 里用 [replay.rviz](launch/rviz/replay.rviz)（Fixed Frame `odom`，Odometry 话题 `/odom`，Keep 200），设 `/use_sim_time true`，再 `rosbag play --clock`：

```bash
rosparam set /use_sim_time true
rosrun rviz rviz -d ~/catkin_ws/src/beginner_tutorials/launch/rviz/replay.rviz
rosbag play --clock ~/w3out/bag/week3_trajectory.bag
```

![关闭 Gazebo 后 RViz 回放](images/04c_rviz_replay.png)

红色箭头是保留的历史里程计位姿，可以看出“直行—后退—左转—直行—右转—直行”的轨迹。

**回放时钟从哪里来**：`/use_sim_time` 为 true 时节点用 `/clock` 话题的时间。跑 Gazebo 时实测：`rostopic info /clock` 的发布者是 `/gazebo`，`rostopic echo /clock/clock` 从 371.234 s 走到 371.243 s；关掉 Gazebo 后在干净的 Master 里回放，`/clock` 的唯一发布者是 `/play_…`，时钟从 456.434 s 走到 456.546 s。所以回放时钟由 `rosbag play --clock` 按 bag 里记录的时间戳发布，来自 bag 记录的仿真时间，不是 Gazebo，也不是系统时间。

![Gazebo 运行中的 /clock](images/04e_gazebo_clock.png)

![回放时的 /clock](images/04d_replay_clock.png)

## 排错记录（简）

1. 四轮车按 `j` 不转：轮子在转但车体不动，是车轮摩擦方向没指定（缺少 `fdir1`，侧向 `mu2` 太大）。给四个轮子加 `<fdir1>1 0 0</fdir1>`、`mu1=1.0`、`mu2=0.1` 后转向正常。
2. 录制中的 `.active` bag 没有索引，`rostopic echo -b` 读不了；停录后再读。
3. 虚拟机内存小，`gzclient` 很占 CPU，仿真实时率下降；录制时关掉 RViz，回放前先关 Gazebo。

## 验收对照

| 任务 | 交付物 |
| --- | --- |
| 1. ROS 服务 | `srv/AddTwoInts.srv`、`scripts/add_two_ints_server.py`、`scripts/add_two_ints_client.py`、`CMakeLists.txt`、`package.xml`、`images/01*.png` |
| 2. 三维 TF | `scripts/pose_to_tf.py`、`launch/tf_static.launch`、`frames.pdf`、`images/02*.png` |
| 3. RViz 参考系 | `launch/rviz/odom.rviz`、`launch/rviz/base_link.rviz`、`images/03_*.png` |
| 4. Gazebo / rosbag | `urdf/week3_four_wheels.urdf`、`worlds/week3.world`、`launch/gazebo_week3.launch`、`launch/rviz/replay.rviz`、`bags/week3_trajectory.bag`、`images/04*.png` |
