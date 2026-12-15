# Week3 实验报告（草稿）

> 说明：本文件为整理过程中的草稿版本，内容与最终版基本一致；最终整理版见 `team_吴巧涵_week3_final.md`。


**姓名：** 吴巧涵  
**组别：** 组2  
**学号：** 2025030003  
**个人 GitHub 仓库：** <https://github.com/wqh123187/week3>  
**组2汇总仓库（组长收集）：** <https://github.com/leimengzhao260-dotcom/BIUH-Group2-RTABMap/tree/main/Week3/%E5%90%B4%E5%B7%A7%E6%B6%B5-%E7%BB%842-2025030003-%E7%AC%AC3%E5%91%A8>  
**提交目录：** 本仓库的 `Week3/` 目录  

## 1. 实验环境与准备

### 1.1 实验环境

| 项目 | 实际配置 |
| --- | --- |
| 宿主机 | macOS，Apple Silicon |
| 虚拟机 | UTM 虚拟机，Ubuntu 20.04.6 LTS（arm64） |
| ROS | ROS 1 Noetic，`rosversion -d` 输出 `noetic` |
| Python | Python 3.8.10 |
| 仿真器 | Gazebo Classic 11.15.1 |
| 可视化 | RViz（ROS Noetic） |
| 工作空间 | `~/Week2/code/catkin_ws`，复用功能包 `beginner_tutorials` |
| 数据记录 | `rosbag` |
| 版本管理 | Git、GitHub |

实验在 UTM 虚拟机中的 Ubuntu 20.04.6 LTS 内完成。由于本次操作通过 SSH 连接虚拟机执行，Turtlesim、RViz 和 Gazebo GUI 显示在虚拟机内的 Xvfb 虚拟显示上，截图使用相应的 X11 窗口捕获；ROS 节点、物理仿真和话题数据本身都在 Ubuntu 虚拟机内运行。

键盘控制节点在 tmux 的伪终端中运行，按键通过 `tmux send-keys` 送入该节点（例如 `i`、`j`、`k`），并非人工逐个按键；节点使用的是系统自带的 `teleop_twist_keyboard`。

### 1.2 环境加载与工具检查

```bash
source /opt/ros/noetic/setup.bash
source ~/Week2/code/catkin_ws/devel/setup.bash
rosversion -d
rospack find beginner_tutorials
```

实际输出 `noetic`，功能包路径为：

```text
/home/student/Week2/code/catkin_ws/src/beginner_tutorials
```

检查过的工具与结果：

| 用途 | 检查命令 | 结果 |
| --- | --- | --- |
| 查看 TF 树 | `rospack find tf2_tools` | `/opt/ros/noetic/share/tf2_tools` |
| 生成 TF 树 PDF | `command -v dot` | `/usr/bin/dot` |
| RViz | `rospack find rviz` | `/opt/ros/noetic/share/rviz` |
| Gazebo 与 ROS 连接 | `rospack find gazebo_ros` | `/opt/ros/noetic/share/gazebo_ros` |
| Gazebo 插件 | `rospack find gazebo_plugins` | `/opt/ros/noetic/share/gazebo_plugins` |
| 键盘控制 | `rospack find teleop_twist_keyboard` | `/opt/ros/noetic/share/teleop_twist_keyboard` |
| 车模描述 | `rospack find xacro` | `/opt/ros/noetic/share/xacro` |

本周交付文件使用 `~/Week3/` 作为整理目录；服务、TF 和仿真所需的运行包仍位于 `~/Week2/code/catkin_ws/src/beginner_tutorials`。

## 2. 任务 1：编写 Python 服务端和客户端

### 2.1 服务接口与构建配置

服务定义文件 `srv/AddTwoInts.srv`：

```text
int64 a
int64 b
---
int64 sum
```

修改 `CMakeLists.txt`：

- 在 `find_package(catkin REQUIRED COMPONENTS ...)` 中加入 `message_generation`、`tf2_ros`、`turtlesim` 等依赖。
- 使用 `add_service_files(FILES AddTwoInts.srv)` 注册服务。
- 使用 `generate_messages(DEPENDENCIES std_msgs)` 生成 Python 服务类型。
- 在 `catkin_package(CATKIN_DEPENDS ...)` 中加入 `message_runtime`。
- 用 `catkin_install_python` 登记两个服务脚本以及 `pose_to_tf.py`、`static_sensor_tf.py`。

