**GitHub 作业目录：** [本人 Week 2 作业目录](https://github.com/leimengzhao260-dotcom/BIUH-Group2-RTABMap/tree/main/Week2/%E7%BD%97%E5%87%AF%E6%81%A9_%E7%BB%842_2025020041_week2)

# Week 2 实习学习笔记：Linux、Python 与 ROS Noetic

## 一、本周任务（Weekly Tasks）

本周主要学习 Linux 基础操作、Python 3 编程以及 ROS1 Noetic 的安装和使用。相比第一周，本周的学习内容更加偏向实际开发，需要自己配置运行环境、编写程序，并通过终端命令观察程序的运行结果。

本周的主要学习目标如下：

### 1. Linux 基础知识

- 熟悉 Ubuntu 系统和 Linux 终端的基本使用。
- 学习文件和目录的创建、复制、移动、删除等操作。
- 掌握常见文件搜索命令及其参数。
- 学习软件安装、进程查看和进程管理。
- 理解 Linux 文件权限和环境变量的基本作用。

### 2. Python 3 基础编程

- 检查 Python 3 开发环境是否正常。
- 学习 Python 文件的创建、保存和运行。
- 使用 `print()` 输出信息。
- 使用 `input()` 获取用户输入。
- 使用 `int()` 进行数据类型转换。
- 编写简单的问候程序和整数求和程序。

### 3. ROS Noetic 环境配置

- 了解 ROS（Robot Operating System）的基本概念。
- 配置 ROS1 Noetic 运行环境。
- 学习 ROS Master 的作用。
- 熟悉 `roscore`、`rosnode`、`rosrun` 和 `rostopic` 等常用命令。
- 了解 ROS 节点和话题之间的关系。

### 4. ROS 工作空间与通信机制

- 创建 catkin 工作空间。
- 创建 `beginner_tutorials` 功能包。
- 理解 `src`、`include` 和 `scripts` 等目录的用途。
- 编写简单的 Python ROS 节点。
- 学习 Publisher 和 Subscriber 的通信方式。
- 通过 `rqt_graph` 观察节点和话题之间的连接关系。

### 5. Turtlesim 仿真与运动控制

- 启动 Turtlesim 仿真环境。
- 使用键盘控制小乌龟运动。
- 通过 ROS 话题发布速度控制指令。
- 使用 Python 程序控制小乌龟运动并绘制圆形轨迹。

本周希望通过这些练习，从 Linux 基础操作逐步过渡到 ROS 程序开发，初步理解机器人软件系统的基本运行方式。

---

## 二、实现过程（Implementation Process）

### 2.1 Linux 基础操作

本周首先在 Ubuntu 环境下进行 Linux 基础命令练习。

Linux 与 Windows 的操作方式有所不同。Windows 通常通过图形界面完成文件管理，而 Linux 可以通过终端命令直接操作文件、目录和系统进程。

在练习过程中，我主要使用了以下命令。

**（1）查看目录和切换路径**

- `pwd`：显示当前所在目录。
- `ls`：查看当前目录下的文件和文件夹。
- `cd`：进入指定目录。
- `cd ..`：返回上一级目录。

例如：

```bash
pwd
ls
cd ~/week2
```

这里的 `~` 表示当前用户的主目录。

通过这些命令，可以快速定位文件，避免在图形界面中反复寻找目录。

**（2）文件和目录管理**

本次练习使用了以下命令：

```bash
mkdir test
touch note.txt
cp note.txt backup.txt
mv backup.txt test/
rm note.txt
```

这些命令分别用于创建文件夹、创建空文件、复制文件、移动文件和删除文件。

需要注意的是，`cp` 和 `mv` 的作用不同：前者保留原文件并生成副本，后者则改变文件的位置或名称。

**（3）查看文件内容和搜索信息**

```bash
cat note.txt
grep -rn "ROS" .
```

其中，`grep` 用于搜索文件中的指定字符串。

参数说明：

- `-r`：递归搜索当前目录及其子目录。
- `-n`：显示匹配内容所在的行号。

通过实际练习，我理解了这两个参数的区别，也学会了在多个文件中快速查找指定内容。

**（4）软件安装和进程管理**

Linux 中可以通过 apt 包管理工具安装软件。

```bash
sudo apt install 软件包名称
```

安装后可以通过以下命令检查软件包：

```bash
dpkg -l | grep 软件包名称
```

另外，使用以下命令查看系统进程：

```bash
ps
ps aux
```

如果需要结束指定进程，可以使用：

```bash
kill 进程ID
```

通过本次练习，我初步了解了 Linux 软件包管理和进程管理的基本方式。

### 2.2 Python 3 基础编程

完成 Linux 基础命令练习后，开始学习 Python 3 的基本使用。

首先通过以下命令检查 Python 版本：

```bash
python3 --version
```

确认环境正常后，在 Week2 目录下创建 `task2` 文件夹，并在其中编写两个 Python 程序。

**（1）hello.py：输出问候语**

第一个程序比较简单，主要练习 Python 文件的创建、保存和运行。

程序使用 `print()` 函数输出：

```python
print("Hello, Python!")
```

保存文件后，在终端中进入对应目录，执行：

```bash
python3 hello.py
```

运行后，终端正常显示：

```text
Hello, Python!
```

通过这个练习，我熟悉了 Python 文件的基本运行方式。

**（2）sum.py：计算两个整数的和**

第二个程序要求从键盘输入两个整数，并计算它们的和。

程序主要使用三个基础功能：

- `input()`：接收用户输入。
- `int()`：将输入内容转换为整数。
- `print()`：输出计算结果。

程序的基本逻辑是先读取两个数字，再进行类型转换，最后完成加法运算。

测试了两组数据：

| 测试次数 | 输入数据 | 预期结果 | 实际结果 |
|---|---|---|---|
| 第一次 | 2、3 | 5 | 5 |
| 第二次 | -2、5 | 3 | 3 |

两次测试均得到正确结果。

这部分让我进一步理解了 Python 中输入、数据类型转换和基本运算之间的关系。

### 2.3 ROS Noetic 环境配置

完成 Python 练习后，开始接触 ROS。

ROS 的英文全称是 Robot Operating System，中文通常称为机器人操作系统。它并不是传统意义上的操作系统，而是一套用于机器人软件开发的框架，提供节点通信、消息传输、程序管理等功能。

本次实验使用 ROS1 Noetic。

**（1）运行环境配置**

由于实验环境涉及 Ubuntu 版本与 ROS Noetic 的兼容性问题，我采用 Docker 容器的方式运行 ROS。

具体环境为：

- 宿主系统：Ubuntu 22.04.5 LTS。
- Docker 容器系统：Ubuntu 20.04.6 LTS。
- ROS 版本：ROS1 Noetic。
- ROS 镜像：`osrf/ros:noetic-desktop-full-focal`。

在配置过程中，最初从 Docker Hub 下载镜像时遇到了 `connection reset by peer` 错误，导致镜像无法正常下载。

经过排查，改用 DaoCloud 镜像源完成下载，之后成功启动 ROS Noetic 容器。

由于宿主系统使用 Wayland 图形环境，在运行 Turtlesim 图形界面时还需要处理 Docker 容器与宿主机之间的图形显示问题，使用 X11 显示环境变量进行配置。

**（2）启动 ROS Master**

ROS 系统中，Master 负责节点注册和系统信息管理。

启动 ROS 环境后，首先执行：

```bash
roscore
```

该命令用于启动 ROS Master，同时启动相关基础服务。

启动成功后，终端会持续输出运行信息。此时不能直接关闭终端，否则相关 ROS 服务也会停止。

**（3）检查 ROS 节点**

另开一个终端，执行：

```bash
rosnode list
```

该命令可以查看当前 ROS 系统中已经注册的节点。

同时，通过以下命令查看 ROS 环境变量：

```bash
echo $ROS_DISTRO
```

可以检查当前使用的 ROS 发行版本。

本次成功完成 ROS Noetic 环境验证，并能够正常启动 ROS Master 和查看节点信息。

### 2.4 ROS 工作空间与功能包创建

完成 ROS 环境配置后，开始创建 ROS 工作空间。

ROS Noetic 使用 catkin 作为主要的工作空间构建工具。

**（1）创建工作空间**

首先创建 `catkin_ws` 工作空间，并在其中建立 `src` 文件夹。

```bash
mkdir -p ~/catkin_ws/src
cd ~/catkin_ws
catkin_make
```

其中，`catkin_make` 用于编译工作空间。

第一次编译成功后，工作空间中生成了 `build` 和 `devel` 等目录。

我对这些目录的理解是：

- `src`：存放功能包和源代码。
- `build`：存放编译过程中生成的文件。
- `devel`：存放开发环境相关文件。

**（2）创建 ROS 功能包**

进入 `src` 目录后，创建名为 `beginner_tutorials` 的功能包。

功能包是 ROS 中组织代码和管理依赖的基本单位。

创建成功后，可以看到 `package.xml` 和 `CMakeLists.txt` 等文件。

其中：

- `package.xml`：记录功能包的信息和依赖关系。
- `CMakeLists.txt`：配置功能包的编译和安装过程。
- `scripts`：存放 Python 节点程序。
- `include`：存放头文件。

**（3）编写 Hello ROS 节点**

在功能包下创建 `scripts` 文件夹，并编写 `hello_ros.py`。

该程序使用 `rospy` 初始化 ROS 节点，并通过日志输出信息。

编写完成后，使用以下命令添加执行权限：

```bash
chmod +x hello_ros.py
```

随后通过 ROS 命令运行节点，检查程序能否正常启动。

通过这个练习，我初步理解了普通 Python 程序与 ROS Python 节点之间的区别：ROS 节点除了执行 Python 代码，还需要通过 ROS 接口参与整个机器人系统的运行。

### 2.5 Publisher 和 Subscriber 通信实验

这是本周 ROS 学习中比较重要的一部分。

ROS 中的节点可以通过话题进行通信。其中，Publisher 负责发布消息，Subscriber 负责接收消息。

本次实验创建了两个 Python 节点：

- `talker.py`：消息发布者。
- `listener.py`：消息订阅者。

**（1）Talker 发布者**

在 `talker.py` 中，首先导入 `rospy` 和 String 消息类型。

然后初始化节点，并创建 Publisher：

```python
rospy.init_node("talker")

pub = rospy.Publisher(
    "chatter",
    String,
    queue_size=10
)
```

这里的 `chatter` 是通信话题的名称，`String` 表示发布的消息类型。

`queue_size=10` 表示发布端消息队列的缓存容量设置为 10。

随后，使用循环不断发布消息：

```python
rate = rospy.Rate(10)

while not rospy.is_shutdown():
    msg = "hello world"
    pub.publish(msg)
    rate.sleep()
```

其中：

- `rospy.Rate(10)`：设置循环频率为 10Hz。
- `pub.publish(msg)`：发布消息。
- `rospy.is_shutdown()`：检查 ROS 节点是否收到关闭请求。
- `rate.sleep()`：根据设定频率控制循环速度。

**（2）Listener 订阅者**

在 `listener.py` 中，使用 Subscriber 订阅 talker 发布的消息。

```python
def callback(msg):
    rospy.loginfo(
        "I heard: [%s]", msg.data
    )

rospy.init_node("listener")

rospy.Subscriber(
    "chatter",
    String,
    callback
)

rospy.spin()
```

其中，`callback()` 是回调函数。当 listener 接收到消息时，就会执行该函数。

`msg.data` 用于获取消息中的实际内容，而 `rospy.spin()` 使节点持续等待并处理接收到的消息。

**（3）运行两个节点**

实验中需要分别启动三个终端：

第一个终端：

```bash
roscore
```

第二个终端：

```bash
rosrun beginner_tutorials talker.py
```

第三个终端：

```bash
rosrun beginner_tutorials listener.py
```

运行后，talker 持续发布消息，listener 接收消息并在终端中输出。

另外，在 `CMakeLists.txt` 中添加 `catkin_install_python` 配置，用于安装和识别相关 Python 脚本。

**（4）观察节点通信关系**

完成通信实验后，使用：

```bash
rqt_graph
```

打开 ROS 节点关系图。

可以观察到 talker 节点通过 `/chatter` 话题向 listener 节点发送消息。

其通信关系可以表示为：

```text
talker
   |
   v
/chatter
   |
   v
listener
```

实验过程中还进行了重复启动 listener 的测试。

当删除 `anonymous=True` 后，如果再次启动具有相同固定名称的 listener 节点，原有节点会被新的同名节点替换并退出。

通过这个实验，我理解了 ROS 节点名称的唯一性要求，以及匿名节点名称的作用。
最初版本的程序输出为 `Hello ROS` 和 `Received:Hello ROS`。为了使实验结果符合任务书要求，随后在 Windows 环境中修改了 talker.py 和 listener.py 的消息内容及日志输出格式。

修改完成后，通过 U 盘将新版功能包导入 Ubuntu，并在 Docker 容器中建立独立的 `week2_test` 测试工作空间，以避免覆盖原有实验代码。

在重新配置文件权限、执行 `catkin_make` 编译并加载工作空间环境后，分别在三个终端中启动 roscore、talker 和 listener。

最终实验结果：

- Talker 持续输出 `hello world`。
- Listener 持续输出 `I heard: [hello world]`。
- 两个节点能够正常进行消息传输。
- 修改后的 CMakeLists.txt 构建配置验证通过。

最终运行结果符合任务书要求，节点通信复测成功。


### 2.6 Turtlesim 仿真与控制

完成节点通信实验后，继续使用 Turtlesim 进行机器人运动控制练习。

Turtlesim 是 ROS 提供的一个简单二维仿真工具，可以通过不同的控制方式让屏幕中的小乌龟运动。

**（1）启动 Turtlesim**

使用：

```bash
rosrun turtlesim turtlesim_node
```

启动仿真节点。

随后，使用另一个终端启动键盘控制节点：

```bash
rosrun turtlesim turtle_teleop_key
```

在键盘控制终端中使用方向键，就可以控制小乌龟前进和转向。

这部分主要是为了熟悉 ROS 节点之间的基本配合关系。

**（2）查看 Turtlesim 话题**

接下来，使用：

```bash
rostopic list
```

查看当前 ROS 系统中的话题。

实验中重点关注了两个话题：

`/turtle1/cmd_vel`

该话题用于接收小乌龟的速度控制指令。

`/turtle1/pose`

该话题用于发布小乌龟当前的位置、方向和速度等信息。

随后使用：

```bash
rostopic info /turtle1/cmd_vel
```

查看话题的消息类型和订阅节点。

其中，速度控制消息类型为：

`geometry_msgs/Twist`

**（3）通过终端发布速度指令**

本次实验要求通过 `rostopic pub` 直接发布速度消息，而不依赖键盘控制节点。

使用的命令如下：

```bash
rostopic pub -r 2 /turtle1/cmd_vel geometry_msgs/Twist '{linear: {x: 1.0, y: 0.0, z: 0.0}, angular: {x: 0.0, y: 0.0, z: 0.0}}'
```

这里：

- `-r 2`：表示以 2Hz 的频率重复发布消息。
- `linear.x`：表示前进方向的线速度。
- `angular.z`：表示绕垂直方向的角速度。

在输入过程中，曾经出现过消息格式解析错误。检查后发现，ROS 对消息类型和参数结构有严格要求，需要按照对应的消息格式填写。

通过这部分练习，我进一步理解了速度话题在机器人运动控制中的作用。

**（4）使用 Python 程序绘制圆形轨迹**

最后，编写 `draw_circle.py`，尝试通过 Python 程序控制小乌龟运动。

程序主要使用：

```python
import rospy
from geometry_msgs.msg import Twist
```

通过 `rospy.Publisher` 创建速度发布者，并向：

`/turtle1/cmd_vel`

发送 `Twist` 类型的消息。

程序中将前进速度 `linear.x` 和转向角速度 `angular.z` 设置为非零值，使小乌龟在前进的同时不断转向。

当程序持续发布速度指令时，小乌龟就会在仿真窗口中形成连续的圆形轨迹。

实验中还观察到，小乌龟在持续运动时可能碰到仿真窗口的边界，因此轨迹不一定始终保持完整的圆形。这也让我注意到，运动控制结果除了受到速度参数影响，还与仿真环境中的运动范围有关。

---

## 三、结果展示（Results）

本周完成了从 Linux 基础操作到 ROS 仿真控制的一系列实验。

目前整理的实验截图共 24 张，按照老师要求分为五个任务保存。

### 3.1 Task 1：Linux 基础命令

完成内容：

- 文件和目录创建、复制、移动及删除。
- 使用 `grep -rn` 搜索文件内容。
- 使用 apt 安装软件并检查安装状态。
- 使用 `ps` 和 `kill` 查看及管理进程。

**实验截图：**

#### 图 1：Linux 文件创建、移动与删除

![文件创建移动删除](../imgs/01_T1_文件创建移动删除.jpg)

#### 图 2：grep 递归搜索与行号显示

![grep递归搜索](../imgs/02_T1_grep递归行号搜索.jpg)

#### 图 3：使用 apt 安装 tree 工具

![apt安装tree](../imgs/03_T1_apt安装tree.jpg)

#### 图 4：使用 dpkg 验证软件安装

![dpkg安装验证](../imgs/04_T1_dpkg安装验证.jpg)

#### 图 5：使用 ps 和 kill 进行进程管理

![进程管理](../imgs/05_T1_ps与kill进程管理.jpg)

### 3.2 Task 2：Python 基础编程

完成内容：

- 检查 Python 3 环境。
- 编写并运行 `hello.py`。
- 编写并运行 `sum.py`。
- 完成两组整数求和测试。

测试结果：

| 输入 | 计算结果 | 实际输出 |
|---|---|---|
| 2 + 3 | 5 | 5 |
| -2 + 5 | 3 | 3 |

**实验截图：**

#### 图 6：hello.py 问候程序运行结果

![hello.py运行结果](../imgs/06_T2_hello_py运行结果.jpg)

#### 图 7：sum.py 两组整数求和测试

![sum.py求和测试](../imgs/07_T2_sum_py两组测试.jpg)

### 3.3 Task 3：ROS Noetic 环境验证

完成内容：

- 配置 Docker ROS Noetic 运行环境。
- 成功启动 ROS Master。
- 使用 `rosnode list` 查看节点。
- 检查 ROS 环境变量。

**实验截图：**
#### 图 8：ROS 环境变量检查

![ROS环境变量](../imgs/08_T3_ROS环境变量.jpg)

#### 图 9：roscore 启动验证

![roscore启动](../imgs/09_T3_roscore启动.jpg)

#### 图 10：使用 rosnode list 查看节点

![rosnode list](../imgs/10_T3_rosnode_list.jpg)

### 3.4 Task 4：ROS 工作空间与通信实验

完成内容：

- 创建 catkin 工作空间。
- 使用 `catkin_make` 完成编译。
- 创建 `beginner_tutorials` 功能包。
- 编写并运行 `hello_ros.py`。
- 编写 `talker.py` 和 `listener.py`。
- 配置 `CMakeLists.txt`。
- 使用 `rqt_graph` 查看通信关系。
- 测试节点名称重复时的运行情况。

修改后的 talker 和 listener 节点已完成重新编译与运行验证，消息发布和订阅功能正常，输出格式符合实验要求。

**实验截图：**

#### 图 11：catkin 工作空间编译

![catkin_make编译](../imgs/11_T4_catkin_make编译.jpg)

#### 图 12：beginner_tutorials 功能包创建

![功能包创建](../imgs/12_T4_beginner_tutorials功能包创建.jpg)

#### 图 13：Hello ROS 节点运行

![Hello ROS节点运行](../imgs/13_T4_hello_ros节点运行.jpg)

#### 图 14：Talker 发布者节点源码

![talker源码](../imgs/14_T4_talker源码.jpg)

#### 图 15：Listener 订阅者节点源码

![listener源码](../imgs/15_T4_listener源码.jpg)

#### 图 16：CMakeLists.txt 配置

![CMakeLists配置](../imgs/16_T4_CMakeLists配置.jpg)

#### 图 17：Talker 与 Listener 通信运行结果

![节点通信运行结果](../imgs/17_T4_talker_listener运行结果.jpg)

#### 图 18：rqt_graph 节点通信关系图

![rqt_graph通信图](../imgs/18_T4_rqt_graph通信图.jpg)

#### 图 19：重复启动 Listener 节点实验

![重复listener节点实验](../imgs/19_T4_重复listener节点实验.jpg)

### 3.5 Task 5：Turtlesim 仿真实验

完成内容：

- 启动 Turtlesim 仿真环境。
- 使用键盘控制小乌龟。
- 查看 `/turtle1/cmd_vel` 和 `/turtle1/pose`。
- 学习使用 `rostopic pub` 发布速度消息。
- 编写 Python 画圆程序。
- 观察小乌龟的运动轨迹。

**实验截图：**

#### 图 20：Turtlesim 仿真环境与键盘控制

![Turtlesim键盘控制](../imgs/20_T5_turtlesim键盘控制.jpg)

#### 图 21：cmd_vel 速度控制话题信息

![速度话题信息](../imgs/21_T5_cmd_vel话题信息.jpg)

#### 图 22：终端话题控制与运动轨迹

![Turtlesim运动轨迹](../imgs/22_T5_turtlesim运动轨迹.jpg)

#### 图 23：draw_circle.py 画圆程序源码

![draw_circle源码](../imgs/23_T5_draw_circle源码.jpg)

#### 图 24：Python 程序控制画圆实验结果

![画圆结果](../imgs/24_T5_画圆结果.jpg)

### 3.6 本周实验结果总结

| 任务 | 主要成果 | 完成情况 |
|---|---|---|
| Task 1 | Linux 基础命令 | 已完成 |
| Task 2 | Python 基础编程 | 已完成 |
| Task 3 | ROS Noetic 环境验证 | 已完成 |
| Task 4 | 工作空间、功能包及节点通信 | 已完成基础实验，最终复测通过 |
| Task 5 | Turtlesim 控制与 Python 画圆 | 已完成 |

本周主要实验内容均已完成，部分代码调整后的最终验证仍需补充。

---

## 四、感悟心得（Reflection）

通过本周的实习，我对 Linux、Python 和 ROS 有了更加具体的认识。

首先，Linux 基础操作是后续机器人开发的重要基础。之前对终端的认识比较有限，经过本周的文件管理、软件安装和进程操作练习，我逐渐熟悉了通过命令完成系统操作的方式。

其次，Python 编程让我进一步理解了程序的基本执行过程。从最简单的输出问候语，到接收用户输入并完成整数计算，虽然程序本身并不复杂，但这些练习帮助我熟悉了 Python 文件的编写和运行方式。

本周最重要的学习内容是 ROS。

在开始学习之前，我对 ROS 的认识主要停留在名称和概念层面。通过实际创建工作空间、功能包和 ROS 节点，我逐渐理解了 ROS 的基本组织结构。

尤其是 Publisher 和 Subscriber 实验，让我认识到 ROS 不只是运行一个个独立的程序，而是可以让不同节点通过话题进行数据交换。talker 负责发布消息，listener 负责接收消息，两者通过 `/chatter` 建立联系。通过 `rqt_graph` 观察节点之间的关系，也让我对 ROS 通信机制有了更加直观的理解。

Turtlesim 实验则让我进一步认识到 ROS 在机器人运动控制中的应用。通过键盘、终端命令和 Python 程序三种不同方式控制小乌龟，我发现同一个运动目标可以通过不同的控制方式实现，而它们最终都可以通过 ROS 话题向仿真节点发送速度信息。

本周也遇到了一些实际问题。例如 Docker 镜像下载失败、图形界面显示配置、Python 文件执行权限、ROS 节点名称冲突以及消息格式错误等。这些问题让我认识到，实际开发并不只是编写代码，还需要理解操作系统、运行环境和程序之间的关系。

另外，我也开始理解代码文件和运行环境之间的区别。在 Windows 中修改代码，并不意味着 Ubuntu 中运行的程序会自动更新。文件需要正确同步到对应的运行环境，并重新进行编译或运行验证。

**这周剩余时间学习计划：**

1. 继续熟悉 ROS 的节点、话题和服务等基本通信机制。
2. 进一步学习 Launch 文件、命名空间和话题重映射。
3. 深入了解 ROS 在移动机器人中的应用。
4. 开始学习 SLAM 的基本概念和 RTAB-Map 的工作原理。
5. 结合后续小车实验，逐步理解机器人定位、地图构建和自主导航的基本流程。

总体来说，本周的学习让我从 Linux 和 Python 基础逐步进入 ROS 开发环境，也让我对后续基于小车的 RTAB-Map 和自主导航项目有了初步的认识。后续还需要通过更多实际操作，逐渐把这些基础知识联系起来。
## 附加题（选做）：多乌龟 Launch 与通信可视化

### 1. 实验目的

本附加题主要学习 ROS Launch 文件和命名空间（Namespace）的使用方法。通过编写一个 Launch 文件，同时启动两个 Turtlesim 实例，并使用不同的命名空间区分两个实例，从而实现对不同小乌龟的独立控制。

### 2. Launch 文件设计与实现

本次实验创建了 `two_turtles.launch` 文件，使用两个 group 分别设置 `sim1` 和 `sim2` 命名空间，并在每个 group 中启动一个 `turtlesim_node` 节点。

通过这种方式，可以在同一个 ROS 环境中同时运行两个 Turtlesim 实例，避免不同实例之间的话题名称发生冲突。

Launch 文件保存在：

`week2_extra/launch/two_turtles.launch`

![Launch 文件源码](../imgs/25_T6_Launch文件源码.jpg)

![两个 Turtlesim 实例运行](../imgs/26_T6_两个Turtlesim实例运行.jpg)



### 3. 命名空间与话题查询

启动两个 Turtlesim 实例后，使用 `rostopic list` 查看当前 ROS 环境中的话题。

终端中观察到的主要话题如下：

| 命名空间 | 速度话题 |
|---|---|
| sim1 | `/sim1/turtle1/cmd_vel` |
| sim2 | `/sim2/turtle1/cmd_vel` |

此外，每个实例还具有独立的 `color_sensor` 和 `pose` 话题。

两个实例的速度控制话题均使用 `geometry_msgs/Twist` 消息类型。

![命名空间与话题列表](../imgs/27_T6_rostopic_list命名空间与速度话题.jpg)

### 4. 两个实例的独立控制

实验中分别向两个命名空间下的速度话题发送速度指令。

**控制 sim1：**

```bash
rostopic pub -r 2 /sim1/turtle1/cmd_vel geometry_msgs/Twist '{linear: {x: 1.0, y: 0.0, z: 0.0}, angular: {x: 0.0, y: 0.0, z: 0.0}}'
```

**控制 sim2：**

```bash
rostopic pub -r 2 /sim2/turtle1/cmd_vel geometry_msgs/Twist '{linear: {x: 1.0, y: 0.0, z: 0.0}, angular: {x: 0.0, y: 0.0, z: 0.0}}'
```

通过观察两个 Turtlesim 窗口中的小乌龟运动情况，可以看到不同命名空间下的话题能够分别寻址，从而实现对不同实例的独立控制。

![sim1 速度控制命令与运行效果](../imgs/28_T6_sim1速度控制命令与运行效果.jpg)

### 5. 使用 rqt_graph 查看通信关系

实验中使用 `rqt_graph` 查看 ROS 节点和话题之间的通信关系。

从截图可以观察到，两个 Turtlesim 实例分别位于 `/sim1` 和 `/sim2` 命名空间下。同时，截图中显示了发布节点通过 `/sim2/turtle1/cmd_vel` 话题与 `/sim2/turtlesim` 节点建立的通信连接。

这有助于理解 ROS 中节点、话题和命名空间之间的关系。

![rqt_graph 通信关系图](../imgs/29_T6_rqt_graph通信关系图.jpg)

### 6. rqt_plot 工具尝试

本次实验还尝试使用 `rqt_plot` 监测速度指令，输入的话题为：

`/sim2/turtle1/cmd_vel/linear/x`

虽然成功打开了 rqt_plot 窗口并添加了话题，但最终截图中没有显示有效的数据曲线，因此该部分尚未完全完成。

![rqt_plot 话题设置](../imgs/30_T6_rqt_plot话题设置但未形成曲线.jpg)

### 7. 实验总结

通过本次拓展实验，我进一步了解了 ROS Launch 文件的基本结构，以及命名空间在多节点、多实例环境中的作用。同时，通过查看话题列表和 rqt_graph，加深了对 ROS 通信机制的理解。

本次实验也让我认识到，在多实例运行环境中，需要正确区分各个节点的话题名称，才能实现准确的控制和通信。
```markdown
