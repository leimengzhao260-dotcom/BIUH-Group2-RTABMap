# ROS Noetic 第三周综合实验报告

**GitHub 提交目录：** [第 2 组 Week3 · 本人目录](https://github.com/leimengzhao260-dotcom/BIUH-Group2-RTABMap/tree/main/Week3/%E5%A7%9C%E9%9B%A8%E5%90%AB-%E7%BB%842-x20250116-%E7%AC%AC3%E5%91%A8)

**姓名：** 姜雨含 
**学号：** x20250116  
**组别：** 第2组  
**实验环境：** Ubuntu 20.04、ROS Noetic、Gazebo 11、RViz  
**工作空间：** `~/catkin_ws`  
**功能包：** `beginner_tutorials`

---

## 1. 实验任务与总体思路

本周实验主要围绕 ROS 中的服务通信、坐标变换、可视化工具以及机器人仿真展开，具体包括以下四项任务：

1. 创建并测试 `AddTwoInts` ROS Service；
2. 使用 turtlesim 和 TF 建立机器人坐标变换树；
3. 使用 RViz 对比不同 Fixed Frame 下的可视化结果；
4. 创建四轮小车 URDF 模型，在 Gazebo 中控制小车运动，并使用 rosbag 记录实验数据。

本次实验没有只关注某一条命令是否能够执行，而是按照完整的 ROS 工程流程进行：

```text
定义接口或模型
    ↓
配置功能包依赖
    ↓
编译工作空间
    ↓
启动 ROS 节点
    ↓
观察运行结果
    ↓
使用工具验证
    ↓
保存实验截图和数据
```

通过这种方式，可以判断问题到底出现在文件定义、依赖配置、编译阶段，还是节点运行阶段。

---

## 2. 实验环境与工作空间结构

本次实验在 Oracle VirtualBox 中运行 Ubuntu 20.04，使用 ROS Noetic 作为机器人软件框架。

实验工作空间结构如下：

```text
~/catkin_ws/
└── src/
    └── beginner_tutorials/
        ├── srv/
        │   └── AddTwoInts.srv
        ├── scripts/
        │   ├── add_two_ints_server.py
        │   ├── add_two_ints_client.py
        │   └── pose_to_tf.py
        ├── urdf/
        │   └── week3_car.urdf
        ├── worlds/
        │   └── week3.world
        ├── bags/
        │   └── week3_motion.bag
        └── images/
            ├── frames.pdf
            └── 实验截图
```

在运行 ROS 程序前，需要加载 ROS 环境和当前工作空间环境：

```bash
source /opt/ros/noetic/setup.bash
source ~/catkin_ws/devel/setup.bash
```

其中，第一条命令加载 ROS Noetic 环境，第二条命令加载当前工作空间中编译生成的功能包和消息。

---

## 3. 任务一：ROS Service AddTwoInts

### 3.1 任务目标

本任务要求创建一个 ROS Service，实现两个整数相加。

客户端发送两个整数 `a` 和 `b`，服务端接收请求后计算：

```text
sum = a + b
```

然后将计算结果返回给客户端。

### 3.2 服务接口设计

首先创建服务目录：

```bash
mkdir -p ~/catkin_ws/src/beginner_tutorials/srv
```

创建服务接口文件：

```bash
nano ~/catkin_ws/src/beginner_tutorials/srv/AddTwoInts.srv
```

服务接口内容如下：

```text
int64 a
int64 b
---
int64 sum
```

横线以上表示请求数据，横线以下表示响应数据。

这意味着客户端需要发送两个 `int64` 类型的整数，服务端返回一个 `int64` 类型的结果。

使用以下命令检查文件内容：

```bash
cat ~/catkin_ws/src/beginner_tutorials/srv/AddTwoInts.srv
```

检查结果如下：

```text
int64 a
int64 b
---
int64 sum
```


### 3.3 配置消息生成依赖

为了让 catkin 根据 `.srv` 文件自动生成服务代码，需要修改 `package.xml`。

加入以下依赖：

```xml
<build_depend>message_generation</build_depend>
<exec_depend>message_runtime</exec_depend>
```

其中，`message_generation` 用于编译阶段生成服务代码，`message_runtime` 用于运行阶段加载服务消息。

然后修改 `CMakeLists.txt`：

```bash
nano ~/catkin_ws/src/beginner_tutorials/CMakeLists.txt
```

在 `find_package` 中加入：

```cmake
message_generation
```

配置结果如下：

```cmake
find_package(catkin REQUIRED COMPONENTS
  geometry_msgs
  rospy
  std_msgs
  message_generation
)
```

加入服务文件：

```cmake
add_service_files(
  FILES
  AddTwoInts.srv
)
```

加入消息生成规则：

```cmake
generate_messages(
  DEPENDENCIES
  std_msgs
)
```

这些配置分别完成以下工作：

- 声明当前功能包需要消息生成工具；
- 告诉 catkin 当前功能包包含 `AddTwoInts.srv`；
- 根据服务接口生成 Python、C++、JavaScript 和 Lisp 等语言的服务代码；
- 声明服务接口使用的消息依赖。

### 3.4 编译功能包

完成配置后进入工作空间：

```bash
cd ~/catkin_ws
catkin_make
```

编译成功后，终端显示：

```text
[100%] Built target beginner_tutorials_generate_messages
```

这说明：

1. 服务接口文件格式正确；
2. 消息生成依赖配置正确；
3. 服务代码已经成功生成；
4. 当前功能包可以继续编写服务端和客户端节点。


### 3.5 服务端节点

服务端文件：

```text
~/catkin_ws/src/beginner_tutorials/scripts/add_two_ints_server.py
```

服务端代码如下：

```python
#!/usr/bin/env python3

import rospy
from beginner_tutorials.srv import AddTwoInts
from beginner_tutorials.srv import AddTwoIntsResponse


def handle_add_two_ints(request):
    result = request.a + request.b

    rospy.loginfo(
        "request: a=%d, b=%d, sum=%d",
        request.a,
        request.b,
        result
    )

    return AddTwoIntsResponse(result)


rospy.init_node("add_two_ints_server")

service = rospy.Service(
    "/add_two_ints",
    AddTwoInts,
    handle_add_two_ints
)

rospy.loginfo("Ready to add two ints.")
rospy.spin()
```

添加执行权限：

```bash
chmod +x ~/catkin_ws/src/beginner_tutorials/scripts/add_two_ints_server.py
```

启动服务端：

```bash
rosrun beginner_tutorials add_two_ints_server.py
```

服务端启动成功后显示：

```text
[INFO] Ready to add two ints.
```

服务端没有返回命令提示符是正常现象，因为 `rospy.spin()` 会让节点持续运行，等待客户端请求。


### 3.6 客户端节点

客户端文件：

```text
~/catkin_ws/src/beginner_tutorials/scripts/add_two_ints_client.py
```

添加执行权限：

```bash
chmod +x ~/catkin_ws/src/beginner_tutorials/scripts/add_two_ints_client.py
```

在新的终端中加载环境：

```bash
source /opt/ros/noetic/setup.bash
source ~/catkin_ws/devel/setup.bash
```

运行客户端：

```bash
rosrun beginner_tutorials add_two_ints_client.py 7 5
```

客户端把 `7` 和 `5` 发送给 `/add_two_ints` 服务，服务端计算完成后返回结果。

### 3.7 服务测试结果

客户端输出：

```text
sum = 12
```

服务端输出：

```text
request: a=7, b=5, sum=12
```

计算过程为：

```text
7 + 5 = 12
```

![AddTwoInts客户端测试结果](images/task1_service_result.png)

从测试结果可以确认：

- 服务接口定义正确；
- 消息生成配置正确；
- 服务端能够正常启动；
- 客户端能够成功调用服务；
- 服务端能够返回正确计算结果。

### 3.8 任务一问题分析与总结

本任务中最容易出现的问题是只创建 `.srv` 文件，却没有配置消息生成依赖。如果缺少 `message_generation`，catkin 就不会根据服务接口生成代码，服务端也无法正确导入：

```python
from beginner_tutorials.srv import AddTwoInts
```

因此，ROS Service 的实现不能只看 Python 代码，还必须同时检查：

- `.srv` 文件；
- `package.xml`；
- `CMakeLists.txt`；
- 工作空间编译结果；
- 服务端运行状态；
- 客户端调用结果。

最终测试结果为：

```text
7 + 5 = 12
```

任务一完成。

---

## 4. 任务二：TF 坐标变换树

### 4.1 任务目标

本任务要求使用 TF 建立机器人坐标系之间的关系，并生成坐标变换树。

本次建立的坐标关系为：

```text
odom
└── base_link
    ├── camera_link
    │   └── camera_optical_frame
    ├── laser
    └── imu_link
```

其中：

- `odom` 表示里程计坐标系；
- `base_link` 表示机器人主体坐标系；
- `camera_link` 表示摄像头坐标系；
- `camera_optical_frame` 表示摄像头光学坐标系；
- `laser` 表示激光雷达坐标系；
- `imu_link` 表示惯性测量单元坐标系。

### 4.2 启动 turtlesim

首先启动 ROS 环境：

```bash
source /opt/ros/noetic/setup.bash
source ~/catkin_ws/devel/setup.bash
```

启动 turtlesim：

```bash
rosrun turtlesim turtlesim_node
```

turtlesim 启动后会生成一个小乌龟，并发布其位置和姿态信息。

![Turtlesim运行结果](images/task2_turtlesim.png)

### 4.3 发布动态 TF

通过 `pose_to_tf.py` 订阅：

```text
/turtle1/pose
```

然后将小乌龟的位置和姿态转换成：

```text
odom → base_link
```

启动节点：

```bash
rosrun beginner_tutorials pose_to_tf.py
```

该节点的主要思路是：

1. 获取小乌龟的 x、y 位置；
2. 获取小乌龟的角度 theta；
3. 将角度转换为四元数；
4. 发布 `odom` 到 `base_link` 的变换。

### 4.4 发布静态 TF

发布机器人主体到摄像头的变换：

```bash
rosrun tf2_ros static_transform_publisher \
0.20 0 0.30 0 0 0 base_link camera_link
```

发布摄像头光学坐标系：

```bash
rosrun tf2_ros static_transform_publisher \
0 0 0 -1.5708 0 -1.5708 camera_link camera_optical_frame
```

发布激光雷达坐标系：

```bash
rosrun tf2_ros static_transform_publisher \
0.15 0 0.20 0 0 0 base_link laser
```

发布 IMU 坐标系：

```bash
rosrun tf2_ros static_transform_publisher \
-0.10 0 0.25 0 0 0 base_link imu_link
```

每个静态 TF 节点启动成功后，终端都会显示：

```text
Spinning until killed
```

这表示节点正在持续发布坐标变换。

![IMU静态坐标变换](images/task2_imu_tf.png)

### 4.5 生成 TF 图

安装 TF 工具：

```bash
sudo apt update
sudo apt install ros-noetic-tf2-tools
```

进入图片目录：

```bash
mkdir -p ~/catkin_ws/src/beginner_tutorials/images
cd ~/catkin_ws/src/beginner_tutorials/images
```

运行：

```bash
rosparam set /use_sim_time false
rosrun tf2_tools view_frames.py
```

最初运行时，程序长时间没有生成文件。经过分析发现，之前的 rosbag 回放可能使 `/use_sim_time` 保持为 `true`，导致工具一直等待模拟时间。

将参数设置为：

```bash
rosparam set /use_sim_time false
```

重新运行后，成功生成：

```text
frames.pdf
```

![TF图生成结果](images/task2_tf_graph_generation.png)

使用以下命令检查文件：

```bash
ls -lh frames.pdf
```

生成的 TF 图文件大小约为 12 KB，说明坐标变换树已经成功保存。

### 4.6 任务二问题分析与总结

任务二的主要问题是 `view_frames.py` 长时间不结束。开始时以为程序没有响应，后来结合终端信息分析，发现它正在等待 TF 数据和时间更新。

解决过程如下：

1. 检查 TF 发布节点是否仍在运行；
2. 检查 turtlesim 和 `pose_to_tf.py` 是否正常；
3. 检查 `/use_sim_time` 参数；
4. 将 `/use_sim_time` 设置为 `false`；
5. 重新运行 `view_frames.py`；
6. 使用 `ls -lh` 检查 `frames.pdf`。

这次问题让我认识到，ROS 中的时间参数会影响 TF、rosbag 和 RViz 等多个工具。出现工具等待时，不能只重复运行命令，还需要检查节点、话题和时间参数。

任务二完成。

---

## 5. 任务三：RViz 坐标系对比

### 5.1 任务目标

本任务要求在 RViz 中使用不同的 Fixed Frame 观察 TF 和 Odometry 的显示效果，理解参考坐标系对可视化结果的影响。

实验中主要比较：

```text
Fixed Frame = odom
Fixed Frame = base_link
```

同时添加：

- TF；
- Odometry；
- Grid；
- `camera_link` 坐标轴。

### 5.2 Fixed Frame 设置为 odom

首先在 RViz 的 Global Options 中将 Fixed Frame 设置为：

```text
odom
```

然后确认：

- TF 状态正常；
- Odometry 状态为 Ok；
- Grid 正常显示；
- `camera_link` 坐标轴能够显示；
- Global Status 为 Ok。

使用 `odom` 作为 Fixed Frame 时，RViz 以里程计坐标系作为整个可视化场景的参考。机器人主体 `base_link` 会根据动态 TF 相对于 `odom` 发生变化。

![RViz使用odom作为Fixed Frame](images/task3_rviz_odom.png)

### 5.3 Fixed Frame 设置为 base_link

然后将 Fixed Frame 修改为：

```text
base_link
```

此时 RViz 以机器人主体坐标系作为参考，其他坐标系相对于机器人本体显示。

对比两种设置可以发现：

- `odom` 更适合观察机器人在世界或里程计坐标中的运动；
- `base_link` 更适合观察安装在机器人上的传感器相对位置；
- Fixed Frame 改变后，显示对象的参考关系会发生变化；
- 只要 TF 树完整，RViz 的 Global Status 就可以保持为 Ok。

![RViz使用base_link作为Fixed Frame](images/task3_rviz_base_link.png)

### 5.4 任务三结果与理解

本任务说明，RViz 不是简单地显示某一个节点的输出，而是根据 TF 坐标树把不同话题中的数据转换到 Fixed Frame 下进行显示。

如果 Fixed Frame 不存在，或者 TF 树不能连接到 Fixed Frame，RViz 就会出现报错或无法显示。因此，RViz 显示是否正常，可以反过来验证 TF 坐标树是否完整。

任务三完成。

---

## 6. 任务四：Gazebo 四轮小车与 rosbag

### 6.1 任务目标

本任务要求创建一个四轮小车 URDF 模型，在 Gazebo 中生成并控制小车运动，同时使用 rosbag 记录控制、里程计和 TF 数据。

### 6.2 创建 Gazebo 世界

创建世界目录：

```bash
mkdir -p ~/catkin_ws/src/beginner_tutorials/worlds
```

复制空世界文件：

```bash
cp /usr/share/gazebo-11/worlds/empty.world \
~/catkin_ws/src/beginner_tutorials/worlds/week3.world
```

### 6.3 创建四轮小车 URDF

URDF 模型主要包括：

- 一个车体 `base_link`；
- 四个轮子；
- 轮子与车体之间的 joint；
- Gazebo skid-steer 控制插件。

模型结构可以概括为：

```text
base_link
├── front_left_wheel
├── front_right_wheel
├── rear_left_wheel
└── rear_right_wheel
```

URDF 中的核心结构如下：

```xml
<robot name="week3_car">

  <link name="base_link">
    <inertial>
      <mass value="5.0"/>
      <inertia ixx="0.2" ixy="0" ixz="0"
               iyy="0.2" iyz="0"
               izz="0.2"/>
    </inertial>

    <visual>
      <geometry>
        <box size="1.2 0.8 0.3"/>
      </geometry>
    </visual>

    <collision>
      <geometry>
        <box size="1.2 0.8 0.3"/>
      </geometry>
    </collision>
  </link>

  <!-- 四个轮子和对应关节 -->

  <gazebo>
    <plugin name="skid_steer_drive"
            filename="libgazebo_ros_skid_steer_drive.so">
      <updateRate>50</updateRate>
      <torque>20</torque>
      <commandTopic>cmd_vel</commandTopic>
      <odometryTopic>odom</odometryTopic>
      <odometryFrame>odom</odometryFrame>
      <robotBaseFrame>base_link</robotBaseFrame>
    </plugin>
  </gazebo>

</robot>
```

创建 URDF 后使用以下命令检查：

```bash
check_urdf ~/catkin_ws/src/beginner_tutorials/urdf/week3_car.urdf
```

检查成功后，终端显示机器人名称和四个轮子子链接。

### 6.4 在 Gazebo 中生成小车

加载 ROS 环境：

```bash
source /opt/ros/noetic/setup.bash
```

启动 Gazebo：

```bash
rosrun gazebo_ros gazebo \
~/catkin_ws/src/beginner_tutorials/worlds/week3.world
```

在新的终端中生成小车：

```bash
rosrun gazebo_ros spawn_model \
-file ~/catkin_ws/src/beginner_tutorials/urdf/week3_car.urdf \
-urdf \
-model week3_car \
-z 0.5
```

终端显示：

```text
Spawn status: SpawnModel: Successfully spawned entity
```

说明 URDF 模型已经成功加载到 Gazebo。

![Gazebo四轮小车](images/task4_gazebo_car.png)

### 6.5 小车运动控制

安装键盘控制节点：

```bash
sudo apt install ros-noetic-teleop-twist-keyboard
```

启动键盘控制：

```bash
rosrun teleop_twist_keyboard teleop_twist_keyboard.py
```

通过键盘发送速度指令：

```text
i：前进
,：后退
j：左转
l：右转
k：停止
```

小车运动时，Gazebo 插件会发布：

```text
/cmd_vel
/odom
/tf
```

### 6.6 遇到的模型问题

最初小车运行一段时间后出现运动不稳定或消失的情况。

经过检查，主要问题与以下参数有关：

- 轮子的惯性参数不完整；
- Gazebo 插件驱动力矩过小；
- 小车生成高度不合适；
- 轮子和地面之间可能发生碰撞。

解决时首先使用 `check_urdf` 检查模型结构，然后补充轮子惯性参数，并将插件中的驱动力矩调整为合理值：

```xml
<torque>20</torque>
```

修正后重新编译并生成小车，小车能够稳定地在 Gazebo 中运动。

### 6.7 rosbag 记录

创建 bag 文件目录：

```bash
mkdir -p ~/catkin_ws/src/beginner_tutorials/bags
```

记录数据：

```bash
rosbag record \
-O ~/catkin_ws/src/beginner_tutorials/bags/week3_motion.bag \
/cmd_vel \
/odom \
/tf \
/tf_static
```

控制小车运动一段时间后按：

```text
Ctrl+C
```

停止录制。

检查 bag 文件：

```bash
rosbag info \
~/catkin_ws/src/beginner_tutorials/bags/week3_motion.bag
```

检查结果显示：

```text
duration: 1:32
size: 4.1 MB
messages: 9216
topics:
  /cmd_vel
  /odom
  /tf
```

![rosbag记录结果](images/task4_rosbag_record.png)

### 6.8 任务四结果与总结

Gazebo 小车能够成功生成并运动，说明以下部分已经正确配合：

- URDF 机器人模型；
- 轮子和关节定义；
- Gazebo 插件；
- `/cmd_vel` 控制话题；
- `/odom` 里程计话题；
- TF 坐标变换；
- rosbag 数据记录。

任务四完成。

---

## 7. 实验中遇到的问题及解决方法

### 7.1 `check_urdf` 命令不存在

现象：

```text
Command 'check_urdf' not found
```

原因是系统没有安装 URDF 检查工具。

解决方法：

```bash
sudo apt install liburdfdom-tools
```

安装后重新执行 `check_urdf`，能够正常解析机器人模型。

### 7.2 `teleop_twist_keyboard` 软件包不存在

现象：

```text
package 'teleop_twist_keyboard' not found
```

解决方法：

```bash
sudo apt install ros-noetic-teleop-twist-keyboard
```

安装完成后能够正常使用键盘控制小车。

### 7.3 重复启动 roscore

有一次启动 `roscore` 时出现：

```text
roscore cannot run as another roscore/master is already running
```

这并不表示 ROS 损坏，而是说明当前系统已经有一个 ROS master 正在运行。

解决方法是不要重复启动 `roscore`，直接使用现有 master。如果需要重新启动，则先在原来的 roscore 终端按 `Ctrl+C`，再重新启动。

### 7.4 TF 图生成长时间等待

运行：

```bash
rosrun tf2_tools view_frames.py
```

后程序长时间没有结束。

经过检查，发现 `/use_sim_time` 可能仍然处于开启状态，导致工具等待模拟时间更新。

解决方法：

```bash
rosparam set /use_sim_time false
```

然后重新运行：

```bash
rosrun tf2_tools view_frames.py
```

最终成功生成 `frames.pdf`。

### 7.5 Gazebo 小车运动不稳定

最初小车运行过程中出现消失或运动异常。

经过分析，问题主要来自轮子惯性参数和驱动力矩设置。修正惯性参数，并在 Gazebo 插件中加入：

```xml
<torque>20</torque>
```

重新生成后，小车能够稳定运动。

---

## 8. 实验结果汇总

| 任务 | 实验内容 | 完成情况 |
|---|---|---|
| 任务1 | AddTwoInts Service | 已完成，测试结果为 `7+5=12` |
| 任务2 | TF 坐标变换树 | 已完成，成功生成 `frames.pdf` |
| 任务3 | RViz Fixed Frame 对比 | 已完成，验证了 `odom` 和 `base_link` |
| 任务4 | Gazebo 四轮小车和 rosbag | 已完成，小车成功生成、运动并完成数据记录 |

最终保存的主要文件包括：

```text
srv/AddTwoInts.srv
scripts/add_two_ints_server.py
scripts/add_two_ints_client.py
scripts/pose_to_tf.py
urdf/week3_car.urdf
worlds/week3.world
bags/week3_motion.bag
images/frames.pdf
```

---

## 9. 思考与反思

本次实验让我认识到，ROS 的各个功能并不是相互独立的。Service 依赖消息接口和功能包配置，TF 依赖坐标系关系和时间戳，RViz 依赖 TF 和话题数据，Gazebo 又同时依赖 URDF、插件、控制话题和物理参数。

在任务一中，我最初关注的是服务端和客户端代码，但后来发现，`.srv` 文件和 CMake 配置同样重要。只有接口、依赖、编译和运行四个环节全部正确，Service 才能真正工作。

在任务二和任务三中，我进一步理解了坐标系的作用。RViz 中的 Fixed Frame 并不是简单的显示选项，它决定了所有数据转换到哪个参考坐标系下。TF 树只要有一处连接断开，RViz 就可能无法正确显示。

在任务四中，我体会到机器人仿真不仅仅是创建一个外观模型。还需要考虑质量、惯性、碰撞、轮子关节、驱动力矩、控制插件和话题通信。模型能够显示并不代表模型能够稳定运动，必须通过 Gazebo 实际运行来验证。

本次实验中还遇到了一些工具和环境问题，例如软件包缺失、重复启动 roscore、`/use_sim_time` 导致工具等待，以及 URDF 参数不合理等。解决这些问题的过程让我形成了更清晰的排查思路：

```text
先看错误信息
    ↓
确认当前目录和文件是否存在
    ↓
检查软件包和依赖
    ↓
检查节点和话题
    ↓
检查时间和坐标变换
    ↓
重新编译并验证
```

总体来看，本周实验完成了从 ROS 接口定义、节点编写、TF 坐标变换，到 Gazebo 仿真和数据记录的完整流程。通过实际编译、运行和截图验证，能够确认各项任务已经达到要求。