修改 `package.xml`：

- 增加 `message_generation` 的 `build_depend` 和 `message_runtime` 的 `exec_depend`。
- 声明 `geometry_msgs`、`rospy`、`std_msgs`、`tf2_ros`、`turtlesim` 的构建/运行依赖。

在 `~/Week2/code/catkin_ws` 中编译：

```bash
cd ~/Week2/code/catkin_ws
catkin_make
source devel/setup.bash
rossrv show beginner_tutorials/AddTwoInts
```

`catkin_make` 成功生成 `beginner_tutorials/AddTwoInts` 服务类型，`rossrv show` 显示 `int64 a`、`int64 b` 和响应 `int64 sum`。

### 2.2 服务端和客户端运行

三个终端分别执行（每个终端先加载上面的 ROS 环境）：

```bash
# 终端 1
roscore

# 终端 2：注册 /add_two_ints 服务
rosrun beginner_tutorials add_two_ints_server.py

# 终端 3
rosservice type /add_two_ints
rosrun beginner_tutorials add_two_ints_client.py 12 30
rosrun beginner_tutorials add_two_ints_client.py -8 3
```

实际运行截图：

![任务1：服务端与两次客户端请求](images/01_task1_service.png)

核对结果：

| 请求 | 客户端打印 | 服务端日志 |
| --- | --- | --- |
| `12 30` | `12 + 30 = 42` | `Received request: 12 + 30`，`Computed response: 42` |
| `-8 3` | `-8 + 3 = -5` | `Received request: -8 + 3`，`Computed response: -5` |

请求由 `add_two_ints_client.py` 发出；服务端 `add_two_ints_server.py` 的 `handle_add_two_ints` 回调读取请求中的 `a`、`b`，完成加法后构造 `AddTwoIntsResponse` 返回；客户端通过 `rospy.ServiceProxy("/add_two_ints", AddTwoInts)` 接收并打印 `sum`。服务端使用 `rospy.spin()` 保持运行，截图中的 `jobs` 也显示服务端进程仍在运行，因此可以继续处理下一次请求。

## 3. 任务 2：构建车体与传感器的三维 TF 树

### 3.1 动态位姿 TF

`scripts/pose_to_tf.py` 订阅 `/turtle1/pose`：

```python
transform.header.stamp = rospy.Time.now()
transform.header.frame_id = "odom"
transform.child_frame_id = "base_link"
transform.transform.translation.x = pose.x - self.origin_x
transform.transform.translation.y = pose.y - self.origin_y
transform.transform.translation.z = 0.0
transform.transform.rotation.z = sin(pose.theta / 2.0)
transform.transform.rotation.w = cos(pose.theta / 2.0)
```

第一次收到 `/turtle1/pose` 时记录 `pose.x`、`pose.y` 作为 `odom` 原点。此后每次回调都用当前 ROS 时间戳发布 `odom → base_link`，平移为相对原点的 XY 位移，旋转为乌龟的偏航角 `pose.theta`。脚本通过 `tf2_ros.TransformBroadcaster` 发布，并已加入 `beginner_tutorials/scripts/`、`CMakeLists.txt` 和 `package.xml`。

### 3.2 传感器静态安装关系

静态 TF 由 `scripts/static_sensor_tf.py` 使用 `tf2_ros.StaticTransformBroadcaster` 发布，启动方式为：

```bash
roslaunch ~/Week3/launch/tf_static.launch
```

实际使用的静态变换：

| 父坐标系 | 子坐标系 | 平移（m） | 方向 |
| --- | --- | --- | --- |
| `base_link` | `laser` | `(0.18, 0.00, 0.22)` | 单位四元数，与车体同向 |
| `base_link` | `imu_link` | `(0.00, 0.00, 0.10)` | 单位四元数，与车体同向 |
| `base_link` | `camera_link` | `(0.20, 0.00, 0.30)` | 单位四元数，与车体同向 |
| `camera_link` | `camera_optical_frame` | `(0.00, 0.00, 0.00)` | 四元数 `(-0.5, 0.5, -0.5, 0.5)` |

