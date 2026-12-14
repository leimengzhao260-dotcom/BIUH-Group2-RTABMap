# Week 3 实验报告：ROS 服务、TF、RViz 与四轮车仿真

**GitHub 目录导航：** [第 2 组 Week3](https://github.com/leimengzhao260-dotcom/BIUH-Group2-RTABMap/tree/main/Week3) · [赵雷蒙 · Week 3 提交目录](https://github.com/leimengzhao260-dotcom/BIUH-Group2-RTABMap/tree/main/Week3/%E8%B5%B5%E9%9B%B7%E8%92%99-%E7%BB%842-2025020043-%E7%AC%AC3%E5%91%A8)

**材料直达：** [截图](images/) · [TF 树 PDF](frames.pdf) · [服务定义](srv/) · [Python 源码](scripts/) · [启动及 RViz 配置](launch/) · [车模](urdf/) · [仿真场景](worlds/) · [实录 bag](bags/)

**赵雷蒙｜第 2 组｜2025020043**  
**项目**：基于小车的 RTAB-Map 建图与自主导航  
**任务依据**：王老师在实习群发布的《Week3任务要求.pdf》（2026-12-11，共 5 页）  
**本次实测**：2026-12-15，北京时间；Windows 本机 VirtualBox 中的 Ubuntu 20.04。  
**提交位置**：第 2 组共享仓库的个人周目录。

- [任务与环境](#任务与环境)
- [任务一：ROS 服务](#任务一ros-服务)
- [任务二：三维-tf-树](#任务二三维-tf-树)
- [任务三：rviz-参考系](#任务三rviz-参考系)
- [任务四：gazebo-与-rosbag](#任务四gazebo-与-rosbag)
- [排错记录](#排错记录) · [验收与总结](#验收与总结)

## 任务与环境

| 任务 | 核心问题 | 主要验收依据 |
| --- | --- | --- |
| 1. ROS 服务 | 客户端如何发送两个整数并收到服务结果？ | Catkin 编译、服务类型和两次实测应答 |
| 2. 三维 TF | 车体运动时，哪些坐标变换改变、哪些不变？ | TF 树 PDF、运动前后读数、传感器安装表 |
| 3. RViz | 切换 Fixed Frame 后如何解释同一棵 TF 树？ | 同一测试的两张参考系截图 |
| 4. Gazebo / rosbag | 怎样把仿真里的运动留成可脱离 Gazebo 回放的记录？ | 四轮车、实际 bag、话题统计、RViz 回放和时钟证据 |

### 环境与运行约定
沿用 Ubuntu 20.04、ROS 1 Noetic、Python 3 和 Week 2 的 `beginner_tutorials` 包。在新的 Week 3 Catkin 工作空间复用该包的副本，避免更改 Week 2 原始文件。实测 `rosversion -d` 返回 `noetic`，`rospack find beginner_tutorials` 定位到 `~/Week3/workspace/src/beginner_tutorials`。从 Ubuntu 现有软件源获取缺少的工具并解包到 Week 3 私有目录，运行时临时加入 `ROS_PACKAGE_PATH`，未修改系统软件源。两项私有工具的实测入口分别是 `~/Week3/deps/opt/ros/noetic/lib/tf2_tools/view_frames.py`、`~/Week3/deps/opt/ros/noetic/lib/teleop_twist_keyboard/teleop_twist_keyboard.py`；如果软件已按常规方式安装，下面的 `rosrun` 命令可直接使用。Gazebo 使用 Classic 11。以下命令按用途分终端执行；每个终端都先加载 ROS 和同一 Catkin 工作空间，再连同一个 ROS Master。任务 2、3 用系统时间，任务 4 录制和回放用仿真时间。

## 任务一：ROS 服务

### 1.1 接口与构建
在 [AddTwoInts.srv](srv/AddTwoInts.srv) 中用三个 `int64` 字段定义请求量 `a`、`b` 和响应 `sum`。修改 [CMakeLists.txt](CMakeLists.txt) 和 [package.xml](package.xml)，加入服务生成及运行依赖，运行 `catkin_make` 并重新加载环境。启动 [服务端](scripts/add_two_ints_server.py) 注册 `/add_two_ints`，再从 [客户端](scripts/add_two_ints_client.py) 发送请求。客户端传入两个数并打印应答，真正执行加法的是服务端；服务端返回结果后继续监听。

### 1.2 运行与复查

先由 `catkin_make` 生成 Python 服务类型，再通过 `source devel/setup.bash` 加载工作空间。服务端和客户端都使用此生成类型。下面以本机路径为例，三个角色分终端运行：

```bash
source /opt/ros/noetic/setup.bash
source "$HOME/Week3/workspace/devel/setup.bash"
# 终端 A：roscore
# 终端 B
rosrun beginner_tutorials add_two_ints_server.py
# 终端 C
rosservice type /add_two_ints
rosrun beginner_tutorials add_two_ints_client.py 12 30
rosrun beginner_tutorials add_two_ints_client.py -8 3
```

`/add_two_ints` 是运行中的服务名；`beginner_tutorials/AddTwoInts` 是通信双方共享的接口类型。先验证正整数，再用负数确认不是预设的固定结果。

![实测：Noetic、工作空间与两组服务应答](images/01_ros_service.png)

| 运行项 | 实测结果 |
| --- | --- |
| `rosservice type /add_two_ints` | `beginner_tutorials/AddTwoInts` |
| 客户端输入 `12 30` | 42 |
| 客户端输入 `-8 3` | -5 |

## 任务二：三维 TF 树

### 2.1 建立动态边和静态分支
结束求和服务端，任务 2 与 3 使用系统时间（`/use_sim_time=false`），只开一个 Turtlesim 实例。[位姿桥接脚本](scripts/pose_to_tf.py) 订阅 `/turtle1/pose`，以第一帧的 X、Y 为原点，使用当前 ROS 时间戳、实时 XY 位移和偏航角更新 `odom → base_link`。启动 [静态 TF](launch/tf_static.launch)，再让乌龟平移和转向。首次数值对照用速度话题产生同一段确定性运动；另用脚本向真实键盘节点送方向键，验证键控，乌龟实测到 `(9.844, 9.657)`、偏航约 `1.376 rad`。方向键由控制脚本送出，并非手工操作。

| 父 → 子 | 平移（m） | 旋转 |
| --- | --- | --- |
| `base_link → laser` | (0.12, 0, 0.24) | 同向 |
| `base_link → imu_link` | (0, 0, 0.08) | 同向 |
| `base_link → camera_link` | (0.20, 0, 0.30) | 同向 |
| `camera_link → camera_optical_frame` | (0, 0, 0) | 四元数 (−0.5, 0.5, −0.5, 0.5)，顺序 x/y/z/w |

光学坐标轴按 REP 103：X 向右、Y 向下、Z 向前；相对于车体约定的 X 前、Y 左、Z 上，光学轴依次是 −Y、−Z、+X。用 `tf_echo` 分别核对动态链和各直接父子关系；用 `tf2_tools/view_frames.py` 导出 [frames.pdf](frames.pdf)。连通路径为 `odom → base_link → camera_link → camera_optical_frame`，另有 laser 与 imu_link 两个车体分支。图中以 odom 为根，每个子 frame 只有一个直接父级。Turtlesim 位姿在这里是车体平面运动的输入，不当作真实机器人里程计。

![任务二：本机生成的 TF 树（frames.pdf 渲染）](images/02a_tf_tree.png)

### 2.2 运动前后怎么核对

结束任务一服务端，保留 Master；先让乌龟停在起点，待 TF 发布后取第一次读数，再平移、转向、停车，取第二次读数。下列持续运行的命令分别开终端；`$WK3` 指向交付版 `Week3/`。没有把静态安装关系写到每次动态回调里。

```bash
rosparam set /use_sim_time false
rosrun turtlesim turtlesim_node
rosrun beginner_tutorials pose_to_tf.py
roslaunch "$WK3/launch/tf_static.launch"
rosrun turtlesim turtle_teleop_key
# 静止和移动后分别核对
rosrun tf tf_echo odom base_link
rosrun tf tf_echo odom camera_optical_frame
rosrun tf tf_echo base_link camera_link
rosrun tf tf_echo camera_link camera_optical_frame
# 在要保存 frames.pdf 的目录执行
rosrun tf2_tools view_frames.py
```

![任务二：运动前后和直接父级读数，来自实测日志回看](images/02b_tf_readings.png)

| 读数 | 运动前 | 运动后 |
| --- | --- | --- |
| `odom → base_link` 平移 | (0, 0, 0) | (2.025, 1.238, 0) |
| `odom → base_link` 偏航 | 0° | 62.567° |
| `odom → camera_optical_frame` 平移 | (0.200, 0, 0.300) | (2.117, 1.416, 0.300) |

车体以及相机相对 odom 的位置随车改变；相机相对车体固定。运动后相机多出的 XY 分量约为 (0.092, 0.178)，与 0.20 m 前移量随车体偏航转动一致。

## 任务三：RViz 参考系
保留任务二的 TF，打开 RViz，添加 TF 和 Axes，Axes 的 Reference Frame 都设为 `camera_link`。
- Fixed Frame 为 `odom`：从不随车体移动的基准观察车体、相机。乌龟移动后，两者都会相对 odom 移动。
- Fixed Frame 为 `base_link`：观察基准改为车体，车体原点不动，相机仍然保持向前 0.20 m、向上 0.30 m 的安装关系。切换只是改变观察参考系，不改变 TF。

### 3.1 两张图怎么对照

用同一次转向后的 TF 状态，先后加载配套的 [odom 配置](launch/rviz/odom.rviz) 和 [base_link 配置](launch/rviz/base_link.rviz)，例如 `rosrun rviz rviz -d "$WK3/launch/rviz/odom.rviz"`。对照两图左侧的 **Global Options → Fixed Frame** 和 **Camera Axes → Reference Frame**，再看场景里 `base_link`、`camera_link` 的坐标轴。视角追踪车体只为把坐标轴留在视野内；真正改变坐标显示基准的是 Fixed Frame。相机 Axes 的 Reference Frame 两张图都不改。

![RViz 固定参考系为 odom](images/03_rviz_odom.png)

![RViz 固定参考系为 base_link](images/03_rviz_base_link.png)

## 任务四：Gazebo 与 rosbag

### 4.1 保存场景、重载四轮车
结束 Turtlesim 与 TF 发布进程，使用独立 ROS Master。先由 Gazebo 加载自带空世界，再将该空场景保存为 [worlds/week3.world](worlds/week3.world)，通过 [启动文件](launch/gazebo_week3.launch) 的 `world_name` 重载：在本提交目录下运行 `roslaunch "$PWD/launch/gazebo_week3.launch" world_name:="$PWD/worlds/week3.world" model_file:="$PWD/urdf/week3_four_wheels.urdf"`。采用原生 URDF 定义 [四轮车](urdf/week3_four_wheels.urdf)：一个底盘、四个连续转动轮关节，以及可视、碰撞、质量和惯性参数。四轮差速插件订阅 `/cmd_vel` 并发布 `/odom` 和 `odom → base_link`。仿真中 `/clock` 连续读数从 2.426 s 到 2.427 s；Gazebo 日志确认模型成功生成。车体长 0.48 m，宽 0.34 m，质量 3 kg；各轮半径 0.08 m，左右轮中心距 0.41 m。驱动插件使用四个轮关节，不是只驱动两个轮子。

![Gazebo 中已加载的四轮小车](images/04_gazebo.png)

### 4.2 键盘操作与 bag 录制

键盘节点通过伪终端收到前进、转向、停车和后退按键（脚本传入，未声称手工操作）。录制 [week3_trajectory.bag](bags/week3_trajectory.bag)，时长 17.5 s、共 1,906 条消息：`/cmd_vel` 150 条（48 前进、32 后退、32 转向、38 停车，分类按本次速度阈值），`/odom` 878 条，`/tf` 878 条。录包中的里程计首尾位置为约 (0.000, −0.002) 和 (0.392, −0.007) m；TF 边为 `odom → base_link`。本车模没有独立静态 TF 发布器，将先前 Turtle TF 节点关闭后录制，因此没有录入无关 `/tf_static`。
用 `teleop_twist_keyboard` 的 `i`、`,`、`j`、`k` 分别发出前进、后退、转向、停车命令。本车的实测包先停止录制、等待索引落盘，再做信息核对。复跑时用新文件名，不覆盖已提交的实录包。

```bash
rosrun teleop_twist_keyboard teleop_twist_keyboard.py _speed:=0.22 _turn:=0.60
rosbag record -O bags/week3_repeat.bag /cmd_vel /odom /tf
rosbag info bags/week3_trajectory.bag
```

![任务四：实录包信息与运动指令分类核验](images/04b_rosbag_info.png)

- `/cmd_vel` 是发送给驱动的线速度和角速度命令；`/odom` 是里程计位姿与速度；`/tf` 是坐标系之间随时间变化的变换。

### 4.3 关闭 Gazebo 后回放
- 回放时不重启 Gazebo，RViz 的 Fixed Frame 指向 `odom`，添加 TF 及订阅 `/odom` 的 Odometry 显示，Keep 调为 200。设置 `/use_sim_time=true` 后运行 `rosbag play --clock bags/week3_trajectory.bag`，回放时的 `/clock` 由 rosbag 按记录时间发布，不由 Gazebo 发布。

实测 `rostopic info /clock` 确认回放时的唯一时钟发布者为 `/play_...`，RViz 正在订阅该时钟。为排除仿真节点残留，另在干净的 ROS Master 中复核并抓图。

```bash
rosparam set /use_sim_time true
rosrun rviz rviz -d "$WK3/launch/rviz/replay.rviz"
# 另一终端，启动回放而非 Gazebo
rosbag play --clock "$WK3/bags/week3_trajectory.bag"
rostopic info /clock
```

图中的红色箭头是保留的历史里程计位姿，不是车道线或 mapping 结果。通过 `/clock` 发布者检查，可以区分“看起来在动”和“确实由 bag 驱动 RViz”。

![任务四：回放时钟与唯一发布者](images/05b_replay_clock.png)

![关闭 Gazebo 后以 odom 为参考系回放](images/05_rviz_replay.png)

## 排错记录
1. ROS Noetic 的 `rosservice` 没有 `wait` 子命令；改成客户端调用 `rospy.wait_for_service`，重测后两组算例均成功。
2. Ubuntu 未预装 `tf2_tools` 与 `teleop_twist_keyboard`；从现有 APT 源下载并解包到 Week 3 目录，分别实测生成 TF 图与四轮车键控。
3. Gazebo 11 的 `gz world` 不支持 `--save`；改为保存已启动的自带空场景定义副本，再通过 `world_name` 重载。录制结束时键盘节点退出超时；用 `rosbag info` 确认 bag 已写完，再读包逐项核对运动指令、里程计与 TF。
4. 第一次抓取两张全屏图相同，不能用来证明不同参考系；随后在 Ubuntu 虚拟机内的独立显示上抓取 RViz 窗口。把 Fixed Frame 和 Camera Axes 配置展开；回放时关闭盖住轨迹的协方差外观，只保留实测里程计轨迹与 TF。
5. 提交版 CMake 一度登记了 Week 2 的演示脚本，但本周没有打包那些脚本。提交版去掉这三条旧安装入口，Week 2 原包不改；另开纯净 Catkin 工作空间用最终提交源码重新编译、再调用服务。

## 验收与总结

### 提交文件和逐项验收
| 任务 | 结果和材料 |
| --- | --- |
| ROS 服务 | Catkin 编译通过；两次请求正常；服务定义、脚本、构建配置齐 |
| TF | 动态与静态变换实测；`frames.pdf`、TF 脚本和静态 launch 齐 |
| RViz | 适用同一 TF 树、不同 Fixed Frame；证据见任务三 |
| Gazebo 与录放 | 四轮车与世界已运行；实录 bag 已核验；回放证据见任务四 |

### 文件怎么放

`Week3/` 根目录保留本报告、`frames.pdf`、`CMakeLists.txt`、`package.xml`。七个一级目录分别是 `images/`（证据图）、`srv/`（服务定义）、`scripts/`（本周源码）、`launch/`（启动文件和可复查的 RViz 配置）、`urdf/`（车模）、`worlds/`（世界文件）、`bags/`（实录包）。这里的分类按任务书，报告和 TF PDF 不另套 `doc/`，Python 代码也不额外套 `code/`。将 `Week3/` 内材料上传自己的仓库对应周目录，压缩包只用于汇总交组长。

### 学到的知识和范围

本周从 Week 2 的单向话题通信扩展到了请求/响应、坐标链与仿真数据回放。关键是分清车体相对世界的动态变换与相机相对车体的固定安装关系，也要分清仿真产生的原始时钟与录包回放产生的时钟。本周结果仅适用于 Ubuntu 内的仿真，尚未验证实体小车。
