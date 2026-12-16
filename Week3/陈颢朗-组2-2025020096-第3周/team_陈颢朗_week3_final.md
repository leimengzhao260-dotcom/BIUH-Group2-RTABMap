# Week3 实验报告

[组库个人目录](https://github.com/leimengzhao260-dotcom/BIUH-Group2-RTABMap/tree/main/Week3/%E9%99%88%E9%A2%A2%E6%9C%97-%E7%BB%842-2025020096-%E7%AC%AC3%E5%91%A8) · [个人仓库目录](https://github.com/chl0412/week3/tree/main/Week3/%E9%99%88%E9%A2%A2%E6%9C%97-%E7%BB%842-2025020096-%E7%AC%AC3%E5%91%A8)

**陈颢朗　｜　组 2　｜　2025020096**

[服务定义](./srv/AddTwoInts.srv) · [TF 树](./frames.pdf) · [四轮车模型](./urdf/week3.urdf.xacro) · [Gazebo 场景](./worlds/week3.world) · [运动录包](./bags/week3.bag)

## 1. 本周任务

本周用两组实验观察机器人运动。第一组让小乌龟代替车体，比较相机在里程计坐标系和车体坐标系下的位姿。第二组在 Gazebo 中驾驶四轮车，关闭仿真后仅靠录制的话题重现运动。

| 实验 | 验证结果 |
| --- | --- |
| Python 求和服务 | 同一服务端连续处理正数、负数和零，拒绝超出 int64 范围的和 |
| 三维 TF 树 | 6 个坐标系、5 条边，车体运动前后 4 组安装变换不变 |
| RViz 参考系对比 | 车体转过 115.508° 后，相机仍在车体前方 0.20 m、上方 0.30 m |
| Gazebo 录制与回放 | 录制 19.04 s，共 2,100 条消息。关闭 Gazebo 后独立回放两次 |

## 2. 实现过程

### 2.1 环境与构建

实训环境为 macOS 上的 UTM 虚拟机，系统为 Ubuntu 20.04.6 LTS（ARM64），使用 ROS 1 Noetic、Python 3.8.10、RViz 1.14.26 和 Gazebo Classic 11.15.1。

从 `~/Week2/code/catkin_ws/src/beginner_tutorials` 复制原包到 `~/Week3_lab/catkin_ws/src/`，在副本上增加服务、TF 和仿真文件。保留原有 `talker.py`、`listener.py` 及其安装规则。包含本报告的个人作业目录就是一个 Catkin 功能包，已在另一空工作空间单独编译并执行 `catkin_make install`。

**从提交目录复现。** 在已安装 Noetic 及相应依赖的 Ubuntu 中，先进入包含 `package.xml` 和 `CMakeLists.txt` 的个人作业目录，再执行以下命令。这里用新目录避免与上周同名包冲突。

```bash
source /opt/ros/noetic/setup.bash
mkdir -p ~/week3_ws/src/beginner_tutorials
cp -a . ~/week3_ws/src/beginner_tutorials/
cd ~/week3_ws
chmod +x src/beginner_tutorials/scripts/*.py
catkin_make -j2
source devel/setup.bash
rosversion -d
rospack find beginner_tutorials
```

新终端均先加载 `source ~/week3_ws/devel/setup.bash`。本机实训副本使用 `source ~/Week3_lab/env.sh`，其中还加载了下文提到的两个本地工具。`rosversion -d` 输出 `noetic`。单独开一个终端运行 `roscore`，四项实验共用这个 Master。

### 2.2 任务 1　两整数求和服务

[接口文件](./srv/AddTwoInts.srv) 的分隔线上方是请求，下方是响应。

```text
int64 a
int64 b
---
int64 sum
```

在 [package.xml](./package.xml) 中声明构建依赖 `message_generation` 和运行依赖 `message_runtime`，在 [CMakeLists.txt](./CMakeLists.txt) 中用 `add_service_files` 注册接口、`generate_messages` 生成类型，使用 `catkin_install_python` 安装节点。

[服务端](./scripts/add_two_ints_server.py) 注册服务名 `/add_two_ints`，用 `rospy.spin()` 等待后续请求。[客户端](./scripts/add_two_ints_client.py) 读取两个整数，等待服务就绪后调用代理。双方使用相同的服务类型 `beginner_tutorials/AddTwoInts`。**客户端发出请求，服务端回调计算并返回 sum，客户端打印响应。**

```bash
# 终端 A
rosrun beginner_tutorials add_two_ints_server.py

# 终端 B
rosservice type /add_two_ints
rossrv show beginner_tutorials/AddTwoInts
rosrun beginner_tutorials add_two_ints_client.py 37 5
rosrun beginner_tutorials add_two_ints_client.py -18 7
```

| 客户端输入 | 实际结果 |
| --- | --- |
| `37 5`、`-18 7` | 分别输出 `37 + 5 = 42`、`-18 + 7 = -11` |
| `abc 1`、`9223372036854775808 1` | 客户端分别拒绝非整数和超范围输入，退出码均为 2 |
| `9223372036854775807 1` | 两个参数各自合法，但和越界。服务端返回 `sum outside int64 range` |
| 随后发送 `0 0` | 输出 `0 + 0 = 0`，无需重启服务端 |

[服务端日志](./logs/service.txt) 还记录了两个 int64 边界值分别与 0 相加的结果。测试完成后用 Ctrl+C 停止服务端，保留 Master。

### 2.3 任务 2　用一个 Turtlesim 构建三维 TF 树

先切回系统时间。以下常驻命令分终端启动，仅运行一个 `turtlesim_node`。确认动态、静态 TF 均已发布后才按方向键。

```bash
rosparam set /use_sim_time false
rosrun turtlesim turtlesim_node
rosrun turtlesim turtle_teleop_key
rosrun beginner_tutorials pose_to_tf.py
roslaunch beginner_tutorials sensors.launch
```

[动态广播节点](./scripts/pose_to_tf.py) 订阅 `/turtle1/pose`。首帧只保存平面原点 `(x₀, y₀)`。后续平移为 `(x − x₀, y − y₀, 0)`，偏航直接采用当前 `θ`，四元数为 `(0, 0, sin(θ/2), cos(θ/2))`。每次回调都用 `rospy.Time.now()` 标记 `odom → base_link`。

[静态启动文件](./launch/sensors.launch) 使用四个 `tf2_ros/static_transform_publisher`。下表的平移以父系表示，四元数按 `(x, y, z, w)` 排列。

| 父坐标系 | 子坐标系 | 平移 (x, y, z) / m | 四元数 | 方向 |
| --- | --- | --- | --- | --- |
| `base_link` | `laser` | (0.12, 0, 0.18) | (0, 0, 0, 1) | 与车体同向 |
| `base_link` | `imu_link` | (−0.08, 0, 0.06) | (0, 0, 0, 1) | 与车体同向 |
| `base_link` | `camera_link` | (0.20, 0, 0.30) | (0, 0, 0, 1) | 与车体同向 |
| `camera_link` | `camera_optical_frame` | (0, 0, 0) | (−0.5, 0.5, −0.5, 0.5) | X 向右、Y 向下、Z 向前 |

雷达与 IMU 的位置是本次选定的安装值。按 [REP 103](https://github.com/ros-infrastructure/rep/blob/master/rep-0103.rst#suffix-frames)，车体 X 向前、Y 向左、Z 向上，因此光学系的三轴依次对应安装系的 −Y、−Z、+X。`tf_echo` 显示的光学四元数为 (0.5, −0.5, 0.5, −0.5)，四个分量同时变号所表示的旋转相同。

分别在起点和按下 ↑、←、↑ 并停车后查询以下变换。每次读取后用 Ctrl+C 结束查询。最后在可写目录运行 `view_frames.py`，生成 [frames.pdf](./frames.pdf)。

```bash
rosrun tf tf_echo odom base_link
rosrun tf tf_echo odom camera_optical_frame
rosrun tf tf_echo base_link laser
rosrun tf tf_echo base_link imu_link
rosrun tf tf_echo base_link camera_link
rosrun tf tf_echo camera_link camera_optical_frame
rosrun tf2_tools view_frames.py
```

### 2.4 任务 3　切换 RViz 参考系

保持同一棵 TF 树和小乌龟实例。在 RViz 中添加 TF 和 Axes，把 Axes 的 Reference Frame 设为 `camera_link`。先以 `odom` 为 Fixed Frame，按方向键 → 转向，再按 ← 转回。保持最终位姿，换成 `base_link` 观察。为避免名称重叠，画面只显示里程计、车体和相机安装系，完整分支见 TF 树。

两组视角分别保存在 [odom.rviz](./rviz/odom.rviz) 和 [base_link.rviz](./rviz/base_link.rviz)。以下命令依次打开两种配置，关闭前一个窗口后再运行下一条。

```bash
rosrun rviz rviz -d "$(rospack find beginner_tutorials)/rviz/odom.rviz"
rosrun rviz rviz -d "$(rospack find beginner_tutorials)/rviz/base_link.rviz"
```

### 2.5 任务 4　四轮车建模、录制与回放

**场景与车模。** 停止前面的 RViz、Turtlesim、键盘和 TF 发布节点，保留独立的 `roscore`。从 `roslaunch gazebo_ros empty_world.launch gui:=false` 开始，在 (−0.50, ±0.85) 和 (2.80, −0.85) m 放入三个静态标志柱。通过 Gazebo 的 `world_sdf` 请求保存当前场景，去掉运行时状态并设置观察视角。关闭空世界后，[car.launch](./launch/car.launch) 将 [week3.world](./worlds/week3.world) 作为 `world_name` 传入，再加载 [Xacro 车模](./urdf/week3.urdf.xacro)。

| 部件 | 几何与质量 | 物理设置 |
| --- | --- | --- |
| 底盘 | 0.48 × 0.30 × 0.105 m，4.00 kg | 长方体碰撞体，按均匀长方体计算惯性 |
| 四个车轮 | 半径 0.085 m，宽 0.060 m，每个 0.32 kg | 圆柱碰撞体，绕 Y 轴转动，按实心圆柱计算惯性 |
| 四个连续轮关节 | 轴距 0.29 m，轮距 0.38 m | 左右各前、后两个轮关节，前进方向为 +X |

车轮转轴沿 Y，因此 `Iyy = mr²/2`，`Ixx = Izz = m(3r² + t²)/12`，其中 `t` 为轮宽。底盘、轮胎均有独立的可视、碰撞和惯性描述。顶盖、灯和轮毂只用于外观，质量计入对应主体。

[四轮滑移转向插件](https://github.com/ros-simulation/gazebo_ros_pkgs/blob/noetic-devel/gazebo_plugins/src/gazebo_ros_skid_steer_drive.cpp#L80-L183) 连接四个轮关节，轮径 0.17 m，更新率 50 Hz，启用 `broadcastTF`。重载后，`/gazebo/get_world_properties` 返回地面、三个标志柱和 `week3_car`。

**驾驶与录制。** 分别启动场景和键盘节点。待车模落地后，另开终端检查时钟并开始录制。复现时把新包写到独立目录，保留提交的原始录包。

```bash
# 终端 A
roslaunch beginner_tutorials car.launch

# 终端 B
rosrun teleop_twist_keyboard teleop_twist_keyboard.py _speed:=0.55 _turn:=1.25 _repeat_rate:=10.0

# 终端 C
rostopic echo -n 2 /clock
rostopic info /tf_static
mkdir -p ~/week3_runs
cd ~/week3_runs
rosbag record -O week3.bag /cmd_vel /odom /tf
```

在键盘终端依次输入 `i → u → i → o → i → k → , → k`，对应直行、左前转、直行、右前转、直行、停车、倒车和停车。最后一次停车后继续录制约 2 s，再在终端 C 用 Ctrl+C 正常结束录制，运行 `rosbag info week3.bag`。

仿真中 `/clock` 的相邻读数由 29.635 s 增至 29.636 s。此时 `/tf` 的发布者是 `/gazebo`。车模未启动 `robot_state_publisher`，前一实验的静态节点也已停止，`rostopic info /tf_static` 显示 `Publishers: None`，因此录包中有以下三个话题。

| 话题 | 消息类型 | 条数 | 保存的信息 |
| --- | --- | ---: | --- |
| `/cmd_vel` | `geometry_msgs/Twist` | 194 | 键盘节点发出的目标线速度和角速度 |
| `/odom` | `nav_msgs/Odometry` | 953 | 车体在 odom 中的位姿、车体速度及协方差 |
| `/tf` | `tf2_msgs/TFMessage` | 953 | 带时间戳的 odom → base_link 动态变换 |

**关闭 Gazebo 后回放。** 停止键盘节点和 Gazebo，确认 `gzserver`、`gzclient` 已退出。保留 Master，核对 `/odom` 没有活动发布者。先打开 RViz，等显示项加载后在另一终端播放已提交的包。

```bash
# 终端 A
rosparam set /use_sim_time true
rosrun rviz rviz -d "$(rospack find beginner_tutorials)/rviz/replay.rviz"

# 终端 B
rosbag play --clock "$(rospack find beginner_tutorials)/bags/week3.bag"

# 终端 C，在播放期间检查
rostopic info /clock
rostopic info /odom
```

[回放配置](./rviz/replay.rviz) 使用 `odom` 作为 Fixed Frame，启用 TF 和订阅 `/odom` 的 Odometry。Keep 设为 300，位置和角度阈值分别为 0.17 m、0.22 rad。历史箭头按阈值抽取，数量小于原始消息数。[回放时钟记录](./logs/play_clock.txt) 显示 `/play_1796894791973586085` 发布 `/clock`。回放时由 `rosbag play --clock` 按录包时间生成时钟，无需另录 `/clock`。

### 2.6 遇到的问题与处理

- **工具缺失。** 初始工作空间找不到 `tf2_tools` 和 `teleop_twist_keyboard`。用现有 APT 源下载 `ros-noetic-tf2-tools` 和 `ros-noetic-teleop-twist-keyboard`，核对 SHA-256 后解包到用户目录。加载本地路径后，`rospack find` 可以定位两者。
- **时间显示不同。** UTM 恢复后，Ubuntu 桌面显示 12 月 10 日。任务 2 和任务 3 使用虚拟机系统时间，截图保留该日期。Gazebo 从仿真零点计时，所以 `rosbag info` 将几十秒的时间解释成 1970 年初的时间。分析运动时使用相对秒数。
- **仿真退出异常。** 录包写完并通过 `rosbag info` 检查后，关闭 Gazebo 时 `gzserver` 报异常，Master 仍留有已退出节点的登记。用 `ps` 确认服务端和客户端已结束，再在本次独立 Master 上运行 `rosnode cleanup`。启动回放前只剩 `/rosout` 和 RViz，`/odom` 无发布者。两次回放均运行至 `Done.`，未查明退出异常的根因。

## 3. 结果展示

### 3.1 车体运动后，相机在哪里

[运动前](./logs/tf_before.txt)与[运动后](./logs/tf_after.txt)的查询结果如下，平移单位为米，角度为弧度。

| 变换 | 起点平移 | 停车后平移 | 偏航变化 |
| --- | --- | --- | --- |
| odom → base_link | (0, 0, 0) | (1.148, 1.819, 0) | 0 → 2.016 |
| odom → camera_optical_frame | (0.200, 0, 0.300) | (1.062, 2.000, 0.300) | −1.571 → 0.445 |
| base_link → camera_link | (0.200, 0, 0.300) | (0.200, 0, 0.300) | 0 → 0 |

[TF 树](./frames.pdf) 中只有 `odom` 没有父系，其余五个坐标系均只有一个父系。从根到光学系依次经过 `odom → base_link → camera_link → camera_optical_frame`。雷达和 IMU 直接挂在车体下。图中动态边的平均频率约 62.7 Hz，静态边的时间戳为 0，不能把图中的 10000 当作传感器实际采样率。

相机光学系与安装系共用原点。车体转向后，前方 0.20 m 在 odom 中的投影为 `(0.20 cos θ, 0.20 sin θ)`。代入停车时的 `θ = 2.016`，得到约 `(−0.086, 0.181)` m。加到车体位置后约为 `(1.062, 2.000, 0.300)` m，保留三位小数后与实测一致。**相机的里程计坐标随车转动，四组静态变换都没有改变。**

### 3.2 同一位置，两种观察基准

**图 1　Fixed Frame = odom。** 左下方是里程计原点，右侧是车体与相机。车体从原点移出后，车体和相机的轴一起转动。原地右转时，车体偏航曾从 2.016 rad 回到约 0，车体平移仍为 (1.148, 1.819, 0) m。

![RViz 中以 odom 为固定系，Axes 的参考系为 camera_link](./imgs/01_odom.png)

**图 2　Fixed Frame = base_link。** 将视角拉近，车体系位于观察基准处。红、绿、蓝分别表示 X、Y、Z；相机在车体前上方，两组轴平行。改变观察基准只改变了 RViz 表达位姿所用的坐标系，`base_link → camera_link` 仍由同一个静态节点发布。

![RViz 中以 base_link 为固定系，能辨认车体和相机安装轴](./imgs/02_base_link.png)

### 3.3 四轮车与回放轨迹

**图 3　Gazebo 重载场景。** 白色前灯标识车头，橙白色标志柱用作固定参照物。仿真时间正在推进。

![Gazebo Classic 中的橙色四轮车和标志柱](./imgs/03_gazebo.png)

**图 4　已回放 9.35 s。** 车体从左下方沿 +X 直行，第一次左转后向图中左上方行驶。橙色箭头保留各采样位姿的朝向。

![RViz 中途回放，左侧可见话题和 Keep 设置](./imgs/04_replay_mid.png)

**图 5　完整回放 19.04 s。** 车体右转后继续向前，在轨迹右端停车，再沿原路后退。最终 `base_link` 位于最右侧箭头的左边。

![关闭 Gazebo 后，RViz 中的完整运动轨迹和停车位置](./imgs/05_replay.png)

[rosbag info 原始输出](./logs/bag_info.txt) 显示起止时间为 41.92 s 和 60.96 s。下表以录包开始为零点，取指令切换时刻附近的里程计读数。位置按米记录，偏航按弧度记录。

| 相对时间 / s | 动作 | x | y | 偏航 |
| ---: | --- | ---: | ---: | ---: |
| 1.451 | 开始直行 | 0.000 | 0.000 | 0.000 |
| 4.438 | 开始左转 | 1.621 | 0.000 | 0.000 |
| 6.831 | 恢复直行 | 2.365 | 0.870 | 2.018 |
| 9.828 | 开始右转 | 1.649 | 2.344 | 2.023 |
| 12.311 | 恢复直行 | 2.200 | 3.356 | −0.113 |
| 15.721 | 第一次停车后开始倒车 | 3.538 | 3.194 | −0.122 |
| 19.040 | 倒车后停稳 | 2.806 | 3.284 | −0.121 |

逐条读取 [week3.bag](./bags/week3.bag)，按消息头时间戳配对，953 帧 `/odom` 全部找到同一时刻的 `/tf`，平面位置差最大值为 0 m。两者来自同一插件，这项检查只能说明两种输出一致。累加相邻里程计位置间的平面距离得到约 **8.07 m**，末帧纵向速度约为 0.000008 m/s。

## 4. 感悟心得

相机向车头前移 0.20 m，车体朝向改变后，它在 odom 中的 X 坐标反而小于车体。把安装偏移先旋转、再平移，就能解释这一读数。后续检查相机数据时，应先核对图像使用的是安装系还是光学系，再按消息时间查询 TF。

这次倒车也说明了轨迹箭头的含义。倒车前后偏航仅变化约 0.001 rad，车体的 X 坐标却减小了约 0.73 m。箭头显示车头朝向，结合负的纵向速度和位置变化，才能判断行驶方向。

下周做建图时，我会先对齐里程计、TF 和传感器消息的时间戳，再检查同一位置在不同视角下能否对齐。Gazebo 退出异常仍需排查，计划分别在空场景和加载车模后记录退出日志，缩小问题范围。

### 参考资料

- [Catkin Noetic 服务类型生成](https://github.com/ros/catkin/blob/noetic-devel/doc/howto/format2/building_msgs.rst)
- [REP 103 坐标轴和光学系约定](https://github.com/ros-infrastructure/rep/blob/master/rep-0103.rst)
- [Gazebo Classic 场景保存与加载](https://classic.gazebosim.org/tutorials?cat=build_world&tut=build_world)
- [RViz Noetic 里程计显示参数](https://github.com/ros-visualization/rviz/blob/noetic-devel/src/rviz/default_plugin/odometry_display.cpp#L44-L95)