相机光学坐标系的轴向按 REP 103/REP 105 设置：

- `camera_link`：X 向前、Y 向左、Z 向上；
- `camera_optical_frame`：X 向右、Y 向下、Z 向前；
- 因此相对于 `camera_link`，光学坐标系满足 `X_opt = -Y_link`、`Y_opt = -Z_link`、`Z_opt = +X_link`。

`tf_echo` 显示的等价四元数为 `[0.500, -0.500, 0.500, -0.500]`（与脚本中的相反数等价），RPY 为 `(-90°, 0°, -90°)`。

### 3.3 启动、运动与读数

任务 2 使用系统时间：

```bash
rosparam set /use_sim_time false

# 终端 A
rosrun turtlesim turtlesim_node

# 终端 B
rosrun beginner_tutorials pose_to_tf.py

# 终端 C
roslaunch ~/Week3/launch/tf_static.launch

# 终端 D：把键盘节点重映射到 Turtlesim 的速度话题
rosrun teleop_twist_keyboard teleop_twist_keyboard.py \
  /cmd_vel:=/turtle1/cmd_vel _speed:=1.0 _turn:=1.0
```

等 `/pose_to_tf` 和 `/static_sensor_tf` 启动并开始发布后，按 `i` 前进、`j` 左转、`k` 停车。本次实测先前进约 0.8 s，再左转约 0.6 s，再前进约 0.6 s。

乌龟位姿：

| 时刻 | x | y | theta（rad） |
| --- | --- | --- | --- |
| 运动前 | 5.544 | 5.544 | 0.000 |
| 运动后 | 6.843 | 5.892 | 0.608 |

用 `tf_echo` 查询的结果：

| 查询 | 运动前 | 运动后 |
| --- | --- | --- |
| `odom → base_link` 平移 | `(0.000, 0.000, 0.000)` | `(1.299, 0.347, 0.000)` |
| `odom → base_link` 偏航 | `0.000 rad / 0.000°` | `0.608 rad / 34.836°` |
| `odom → camera_optical_frame` 平移 | `(0.200, 0.000, 0.300)` | `(1.463, 0.462, 0.300)` |
| `odom → camera_optical_frame` RPY | `(-90°, 0°, -90°)` | `(-90°, 0°, -55.164°)` |
| `base_link → camera_link` | `(0.200, 0.000, 0.300)`，单位旋转 | 同为 `(0.200, 0.000, 0.300)`，单位旋转 |
| `camera_link → camera_optical_frame` | `(0, 0, 0)`，RPY `(-90°, 0°, -90°)` | 保持不变 |
| `base_link → laser` | `(0.180, 0.000, 0.220)`，单位旋转 | 保持不变 |
| `base_link → imu_link` | `(0.000, 0.000, 0.100)`，单位旋转 | 保持不变 |

`tf_echo` 实测读数截图（运动前后 `odom → base_link` 与 `odom → camera_optical_frame`）：

![任务2：运动前后 tf_echo 读数](images/02_task2_tf_readings.png)

从 `odom` 到 `camera_optical_frame` 的变换路径为：

```text
odom → base_link → camera_link → camera_optical_frame
```

车体运动改变的是动态边 `odom → base_link`，因此复合变换 `odom → camera_optical_frame` 也随车体位置和偏航变化；`base_link → laser`、`base_link → imu_link`、`base_link → camera_link` 和 `camera_link → camera_optical_frame` 是静态安装关系，不随车体运动变化。运动后相机相对 `odom` 的 XY 位移相对车体多出的 `(0.164, 0.115)` 与 `0.20 m` 前移量绕偏航角 `0.608 rad` 的旋转结果一致。

### 3.4 TF 树检查

在需要保存 `frames.pdf` 的目录运行：

```bash
cd ~/Week3
rosrun tf2_tools view_frames.py
```

生成的 `frames.pdf` 已放在 `Week3/frames.pdf`。树形结构为：

```text
odom
└── base_link
    ├── laser
    ├── imu_link
    └── camera_link
        └── camera_optical_frame
```

`frames.pdf` 渲染图：

![任务2：view_frames 生成的 TF 树](images/03_task2_frames_tree.png)

