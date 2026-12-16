# Week3 实验报告

## 本人当周目录：https://github.com/leimengzhao260-dotcom/BIUH-Group2-RTABMap/tree/main/Week3/%E9%BB%84%E4%BF%8A%E7%A8%8B-%E7%BB%842-2025020088-%E7%AC%AC3%E5%91%A8
## Github仓库地址：https://github.com/ACEtrigger01/G2-huang-juncheng-2025020088


## 1. 实验任务

本周继续在 week1 装好的 VMware 虚拟机（Ubuntu 20.04 + ROS Noetic）里做，一共 4 个必做任务：

1. **ROS 服务**：在 `beginner_tutorials` 里自定义 `AddTwoInts.srv`，写 Python 服务端和客户端，完成一次两整数求和的请求/响应。
2. **三维 TF 树**：以 `odom` 为根，用 turtlesim 的位姿发布 `odom → base_link` 动态变换，用 tf2 发布 `laser`、`imu_link`、`camera_link`、`camera_optical_frame` 的静态安装变换，用 `tf_echo` 和 `view_frames.py` 检查。
3. **RViz 参考系对比**：分别把 Fixed Frame 设成 `odom` 和 `base_link`，用 TF + Axes 显示车体与相机坐标系。
4. **Gazebo 四轮车 + rosbag 回放**：用 URDF 建四轮小车，接 `gazebo_ros_skid_steer_drive` 插件，键盘控制并在 Gazebo 里跑一段，录 `/cmd_vel`、`/odom`、`/tf`、`/tf_static`，关掉 Gazebo 后在 RViz 里用 `rosbag play --clock` 回放轨迹。

实验环境：

| 项目 | 版本 |
| --- | --- |
| 虚拟机 | VMware Workstation 17.6.1 |
| 系统 | Ubuntu 20.04.6 LTS（kernel 5.15.0-139-generic，x86_64） |
| Python | 3.8.10 |
| ROS | ROS Noetic（ros_comm 1.17.4） |
| Gazebo | Gazebo Classic 11.15.1（ros-noetic-gazebo-ros-pkgs 2.9.3） |
| 工作空间 | `~/catkin_ws`，功能包 `beginner_tutorials`（复用 week2 建的包） |

本周新增目录：`~/Week3/{srv,scripts,urdf,worlds,launch,bags,rviz}` 用来存放要提交的材料，`frames.pdf` 也生成在 `~/Week3/` 下。


---

## 2. 实现过程（含主要步骤与截图）

### 2.1 任务 1：Python 服务端与客户端

#### 2.1.1 定义服务接口

在功能包里新建 `srv/AddTwoInts.srv`，`---` 上面是请求、下面是响应，字段都用 `int64`：

```
int64 a
int64 b
---
int64 sum
```

要让 catkin 真的生成 Python 可用的 `AddTwoInts` 类型，还得改两处构建配置：

`CMakeLists.txt`：

```cmake
find_package(catkin REQUIRED COMPONENTS
  roscpp
  rospy
  std_msgs
  message_generation          # 新增：用 .srv 生成代码
)

add_service_files(            # 取消注释并填上自己的 srv
  FILES
  AddTwoInts.srv
)

generate_messages(            # 取消注释
  DEPENDENCIES
  std_msgs
)

catkin_package(
  CATKIN_DEPENDS roscpp rospy std_msgs message_runtime
)
```

`package.xml` 里加了 `message_generation`（build_depend）和 `message_runtime`（exec_depend）：

```xml
<build_depend>message_generation</build_depend>
...
<exec_depend>message_runtime</exec_depend>
```

改完 `catkin_make`，输出里能看到 `beginner_tutorials: 0 messages, 1 services` 和 `Using these message generators: gencpp;geneus;genlisp;gennodejs;genpy`，说明服务类型已经生成；`rossrv show beginner_tutorials/AddTwoInts` 也能把 a、b、sum 三个字段读出来。

![服务定义与构建配置](../images/02_service_definition.png)

#### 2.1.2 服务端

`scripts/add_two_ints_server.py`：

