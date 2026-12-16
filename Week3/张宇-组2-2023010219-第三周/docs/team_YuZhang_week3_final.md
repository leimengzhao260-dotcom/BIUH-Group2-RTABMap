# ROS 1 实训 Week3 实验报告

**GitHub 提交目录：** [第 2 组 Week3 · 本人目录](https://github.com/leimengzhao260-dotcom/BIUH-Group2-RTABMap/tree/main/Week3/%E5%BC%A0%E5%AE%87-%E7%BB%842-2023010219-%E7%AC%AC%E4%B8%89%E5%91%A8)

- 团队/个人：team_2
- 姓名：Zhang yu
- 学号：2023010219
- 日期：2026-12-15
- 工作空间：`~/cpp_test/week2/catkin_ws`
- 提交目录：`~/cpp_test/Week3`

---

## 一、实验环境与准备

### 1.1 系统与 ROS 版本

- Ubuntu 20.04
- ROS 1 Noetic
- Python 3
- Gazebo Classic 11
- RViz、tf2_tools、graphviz、teleop_twist_keyboard、xacro、gazebo_ros_pkgs

### 1.2 环境加载

```bash
source /opt/ros/noetic/setup.bash
source ~/cpp_test/week2/catkin_ws/devel/setup.bash
rosversion -d
rospack find beginner_tutorials
```

### 1.3 工具检查与安装

使用 `rospack find`、`command -v dot` 逐项检查任务所需工具，缺失项通过 APT 安装：

```bash
sudo apt update
sudo apt install ros-noetic-tf2-tools graphviz ros-noetic-rviz \
  ros-noetic-gazebo-ros-pkgs ros-noetic-gazebo-plugins \
  ros-noetic-teleop-twist-keyboard ros-noetic-xacro
```

说明：任务 1 复用 Week2 的 `beginner_tutorials` 功能包，任务 2、3 使用单实例 Turtlesim，任务 4 使用独立 Gazebo 仿真。

---

## 二、任务 1：Python 服务端与客户端

### 2.1 服务接口定义

文件：`srv/AddTwoInts.srv`

```text
int64 a
int64 b
---
int64 sum
```

`---` 上方为请求字段，下方为响应字段，字段类型均为 `int64`。

### 2.2 功能包依赖与构建配置

修改 `beginner_tutorials/package.xml`，加入：

```xml
<build_depend>message_generation</build_depend>
<exec_depend>message_runtime</exec_depend>
```

修改 `beginner_tutorials/CMakeLists.txt` 的关键部分：

```cmake
find_package(catkin REQUIRED COMPONENTS
  roscpp
  rospy
  std_msgs
  message_generation
)

add_service_files(
  FILES
  AddTwoInts.srv
)

generate_messages(
  DEPENDENCIES
  std_msgs
)

catkin_package(
  CATKIN_DEPENDS roscpp rospy std_msgs message_runtime
)
```

并在 `catkin_install_python` 中加入两个新脚本：

```cmake
catkin_install_python(PROGRAMS
  scripts/talker.py
  scripts/listener.py
  scripts/add_two_int_server.py
  scripts/add_two_int_client.py
  DESTINATION ${CATKIN_PACKAGE_BIN_DESTINATION}
)
```

### 2.3 服务端脚本

文件：`scripts/add_two_int_server.py`

```python
#!/usr/bin/env python3
import rospy
from beginner_tutorials.srv import AddTwoInts, AddTwoIntsResponse

def handle(req):
    result = req.a + req.b
    rospy.loginfo("%d + %d = %d", req.a, req.b, result)
    return AddTwoIntsResponse(result)

if __name__ == "__main__":
    rospy.init_node("add_two_int_server")
    rospy.Service("add_two_int", AddTwoInts, handle)
    rospy.loginfo("service add_two_int ready")
    rospy.spin()
```

### 2.4 客户端脚本

文件：`scripts/add_two_int_client.py`

```python
#!/usr/bin/env python3
import sys
import rospy
from beginner_tutorials.srv import AddTwoInts, AddTwoIntsRequest

if __name__ == "__main__":
    if len(sys.argv) != 3:
        print("usage: add_two_int_client.py A B")
        sys.exit(1)
    a, b = int(sys.argv[1]), int(sys.argv[2])

    rospy.init_node("add_two_int_client")
    rospy.wait_for_service("add_two_int")
    try:
        client = rospy.ServiceProxy("add_two_int", AddTwoInts)
        resp = client(AddTwoIntsRequest(a=a, b=b))
        print("sum =", resp.sum)
    except rospy.ServiceException as e:
        rospy.logerr("service call failed: %s", e)
```

### 2.5 编译与运行步骤

```bash
cd ~/cpp_test/week2/catkin_ws/src/beginner_tutorials
chmod +x scripts/add_two_int_server.py scripts/add_two_int_client.py

cd ~/cpp_test/week2/catkin_ws
catkin_make
source devel/setup.bash
```

终端 1 保留 `roscore`；终端 2 运行服务端：

```bash
rosrun beginner_tutorials add_two_int_server.py
```

终端 3 运行客户端：

```bash
rosrun beginner_tutorials add_two_int_client.py 3 4
```

### 2.6 运行结果

- 服务端输出 `service add_two_int ready`，收到请求后打印 `3 + 4 = 7`。
- 客户端等待服务可用后发送请求，并显示 `sum = 7`。

![服务端运行](../images/task1_server.png)

![客户端运行](../images/task1_client.png)

**请求与响应分工说明**：请求由客户端节点 `/add_two_int_client` 发起，调用服务名 `add_two_int`、服务类型 `beginner_tutorials/AddTwoInts`；服务端节点 `/add_two_int_server` 接收请求、完成加法计算，并将 `sum` 封装为响应返回客户端。服务端通过 `rospy.spin()` 保持运行，可持续处理后续请求。

---

## 三、任务 2：构建车体与传感器的三维 TF 树

### 3.1 运行前设置

结束任务 1 服务端，保留 `roscore`。任务 2 使用系统时间：

```bash
rosparam set /use_sim_time false
```

启动 Turtlesim 和键盘控制（分终端运行）：

```bash
rosrun turtlesim turtlesim_node
rosrun turtlesim turtle_teleop_key
```

### 3.2 车体动态 TF：`pose_to_tf.py`

文件：`scripts/pose_to_tf.py`

```python
#!/usr/bin/env python3
import math
import rospy
from geometry_msgs.msg import TransformStamped
from tf2_ros import TransformBroadcaster
from turtlesim.msg import Pose


class PoseToTf:
    def __init__(self):
        self.origin_x = None
        self.origin_y = None
        self.broadcaster = TransformBroadcaster()
        rospy.Subscriber("/turtle1/pose", Pose, self.pose_callback)
        rospy.loginfo("pose_to_tf started, waiting for /turtle1/pose ...")

    def pose_callback(self, msg):
        if self.origin_x is None:
            self.origin_x = msg.x
            self.origin_y = msg.y
            rospy.loginfo("origin set: x=%.3f y=%.3f", self.origin_x, self.origin_y)

        t = TransformStamped()
        t.header.stamp = rospy.Time.now()
        t.header.frame_id = "odom"
        t.child_frame_id = "base_link"

        t.transform.translation.x = msg.x - self.origin_x
        t.transform.translation.y = msg.y - self.origin_y
        t.transform.translation.z = 0.0

        t.transform.rotation.x = 0.0
        t.transform.rotation.y = 0.0
        t.transform.rotation.z = math.sin(msg.theta / 2.0)
        t.transform.rotation.w = math.cos(msg.theta / 2.0)

        self.broadcaster.sendTransform(t)


if __name__ == "__main__":
    rospy.init_node("pose_to_tf")
    PoseToTf()
    rospy.spin()
```

启动前赋权：

```bash
chmod +x ~/cpp_test/week2/catkin_ws/src/beginner_tutorials/scripts/pose_to_tf.py
rosrun beginner_tutorials pose_to_tf.py
```

说明：脚本订阅 `/turtle1/pose`，将第一帧的 `(x, y)` 锁存为原点，后续发布 `odom → base_link`；平移为相对原点的偏移，旋转由偏航角 `theta` 转为四元数 `(0, 0, sin(theta/2), cos(theta/2))`，时间戳使用 `rospy.Time.now()`。

### 3.3 静态安装 TF

使用 `tf2_ros` 的 `static_transform_publisher` 发布静态变换，可写入 launch 文件一次启动。本实验采用的静态变换如下：

| 父坐标系 | 子坐标系 | 三维平移 (m) | 方向 (roll, pitch, yaw) | 说明 |
|---|---|---|---|---|
| `base_link` | `camera_link` | `0.20, 0, 0.30` | `0, 0, 0` | 相机沿车体 X 前移 0.20 m，Z 上移 0.30 m，方向与车体一致 |
| `camera_link` | `camera_optical_frame` | `0, 0, 0` | `-π/2, 0, -π/2` | 按 REP103 将 body 帧转为 optical 帧 |
| `base_link` | `laser` | `0, 0, 0.15` | `0, 0, 0` | 雷达安装于车体中心上方 0.15 m |
| `base_link` | `imu_link` | `0.05, 0, 0.10` | `0, 0, 0` | IMU 前移 0.05 m、上移 0.10 m |

对应启动命令：

```bash
rosrun tf2_ros static_transform_publisher 0.20 0 0.30 0 0 0 base_link camera_link
rosrun tf2_ros static_transform_publisher 0 0 0 -1.5708 0 -1.5708 camera_link camera_optical_frame
rosrun tf2_ros static_transform_publisher 0 0 0.15 0 0 0 base_link laser
rosrun tf2_ros static_transform_publisher 0.05 0 0.10 0 0 0 base_link imu_link
```

**相机光学坐标系轴向说明（REP 103）**：`camera_link` 为 body 帧，采用 X 向前、Y 向左、Z 向上；`camera_optical_frame` 为光学帧，采用 **Z 向前（光轴方向）、X 向右、Y 向下**。因此两者之间需要用 `roll = -π/2, yaw = -π/2` 的旋转完成轴向映射。

### 3.4 观察父子关系与运动

启动所有 TF 节点后，用 `tf_echo` 查询：

```bash
rosrun tf tf_echo odom base_link
rosrun tf tf_echo odom camera_optical_frame
rosrun tf tf_echo base_link camera_link
rosrun tf tf_echo camera_link camera_optical_frame
```

移动前记录 `odom → camera_optical_frame`：

![移动前TF](../images/task2_tf_before.png)

控制小乌龟平移、转向后再查询：

![移动后TF](../images/task2_tf_after.png)

查询静态段 `base_link → camera_link`，运动前后保持不变：

![静态相机变换](../images/task2_static_camera.png)

生成 TF 树：

```bash
cd ~/cpp_test/Week3
rosrun tf2_tools view_frames.py
```

生成的 `frames.pdf` 位于 `Week3/frames.pdf`，截图如下：

![TF树frames.pdf](../images/task2_frames.png)

### 3.5 路径与动静态关系分析

从 `odom` 到 `camera_optical_frame` 的坐标变换路径为：

```text
odom → base_link → camera_link → camera_optical_frame
```

- `odom → base_link` 是由 `/turtle1/pose` 驱动的**动态变换**，随乌龟平移、转向而变化。
- `base_link → camera_link`、`camera_link → camera_optical_frame` 以及 `base_link → laser`、`base_link → imu_link` 是**静态安装变换**，由静态 TF 发布。
- 因此，车体运动时，`odom → camera_link` 和 `odom → camera_optical_frame` 的读数会随车体变化；但传感器相对其直接父坐标系的位姿保持不变。

---

## 四、任务 3：在 RViz 中对比参考系

### 4.1 启动与配置

保持任务 2 的 TF 树正常发布，另开终端：

```bash
rosrun rviz rviz
```

在 RViz 中：

1. `Global Options → Fixed Frame` 设为 `odom`；
2. `Add → TF`，将 TF 显示项的 `Reference Frame` 设为 `camera_link`，勾选 `Show Axes`；
3. `Add → Grid`，便于观察平面运动。

### 4.2 Fixed Frame = odom

用键盘控制小乌龟移动或转向，观察 `base_link` 和 `camera_link` 相对 `odom` 的变化：

![FixedFrame为odom](../images/task3.png)

此时参考系为 `odom`。车体 `base_link` 和相机 `camera_link` 都在 `odom` 坐标系下随乌龟运动而移动、旋转，相机坐标轴的方向与车体一致。

### 4.3 Fixed Frame = base_link

将 `Global Options → Fixed Frame` 改为 `base_link`：

![FixedFrame为base_link](../images/task3.png)

此时参考系为 `base_link`。车体坐标系成为观察基准，相机分支相对车体表现为固定安装位置和方向；乌龟运动时，表现为 `odom` 相对 `base_link` 反向运动。

### 4.4 对比说明

| Fixed Frame | 观察基准 | 车体/相机表现 |
|---|---|---|
| `odom` | 世界/里程计原点 | 车体和相机随运动在 `odom` 中移动 |
| `base_link` | 车体坐标系 | 相机相对车体固定，`odom` 反向运动 |

相机相对车体的安装关系在两种设置下保持一致，是因为 `base_link → camera_link → camera_optical_frame` 由**静态 TF** 描述，不随车体运动而改变；车体运动只改变 `odom → base_link` 这段动态变换。

---

## 五、任务 4：构建四轮仿真车并录制、回放运动

### 5.1 仿真场景 `week3.world`

从 Gazebo 空世界开始，保存简单场景到 `worlds/week3.world`，通过 `world_name` 重载。文件内容：

```xml
<?xml version="1.0" ?>
<sdf version="1.6">
  <world name="week3">
    <include>
      <uri>model://ground_plane</uri>
    </include>
    <include>
      <uri>model://sun</uri>
    </include>
  </world>
</sdf>
```

启动 Gazebo：

```bash
rosrun gazebo_ros gazebo ~/cpp_test/Week3/worlds/week3.world
```

### 5.2 四轮车 Xacro/URDF

文件：`urdf/four_wheel_car.urdf.xacro`

车模包含底盘 `base_link`、四个车轮 link 和四个 continuous 轮关节，并为每个 link 设置 `<visual>`、`<collision>`、`<inertial>`。底盘与车轮参数如下：

- 底盘：`box size="0.40 0.26 0.10"`，质量 `5.0 kg`；
- 车轮：`cylinder radius="0.10" length="0.06"`，质量 `1.0 kg`；
- 轮距 `wheelSeparation=0.36`，轮径 `wheelDiameter=0.20`；
- 四个轮关节：`front_left_wheel_joint`、`front_right_wheel_joint`、`rear_left_wheel_joint`、`rear_right_wheel_joint`，轴为 `0 1 0`。

Gazebo 四轮驱动插件配置：

```xml
<gazebo>
  <plugin filename="libgazebo_ros_skid_steer_drive.so" name="skid_steer_drive_controller">
    <updateRate>50.0</updateRate>
    <robotNamespace>/</robotNamespace>

    <leftFrontJoint>front_left_wheel_joint</leftFrontJoint>
    <rightFrontJoint>front_right_wheel_joint</rightFrontJoint>
    <leftRearJoint>rear_left_wheel_joint</leftRearJoint>
    <rightRearJoint>rear_right_wheel_joint</rightRearJoint>

    <wheelSeparation>0.36</wheelSeparation>
    <wheelDiameter>0.20</wheelDiameter>
    <robotBaseFrame>base_link</robotBaseFrame>
    <torque>20</torque>

    <topicName>cmd_vel</topicName>
    <odometryTopic>odom</odometryTopic>
    <odometryFrame>odom</odometryFrame>

    <broadcastTF>true</broadcastTF>
  </plugin>
</gazebo>
```

说明：四轮小车使用 `libgazebo_ros_skid_steer_drive.so` 而不是两轮差速插件；插件订阅 `/cmd_vel`，发布 `/odom`，并通过 `broadcastTF=true` 发布 `odom → base_link` 的 TF。

### 5.3 加载车模与启动键盘控制

先将 Xacro 转换为 URDF：

```bash
rosrun xacro xacro ~/cpp_test/Week3/urdf/four_wheel_car.urdf.xacro \
  > ~/cpp_test/Week3/urdf/four_wheel_car.urdf
check_urdf ~/cpp_test/Week3/urdf/four_wheel_car.urdf
```

`check_urdf` 应显示 `Successfully Parsed XML`。然后加载到 Gazebo：

```bash
rosrun gazebo_ros spawn_model -urdf \
  -file ~/cpp_test/Week3/urdf/four_wheel_car.urdf \
  -model four_wheel_car -z 0.15
```

`-z 0.15` 用于抬高模型，避免车轮初始陷入地面。车模稳定后截图：

![Gazebo四轮车模](../images/task4_gazebo_model.png)

启动键盘控制：

```bash
rosrun teleop_twist_keyboard teleop_twist_keyboard.py
```

使用按键 `i` 前进、`,` 后退、`j` 左转、`l` 右转、`k` 停车。仿真运行时 `/clock` 随 Gazebo 更新，可用于确认仿真时钟正常推进。

### 5.4 录制 rosbag

录制一段包含直行、转向和停车的仿真运动：

```bash
rosbag record -O ~/cpp_test/Week3/bags/week3_run.bag \
  /cmd_vel /odom /tf /tf_static /clock
```

录制完成后查看信息：

```bash
rosbag info ~/cpp_test/Week3/bags/week3_run.bag
```

![rosbag info](../images/task4_bag_info.png)

录制话题说明：

| 话题 | 保存的信息 |
|---|---|
| `/cmd_vel` | 键盘控制节点发布的 `geometry_msgs/Twist` 速度指令 |
| `/odom` | 车体里程计位姿与速度（`nav_msgs/Odometry`） |
| `/tf` | 坐标变换树中的动态变换，如 `odom → base_link` |
| `/tf_static` | 静态安装变换 |
| `/clock` | Gazebo 仿真时钟，用于 `--clock` 回放 |

### 5.5 关闭 Gazebo 后用 RViz 回放

停止 Gazebo、键盘控制和本次仿真相关进程，保留 `roscore`。设置仿真时间并启动 RViz：

```bash
rosparam set /use_sim_time true
rosrun rviz rviz
```

RViz 设置：

- `Fixed Frame = odom`；
- 添加 `TF`；
- 添加 `Odometry`，Topic 设为 `/odom`；
- 将 Odometry 的 `Keep` 调大或设为 `0`，保留多帧历史轨迹；
- 保持 `Unreliable` 不勾选，使用默认可靠传输。

回放：

```bash
rosbag play --clock ~/cpp_test/Week3/bags/week3_run.bag
```

回放到轨迹明显时截图：

![RViz回放](../images/task4_rviz_playback.png)

回放步骤说明：

1. 关闭 Gazebo，保留 `roscore`；
2. 执行 `rosparam set /use_sim_time true`；
3. 启动 RViz，以 `odom` 为 Fixed Frame，添加 TF 和 `/odom` 的 Odometry 显示；
4. 执行 `rosbag play --clock` 回放 bag，观察 `base_link` 坐标系移动和里程计历史轨迹。

回放时仿真时钟来自 `rosbag play --clock` 发布的 `/clock` 话题，配合 `/use_sim_time true`，因此不再需要 Gazebo 运行。

---

## 六、遇到的问题与处理

1. **工作空间路径变更导致 `catkin_make` 报错**
   - 现象：`CMake Error` 提示当前 `CMakeCache.txt` 目录与生成时目录不同。
   - 原因：工作空间由旧路径移动到 `~/cpp_test/week2/catkin_ws`，缓存中仍保留旧绝对路径。
   - 处理：删除 `build` 和 `devel` 后重新 `catkin_make`，并重新 `source devel/setup.bash`。

2. **两个 `CMakeLists.txt` 容易混淆**
   - 现象：`catkin_ws/src` 和 `beginner_tutorials` 下各有一个 `CMakeLists.txt`。
   - 处理：只修改功能包 `beginner_tutorials/CMakeLists.txt`，工作空间顶层 `src/CMakeLists.txt` 保持不动。

3. **单终端运行多条 `rosrun` 只能执行一条**
   - 原因：`rosrun` 默认前台运行，会占用终端。
   - 处理：`roscore`、`turtlesim_node`、`turtle_teleop_key`、`pose_to_tf.py` 分别使用不同终端，或使用 launch 文件。

4. **Turtlesim 小乌龟无法移动**
   - 原因：键盘焦点不在 `turtle_teleop_key` 终端，或使用了中文输入法。
   - 处理：鼠标点击 `turtle_teleop_key` 终端，切换英文输入法后使用方向键控制。

5. **`tf2_tools` 未安装**
   - 现象：`package 'tf2_tools' not found`。
   - 处理：安装 `ros-noetic-tf2-tools` 和 `graphviz`。

6. **首次生成的 `frames.pdf` 只有 `odom → base_link`**
   - 原因：静态 TF 节点没有启动，相机、雷达、IMU 分支缺失。
   - 处理：启动静态 TF 后重新运行 `view_frames.py`，确认 `base_link` 下出现 `camera_link`、`laser`、`imu_link`，且 `camera_link` 下出现 `camera_optical_frame`。

7. **RViz 初始报 `Unknown frame map`**
   - 原因：RViz 默认 Fixed Frame 为 `map`，当前 TF 树中没有该坐标系。
   - 处理：将 Fixed Frame 改为 `odom`，并设置 `DISABLE_ROS1_EOL_WARNINGS=1` 关闭 Noetic EOL 提示。

8. **`spawn_model` 使用 `-xacro` 报错**
   - 现象：`invalid float value: 'acro'`。
   - 原因：`spawn_model` 不支持 `-xacro` 参数。
   - 处理：先用 `rosrun xacro xacro` 将 `.xacro` 转换为 `.urdf`，再用 `spawn_model -urdf -file` 加载。

9. **`check_urdf` 报找不到 `<robot>` 元素**
   - 原因：Xacro 文件最初只写了 `<plugin>`，缺少 `<robot>` 根标签、底盘 link、车轮 link 和关节定义。
   - 处理：补全完整 URDF/Xacro 结构后重新转换，`check_urdf` 通过，`spawn_model` 成功加载。

10. **Gazebo 中重置世界后小车无法移动**
    - 原因：Reset World 后四轮驱动插件状态异常。
    - 处理：不使用 Reset World，改为重启 Gazebo 并重新 `spawn_model -z 0.15` 加载车模，小车恢复正常。

11. **回放前 `/use_sim_time` 未设置**
    - 现象：`Parameter [/use_sim_time] is not set`。
    - 处理：执行 `rosparam set /use_sim_time true`，并使用 `rosbag play --clock` 回放。

12. **RViz 回放显示异常 / 视角问题**
    - 处理：确认 `Fixed Frame=odom`、`Odometry` Topic 为 `/odom`、`Keep` 调大或设为 `0`；`Unreliable` 保持不勾选；重置视角或使用软件渲染启动 RViz。

---

## 七、提交文件清单

```text
Week3/
├── srv/AddTwoInts.srv
├── scripts/add_two_int_server.py
├── scripts/add_two_int_client.py
├── scripts/pose_to_tf.py
├── package.xml
├── CMakeLists.txt
├── frames.pdf
├── urdf/four_wheel_car.urdf.xacro
├── urdf/four_wheel_car.urdf
├── worlds/week3.world
├── bags/week3_run.bag
├── launch/（如有）
├── images/
│   ├── task1_server.png
│   ├── task1_client.png
│   ├── task2_tf_before.png
│   ├── task2_tf_after.png
│   ├── task2_static_camera.png
│   ├── task2_frames.png
│   ├── task3_fixed_odom.png
│   ├── task3_fixed_base.png
│   ├── task4_gazebo_model.png
│   ├── task4_bag_info.png
│   └── task4_rviz_playback.png
└── team_姓名_week3_final.md
```

---

## 八、实验总结

本周完成了 ROS 服务通信、三维 TF 树、RViz 参考系对比以及 Gazebo 四轮车仿真与 rosbag 回放。重点掌握了服务端/客户端分工、动态 TF 与静态 TF 的区别、REP 103 相机光学坐标系约定，以及 rosbag 在无 Gazebo 环境下借助 `/clock` 和 `/use_sim_time` 回放运动轨迹的方法。
```
