# Week 3 实验报告：ROS 服务、TF、RViz 与四轮车仿真

**GitHub 目录导航：** [第 2 组 Week3](https://github.com/leimengzhao260-dotcom/BIUH-Group2-RTABMap/tree/main/Week3) · [宋美希 · Week 3 提交目录](https://github.com/leimengzhao260-dotcom/BIUH-Group2-RTABMap/tree/main/Week3/%E5%AE%8B%E7%BE%8E%E5%B8%8C-%E7%BB%842-2025030027-%E7%AC%AC3%E5%91%A8)

**材料直达：** [截图](images/) · [TF 树 PDF](frames.pdf) · [服务定义](srv/) · [Python 源码](scripts/) · [启动及 RViz 配置](launch/) · [车模](urdf/) · [仿真场景](worlds/) · [实录 bag](bags/)

**宋美希｜第 2 组｜2025030027**
**项目**：基于小车的 RTAB-Map 建图与自主导航
**任务依据**：《Week3任务要求.pdf》（共 5 页）
**本次实测**：2026-12-18 与 2026-12-22，北京时间；Windows 本机 VirtualBox 虚拟机中的 Ubuntu 20.04。
**提交位置**：第 2 组共享仓库 `Week3/宋美希-组2-2025030027-第3周/`。

- [任务与环境](#任务与环境)
- [任务一：ROS 服务](#任务一ros-服务)
- [任务二：三维 TF 树](#任务二三维-tf-树)
- [任务三：RViz 参考系](#任务三rviz-参考系)
- [任务四：Gazebo 与 rosbag](#任务四gazebo-与-rosbag)
- [排错记录](#排错记录) · [验收与总结](#验收与总结)

## 任务与环境

| 任务 | 要回答的问题 | 我的实测依据 |
| --- | --- | --- |
| 1. ROS 服务 | 两个整数由谁发送、谁计算、谁返回？ | 编译通过、服务类型和两组请求的应答截图 |
| 2. 三维 TF | 车体运动时哪些相对位姿变、哪些不变？ | `tf_echo` 运动前后读数、静态安装表、`frames.pdf` |
| 3. RViz | 换 Fixed Frame 后同一棵 TF 树怎么读？ | 同一时刻的两张 RViz 截图 |
| 4. Gazebo / rosbag | 怎样把仿真运动录下来、脱离 Gazebo 回放？ | 四轮车截图、`rosbag info`、回放截图和 `/clock` 证据 |

### 环境与运行约定

- 系统：Ubuntu 20.04.6 LTS（VirtualBox 虚拟机），ROS 1 Noetic，Python 3.8.10，Gazebo Classic 11.15.1。
- 工作空间：沿用 Week 2 的 `~/catkin_ws`，功能包为 `beginner_tutorials`（`rospack find beginner_tutorials` 返回 `/home/smx/catkin_ws/src/beginner_tutorials`）。本周在包内新增 `srv/`、`scripts/`、`launch/`、`urdf/`、`worlds/`，并修改 `CMakeLists.txt` 和 `package.xml`。
- 每个终端先 `source /opt/ros/noetic/setup.bash` 和 `source ~/catkin_ws/devel/setup.bash`，所有终端连同一个 ROS Master。
- 任务 1–3 使用系统时间（`/use_sim_time` 为 false）；任务 4 由 Gazebo 发布 `/clock`，使用仿真时间。
- 说明：虚拟机通过脚本和 `xdotool` 模拟键盘输入，任务 4 的 teleop 按键是脚本送出的，不是手工按键；所有截图都是虚拟机屏幕的实测抓图。

## 任务一：ROS 服务

### 1.1 接口定义与构建

[srv/AddTwoInts.srv](srv/AddTwoInts.srv)：

```
int64 a
int64 b
---
int64 sum
```

`---` 上面是请求（两个 `int64`），下面是响应（一个 `int64`）。

[CMakeLists.txt](CMakeLists.txt) 的改动：

- `find_package(catkin REQUIRED COMPONENTS ...)` 增加 `message_generation`；
- `add_service_files(FILES AddTwoInts.srv)`；
- `generate_messages(DEPENDENCIES std_msgs)`，生成 Python 服务类型 `beginner_tutorials.srv.AddTwoInts`；
- `catkin_package(CATKIN_DEPENDS ... message_runtime)`；
- `catkin_install_python(PROGRAMS ...)` 登记本周三个脚本。

[package.xml](package.xml) 的改动：增加 `<build_depend>message_generation</build_depend>` 和 `<exec_depend>message_runtime</exec_depend>`。

编译与检查：

```bash
cd ~/catkin_ws
catkin_make
source devel/setup.bash
rossrv show beginner_tutorials/AddTwoInts
rospack find beginner_tutorials
```

![编译结果与服务类型](images/01a_build.png)

`rossrv show` 输出 `int64 a / int64 b / --- / int64 sum`，说明服务类型已经生成并可以被找到。

### 1.2 谁发送、谁计算、谁返回

| 角色 | 程序 / 节点 | 做的事 |
| --- | --- | --- |
| 客户端 | [add_two_ints_client.py](scripts/add_two_ints_client.py)（节点 `add_two_ints_client`） | 从命令行读两个整数 → 用 `rospy.wait_for_service('add_two_ints')` 等服务出现 → 用 `ServiceProxy('add_two_ints', AddTwoInts)` 把 `a`、`b` **发送**给服务 → 阻塞等待 → 打印响应里的 `sum` |
| 服务端 | [add_two_ints_server.py](scripts/add_two_ints_server.py)（节点 `add_two_ints_server`） | 用 `rospy.Service('add_two_ints', AddTwoInts, handle_add_two_ints)` 注册服务；回调里执行 `req.a + req.b` **计算**，记录日志并返回 `AddTwoIntsResponse(result)` **返回**结果；`rospy.spin()` 让节点一直运行，等待下一次请求 |
| ROS Master | `roscore` | 只负责节点和服务的名字注册、让客户端找到服务端；不做加法 |

一句话：**客户端发送请求，服务端计算并返回，客户端显示结果。**

### 1.3 运行与实测

```bash
# 终端 A
roscore
# 终端 B：服务端（一直运行）
rosrun beginner_tutorials add_two_ints_server.py
# 终端 C：客户端
rosservice type /add_two_ints
rosrun beginner_tutorials add_two_ints_client.py 12 30
rosrun beginner_tutorials add_two_ints_client.py -8 3
```

![任务一：服务端日志与两次客户端调用](images/01_ros_service.png)

| 运行项 | 实测输出 |
| --- | --- |
| 服务端启动日志 | `服务 /add_two_ints 已注册（类型 beginner_tutorials/AddTwoInts），等待请求...` |
| `rosservice type /add_two_ints` | `beginner_tutorials/AddTwoInts` |
| 客户端 `12 30` | `发送请求: a=12, b=30` → `收到响应: sum=42`；服务端同时打印 `收到请求: a=12, b=30 -> 计算 sum=42 并返回` |
| 客户端 `-8 3` | `发送请求: a=-8, b=3` → `收到响应: sum=-5`；服务端同时打印 `收到请求: a=-8, b=3 -> 计算 sum=-5 并返回` |

两次调用后服务端仍在运行，第二次请求不用重启服务端；第二组故意用负数，是为了排除“结果是写死的”。

## 任务二：三维 TF 树

### 2.1 动态边 `odom → base_link`

[scripts/pose_to_tf.py](scripts/pose_to_tf.py) 订阅 `/turtle1/pose`，每一帧发布一条 `odom → base_link` 的变换：

- 第一帧的 `x`、`y` 记为原点（实测日志：`原点已记录: x0=5.5444, y0=5.5444`，就是乌龟在 Turtlesim 里的起始位置）；
- 平移 = `(pose.x - x0, pose.y - y0, 0)`；
- 旋转 = 绕 Z 轴转 `pose.theta`，四元数 `(0, 0, sin(θ/2), cos(θ/2))`；
- 时间戳 = `rospy.Time.now()`（当前 ROS 时间，任务 2、3 里是系统时间）。

启动日志显示 `pose_to_tf 已启动`；`view_frames` 里这条边由 `/pose_to_tf` 发布，平均频率约 29.5 Hz。

### 2.2 静态边（tf_static.launch）

[launch/tf_static.launch](launch/tf_static.launch) 用四个 `static_transform_publisher` 节点发布安装关系。四元数顺序为 x, y, z, w：

| 父 → 子 | 平移 (m) | 旋转 | 节点 | 说明 |
| --- | --- | --- | --- | --- |
| `base_link → laser` | (0.12, 0, 0.24) | (0, 0, 0, 1)，同向 | `laser_tf` | 自选：车体前方 0.12 m、上方 0.24 m 的激光雷达 |
| `base_link → imu_link` | (0, 0, 0.08) | (0, 0, 0, 1)，同向 | `imu_tf` | 自选：车体中心正上方 0.08 m 的 IMU |
| `base_link → camera_link` | (0.20, 0, 0.30) | (0, 0, 0, 1)，同向 | `camera_tf` | 题目指定：前方 0.20 m、上方 0.30 m，姿态与车体一致 |
| `camera_link → camera_optical_frame` | (0, 0, 0) | (−0.5, 0.5, −0.5, 0.5)，即 RPY (−90°, 0, −90°) | `camera_optical_tf` | 按 REP 103 的光学坐标系 |

### 2.3 坐标轴方向

- `base_link`（车体）：**X 向前、Y 向左、Z 向上**。
- `laser`、`imu_link`、`camera_link` 与 `base_link` 姿态相同，所以三轴方向与车体一致。
- `camera_optical_frame`（相机光学坐标系，REP 103）：**Z 向前（沿光轴）、X 向右、Y 向下**。对照车体轴：X_optical = −Y_base（向右），Y_optical = −Z_base（向下），Z_optical = +X_base（向前）。这就是从 `camera_link` 到 `camera_optical_frame` 要转 (−90°, 0, −90°) 的原因。

`tf_echo camera_link camera_optical_frame` 实测输出 RPY `[-90.000, -0.000, -90.000]` 度，四元数 `[0.500, -0.500, 0.500, -0.500]`；它是 launch 里 (−0.5, 0.5, −0.5, 0.5) 的反号，四元数 q 与 −q 表示同一个旋转，所以两者一致。

### 2.4 运行与运动前后读数

```bash
# 终端 A
roscore
# 终端 B：任务 2、3 用系统时间
rosparam set /use_sim_time false
rosrun turtlesim turtlesim_node
# 终端 C
rosrun beginner_tutorials pose_to_tf.py
# 终端 D
roslaunch ~/catkin_ws/src/beginner_tutorials/launch/tf_static.launch
# 终端 E：运动前读数
rosrun tf tf_echo odom base_link
# 终端 F：键盘控制节点
rosrun turtlesim turtle_teleop_key
```

运动（终端 G）：先前进，再原地左转；每条速度指令发一次（`-1`，latched 3 秒），随后发空指令停车：

```bash
rostopic pub -1 /turtle1/cmd_vel geometry_msgs/Twist '{linear: {x: 1.5}, angular: {z: 0.0}}'; sleep 2; rostopic pub -1 /turtle1/cmd_vel geometry_msgs/Twist '{}'
rostopic pub -1 /turtle1/cmd_vel geometry_msgs/Twist '{linear: {x: 0.0}, angular: {z: 1.0}}'; sleep 1.2; rostopic pub -1 /turtle1/cmd_vel geometry_msgs/Twist '{}'
```

上面的速度话题指令产生的是确定性的运动。另起一组同样的节点（新的 Turtlesim 实例，原点同样是 5.5444, 5.5444），用键盘控制节点 `turtle_teleop_key`（终端 F）的 ↑、← 方向键复测键控：按 ↑ 后乌龟前进，`odom → base_link` 平移到 (2.016, 0.000)；再按 ← 后原地左转，偏航 2.016 rad（115.508°）。方向键由脚本（xdotool）送出，不是手工按键。

![键盘控制节点 turtle_teleop_key 实测](images/02h_teleop_key.png)

图里上方是 pose_to_tf 记录的起点 (5.5444, 5.5444)，中间的 `tf_echo` 显示 `odom → base_link` 平移 (2.016, 0.000, 0.000)、RPY 2.016 rad = 115.508°、四元数 (0.000, 0.000, 0.846, 0.534)，下方是 `turtle_teleop_key` 的提示，右下是转向后的乌龟。

运动后再读：

```bash
rosrun tf tf_echo odom base_link
rosrun tf tf_echo odom camera_optical_frame
rosrun tf tf_echo base_link camera_link
rosrun tf tf_echo camera_link camera_optical_frame
rosrun tf tf_echo base_link laser
rosrun tf tf_echo base_link imu_link
# 在要保存 frames.pdf 的目录里执行
rosrun tf2_tools view_frames.py
```

**运动前**（乌龟在原点）：

![运动前 odom → base_link](images/02b_tf_before.png)

**运动后**（前进约 1.46 m 后左转约 55.9°）：

![运动后 odom → base_link](images/02c_tf_after_base.png)

汇总：

| 读数 | 运动前 | 运动后 |
| --- | --- | --- |
| `odom → base_link` 平移 (m) | (0.000, 0.000, 0.000) | (1.464, 0.000, 0.000) |
| `odom → base_link` 四元数 | (0, 0, 0, 1) | (0.000, 0.000, 0.469, 0.883) |
| `odom → base_link` 偏航 | 0° | 0.976 rad = 55.921° |
| `odom → camera_optical_frame` 平移 (m) | — | (1.576, 0.166, 0.300) |
| `odom → camera_optical_frame` RPY | — | (−90.000°, 0°, −34.079°) |

（“—”表示运动前没有单独抓这一项的读数。）

各直接父子关系的读数：

| 读数 | 平移 (m) | 旋转 |
| --- | --- | --- |
| `base_link → camera_link` | (0.200, 0.000, 0.300) | 四元数 (0, 0, 0, 1)，RPY 0 |
| `camera_link → camera_optical_frame` | (0.000, 0.000, 0.000) | 四元数 (0.500, −0.500, 0.500, −0.500)，RPY (−90°, 0°, −90°) |
| `base_link → laser` | (0.120, 0.000, 0.240) | 四元数 (0, 0, 0, 1)，RPY 0 |
| `base_link → imu_link` | (0.000, 0.000, 0.080) | 四元数 (0, 0, 0, 1)，RPY 0 |

![运动后 odom → camera_optical_frame](images/02d_tf_after_camera.png)

![camera_link → camera_optical_frame](images/02e_tf_after_optical_camera.png)

![base_link → laser](images/02f_tf_after_laser.png)

![base_link → imu_link](images/02g_tf_after_imu.png)

核对：车体在 odom 下偏航 55.921°，相机装在车体前方 0.20 m，它相对 odom 的 XY 位移应比车体多 `(0.20·cos 55.921°, 0.20·sin 55.921°) ≈ (0.112, 0.166)`。实测相机平移 (1.576, 0.166, 0.300) 比车体 (1.464, 0, 0) 多出 (0.112, 0.166)，z 多 0.300，与安装关系吻合。相机相对 odom 的偏航 −34.079° = 车体 55.921° − 90°，也符合光学坐标系比 `camera_link` 绕 Z 转 −90° 的定义。

### 2.5 TF 树（frames.pdf）

`view_frames.py` 生成的树见 [frames.pdf](frames.pdf)，渲染截图如下：

![TF 树](images/02a_tf_tree.png)

- 根节点是 `odom`；
- `odom → base_link` 由 `/pose_to_tf` 动态发布（约 29.5 Hz，Buffer length 5.05 s）；
- `base_link` 下面分出三条静态边：`laser`（`/laser_tf`）、`imu_link`（`/imu_tf`）、`camera_link`（`/camera_tf`）；`camera_link` 下面再挂 `camera_optical_frame`（`/camera_optical_tf`）。静态边频率显示 10000.0 Hz，表示它们只在启动时发一次、由 `/tf_static` 保存；
- 每个子坐标系都只有一个直接父级，没有断链或重复父级。连通链为 `odom → base_link → camera_link → camera_optical_frame`，另有 `base_link → laser` 和 `base_link → imu_link` 两个分支。

### 2.6 哪些相对位姿会变，哪些不变

| 变换 | 是否随运动改变 | 原因 |
| --- | --- | --- |
| `odom → base_link` | **变** | 由乌龟位姿实时计算：平移 (x−x0, y−y0)、偏航 θ 都在变 |
| `odom → camera_link`、`odom → camera_optical_frame`、`odom → laser`、`odom → imu_link` | **变**（相对 odom） | 它们是动态边与静态边的复合，车体一动就跟着动 |
| `base_link → laser`、`base_link → imu_link`、`base_link → camera_link` | **不变** | 传感器在车体上的安装位置，写在 `tf_static.launch` 里，是常数 |
| `camera_link → camera_optical_frame` | **不变** | 只是同一个相机坐标系的不同轴向约定，常数旋转 |

一句话：**相对世界（odom）的位姿随运动变；相对车体（base_link）的安装位姿不变。**

## 任务三：RViz 参考系

### 3.1 配置

保留任务二的 TF 不动，打开 RViz：

- Displays 添加 **Grid**、**TF**，以及一个 Axes 显示（名字设为 `Camera Axes`）：**Reference Frame = `camera_link`**，Length 0.35，Radius 0.02；
- 先加载 [odom.rviz](launch/rviz/odom.rviz)（Fixed Frame = `odom`）截图，再加载 [base_link.rviz](launch/rviz/base_link.rviz)（Fixed Frame = `base_link`）截图。两张图之间只改了 Fixed Frame，TF 树、Camera Axes 的 Reference Frame 都没改。

```bash
rosrun rviz rviz -d ~/catkin_ws/src/beginner_tutorials/launch/rviz/odom.rviz
rosrun rviz rviz -d ~/catkin_ws/src/beginner_tutorials/launch/rviz/base_link.rviz
```

### 3.2 两张截图对照

![Fixed Frame = odom](images/03_rviz_odom.png)

**图 1：Fixed Frame = `odom`。** 左侧 Global Options 显示 `Fixed Frame: odom`，Camera Axes 的 `Reference Frame: camera_link`。场景里 `odom` 固定在网格远端；`base_link` 和相机坐标轴一起出现在乌龟当前所在的位置（画面左下），几条轴叠在一起，还能看到 laser、imu_link 的标签。也就是说，观察基准是不动的 odom，车体（连同装在上面的传感器）相对 odom 移动。

![Fixed Frame = base_link](images/03_rviz_base_link.png)

**图 2：Fixed Frame = `base_link`。** 左侧 `Fixed Frame: base_link`，Camera Axes 的 `Reference Frame` 仍是 `camera_link`。场景里 `base_link` 和装在它上面的 camera、laser、imu 坐标轴聚在画面中间不动，`odom` 的标签被甩到右下角远处，两者之间有一条黄色的 TF 连线。也就是说，观察基准换成了车体自己，车体在原点不动，odom 相对车体后退。

### 3.3 为什么相机相对车体保持不变

- `camera_link` 是通过 `base_link → camera_link` 这条**静态**变换（平移 (0.20, 0, 0.30)，无旋转）挂在车体上的。车体在动时 `odom → base_link` 在变，但 `base_link → camera_link` 一直是同一个常数。
- RViz 的 Fixed Frame 只是“把哪个坐标系放在屏幕原点当观察基准”，切换它不会改变 TF 树里的任何数值。以 `base_link` 为基准时，相机的位置就是静态安装值，所以始终在车体前方 0.20 m、上方 0.30 m，方向和车体一致。
- 以 `odom` 为基准时，相机位置 = `odom → base_link` 复合 `base_link → camera_link`，车体一动它就跟着动（任务 2 里实测从 (0.200, 0, 0.300) 变成 (1.576, 0.166, 0.300)），但相对车体的那一份始终没变。
- 图中 `Camera Axes` 的 Reference Frame 在两张图里都是 `camera_link`，所以那组粗坐标轴画的始终是相机自己的坐标轴（X 向右、Y 向下、Z 向前），它跟着相机走，不是跟着 Fixed Frame 走。

## 任务四：Gazebo 与 rosbag

### 4.1 保存场景并通过 world_name 重载

1. 启动 Gazebo Classic 11，加载自带空世界（只有地面、太阳和默认相机视角）。
2. 在 Gazebo 里把场景保存为 [worlds/week3.world](worlds/week3.world)（SDF 1.7，含 `sun`、`ground_plane`、ODE 物理参数和保存时的 `gui` 相机位姿）。
3. 关闭 Gazebo，用 [launch/gazebo_week3.launch](launch/gazebo_week3.launch) 重载该世界并生成车模：

```bash
roslaunch beginner_tutorials gazebo_week3.launch world_name:=$HOME/catkin_ws/src/beginner_tutorials/worlds/week3.world
```

launch 文件做了两件事：

- `include $(find gazebo_ros)/launch/empty_world.launch`，把 `world_name` 传给它（`paused=false`、`use_sim_time=true`、`gui=true`、`headless=false`）；
- 用 `spawn_model` 把 `$(find beginner_tutorials)/urdf/week3_four_wheels.urdf` 读入参数 `robot_description`，以模型名 `week3_four_wheels`、初始位置 (0, 0, 0.20) 生成到场景里。

### 4.2 四轮车 URDF

[urdf/week3_four_wheels.urdf](urdf/week3_four_wheels.urdf) 是原生 URDF：

| 部件 | 几何 | 质量 | 惯性 (ixx, iyy, izz) |
| --- | --- | --- | --- |
| 底盘 `base_link` | 长方体 0.48 × 0.34 × 0.10 m | 3.0 kg | 0.0314, 0.0601, 0.0865 kg·m² |
| 四个车轮（`front_left_wheel`、`front_right_wheel`、`rear_left_wheel`、`rear_right_wheel`） | 圆柱 半径 0.08 m、宽 0.04 m（visual 与 collision 都绕 X 转 90° 立起来） | 每个 0.3 kg | 0.00052, 0.00096, 0.00052 kg·m² |

- 每个 link 都有 `<visual>`、`<collision>`、`<inertial>`；
- 四个关节 `front_left_wheel_joint` 等类型都是 `continuous`，父 `base_link`、子为对应车轮，转轴 `axis = 0 1 0`，安装位置 `(±0.15, ±0.205, −0.07)`（前后轮距 0.30 m，左右轮距 0.41 m），带阻尼 0.05。

驱动插件（写在 `<gazebo>` 里）：

```xml
<plugin name="skid_steer_drive_controller" filename="libgazebo_ros_skid_steer_drive.so">
  <leftFrontJoint>front_left_wheel_joint</leftFrontJoint>
  <rightFrontJoint>front_right_wheel_joint</rightFrontJoint>
  <leftRearJoint>rear_left_wheel_joint</leftRearJoint>
  <rightRearJoint>rear_right_wheel_joint</rightRearJoint>
  <wheelSeparation>0.41</wheelSeparation>
  <wheelDiameter>0.16</wheelDiameter>
  <robotBaseFrame>base_link</robotBaseFrame>
  <torque>20</torque>
  <commandTopic>cmd_vel</commandTopic>
  <odometryTopic>odom</odometryTopic>
  <odometryFrame>odom</odometryFrame>
  <odometrySource>world</odometrySource>
  <broadcastTF>true</broadcastTF>
  <publishWheelTF>false</publishWheelTF>
  <publishWheelJointState>true</publishWheelJointState>
</plugin>
```

四个轮关节全部交给插件，不是只驱动两个轮子；它订阅 `/cmd_vel`（`geometry_msgs/Twist`），发布 `/odom`（`nav_msgs/Odometry`）并广播 `odom → base_link` 的 TF。`odometrySource` 为 `world`，所以 `/odom` 里的位姿是 Gazebo 世界里的位姿。

![Gazebo 中的四轮车和 week3.world 场景](images/04a_gazebo.png)

### 4.3 键盘控制与录制

```bash
# 终端 A：Gazebo + 车模（上一节）
# 终端 B：键盘控制（默认 speed=0.5 m/s，turn=1.0 rad/s）
rosrun teleop_twist_keyboard teleop_twist_keyboard.py
# 终端 C：录制
rosbag record -O ~/w3out/bag/week3_trajectory.bag /cmd_vel /odom /tf
```

按键：`i` 前进（linear.x = +0.5）、`,` 后退（linear.x = −0.5）、`j` 左转（angular.z = +1.0）、`l` 右转（angular.z = −1.0）、`k` 停车。实际录制时按键由脚本按顺序送出：`i → k → , → k → j → k → i → k → l → k → i → k`，共 12 次，所以 `/cmd_vel` 里正好 12 条消息。录制前另做过一次后退核对：按 `,` 后从 `/gazebo/model_states` 读到小车从 x = 0 退到 x = −1.145 m。录完后先停录制，等 bag 写完索引再查看。

没有录 `/tf_static`：这个车模的 URDF 里没有静态 TF 发布节点，任务二、三的 turtlesim 和静态 TF 进程在开始任务四前已经全部关闭，录制时没有任何节点发布 `/tf_static`。bag 里 `/tf` 中的变换全部是插件广播的 `odom → base_link`。

### 4.4 rosbag info 与轨迹

![rosbag info](images/04b_rosbag_info.png)

| 项目 | 实测值 |
| --- | --- |
| 文件 | `bags/week3_trajectory.bag`（2.9 MB，未压缩） |
| 时长 | 1:05（65 s），起始 409.64 s，结束 474.90 s |
| 消息总数 | 6536 |
| `/cmd_vel` | 12 条，`geometry_msgs/Twist` |
| `/odom` | 3260 条，`nav_msgs/Odometry`（约 50 Hz） |
| `/tf` | 3264 条，`tf2_msgs/TFMessage`（约 50 Hz） |

注意 `rosbag info` 里起始时间显示为 `Jan 01 1970 08:06:49.64 (409.64)`：录制时 `/use_sim_time` 为 true，bag 里的时间戳是 Gazebo 的仿真时间（从 0 开始计），换算成日期就是 1970-01-01 之后 409.64 s，并不是真的在 1970 年录的。

读包统计 `/cmd_vel` 与 `/odom`：

| 仿真时间 (s) | 指令 | 结果 |
| --- | --- | --- |
| 438.80 | `i`：linear.x = +0.5 | 从 (−0.205, 0.000) 前进到 (1.073, 0.000)，偏航 0 |
| 442.52 | `,`：linear.x = −0.5 | 倒车到 (−0.178, 0.000)，位移 −1.250 m，偏航仍为 0 |
| 446.29 | `j`：angular.z = +1.0 | 原地左转，偏航 0.010 → 2.046 rad |
| 449.59 | `i`：linear.x = +0.5 | 沿偏航约 2.0 rad 方向前进到 (−0.678, 1.054) |
| 452.90 | `l`：angular.z = −1.0 | 原地右转，偏航 1.991 → 1.312 rad |
| 454.92 | `i`：linear.x = +0.5 | 前进到终点 (−0.537, 1.983)，偏航 1.348 rad |

（每条运动指令后面都有一次 `k` 的零速度消息，时间分别在 441.35、445.04、448.55、451.94、453.64、456.82 s。）录制开始时小车停在 (−0.209, 0.000)，前 29 s 是按键前的静止段，最后约 18 s 是停车后的静止段。终点位姿 x = −0.537 m、y = 1.983 m、yaw = 1.348 rad。轨迹形状是“直行—后退—左转—直行—右转—直行”。

### 4.5 关闭 Gazebo 后用 RViz 回放

回放前先结束 Gazebo（`gzserver`、`gzclient` 都关闭）和 teleop，只保留 roscore。RViz 用 [replay.rviz](launch/rviz/replay.rviz)：Fixed Frame `odom`，Displays 为 Grid、TF、Odometry（Topic `/odom`，Keep 200，Shape Arrow，Position Tolerance 0.05）。

```bash
# 终端 A：roscore
# 终端 B：让所有节点使用仿真时间
rosparam set /use_sim_time true
# 终端 C：RViz
rosrun rviz rviz -d ~/catkin_ws/src/beginner_tutorials/launch/rviz/replay.rviz
# 终端 D：回放 bag，并由 rosbag 发布 /clock
rosbag play --clock ~/w3out/bag/week3_trajectory.bag
```

![关闭 Gazebo 后 RViz 回放](images/04c_rviz_replay.png)

RViz 里 Fixed Frame 是 `odom`，Odometry 显示状态 `Status: Ok`、Topic `/odom`，红色箭头是保留的历史里程计位姿（Keep 200），可以看到直行、后退、左转、直行、右转、直行的各段（后退段和第一段直行在同一条线上）；黄色线是 TF 的 `odom → base_link`。图里没有 Gazebo 窗口。截图前用滚轮把视角拉远（Orbit Distance 7.08）以看全轨迹，所以标题栏的 `replay.rviz*` 带星号；显示配置没有改。

### 4.6 回放时的时钟从哪里来

- 任务 4 的节点都开了 `/use_sim_time = true`，它们不看电脑的系统时钟，而是订阅 `/clock` 话题（`rosgraph_msgs/Clock`），用里面的时间作为“现在”。
- 跑 Gazebo 时，`/clock` 由 Gazebo（`/gazebo` 节点）根据仿真世界的时间发布。实测：`rosparam get /use_sim_time` 为 `true`，`rostopic info /clock` 的 Publishers 只有 `/gazebo`，`rostopic echo /clock/clock` 连续读到 371.234 s → 371.243 s，同一时刻 Gazebo 状态栏的 Sim Time 在走、小车在场景里。**Gazebo 关掉以后 `/clock` 就没人发了**，这时直接回放，RViz 会因为等不到时间而不动。
- `rosbag play --clock` 让 rosbag 自己当时钟源：它按 bag 里记录的时间戳把每条消息“按时”放出，同时用这些时间戳发布 `/clock`。所以回放时的时间来自 **bag 文件里记录的仿真时间**，由 `rosbag play --clock` 发布，不是 Gazebo，也不是系统时间。
- 回放时的实测证据：在干净的 ROS Master 里（`gzserver`、`gzclient` 都没有运行，`rosnode list` 只有 `/play_…`、`/rviz_…`、`/rosout`），回放时 `rostopic info /clock` 显示 `Type: rosgraph_msgs/Clock`，Publishers 只有 `/play_1797928470568215728`；`rostopic echo /clock/clock` 读到 456.434 s → 456.546 s，在往前走；同一时刻 RViz 正在用这组时间刷新轨迹。

![Gazebo 运行中：/clock 由 /gazebo 发布并随仿真更新](images/04e_gazebo_clock.png)

![关闭 Gazebo 后回放：/clock 的唯一发布者是 rosbag play](images/04d_replay_clock.png)

## 排错记录

1. **四轮车能直行但转不动。** 一开始用 `teleop_twist_keyboard` 按 `j`，有时车不动；用 `/gazebo/link_states` 看轮子转速，轮子在转（约 ±2.56 rad/s）但车体不转。原因是 URDF 里车轮只设了 `mu1/mu2`，没有指定摩擦第一方向 `fdir1`，Gazebo 的 ODE 会自动选方向，侧向摩擦（mu2=0.6）太大，四轮差速转向时轮子“搓不动”。在四个轮子的 `<gazebo reference=…>` 里加上 `<fdir1>1 0 0</fdir1>`（滚动方向为 X），`mu1=1.0`（纵向抓地）、`mu2=0.1`（侧向取小，便于差速转向时打滑），用 `gz sdf -p` 确认参数已写进碰撞体，之后按键转向正常（实测角速度约 0.9 rad/s）。
2. **按键脚本有时“没反应”。** `rostopic pub -r 20` 配 `timeout` 或脚本送键太快时，车偶尔不动；改成每条指令后停一下再送下一个键，并写了一个小脚本以 20 Hz 发 `/cmd_vel` 同时读车体位姿，才定位到是上面的摩擦问题，不是按键问题。
3. **`rostopic echo -b` 读 `.active` 文件报错。** 录制还在进行时 bag 没有索引，等录制结束（文件不再是 `.active`）后再 `rosbag info` / 读包就正常了。
4. **虚拟机内存只有 2 GB，`gzclient` 很吃 CPU。** 仿真实时率一度掉到 0.2 左右，Gazebo 界面响应很慢；录制时关掉不需要的 RViz，录完先关 Gazebo 再做回放。
5. **`pkill -f` 误杀自己。** 在脚本里用 `pkill -f 'roslaunch …'` 会把包含同样字符串的当前 shell 也杀掉，改成匹配 `[x]` 或按进程名 `-x` 来杀。
6. **RViz 回放时弹出的 “ROS 1 End-of-Life” 对话框**只是提示，点 OK 即可，不影响显示。
7. **回放结束后终端里的 `rostopic echo /clock` 一直不返回。** 回放结束后 `/clock` 不再发布，`rostopic echo` 会一直等；重新 `rosbag play --clock` 后再读即可（报告里的时钟截图就是在回放进行中抓的）。

## 验收与总结

### 提交文件和逐项验收

| 任务 | 要求 | 我的提交 |
| --- | --- | --- |
| 1. ROS 服务 | 自定义 srv、服务端常驻、客户端传两个整数并显示结果、改构建配置、截图和说明谁发送/计算/返回 | [srv/AddTwoInts.srv](srv/AddTwoInts.srv)、[scripts/add_two_ints_server.py](scripts/add_two_ints_server.py)、[scripts/add_two_ints_client.py](scripts/add_two_ints_client.py)、[CMakeLists.txt](CMakeLists.txt)、[package.xml](package.xml)、`images/01*.png`、本报告 1.2 节 |
| 2. 三维 TF | 动态 `odom → base_link`；静态分支 laser、imu_link、camera_link、camera_optical_frame；`tf_echo` 运动前后读数；`frames.pdf`；说明坐标轴和哪些位姿会变 | [scripts/pose_to_tf.py](scripts/pose_to_tf.py)、[launch/tf_static.launch](launch/tf_static.launch)、[frames.pdf](frames.pdf)、`images/02*.png`、本报告 2.1–2.6 节 |
| 3. RViz 参考系 | Fixed Frame 分别为 odom 和 base_link 的两张对比图；说明参考系和相机相对车体不变的原因 | [launch/rviz/odom.rviz](launch/rviz/odom.rviz)、[launch/rviz/base_link.rviz](launch/rviz/base_link.rviz)、`images/03_rviz_odom.png`、`images/03_rviz_base_link.png`、本报告任务三 |
| 4. Gazebo / rosbag | 保存并重载 world；四轮车 URDF；键盘控制；录 `/cmd_vel /odom /tf`；`rosbag info`；关 Gazebo 后 RViz 回放；说明话题和时钟 | [worlds/week3.world](worlds/week3.world)、[urdf/week3_four_wheels.urdf](urdf/week3_four_wheels.urdf)、[launch/gazebo_week3.launch](launch/gazebo_week3.launch)、[launch/rviz/replay.rviz](launch/rviz/replay.rviz)、[bags/week3_trajectory.bag](bags/week3_trajectory.bag)、`images/04*.png`、本报告任务四 |

### 文件怎么放

本目录 `宋美希-组2-2025030027-第3周/` 的最外层：本报告（草稿和终稿）、[frames.pdf](frames.pdf)、[CMakeLists.txt](CMakeLists.txt)、[package.xml](package.xml)。七个子目录：

- `images/`：全部实测截图（17 张，正文按相对路径引用）；
- `srv/`：服务定义 `AddTwoInts.srv`；
- `scripts/`：本周三个 Python 脚本；
- `launch/`：`tf_static.launch`、`gazebo_week3.launch`，以及 `rviz/` 下三份 RViz 配置；
- `urdf/`：四轮车模型 `week3_four_wheels.urdf`；
- `worlds/`：保存的场景 `week3.world`；
- `bags/`：实录的 `week3_trajectory.bag`。

### 学到的知识和范围

- 话题是单向的“广播”，服务是“请求—响应”：客户端发请求后要等，服务端算完返回，Master 只牵线不算数。
- TF 树里要把“相对世界的运动”（`odom → base_link`，会变）和“相对车体的安装”（`base_link → 传感器`，不变）分开；传感器坐标系和光学坐标系轴向不同，需要用 REP 103 的四元数转换。
- RViz 的 Fixed Frame 只是观察基准，切换它不改变 TF；同一棵树换个基准看，能更清楚地看出哪些量是相对的、哪些量是绝对的。
- 仿真里的时间由 `/clock` 统一发布；录包时用仿真时间，回放时用 `rosbag play --clock` 把 bag 里的时间重新发出来，才能在不启动 Gazebo 的情况下复现轨迹。
- 本周全部在 Ubuntu 的仿真环境里完成，还没有在实体小车上验证。