```python
#!/usr/bin/env python3
import rospy
from beginner_tutorials.srv import AddTwoInts, AddTwoIntsResponse


def handle_add_two_ints(req):
    rospy.loginfo("收到请求: a=%d, b=%d", req.a, req.b)
    total = req.a + req.b
    rospy.loginfo("计算完成，返回响应: sum=%d", total)
    return AddTwoIntsResponse(total)


def add_two_ints_server():
    rospy.init_node('add_two_ints_server')
    rospy.Service('add_two_ints', AddTwoInts, handle_add_two_ints)
    rospy.loginfo("服务 /add_two_ints 已就绪，等待客户端请求 ...")
    rospy.spin()
```

`rospy.Service(服务名, 服务类型, 回调)` 把 `/add_two_ints` 注册到 master 上；`rospy.spin()` 让节点一直停在这里，每来一个请求就进一次 `handle_add_two_ints`，所以服务端只启动一次就能连续处理多个请求。

#### 2.1.3 客户端

`scripts/add_two_ints_client.py` 从命令行取两个整数，先 `wait_for_service` 再调用：

```python
#!/usr/bin/env python3
import sys
import rospy
from beginner_tutorials.srv import AddTwoInts


def add_two_ints_client(x, y):
    rospy.init_node('add_two_ints_client', anonymous=True)
    rospy.wait_for_service('add_two_ints')
    try:
        add_two_ints = rospy.ServiceProxy('add_two_ints', AddTwoInts)
        rospy.loginfo("发送请求: a=%d, b=%d", x, y)
        resp = add_two_ints(x, y)
        rospy.loginfo("收到响应: %d + %d = %d", x, y, resp.sum)
        return resp.sum
    except rospy.ServiceException as e:
        rospy.logerr("服务调用失败: %s", e)
```

`ServiceProxy` 把服务名和服务类型绑成一个可调用对象，`resp = add_two_ints(x, y)` 这一行会一直阻塞到服务端把响应发回来。

#### 2.1.4 运行结果

三个终端分别跑 `roscore`、服务端、客户端，客户端跑了两次：

| 次数 | 请求 | 响应 |
| --- | --- | --- |
| 第 1 次 | a=3, b=5 | sum=8 |
| 第 2 次 | a=-7, b=12 | sum=5 |

![服务端与客户端运行](../images/01_service_run.png)

**请求由谁发出、结果由谁计算并返回**：请求由**客户端**（`add_two_ints_client` 节点）通过 `ServiceProxy` 发出；服务端 `add_two_ints_server` 收到请求后在自己的回调 `handle_add_two_ints` 里完成加法，把结果封装成 `AddTwoIntsResponse` 返回；客户端只是等在 `ServiceProxy` 调用处接收这个响应并打印。可以从截图里对上：服务端窗口先打印"收到请求: a=3, b=5"，再打印"计算完成，返回响应: sum=8"，客户端窗口紧接着才打印"收到响应: 3 + 5 = 8"。

---

### 2.2 任务 2：构建车体与传感器的三维 TF 树

先按任务书把 `/use_sim_time` 设回 false，再依次启动 `roscore`、`turtlesim_node`、`turtle_teleop_key`、`pose_to_tf.py`、`static_sensor_tf.py`。目标是下面这棵树：

```
odom
└── base_link
    ├── laser
    ├── imu_link
    └── camera_link
        └── camera_optical_frame
```

#### 2.2.1 动态 TF：pose_to_tf.py

`pose_to_tf.py` 订阅 `/turtle1/pose`，把乌龟的平面位姿转成 `odom → base_link`：

```python
class PoseToTF(object):
    def __init__(self):
        rospy.init_node('pose_to_tf')
        self.broadcaster = tf2_ros.TransformBroadcaster()
        self.origin = None
        self.tf_msg = geometry_msgs.msg.TransformStamped()
        self.tf_msg.header.frame_id = 'odom'
        self.tf_msg.child_frame_id = 'base_link'
        rospy.Subscriber('/turtle1/pose', Pose, self.pose_callback)

    def pose_callback(self, msg):
        if self.origin is None:                      # 第一帧记成原点
            self.origin = (msg.x, msg.y)
        x = msg.x - self.origin[0]
        y = msg.y - self.origin[1]
        q = quaternion_from_euler(0.0, 0.0, msg.theta)   # 只有偏航角
        self.tf_msg.header.stamp = rospy.Time.now()      # 当前 ROS 时间
        self.tf_msg.transform.translation.x = x
        self.tf_msg.transform.translation.y = y
        self.tf_msg.transform.translation.z = 0.0
        self.tf_msg.transform.rotation.x = q[0]
        self.tf_msg.transform.rotation.y = q[1]
        self.tf_msg.transform.rotation.z = q[2]
        self.tf_msg.transform.rotation.w = q[3]
        self.broadcaster.sendTransform(self.tf_msg)
```