图中各分支连通，每个子坐标系只有一个直接父坐标系：`base_link` 的父级是 `odom`，`laser`/`imu_link`/`camera_link` 的父级是 `base_link`，`camera_optical_frame` 的父级是 `camera_link`。动态 `odom → base_link` 由 `/pose_to_tf` 发布，静态分支由 `/static_sensor_tf` 发布。

## 4. 任务 3：在 RViz 中对比参考系

保持任务 2 的 Turtlesim、`pose_to_tf.py` 和静态 TF 节点运行，打开 RViz：

```bash
rosrun rviz rviz -d ~/Week3/launch/rviz/odom.rviz
```

配置内容：

- Global Options → Fixed Frame：`odom`（另一张图为 `base_link`）；
- 添加 Grid、TF 显示；TF 显示打开 Show Names、Show Axes，Show Arrows 关闭（减少连线对坐标轴文字的遮挡）；
- 添加 Axes 显示，名称设为 `Camera Axes`，其 Reference Frame 设为 `camera_link`，Length 为 0.4 m。

为了让 `base_link` 与 `camera_link` 的文字清晰可辨，本次截图的 TF 显示只启用了 `odom`、`base_link`、`camera_link` 三个 frame；`laser`、`imu_link` 和与 `camera_link` 同原点的 `camera_optical_frame` 在 RViz 中暂时关闭，完整的 TF 树见 `frames.pdf`。

两张截图取自同一次任务 2 运动后的同一 TF 状态，仅更换 Fixed Frame：

![任务3：Fixed Frame 为 odom](images/04_task3_rviz_odom.png)

![任务3：Fixed Frame 为 base_link](images/05_task3_rviz_base_link.png)

- Fixed Frame 为 `odom` 时，`odom` 坐标系是静止的观察基准；`base_link` 和 `camera_link` 随乌龟的位置与偏航一起相对 `odom` 移动、转动。
- Fixed Frame 为 `base_link` 时，观察基准改为车体；`base_link` 位于原点不再移动，`camera_link` 始终在车体前方 0.20 m、上方 0.30 m 的位置，方向与车体一致。

切换 Fixed Frame 只改变显示参考系，不改变 TF 数据；相机相对车体的安装关系是静态变换 `base_link → camera_link`，所以两张图中它都保持不变。`Camera Axes` 的 Reference Frame 在两图中始终为 `camera_link`。

## 5. 任务 4：构建四轮仿真车并录制、回放运动

### 5.1 世界文件和四轮车模型

先结束任务 2/3 的 Turtlesim、键盘控制和 TF 节点，保留独立的 ROS Master。使用 `worlds/week3.world` 作为简单场景：从 Gazebo 空世界出发，保存为包含太阳、地面和物理参数的 SDF 世界，再通过 `world_name` 重载：

```bash
roslaunch ~/Week3/launch/gazebo_week3.launch \
  world_name:=$HOME/Week3/worlds/week3.world \
  model_file:=$HOME/Week3/urdf/week3_car.urdf \
  gui:=false
```

可用的 `launch/gazebo_week3.launch` 直接把 `world_name` 传给 `gazebo_ros/empty_world.launch`，并用 `spawn_model` 加载 `urdf/week3_car.urdf`。`gui:=false` 时运行 `gzserver`；截图时再单独启动 `gzclient`。

车模 `urdf/week3_car.urdf` 的结构和参数：

| 部件 | 数量/尺寸 | 质量/惯性 |
| --- | --- | --- |
| `base_link` 底盘 | 长方体 0.46 × 0.32 × 0.12 m | 2.5 kg，惯性 `ixx=0.0243`、`iyy=0.0471`、`izz=0.0654` kg·m² |
| 四个车轮 | 半径 0.07 m，宽 0.04 m，圆柱体 | 每个 0.25 kg，惯性 `ixx=izz=0.000340`、`iyy=0.000613` kg·m² |
| 轮关节 | 4 个 `continuous` 关节 | 轮心位置 `x=±0.16 m`、`y=±0.19 m`、`z=-0.05 m`，轴为 `0 1 0` |

底盘和车轮均包含 `<visual>`、`<collision>`、`<inertial>` 属性。四个关节为：

```text
front_left_wheel_joint
front_right_wheel_joint
rear_left_wheel_joint
rear_right_wheel_joint
```

