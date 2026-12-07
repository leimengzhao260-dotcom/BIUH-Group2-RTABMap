# Week 2 实验报告：Linux、Python 与 ROS 1 Noetic 仿真入门

**姓名**：赵雷蒙　**小组**：第 2 组　**学号**：2025020043  
**项目**：基于小车的 RTAB-Map 建图与自主导航  
**GitHub 作业目录**：[本人 Week 2 作业目录](https://github.com/leimengzhao260-dotcom/BIUH-Group2-RTABMap/tree/main/Week2/%E8%B5%B5%E9%9B%B7%E8%92%99-%E7%BB%842-2025020043-%E7%AC%AC2%E5%91%A8)

## 目录

- [1. 实验任务与环境](#1-实验任务与环境)
- [2. 实现过程与实测截图](#2-实现过程与实测截图)
  - [2.1 Linux 基础操作](#21-linux-基础操作)
  - [2.2 Python 基础编程](#22-python-基础编程)
  - [2.3 ROS 1 Noetic 安装与验收](#23-ros-1-noetic-安装与验收)
  - [2.4 catkin 工作空间与节点通信](#24-catkin-工作空间与节点通信)
  - [2.5 Turtlesim 单海龟控制](#25-turtlesim-单海龟控制)
- [3. 遇到的问题与解决方法](#3-遇到的问题与解决方法)
- [4. 知识点理解与总结](#4-知识点理解与总结)
- [5. 验收状态与附件](#5-验收状态与附件)

## 1. 实验任务与环境

本周从上一周已经配置好的 Ubuntu 虚拟机继续，不重新安装操作系统。实验依次完成 Linux 命令、Python 脚本、ROS 1 安装、节点通信和单海龟仿真。前两项可以独立验证，后两项依赖 ROS 环境；因此安装后先验证 ROS Master，再编译功能包和控制仿真。双海龟及其 Launch、命名空间实验是选做，本次未执行。

| 项目 | 实测环境 |
| --- | --- |
| 宿主机与虚拟化 | Windows 11、VirtualBox；虚拟机为 Group2-Ubuntu20.04 |
| 虚拟机内系统 | Ubuntu 20.04.6 LTS（focal） |
| Python | 虚拟机 Python 3.8.10；Windows 的预检查不代替 Ubuntu 验收 |
| ROS | ROS 1 Noetic，ROS Master 在虚拟机内的 `localhost:11311` |
| 操作与证据 | 通过仅限本机的连接在虚拟机内实测；终端输出、仿真截图与录屏来自本次环境 |

## 2. 实现过程与实测截图

### 2.1 Linux 基础操作

**任务 1-1｜创建、移动、删除。** 先用 `mktemp -d "$HOME/week2-linux.XXXXXX"` 创建独立练习目录，再进入该目录。创建 `demo/` 与空文件 `note.txt`，用 `mv -- note.txt demo/` 移动文件，最后仅删除本次新建的 `demo/note.txt`。两次 `ls` 分别核对创建和移动，最后用 `test ! -e demo/note.txt` 与 `ls -la demo` 核查删除，而不是只根据 `rm` 没有输出判断。

![创建、移动、删除测试文件](../imgs/01_linux_files.png)

*图 2-01 创建、移动、删除测试文件。看创建后的 note.txt、移动后的 demo/note.txt，以及删除后的目录列表。*

**任务 1-2｜递归搜索。** 用三行测试文本建立 `demo/sample.txt`，把 `ROS check` 放在第 2 行。运行 `grep -rn -- 'ROS' demo`，得到 `demo/sample.txt:2:ROS check`。其中 `-r` 是递归搜索，`-n` 显示行号；结果同时给出文件路径、匹配行号和内容。

![用 grep 递归查找关键词](../imgs/02_linux_grep.png)

*图 2-02 用 grep 递归查找关键词。终端返回 sample.txt 的第 2 行。*

**任务 1-3｜安装并核对软件包。** 使用 APT 从 Ubuntu 软件源安装 `tree`，再用 `dpkg -l` 配合 `grep` 检查。实际安装版本为 `1.8.0-1`；`ii` 表示包已安装。首次安装日志和后续复核分别证明了安装动作与当前状态，两者不是同一类证据。

![tree 首次安装日志](../imgs/06a_linux_apt_first_install.png)

*图 2-03 tree 首次安装日志。看 APT 的安装过程，不把后续的已安装提示当成首次安装。*
![复核 tree 的安装状态](../imgs/06_linux_apt_tree.png)

*图 2-04 复核 tree 的安装状态。看包名、版本和 dpkg 的 ii 状态。*

**任务 1-4｜确认并结束指定进程。** 运行 `sleep 300 &` 启动自己的测试进程，紧接着用 `pid=$!` 保存 PID。先用 `ps -p "$pid" -o pid,comm` 对上进程名，再执行 `kill "$pid"`，最后复查同一 PID。截图中对应的 PID 为 5054，仅用于本次举证，复现时应以当时的 `$!` 为准。

![识别并结束本次启动的 sleep](../imgs/03_linux_process.png)

*图 2-05 识别并结束本次启动的 sleep。看同一个 PID 在结束前的进程记录，以及结束后的复查。*

### 2.2 Python 基础编程

在虚拟机的 `~/Week2/task2` 中运行两个脚本。先用 `python3 --version` 核对解释器，再分别执行 `python3 hello.py` 和 `python3 sum.py`。源代码：[hello.py](../code/task2/hello.py)、[sum.py](../code/task2/sum.py)。

| 程序 | 测试输入 | Ubuntu 实际输出 | 能证明什么 |
| --- | --- | --- | --- |
| hello.py | 无 | `Hello, Python!` | Python 解释器能加载并运行脚本 |
| sum.py | `2`、`3` | `5` | 两个输入先转为整数，而非拼接成字符串 |
| sum.py | `-2`、`5` | `3` | 负整数参与求和正常 |

`sum.py` 分别用两次 `input()` 读取文本，再用 `int()` 转换、用 `print()` 输出和。本周验收范围是整数，未把非整数输入或异常处理写成已通过。

![在 Ubuntu 运行 hello.py](../imgs/04_python_hello.png)

*图 2-06 在 Ubuntu 运行 hello.py。看运行命令及问候文本。*
![求和脚本的两组输入输出](../imgs/05_python_sum.png)

*图 2-07 求和脚本的两组输入输出。分别核对 2 + 3 和 -2 + 5 的实际结果。*

### 2.3 ROS 1 Noetic 安装与验收

**配置与安装。** 在 Ubuntu 20.04（focal）使用 Open Robotics 官方签名的软件源。下载中遇到一个约 40.9 MB 的 Gazebo 依赖长时间不前进。改用清华镜像取得需要的大包，验证仓库签名，并按官方索引 SHA-256 核对文件后利用已有缓存。续装仅需再下载约 10.9 MB（总计约 630 MB），下载约 2 秒；随后仍须等解包和配置完成。未关闭签名检查，未永久修改原软件源。具体排查见第 3 节。

![ROS 软件源配置](../imgs/07_ros_source.png)

*图 2-08 ROS 软件源配置。这张图说明安装来源，不能单独证明安装完成。*
![复用缓存续装](../imgs/08a_ros_mirror_resume.png)

*图 2-09 复用缓存续装。下载进度只证明续装开始，是否完成另看验收截图。*

**验收一｜软件包与依赖索引。** 通过 `dpkg -l` 确认 `ros-noetic-desktop-full 1.5.0-1focal.20250521.014741` 和 `python3-rosdep 0.25.1-1` 均为 `ii`，并核对 `/opt/ros/noetic/setup.bash` 存在。执行 `sudo rosdep init` 建立默认源列表，`rosdep update --include-eol-distros` 的结果包含 `Add distro "noetic"`，证明本次本地缓存更新确实覆盖 Noetic。

![核对 Noetic 安装状态](../imgs/08b_ros_install_verified.png)

*图 2-10 核对 Noetic 安装状态。看软件包的 ii 状态和 Noetic 环境脚本。*
![核对 rosdep 初始化及更新](../imgs/08c_rosdep_verified.png)

*图 2-11 核对 rosdep 初始化及更新。看 Noetic 被列入索引，以及缓存更新结果。*

**验收二｜核心服务与独立终端。** 加载 Noetic 环境后启动 `roscore`，确认 `ros_comm 1.17.4` 与 `/rosout`。在另一个终端加载同一环境，运行 `rosnode list` 和 `rosversion -d`，分别见到 `/rosout` 与 `noetic`；核查环境变量 `ROS_DISTRO=noetic`、`ROS_VERSION=1`、`ROS_PYTHON_VERSION=3`。终端间能访问同一 Master，比只看到安装文件更能说明 ROS 实际能运行。

![启动 ROS 核心服务](../imgs/09_roscore.png)

*图 2-12 启动 ROS 核心服务。核对 Master 启动和 rosout 信息。*
![在独立终端验证节点和环境变量](../imgs/10_rosnode_env.png)

*图 2-13 在独立终端验证节点和环境变量。核对 /rosout、noetic 与 Python 版本变量。*

### 2.4 catkin 工作空间与节点通信

**任务 4-1｜创建与编译。** 在 `~/catkin_ws/src` 建立 `beginner_tutorials` 功能包，声明 `rospy`、`std_msgs`、`geometry_msgs` 依赖，并为 Python 脚本补执行权限。在 [CMakeLists.txt](../code/task4/beginner_tutorials/CMakeLists.txt) 用 `catkin_install_python(...)` 登记脚本，[package.xml](../code/task4/beginner_tutorials/package.xml) 保存功能包元数据与依赖声明。由工作空间根目录执行 `catkin_make -DPYTHON_EXECUTABLE=/usr/bin/python3 -j2`，成功后加载 `devel/setup.bash`。安装 ROS 的环境脚本与这里的工作空间脚本用途不同：后者把刚编译的功能包加入当前终端的查找范围。

![编译工作空间和登记脚本](../imgs/11_catkin_build.png)

*图 2-14 编译工作空间和登记脚本。单看目录存在不足以验收，要看实际构建结果。*

**任务 4-2｜启动最小节点。** 执行 `rosrun beginner_tutorials hello_ros.py`。[hello_ros.py](../code/task4/beginner_tutorials/scripts/hello_ros.py) 先注册节点，再用 `rospy.loginfo()` 输出日志。看到 `Hello, ROS!`，证明脚本能通过功能包被定位并作为 ROS 节点执行。

![最小 ROS 节点运行结果](../imgs/12_hello_ros.png)

*图 2-15 最小 ROS 节点运行结果。看 rosrun 命令和 Hello, ROS! 日志。*

**任务 4-3｜验证发布与订阅。** [talker.py](../code/task4/beginner_tutorials/scripts/talker.py) 以 2 Hz 向 `/chatter` 发布 `std_msgs/String`；[listener.py](../code/task4/beginner_tutorials/scripts/listener.py) 在回调中取 `message.data`。发布端显示 `hello world`，订阅端显示 `I heard: [hello world]`，另用 `rostopic echo -n 1 /chatter` 对照载荷。图形化检查用 `rqt_graph`，其中较早那次运行显示的监听器带匿名后缀；两张图的验证目标分别是「消息内容」和「连接关系」。

![发布端发送，订阅端收到](../imgs/13b_chatter_required_output.png)

*图 2-16 发布端发送，订阅端收到。两端日志逐字对上 hello world。*
![rqt_graph 可视化通信](../imgs/14_rqt_graph.png)

*图 2-17 rqt_graph 可视化通信。从发布节点沿 /chatter 到订阅节点；匿名后缀可随运行变化。*

**任务 4-4｜同名节点对照。** 在单独的测试副本中去掉匿名参数，依次启动两个固定名称的 `/listener`。实际结果是先启动的进程（PID 32332）退出，后来启动的进程（PID 32348）继续运行。本对照实验结束后，提交的正式监听脚本仍保留 `anonymous=True`。

![同名节点对照实验](../imgs/15_same_name.png)

*图 2-18 同名节点对照实验。对比先后两个 PID 和最终保留的 /listener。*

### 2.5 Turtlesim 单海龟控制

实验中依次隔离三种控制方式，停止上一种发布源后再开始下一种，避免多个节点同时给同一条速度话题发指令。这里只记录仿真，不代表实体小车已运行或已验证导航。

**任务 5-1｜键盘节点。** 启动 `turtlesim_node` 与真实的 `turtle_teleop_key`。为了复现输入序列，向节点终端依次注入上、左、上、右方向键事件，并非人工逐键操作。实测轨迹发生转向，结束位置约为 x=6.84、y=7.35。

![方向键输入与仿真轨迹](../imgs/16a_turtle_keyboard_trajectory.png)

*图 2-19 方向键输入与仿真轨迹。看转向后的路径以及对应的姿态输出。*

**任务 5-2｜检查话题并从命令行控制。** 先核对完整话题名与类型：`/turtle1/cmd_vel` 为 `geometry_msgs/Twist`，用于接收速度；`/turtle1/pose` 为 `turtlesim/Pose`，用于观察位置和方向。停止键盘节点后，按 2 Hz 发布前进速度，保持角速度为零：

```bash
rostopic pub -r 2 /turtle1/cmd_vel geometry_msgs/Twist '{linear: {x: 1.3}, angular: {z: 0.0}}'
```

实测形成直线，结束时 x≈8.79、y≈5.54、θ=0。可对照[约 14 秒的直行录屏](../videos/Week2_Turtlesim_straight.webm)；录屏只证明直行，不把它当成画圆证据。

![核对速度与姿态话题](../imgs/17_turtle_topics.png)

*图 2-20 核对速度与姿态话题。看两个话题的完整名称和消息类型。*
![命令行发送速度后的直行](../imgs/18_turtle_straight.png)

*图 2-21 命令行发送速度后的直行。角速度为零，轨迹直，y 与朝向基本不变。*

**任务 5-3｜Python 程序画圆。** 停止命令行发布，重置仿真状态，再运行 [draw_circle.py](../code/task5/draw_circle.py)。脚本以 10 Hz 发送 `Twist`，设置 `linear.x=1.0`、`angular.z=1.0`。前进和转向同时发生，实际画出闭合圆形轨迹。圆形轨迹由截图证明，未另录画圆视频。

![Python 节点控制海龟画圆](../imgs/19_turtle_circle.png)

*图 2-22 Python 节点控制海龟画圆。看连续弯曲并闭合的轨迹，与直行结果对照。*

## 3. 遇到的问题与解决方法

| 问题 | 如何定位 | 如何处理、如何验证 |
| --- | --- | --- |
| ROS 主站下载不前进 | 安装停在一个 Gazebo 大依赖，未到解包阶段；终端进度不变化不等于整台虚拟机死机 | 核对签名及包哈希后从镜像补齐缺包、复用缓存；最终以 `dpkg`、`rosdep` 和 `roscore` 三层证据确认成功 |
| 安装完成与 ROS 可运行不能混为一谈 | 已有包不代表当前终端已加载环境，也不代表 Master 正常 | 分开检查软件包、依赖索引、核心服务和独立终端节点列表，避免把某一张截图当全部证明 |
| 两个监听节点使用相同固定名称 | 对照时第二个节点注册后，原节点收到关闭并退出 | 通过两个 PID 和节点列表复核；只在测试副本去掉匿名参数，正式脚本保持原设计 |
| 多种控制方式可能同时发速度 | 三种方式最终都会给同一个速度话题送指令 | 逐项停止旧发布源，必要时重置仿真后再开始下一项；分别记录键盘、直行、画圆的证据 |

## 4. 知识点理解与总结

- **Linux 验证靠输出。** 文件操作前后用目录或存在性检查核对；查关键词保留路径和行号；结束进程时先确认 PID 再操作。相同思路也适用于后续的环境、节点和话题排查。
- **ROS 通信要同时验证内容和拓扑。** Master 帮助节点发现彼此，话题名称和消息类型必须匹配。看到节点存在只证明已注册；`rostopic echo` 和订阅日志验证消息确实到达，`rqt_graph` 则回答谁连接到了谁。
- **控制命令不是实际位姿。** `cmd_vel` 是发给仿真器的速度命令，`pose` 才是结果。相同前进方向下，将角速度由零变为非零，会得到直线和圆形两种轨迹。本周的闭环检查是「发出命令后观察位姿和轨迹」，不是已实现自动导航。
- **与后续项目的关系。** 以后接入小车、建图节点和导航模块时，可以沿用本周的排查顺序：环境 → 节点 → 话题与类型 → 实际数据，再判断上层算法。Week 2 未进行实体小车或 RTAB-Map 建图测试。

## 5. 验收状态与附件

| 验收项 | 状态 | 证据位置 |
| --- | --- | --- |
| 任务 1：Linux 文件、搜索、软件包、进程 | 已实测 | 2.1 的 5 张截图 |
| 任务 2：Python 两份脚本 | 已实测 | 2.2 的两张截图、源码和三项测试结果 |
| 任务 3：安装 ROS 和验证 | 已实测 | 2.3 的安装、索引和核心服务截图 |
| 任务 4：构建、收发、同名节点 | 已实测 | 2.4 的构建、日志及通信图 |
| 任务 5：单海龟三种控制 | 已实测 | 2.5 的轨迹、话题截图和直行视频 |
| 双海龟、Launch 与命名空间 | 选做，未执行 | 不计入本次实测范围 |
| GitHub | 在第 2 组仓库按目录归档 | 见报告开头的 Week 2 直达链接 |

报告内嵌 22 张截图，保留截图原文件和相对路径；`code/` 为源文件，`videos/` 为实测视频。工作区另存下载过程及其他重复取证原图，未混入正式提交包。