乌龟一开始在画布中心，所以第一帧记下来的原点是 `x0=5.544, y0=5.544`，之后 `odom` 就是乌龟的出发点，`base_link` 相对它移动、转向。

#### 2.2.2 静态 TF：传感器的三维安装关系

`static_sensor_tf.py` 用 `tf2_ros.StaticTransformBroadcaster` 一次性发布 4 个变换（走 `/tf_static`，latched），节点保持运行：

```python
transforms = [
    make_transform('base_link', 'laser', (0.12, 0.0, 0.18), (0, 0, 0)),
    make_transform('base_link', 'imu_link', (0.0, 0.0, 0.08), (0, 0, 0)),
    make_transform('base_link', 'camera_link', (0.20, 0.0, 0.30), (0, 0, 0)),
    make_transform('camera_link', 'camera_optical_frame',
                   (0.0, 0.0, 0.0), (-math.pi / 2.0, 0.0, -math.pi / 2.0)),
]
broadcaster.sendTransform(transforms)
rospy.spin()
```

各静态变换记录如下：

| 父坐标系 | 子坐标系 | 三维平移 (x, y, z) / m | 方向（RPY，度） |
| --- | --- | --- | --- |
| base_link | laser | (0.12, 0.00, 0.18) | (0, 0, 0)，与车体同向 |
| base_link | imu_link | (0.00, 0.00, 0.08) | (0, 0, 0)，与车体同向 |
| base_link | camera_link | (0.20, 0.00, 0.30) | (0, 0, 0)，沿车体 X 前移 0.20 m、Z 上移 0.30 m |
| camera_link | camera_optical_frame | (0.00, 0.00, 0.00) | (−90, 0, −90)，按 REP 103 转为光学坐标系 |

相机光学坐标系按 REP 103 的约定：**z 轴指向相机前方（即车体 +x）**、**x 轴指向右方（即车体 −y）**、**y 轴指向下方（即车体 −z）**。用 `rpy=(-π/2, 0, -π/2)` 正好完成这个旋转——先绕 Z 轴 −90° 把车体的 x 转到光学系的 z，再绕 X 轴 −90° 把车体的 y/z 换成光学系的 x/y。`tf_echo camera_link camera_optical_frame` 输出的四元数 `[-0.500, 0.500, -0.500, 0.500]` 和 RPY `[-90, 0, -90]` 与手算一致。

![TF 节点运行与运动前读数](../images/03_tf_running.png)

#### 2.2.3 运动前后的读数

用键盘控制小乌龟"前进 → 左转 → 前进"，停下后再查一遍：

| 查询 | 运动前 | 运动后 |
| --- | --- | --- |
| `tf_echo odom base_link` | Translation [0.000, 0.000, 0.000]，yaw 0° | Translation [1.148, 1.819, 0.000]，yaw 115.5° |
| `tf_echo odom camera_optical_frame` | Translation [0.200, 0.000, 0.300]，RPY [−90, 0, −90] | Translation [1.062, 2.000, 0.300]，RPY [−90, 0, 25.5] |
| `tf_echo base_link camera_link` | — | Translation [0.200, 0.000, 0.300]，RPY [0, 0, 0] |
| `tf_echo camera_link camera_optical_frame` | — | Translation [0.000, 0.000, 0.000]，RPY [−90, 0, −90] |

![运动前后的 tf_echo 读数与安装关系](../images/04_tf_echo_and_static.png)

几个能直接看出来的结论：