底盘使用 Gazebo 插件：

```xml
<plugin name="week3_skid_steer_drive"
        filename="libgazebo_ros_skid_steer_drive.so">
  <updateRate>50.0</updateRate>
  <leftFrontJoint>front_left_wheel_joint</leftFrontJoint>
  <rightFrontJoint>front_right_wheel_joint</rightFrontJoint>
  <leftRearJoint>rear_left_wheel_joint</leftRearJoint>
  <rightRearJoint>rear_right_wheel_joint</rightRearJoint>
  <wheelSeparation>0.38</wheelSeparation>
  <wheelDiameter>0.14</wheelDiameter>
  <robotBaseFrame>base_link</robotBaseFrame>
  <torque>15</torque>
  <commandTopic>/cmd_vel</commandTopic>
  <odometryTopic>/odom</odometryTopic>
  <odometryFrame>odom</odometryFrame>
  <broadcastTF>true</broadcastTF>
</plugin>
```

轮子与地面的摩擦参数设置为 `mu1=1.0`、`mu2=0.05`，并设置 `fdir1=(1, 0, 0)`，用于让四个轮子在差速转向时能够产生必要的横向滑动。

Gazebo 中的四轮车截图：

![任务4：Gazebo 中的四轮车](images/06_task4_gazebo.png)

### 5.2 键盘控制与录包

启动键盘控制节点：

```bash
rosrun teleop_twist_keyboard teleop_twist_keyboard.py \
  _speed:=0.3 _turn:=0.8
```

使用 `i` 前进、`,` 后退、`j` 左转、`l` 右转、`k` 停车。本次实际送入节点的控制序列为：前进约 2 s → 停车 → 左转约 1 s → 停车 → 前进约 1.5 s → 停车 → 右转约 0.75 s → 停车 → 后退约 1 s → 停车 → 前进约 1 s → 停车。

录制命令：

```bash
rosbag record -O ~/Week3/bags/week3_drive.bag \
  /cmd_vel /odom /tf /tf_static
```

`rosbag info` 结果：

```text
duration:    15.8s
start:       Jan 01 1970 00:00:18.93 (18.93)
end:         Jan 01 1970 00:00:34.69 (34.69)
size:        728.8 KB
messages:    1590
topics:      /cmd_vel    12 msgs    : geometry_msgs/Twist
             /odom      789 msgs    : nav_msgs/Odometry
             /tf        789 msgs    : tf2_msgs/TFMessage
```

![任务4：rosbag info](images/07_task4_rosbag_info.png)

`/cmd_vel` 的 12 条命令依次为前进、停车、左转、停车、前进、停车、右转、停车、后退、停车、前进、停车，线性速度为 `0.30`、`-0.30` 或 `0.00 m/s`，角速度为 `0.80`、`-0.80` 或 `0.00 rad/s`。录制时同时订阅了 `/tf_static`；本车模没有发布固定关节或静态 TF，因此 `rosbag info` 中没有 `/tf_static` 消息条目（不是录制命令遗漏）。

从录包中读取 `/odom` 可看到实际车体运动：起始位置约为 `(x=-0.004, y=-0.010)`、偏航约 `0.93°`，结束时约为 `(x=0.915, y=0.307)`、偏航约 `28.79°`；转向阶段偏航角最大约 `61°`，说明记录中包含实际的转向，而不是只有速度指令。

### 5.3 关闭 Gazebo 后在 RViz 中回放

停止 Gazebo、键盘控制和相关仿真个进程，保留 ROS Master，并设置仿真时间：

```bash
rosparam set /use_sim_time true
rosrun rviz rviz -d ~/Week3/launch/rviz/replay.rviz
```

`replay.rviz` 的配置：Global Options → Fixed Frame 为 `odom`；添加 TF 显示；添加 `Recorded Odometry` 显示，Topic 为 `/odom`，Keep 为 200，Shape 为 Arrow，关闭协方差显示，Position Tolerance 为 0.02 m、Angle Tolerance 为 0.03 rad。然后在另一终端执行：

```bash
rosbag play --clock ~/Week3/bags/week3_drive.bag
```

关闭 Gazebo 后，RViz 以 `odom` 为固定参考系回放录下的 TF 和 Odometry，橙色箭头保留了历史里程计位姿，形成运动轨迹：

