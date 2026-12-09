**GitHub 作业目录：** [本人 Week 2 作业目录](https://github.com/leimengzhao260-dotcom/BIUH-Group2-RTABMap/tree/main/Week2/%E5%BC%A0%E5%AE%87-%E7%BB%842-2023010219-%E7%AC%AC%E4%BA%8C%E5%91%A8)

# ROS 入门实验报告（Week 2）
## 基本信息

| 项目 | 内容 |
|---|---|
| 团队 | Team2 |
| 姓名 | YuZhang |
| 学号 | 2023010219 |
| 实验日期 | 2026 年 12 月 6 日 |
| 系统环境 | Ubuntu 64 位虚拟机（VMware Workstation 20.04|
| ROS 版本 | ROS 1 Noetic |

## 实验目标

1. 熟悉 Linux 常用命令和终端操作。
2. 编写并运行简单 Python 程序，完成问候输出与两数求和。
3. 安装并验证 ROS 1 Noetic。
4. 创建 catkin 工作空间及 `beginner_tutorials` 功能包，编写并运行 HelloWorld、talker 和 listener 节点。
5. 使用 Turtlesim 完成键盘控制、话题控制和 Python 画圆，并了解 Launch、namespace 与 remap 的基础用途。

## 实验环境与准备

- 操作系统：Ubuntu 64 位虚拟机（VMware Workstation）
- ROS：ROS 1 Noetic
- Python：Python 3（ROS 环境截图显示 `ROS_PYTHON_VERSION=3`）
- 工作空间：`~/catkin_ws`
- 功能包：`beginner_tutorials`

开始前确认系统网络、ROS 软件源和依赖可用。每个终端运行 ROS 命令前，按环境配置 source ROS 与工作空间：

```bash
source /opt/ros/noetic/setup.bash
source ~/catkin_ws/devel/setup.bash
```

已将 source 命令写入 `~/.bashrc`，新终端会自动加载相应环境；

## 任务一：Linux 基础命令

本任务练习终端目录切换、文件管理、软件包安装和进程管理。截图记录了以下操作：

| 命令 | 用途 | 实际结果/备注 |
|---|---|---|
| `pwd`、`cd` | 查看/切换当前目录 | 在 `~`、`~/week2`、`~/week2/demo` 间操作 |
| `mkdir`、`touch` | 创建目录和文件 | 创建 `week2`、`demo` 目录及 `a.txt` |
| `mv`、`rm`、`rmdir` | 移动、删除文件和目录 | 移动并删除 `a.txt`，删除 `demo`；后续 `rmdir` 因目录已不存在而提示错误 |
| `ls` / `ll` | 查看文件与目录 | 查看目录及 `a.txt` 信息 |
| `echo`、`grep` | 写入文本与检索内容 | 向 `test.txt` 写入两行文本，并执行 `grep -rn "ROS"` |
| `apt install`、`dpkg -l` | 安装及检查软件包 | 安装 `tree` 并查看安装记录 |
| `sleep`、`ps`、`kill` | 启动、查询和结束进程 | 后台运行 `sleep 300`，查询 PID 9795 并结束进程 |

**结果记录：** 截图显示创建目录和文件、目录切换、移动/删除文件，安装 `tree` 后用 `dpkg -l | grep tree` 查看安装记录；也展示了后台启动 `sleep 300`、查询进程并用 `kill` 结束进程。操作中出现路径不存在提示后继续在当前目录操作。

**截图：** [task_1.png](../images/task_1.png)、[task1_2-3.png](../images/task1_2-3.png)、[task1_4.png](../images/task1_4.png)。

## 任务二：Python 脚本

### 2.1 `hello.py`

创建 `hello.py`，输出问候信息。实际运行输出为 `hello world`。

```python
print("Hello, ROS!")
```

运行方式：

```bash
python3 hello.py
```

实际输出：

```text
hello world
```

### 2.2 `sum.py`

创建 `sum.py`，读取两个数并输出它们的和。参考实现：

```python
first = float(input("请输入第一个数："))
second = float(input("请输入第二个数："))
print("两数之和：", first + second)
```

运行方式：

```bash
python3 sum.py
```

**实测记录：** `hello.py` 输出 `hello world`。`sum.py` 使用整数输入，截图中的一组测试输入为 1 和 2，输出为 3；

**截图：** [task2.png](../images/task2.png)。

## 任务三：安装与验证 ROS 1 Noetic

更新 ROS 软件索引并验证 ROS Noetic 环境及 ROS Master。

安装后检查 ROS 环境：

```bash
source /opt/ros/noetic/setup.bash
rosversion -d
which roscore
```

启动 ROS Master 验证：

```bash
roscore
```

`roscore` 启动成功，日志显示 `ros_comm version 1.17.4`；执行 `rosnode list` 可见 `/rosout`。

| 验证项 | 实测结果 |
|---|---|
| ROS 环境 | `ROS_VERSION=1`、`ROS_PYTHON_VERSION=3`、`ROS_DISTRO=noetic` |
| `roscore` | 启动成功，`ros_comm version 1.17.4` |
| `rosnode list` | `/rosout` |

**实测记录：** 截图显示 `ROS_VERSION=1`、`ROS_PYTHON_VERSION=3`、`ROS_DISTRO=noetic`，`roscore` 成功启动，日志显示 `ros_comm version 1.17.4`；随后运行 `rosnode list`，输出 `/rosout`。

**截图：** [task3_1.png](../images/task3_1.png)、[task3_2.png](../images/task3_2.png)。

## 任务四：catkin 工作空间、功能包与 ROS 节点

### 4.1 创建工作空间与功能包

创建并编译 catkin 工作空间：

```bash
mkdir -p ~/catkin_ws/src
cd ~/catkin_ws
catkin_make
source devel/setup.bash
```

在 `src` 下创建 `beginner_tutorials` 功能包。使用 Python 节点时确保声明 `rospy` 等依赖；具体依赖以实际代码为准：

```bash
cd ~/catkin_ws/src
catkin_create_pkg beginner_tutorials rospy std_msgs
cd ~/catkin_ws
catkin_make
```

功能包用于组织节点、消息、服务及构建配置。`package.xml` 描述包信息与依赖，`CMakeLists.txt` 描述 catkin 构建配置。每次修改构建配置或新增需要构建的内容后，应重新构建并 source 工作空间。


### 4.2 HelloWorld 节点

在功能包内创建 Python 节点文件（例如 `scripts/hello.py`），添加可执行权限并运行。下面是 ROS Python 节点的基本形式：

```python
#!/usr/bin/env python3
import rospy

rospy.init_node("hello_node")
rospy.loginfo("Hello, ROS!")
```

运行前确保脚本已设置可执行权限，并已 source ROS 和工作空间：

```bash
chmod +x ~/catkin_ws/src/beginner_tutorials/scripts/hello.py
rosrun beginner_tutorials hello.py
```

实测输出：节点运行成功，终端日志为 `[INFO] ... Hello, ROS!`。截图中的脚本名为 `hello_ros.py`。

### 4.3 Talker/Listener 发布与订阅

Talker 节点作为发布者，周期性向某个话题发布消息；Listener 节点作为订阅者，订阅同一话题并处理收到的消息。两者需要使用一致的话题名称和兼容的消息类型，例如 `std_msgs/String`。ROS Master 帮助节点发现彼此，节点间消息随后通过 ROS 通信连接传输。

运行步骤：

1. 在一个终端启动 `roscore`。
2. 在另一个终端运行 talker 发布节点。
3. 在第三个终端运行 listener 订阅节点。
4. 查看 listener 是否持续收到 talker 发布的消息，并可用 `rostopic list`、`rostopic echo <话题名>` 检查话题。


#### `anonymous=True` 的作用与现象

在 `rospy.init_node()` 中设置 `anonymous=True` 时，ROS 会为节点名称附加唯一标识，避免同名节点启动时发生名称冲突。它适用于允许多个实例并存的场景。相应地，节点在 ROS 图中的实际名称会带有后缀，因此命令行查询节点名称时可能与代码中给出的基础名称不同。若不需要多个同名实例，应使用稳定、明确的节点名。


**实测记录：** `catkin_make` 成功生成工作空间，创建 `beginner_tutorials` 时声明依赖 `std_msgs rospy roscpp`。Listener 截图持续收到 `hello world` 消息，节点名带有唯一后缀，与 `anonymous=True` 的运行效果一致。

**截图：** [task4_1-2.png](../images/task4_1-2.png)、[task4_3.png](../images/task4_3.png)、[task4_5..png](../images/task4_5..png)、[task4_6.png](../images/task4_6.png)。

## 任务五：Turtlesim 控制与 Launch 基础
**5.1 启动单实例 Turtlesim 与键盘控制**
操作步骤：
启动 `ROS Master` 后，在新终端运行 `rosrun turtlesim turtlesim_node`，确认仿真窗口中只有一个乌龟实例。键盘控制可通过 `rosrun turtlesim turtle_teleop_key` 启动，将焦点放在键盘控制终端，使用方向键控制乌龟运动。键盘节点通常将速度命令发布到乌龟速度话题。

**实验结果与验证：**

实验结果：终端出现 `Use arrow keys to move the turtle. 'q' to quit`. 提示。点击终端获取焦点后，按方向键，仿真窗口中的小乌龟产生相应的平移和旋转。

验证方法：当乌龟移动到仿真窗口边缘继续按键时，乌龟不再移动，同时终端输出 Oh no! I hit the wall! 的警告信息，证明乌龟的位置被限制在边界内，且碰撞检测机制生效。

![截图](../images/task5_1.png)

**5.2 使用话题控制乌龟移动**
操作步骤：
检查话题与消息类型：使用 `rostopic list` 找到 `/turtle1/cmd_vel`，使用 `rostopic info /turtle1/cmd_vel` 确认其消息类型为 `geometry_msgs/Twist`。通过 `rostopic pub `向该话题发布带有 `linear`（线速度）和 `angular`（角速度）字段的消息。

**实验结果与验证：**

实验结果：使用 `rostopic pub -r 2 /turtle1/cmd_vel geometry_msgs/Twist '{linear: {x: 1.0, y: 0.0, z: 0.0}, angular: {x: 0.0, y: 0.0, z: 0.0}}' `指令后，小乌龟沿当前朝向做直线运动。

验证方法：在终端使用 `rostopic echo /turtle1/pose `可以实时观察到乌龟坐标 x 值的增加，证明速度指令被成功接收并转化为运动。

![截图](../images/task5_2.png)

**5.3 使用 Python 节点画圆**
操作步骤：
Python 控制节点创建 `geometry_msgs/Twist` 发布者，持续向 `/turtle1/cmd_vel` 发布消息；令线速度为正、角速度为正，乌龟会沿曲线运动。

实验结果与验证：

实验结果：运行 `draw_circle.py` 后，小乌龟一边前进一边转弯，在仿真窗口中画出完美的圆形轨迹。

验证方法：通过修改代码中 `cmd.linear.x `和 `cmd.angular.z` 的比例（如将角速度改为 2.0），观察画出的圆形半径变小；同时验证了当程序被 Ctrl+C 中断时，程序退出会停止发布速度，乌龟随之停止运动。

![截图](../images/task5_3.png)

**核心代码（draw_circle.py）：**

```python
#!/usr/bin/env python3
import rospy
from geometry_msgs.msg import Twist

def draw_circle():
    rospy.init_node('draw_circle_node')
    pub = rospy.Publisher('/turtle1/cmd_vel', Twist, queue_size=10)
    rate = rospy.Rate(10)
    cmd = Twist()
    cmd.linear.x = 1.0
    cmd.angular.z = 1.0
    while not rospy.is_shutdown():
        pub.publish(cmd)
        rate.sleep()
```

## 6. 附加题（选做）：多乌龟 Launch + rqt_graph

### 6.1 Launch 文件设置命名空间

![6.2 two running](../images/task6_1opt.png)

**操作说明：**

使用 `<group ns="sim1">` 和 `<group ns="sim2">` 标签，将两个 `turtlesim_node` 实例分别隔离在不同的命名空间中。

通过命名空间隔离，可以避免两个节点实例之间的节点名和话题名发生冲突，使两个乌龟能够独立运行和接受控制指令。

### 6.2 独立控制验证

![6.2 two running](../images/task6_2opt.png)

**命名空间与话题：**

- 实例 1：
  - 命名空间：`sim1`
  - 速度话题：`/sim1/turtle1/cmd_vel`

- 实例 2：
  - 命名空间：`sim2`
  - 速度话题：`/sim2/turtle1/cmd_vel`

**验证方法：**

通过终端分别向两个不同的话题发布速度指令，并设置相反的角速度：

- 实例 1：角速度为 `1.0`
- 实例 2：角速度为 `-1.0`

**实验结果：**

观察两个 turtlesim 窗口，可以发现两只乌龟分别按照各自接收到的速度指令进行运动，并且画出方向相反的圆形轨迹。

实验结果表明，两个乌龟实例能够独立接收和执行控制指令，互不干扰，证明了命名空间隔离配置成功。

### 6.3 通信可视化曲线

![6.3:curl](../images/task6_3opt.png)

**操作说明：**

在持续发送速度控制指令的过程中，打开 `rqt_plot` 工具，并输入以下话题：

`/sim1/turtle1/cmd_vel/linear/x`

通过该工具实时监测实例 1 的线速度变化情况。

**实验结果：**

成功绘制出线速度随时间变化的曲线。当持续发送线速度为 `1.0` 的控制指令时，rqt_plot 显示出一条数值稳定在 `1.0` 附近的红色直线。

实验结果表明，ROS 话题通信正常，能够通过 rqt_plot 实现对节点速度数据的实时可视化监测。

## 七、个人收获与反思

### 7.1 主要收获
1. **打通了从操作系统到机器人的链路**：通过本周实训，我从最基础的 Linux 文件与进程管理起步，经历了 Python 脚本编写，最终成功在 ROS 环境下通过 Python 节点控制仿真机器人（Turtlesim）。这种从底层命令到上层应用的全栈体验，让我对机器人开发有了具象的认知。
2. **深刻理解了 ROS 的通信架构**：在编写 `talker.py` 和 `listener.py` 的过程中，我彻底搞懂了“节点（Node）”、“话题（Topic）”、“发布者（Publisher）”和“订阅者（Subscriber）”的关系。特别是通过 `rqt_graph` 直观地看到节点间的连线时，抽象的概念瞬间变得清晰。
3. **掌握了命名空间与多机隔离的方法**：在附加题中，我通过 `namespace` 和 `<group>` 标签成功实现了两只乌龟的独立控制。这让我初步理解了在复杂机器人系统中，如何通过命名空间来避免同名节点和话题的冲突，这是走向多机器人协同开发的关键一步。

### 7.2 问题反思与经验总结
在实训过程中，我遇到了一些报错，但也借此积累了宝贵的排错经验：
1. **基础命令与权限的教训**：在新建工作空间时，我曾因为误用 `sudo` 导致文件夹带有锁（root 权限），后来通过 `chown` 命令才修复。这让我牢记了“普通用户操作普通目录，`sudo` 只留给系统级配置”的原则。
2. **编译机制的理解盲区**：在编写 launch 文件时，遇到了 `roslaunch` 提示找不到文件的报错。排查后发现，是因为在 `src` 下新建了文件夹后没有重新运行 `catkin_make`，导致 ROS 环境没识别到它。这让我明白了 ROS 工作空间的底层逻辑：所有的包和 launch 文件都需要通过编译注册到 `devel` 空间中。
3. **细节决定成败**：无论是 Python 首行必须写的 `#!/usr/bin/env python3`，还是执行前必须 `chmod +x`，亦或是改完 CMake 宏后必须重新编译，ROS 开发对细节要求极高。很多时候报错都是因为漏了一步 `source` 或者拼写错误，培养了我严谨细致的工作习惯。

### 7.3 下一步计划
在接下来的学习中，我计划进一步探索 ROS 中更为复杂的消息类型（如 `sensor_msgs`），并尝试使用 C++ 编写节点。同时，我也会系统复习 Linux 的管道操作和权限管理，为后续学习建图、导航等高级算法打下坚实的工程基础。

## 总结

本周任务围绕 Linux、Python 和 ROS 1 Noetic 展开。通过 Linux 命令完成文件与目录操作，通过 Python 脚本练习输入、计算和输出；借助 catkin 工作空间和功能包组织 ROS 程序，并通过 HelloWorld 节点验证运行环境。Talker/Listener 实验体现了 ROS 中发布者与订阅者通过话题交换消息的基本机制；Turtlesim 则将键盘、话题和 Python 控制联系起来。Launch 文件、namespace 与 remap 为组织多个节点和调整通信名称提供了基础工具。