- **`odom → camera_optical_frame` 的路径是**：`odom → base_link → camera_link → camera_optical_frame`，中间经过 3 段变换。前一段是动态的（乌龟位姿），后两段是静态的（相机安装位姿和光学坐标系旋转）。
- **车体运动会改变哪些相对位姿**：`odom → base_link` 会变（平移和偏航角都变），因此由它派生出来的 `odom → laser`、`odom → imu_link`、`odom → camera_link`、`odom → camera_optical_frame` 的绝对位姿也全都会变；而 `base_link → laser`、`base_link → imu_link`、`base_link → camera_link`、`camera_link → camera_optical_frame` 这 4 段是安装关系，**始终不变**。截图里 `base_link → camera_link` 在运动后仍然是 [0.200, 0.000, 0.300]、RPY 全 0 就是证据。
- 运动后 `odom → camera_optical_frame` 的平移是 [1.062, 2.000, 0.300]，正好等于"车体位置 [1.148, 1.819] 加上把 (0.20, 0, 0) 按 115.5° 转过去"的结果，说明 TF 树是把各段变换串起来算的。

#### 2.2.4 frames.pdf

`rosrun tf2_tools view_frames.py` 监听 5 秒后生成 `frames.pdf`：

```
odom → base_link（Broadcaster: /pose_to_tf）
base_link → laser        \
base_link → imu_link      > Broadcaster: /static_sensor_tf
base_link → camera_link  /
camera_link → camera_optical_frame
```

![view_frames 生成的 TF 树](../images/10_tf_frames_pdf.png)

从图里能确认两点：一是各分支都连通（从 odom 出发能走到每一个 frame），二是每个子坐标系只有一个父坐标系（没有出现一个 frame 挂两个父节点的情况，否则 view_frames 会把冲突标出来）。

---

### 2.3 任务 3：在 RViz 中对比参考系

保持任务 2 的 TF 树不变，用两个 RViz 配置分别把 Fixed Frame 设成 `odom` 和 `base_link`，显示项都是 Grid + TF（Show Axes、Show Names）+ Axes（Reference Frame = `camera_link`）。

#### 2.3.1 Fixed Frame = odom

![Fixed Frame 为 odom](../images/05_rviz_fixed_odom.png)

左上角 Global Options 里 `Fixed Frame: odom`，Axes 显示的 `Reference Frame: camera_link`。3D 视图里 `odom` 原点固定在画面偏上的位置，`base_link`、`laser`、`imu_link`、`camera_link` 一起落在乌龟当前的位置——也就是"以世界（里程计）为基准看车体在哪儿"。

#### 2.3.2 Fixed Frame = base_link

![Fixed Frame 为 base_link](../images/06_rviz_fixed_base_link.png)

把 Fixed Frame 改成 `base_link` 以后，`base_link` 被固定在原点，`odom` 反而跑到了画面的另一侧，`camera_link` / `camera_optical_frame` 仍然在车体上方 0.30 m 处，姿态也仍然是绕 X 轴 −90°、绕 Z 轴 −90°。

**两种显示各自的参考系**：第一张的参考系是 `odom`（里程计原点，车体在动），第二张的参考系是 `base_link`（车体本身，世界在动）。**相机相对车体的安装关系为什么保持一致**：因为 `base_link → camera_link → camera_optical_frame` 这两段是静态 TF，只由 URDF/静态发布器决定，与 Fixed Frame 选谁无关；换 Fixed Frame 只是换了一个观察基准，TF 树本身没变，所以相机相对车体的平移 (0.20, 0, 0.30) 和 RPY (0, 0, 0)、(−90, 0, −90) 在两张图里都相同。

---

### 2.4 任务 4：四轮仿真车、录制与回放

#### 2.4.1 场景与车模

`worlds/week3.world` 是在 Gazebo 空世界的基础上加了一个 `ground_plane`、一个 `sun` 和三个简单障碍物（1 m 立方体、半径 0.35 m 的圆柱、2 × 0.2 × 0.6 的矮墙），启动时通过 `world_name` 参数重载。

`urdf/week3_car.urdf` 按 DT-mini 的四轮布局定义：一个 0.36 × 0.24 × 0.10 的底盘 `base_link`（质量 4 kg，惯量按长方体公式算），左右各两个半径 0.06 m、宽 0.03 m 的圆柱车轮（各 0.5 kg），4 个 `continuous` 关节 `front_left_joint / front_right_joint / rear_left_joint / rear_right_joint`，轮心在 `x=±0.12, y=±0.135, z=−0.04`（相对底盘中心），轮距 0.27 m。每个 link 都有 visual、collision、inertial 三部分。

驱动用的是插件 `libgazebo_ros_skid_steer_drive.so`：