![任务4：关闭 Gazebo 后在 RViz 中回放](images/08_task4_rviz_replay.png)

回放时仿真时钟来自 `rosbag play --clock`：它按 bag 中记录的时间戳发布 `/clock` 话题，而不是由已经关闭的 Gazebo 发布。在回放过程中执行：

```bash
rostopic info /clock
```

输出中 `/clock` 的 Publishers 只有 `/play_<时间戳>`，Subscribers 包含 `/rviz_<时间戳>`：

![任务4：回放时 /clock 的唯一发布者](images/09_task4_clock_source.png)

这也说明 `/use_sim_time=true` 时 RViz 使用的是 bag 回放产生的仿真时钟；回放结束后该 `/play_...` 时钟发布节点随之退出。

## 6. 处理过的问题

1. **四轮车原来只能直行，不能有效转向。** 初版 URDF 使用 `mu2=0.5` 且没有指定轮子的摩擦方向，送出角速度 `+0.8 rad/s` 后虽然左右轮关节速度相反，但车体和 `/odom` 偏航几乎没有变化。将四个车轮的 `<mu2>` 改为 `0.05`，并加入 `<fdir1>1 0 0</fdir1>` 后重新启动 Gazebo，车体可以明显旋转，重新录制的 bag 中 `/odom` 偏航角也随转向改变。
2. **Gazebo 启动后 `tf_echo` 曾短暂报告 `odom` 不存在。** 重新等待仿真和 TF 数据稳定后再查询，`odom → base_link` 输出正常；说明 TF 广播本身已经开启。
3. **RViz 启动时的 ROS 1 End-of-Life 提示对话框遮挡了画面。** 用键盘关闭该提示后重新抓取 RViz 窗口，避免对话框出现在提交截图中。
4. **RViz 回放时 Odometry 箭头过大、遮挡轨迹。** RViz 的 Odometry 显示中，箭头尺寸是 `Shape` 下的子属性；把 `Shaft Length`、`Shaft Radius`、`Head Length`、`Head Radius` 正确写入 `Shape` 子项，并适当减小箭头尺寸、调整位置/角度容差和 Keep 后，轨迹清晰可见。
5. **Turtlesim 的 `turtle_teleop_key` 没有空格停车键。** 任务 2 改用 `teleop_twist_keyboard` 并重映射 `/cmd_vel:=/turtle1/cmd_vel`，使用 `i/j/k` 完成前进、左转和停车；任务 4 使用同一节点控制 `/cmd_vel`。键值由 tmux 送入节点，保证操作可复现。
6. **尝试热替换 Gazebo 模型时 `gzserver` 退出。** 带插件的模型使用 `/gazebo/delete_model` 后再加载不稳定，最终改为退出 `roslaunch` 并重新启动完整的仿真世界和车模；提交的 bag 来自最终完整重启后的实际仿真。

## 7. 提交文件与验收对照

| 要求 | 本提交中的文件/位置 | 核对结果 |
| --- | --- | --- |
| 服务定义 | `srv/AddTwoInts.srv` | `int64 a`、`int64 b`、响应 `int64 sum` |
| 服务端、客户端脚本 | `scripts/add_two_ints_server.py`、`scripts/add_two_ints_client.py` | 两次请求分别返回 42、-5；服务端保持运行 |
| 构建配置 | `package.xml`、`CMakeLists.txt` | `catkin_make` 成功，生成 `beginner_tutorials/AddTwoInts` |
| 动态 TF | `scripts/pose_to_tf.py` | 以第一帧 X/Y 为原点发布 `odom → base_link` |
| 静态 TF | `scripts/static_sensor_tf.py`、`launch/tf_static.launch` | 四个静态分支；重复查询保持不变 |
| TF 树 PDF | `frames.pdf` | 五个子坐标系各只有一个父级，分支连通 |
| 任务 3 RViz 对比 | `launch/rviz/odom.rviz`、`launch/rviz/base_link.rviz`；`images/04_task3_rviz_odom.png`、`images/05_task3_rviz_base_link.png` | 同一 TF 状态、不同 Fixed Frame；`Camera Axes` Reference Frame 为 `camera_link` |
| 四轮车模型 | `urdf/week3_car.urdf` | 底盘 + 四轮、可视/碰撞/质量/惯性、四轮差速插件 |
| 世界文件 | `worlds/week3.world` | 空世界保存的太阳/地面/物理场景，通过 `world_name` 重载 |
| 录包 | `bags/week3_drive.bag` | 15.8 s；`/cmd_vel` 12、`/odom` 789、`/tf` 789 条消息 |
| 仿真截图 | `images/06_task4_gazebo.png` | Gazebo 中可见蓝底四轮车 |
| 回放截图 | `images/08_task4_rviz_replay.png` | 关闭 Gazebo 后，RViz Fixed Frame 为 `odom`，Odometry 历史轨迹可见 |
| 时钟来源证据 | `images/09_task4_clock_source.png` | 回放时 `/clock` 发布者仅 `/play_...` |