```xml
<plugin name="skid_steer_drive_controller" filename="libgazebo_ros_skid_steer_drive.so">
  <updateRate>50.0</updateRate>
  <leftFrontJoint>front_left_joint</leftFrontJoint>
  <rightFrontJoint>front_right_joint</rightFrontJoint>
  <leftRearJoint>rear_left_joint</leftRearJoint>
  <rightRearJoint>rear_right_joint</rightRearJoint>
  <wheelSeparation>0.27</wheelSeparation>
  <wheelDiameter>0.12</wheelDiameter>
  <torque>8.0</torque>
  <commandTopic>cmd_vel</commandTopic>
  <odometryTopic>odom</odometryTopic>
  <odometryFrame>odom</odometryFrame>
  <robotBaseFrame>base_link</robotBaseFrame>
  <broadcastTF>true</broadcastTF>
  <publishOdomTF>true</publishOdomTF>
  <legacyMode>false</legacyMode>
</plugin>
```

启动文件 `launch/week3_gazebo.launch` 做三件事：用 `world_name` 加载 `week3.world`、把 URDF 塞进 `robot_description` 再用 `spawn_model` 生成 `week3_car`、起一个 `robot_state_publisher` 发布车轮关节的 TF。

```bash
roslaunch beginner_tutorials week3_gazebo.launch
```

日志里能看到 `Spawn status: SpawnModel: Successfully spawned entity`，`rostopic list` 里出现了 `/cmd_vel`、`/odom`、`/tf`、`/clock` 和 `/gazebo/model_states`。

![Gazebo 中的四轮车与运行中的话题](../images/07_gazebo_car_drive.png)

#### 2.4.2 键盘控制

另开终端跑 `rosrun teleop_twist_keyboard teleop_twist_keyboard.py`，它把按键翻译成 `geometry_msgs/Twist` 发到 `/cmd_vel`（i 前进、j 左转、l 右转、k 停车）。按"前进 → 左转 → 前进 → 停车"走了一段，`/clock` 一直在涨（截图里 secs=43），`/odom` 的位置从 (0, 0) 变成 `x=1.522, y=0.317`，说明插件确实在按速度指令驱动四个轮子、并把里程计算出来了。

#### 2.4.3 录制 rosbag

```bash
rosbag record -O ~/Week3/bags/week3_drive.bag /cmd_vel /odom /tf /tf_static
# 用键盘控制小车前进、左转、再前进，最后停车
# Ctrl+C 停止录制
rosbag info ~/Week3/bags/week3_drive.bag
```

`rosbag info` 的结果：

| 项目 | 值 |
| --- | --- |
| duration | 25.7 s |
| messages | 2591 |
| size | 1.2 MB |
| /cmd_vel | 20 msgs，geometry_msgs/Twist |
| /odom | 1285 msgs，nav_msgs/Odometry |
| /tf | 1285 msgs，tf2_msgs/TFMessage |
| /tf_static | 1 msgs，tf2_msgs/TFMessage |

![rosbag 录制与 rosbag info](../images/08_rosbag_info.png)

录制时终端会提示"Less than 5 × 1G of space free on disk"，是因为虚拟机根分区只剩 3.8 G（装 Gazebo 用掉了 1 G 多）；这个只是 rosbag 的空间预警，包本身只有 1.2 MB，录制和回放都正常。

#### 2.4.4 关掉 Gazebo，只用 RViz 回放

```bash
# 结束 Gazebo、键盘控制（保留 roscore）
rosparam set /use_sim_time true          # 回放用 bag 里的仿真时钟
rosrun rviz rviz -d ~/Week3/rviz/rviz_replay.rviz   # Fixed Frame: odom
rosbag play --clock ~/Week3/bags/week3_drive.bag
```

RViz 里加了 TF 显示和一个订阅 `/odom` 的 Odometry 显示，Keep 设成 300 帧，这样历史位姿会一直留着，画出小车走过的轨迹。

![关闭 Gazebo 后在 RViz 中回放轨迹](../images/09_rviz_bag_replay.png)

回放结束（终端打出 `Done.`）后轨迹还在：一段直线（前进）、一个明显的转弯（左转）、再一段直线（第二次前进），和实际控制的动作对得上。

**三个话题分别保存什么**：

- `/cmd_vel`：键盘控制节点发出来的速度指令（`geometry_msgs/Twist`，linear.x 和 angular.z），是"人想让它怎么走"；
- `/odom`：插件根据轮速积分出来的里程计（`nav_msgs/Odometry`，包含位置、姿态、线速度/角速度），是"它实际走到哪、走多快"；
- `/tf`：坐标系之间的变换，这里主要是插件发布的 `odom → base_link` 动态变换（以及 robot_state_publisher 根据 joint_states 发布的车轮变换）；
- `/tf_static`：`robot_state_publisher` 发布的静态安装变换（车轮相对底盘），只发一次，所以要单独录进来，否则回放时车轮的 TF 会缺。

**回放时仿真时钟来自哪里**：来自 bag 文件本身。`rosbag play --clock` 会把包里记录的时间戳当作 `/clock` 发布出去，同时把 `/use_sim_time` 设成 true 的节点（RViz、TF）都改用这个时钟，所以即使 Gazebo 已经关了，TF 和 Odometry 的时间仍然能对上，轨迹才能连续地画出来。

---

## 3. 遇到的问题与解决方法

### 3.1 虚拟机起来后没有图形会话，截图全是黑的

开机后 SSH 能连上，但 `xdpyinfo` 报 `Can't open display :0`，`loginctl` 里只有一个 gdm 的 greeter 会话，说明系统停在登录界面，没人登录。

解决：编辑 `/etc/gdm3/custom.conf`，打开自动登录并强制用 Xorg：

```ini
[daemon]
WaylandEnable=false
AutomaticLoginEnable=true
AutomaticLogin=acetriggerex
```

`sudo systemctl restart gdm` 之后会话自动建好，`XAUTHORITY` 也在 `/run/user/1000/gdm/Xauthority`，`gnome-screenshot` 和 `xdotool` 都能用了。

### 3.2 分辨率总是掉回 800×600

VMware 的虚拟显示器默认是 800×600，手动 `xrandr --output Virtual1 --mode 1920x1080` 改好之后，只要 gnome-shell 重启一次（比如改完 gdm 配置），分辨率又回到 800×600，窗口全被挤在一起。

解决：在每次做实验的脚本开头都先检查 `xdpyinfo` 的 dimensions，不是 1920×1080 就重新 `xrandr` 设一遍，同时 `xset s off -dpms` 关掉黑屏，避免截图中途变黑。

### 3.3 关掉终端窗口把 roscore 一起关了

第一次做任务 2 的时候，我把启动 `roscore` 的那个终端窗口直接关掉想省地方，结果所有节点都开始报 `Unable to register with master`，turtlesim 窗口也没了。

原因：`roscore` 是这个终端的子进程，关窗口会给整个进程组发 SIGHUP；`nohup` 只保护直接子进程，roscore 派生出来的 rosmaster 还是会被杀。

解决：`roscore` 单独开一个终端并一直留着，不要关；确实要隐藏的话用 `setsid` 让它脱离当前会话。后面任务 4 的 Gazebo 也踩了同样的坑——把 `roslaunch` 的终端关掉，gzserver 跟着退出，Gazebo 直接"意外关闭"。

### 3.4 客户端没有任何输出

服务端能收到请求、也算出了结果，但客户端终端里除了命令行什么都没有。

原因：客户端脚本里没有调用 `rospy.init_node()`。`rospy.loginfo` 的终端输出要等节点初始化后才配置好，没 init 的节点日志被丢掉了。

解决：在客户端开头加 `rospy.init_node('add_two_ints_client', anonymous=True)`，之后两行 INFO 就正常打出来了。

### 3.5 xdotool 改不了 Gazebo 窗口大小

想用 `xdotool windowsize` 把 Gazebo 窗口缩小到 1250×870 方便和终端拼图，结果尺寸纹丝不动，一直占满 1848×1016。

原因：Gazebo 启动时窗口是**最大化**状态（`_NET_WM_STATE_MAXIMIZED_HORZ/VERT`），窗口管理器不允许直接改最大化窗口的尺寸。

解决：先用 `wmctrl -i -r <窗口id> -b remove,maximized_vert,maximized_horz` 取消最大化，再 `wmctrl -i -r <id> -e 0,20,40,1250,870` 设置位置和大小。

### 3.6 RViz 打开的是默认配置