### 7.1 目录结构

```text
Week3/
├── srv/
│   └── AddTwoInts.srv
├── scripts/
│   ├── add_two_ints_server.py
│   ├── add_two_ints_client.py
│   ├── pose_to_tf.py
│   └── static_sensor_tf.py
├── launch/
│   ├── tf_static.launch
│   ├── turtle_tf.launch
│   ├── gazebo_week3.launch
│   └── rviz/
│       ├── odom.rviz
│       ├── base_link.rviz
│       └── replay.rviz
├── urdf/
│   └── week3_car.urdf
├── worlds/
│   └── week3.world
├── bags/
│   └── week3_drive.bag
├── images/
│   ├── 01_task1_service.png
│   ├── 02_task2_tf_readings.png
│   ├── 03_task2_frames_tree.png
│   ├── 04_task3_rviz_odom.png
│   ├── 05_task3_rviz_base_link.png
│   ├── 06_task4_gazebo.png
│   ├── 07_task4_rosbag_info.png
│   ├── 08_task4_rviz_replay.png
│   └── 09_task4_clock_source.png
├── frames.pdf
├── package.xml
├── CMakeLists.txt
├── README.md
├── team_吴巧涵_week3_draft.md
└── team_吴巧涵_week3_final.md
```

### 7.2 主要复现步骤汇总

```bash
source /opt/ros/noetic/setup.bash
source ~/Week2/code/catkin_ws/devel/setup.bash

# 任务1
roscore
rosrun beginner_tutorials add_two_ints_server.py
rosrun beginner_tutorials add_two_ints_client.py 12 30
rosrun beginner_tutorials add_two_ints_client.py -8 3

# 任务2/3
rosparam set /use_sim_time false
rosrun turtlesim turtlesim_node
rosrun beginner_tutorials pose_to_tf.py
roslaunch ~/Week3/launch/tf_static.launch
rosrun teleop_twist_keyboard teleop_twist_keyboard.py /cmd_vel:=/turtle1/cmd_vel _speed:=1.0 _turn:=1.0
rosrun tf tf_echo odom camera_optical_frame
rosrun tf2_tools view_frames.py
rosrun rviz rviz -d ~/Week3/launch/rviz/odom.rviz

# 任务4
roslaunch ~/Week3/launch/gazebo_week3.launch gui:=false
rosrun teleop_twist_keyboard teleop_twist_keyboard.py _speed:=0.3 _turn:=0.8
rosbag record -O ~/Week3/bags/week3_drive.bag /cmd_vel /odom /tf /tf_static
rosbag info ~/Week3/bags/week3_drive.bag
rosparam set /use_sim_time true
rosrun rviz rviz -d ~/Week3/launch/rviz/replay.rviz
rosbag play --clock ~/Week3/bags/week3_drive.bag
rostopic info /clock
```

## 8. 总结

本周完成了 ROS 服务请求/响应、Turtlesim 位姿到 TF 树的动态/静态变换、RViz 中固定参考系切换对比，以及 Gazebo 四轮车仿真和 rosbag 录放。通过任务 2 的静态 TF 与运动前后读数，可以明确区分“车体相对 odom 的动态变换”和“传感器相对车体的固定安装关系”；通过任务 4 的录包和回放，可以区分 Gazebo 仿真时钟和 `rosbag play --clock` 提供的回放时钟。所有结果均在 Ubuntu 20.04 + ROS Noetic 仿真环境内完成。