第一次回放时 `rviz -d ~/Week3/rviz/rviz_replay.rviz` 打开后标题是 `default.rviz*`，Fixed Frame 是 `map`，状态栏报 `Unknown frame map`。

原因：配置文件只写在了本机，忘了传到虚拟机里，`-d` 指向的文件不存在，RViz 就退回默认配置了。

解决：重新 `scp` 配置文件到 `~/Week3/rviz/`，再启动就正常加载 `rviz_replay.rviz`、Fixed Frame 是 `odom`。

### 3.7 键盘控制小乌龟没反应

任务 2 里用 `xdotool key i` 模拟"前进"，乌龟一动不动，`odom → base_link` 一直是 [0, 0, 0]。

原因：`turtlesim` 的键盘控制节点 `turtle_teleop_key` 认的是**方向键**（Up/Down/Left/Right），不是 teleop_twist_keyboard 的 i/j/k/l。`i` 在它这里没有被映射。

解决：改成 `xdotool key Up / Left`，并且记住 turtlesim 的速度指令是**保持**的——按一次 Up 之后乌龟会一直走，所以在最后要用 `rostopic pub -1 /turtle1/cmd_vel ...` 发一条零速度把它停下来。

### 3.8 Gazebo 崩溃后弹"应用程序 Gazebo 已意外关闭"

除了上面 3.3 说的关终端导致的问题，还有一次是启动后不久 gzclient 自己崩了，屏幕中间弹出 Ubuntu 的崩溃报告框，挡住了半张截图。

解决：先 `pkill -f gzserver; pkill -f gzclient` 把所有残留进程清掉，再重新 `roslaunch`；崩溃报告框用 `xdotool search --name "^Ubuntu$" windowclose` 关掉。之后每次启动前都先清理一遍旧进程，就没再出现。

---

## 4. 总结与心得

这周的内容比前两周更"系统"：服务、TF、RViz、Gazebo、rosbag 其实是把 ROS 里"节点之间怎么通信""坐标系怎么串起来""怎么把一次运行记录下来再重放"这三件事各讲了一遍，而且它们是连着的——TF 要靠话题发布，RViz 要靠 TF 显示，Gazebo 的车又通过插件往 TF 里写 `odom → base_link`，最后 rosbag 把这一整套录下来。

服务这部分是最容易理解的，因为"客户端发请求、服务端算完返回"和普通的函数调用很像，区别只是中间隔了一次网络通信。真正让我改了代码的是"客户端没 init 就没日志"这个坑，查了半天才发现不是服务没通，而是日志根本没配置。

TF 是这周最花时间的。一开始觉得 `odom → base_link → camera_link → camera_optical_frame` 这棵树很抽象，直到在 RViz 里把 Fixed Frame 从 odom 换到 base_link，看到"车体不动了、世界反过来动"，才真正理解 Fixed Frame 是什么意思。相机光学坐标系的 `rpy(-π/2, 0, -π/2)` 也是自己推了一遍：REP 103 要求光学系的 z 朝前、x 朝右、y 朝下，而 `camera_link` 是 x 朝前、y 朝左、z 朝上，所以要先绕 Z 转 −90° 再绕 X 转 −90°，推完再用 `tf_echo` 对四元数，结果一致，这个比背下来靠谱。

Gazebo 和 rosbag 是动手最多的部分。URDF 里惯量、碰撞体、关节轴这些参数写错一点，车就会抖或者走不动；插件里 `wheelSeparation` 和 `wheelDiameter` 要和 URDF 里的实际尺寸对上，否则里程计会偏。录包的时候一开始以为 `/tf` 会自动带上静态变换，后来看 `rosbag info` 里 `/tf_static` 只有 1 条，才意识到静态 TF 是 latched 的、只发一次，所以必须显式录进去。回放时 `--clock` 和 `/use_sim_time` 的配合也挺关键：前者把 bag 里的时间戳变成 `/clock`，后者让 RViz 相信这个时钟，两个都设对了轨迹才是连续的。

另外这周在"和虚拟机打交道"上也积累了不少经验：自动登录、分辨率、窗口管理（wmctrl / xdotool）、进程清理，这些东西和 ROS 本身没关系，但少一样实验就卡住。下周如果做小车建模和导航，应该会直接用到这周的 TF 和 Gazebo 环境，到时候把 URDF 换成带雷达和相机的完整模型就行。
