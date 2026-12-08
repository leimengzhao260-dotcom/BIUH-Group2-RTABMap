# Week 2 - Linux, Python and ROS Noetic

## 1. 项目简介（Introduction）

本项目为自动驾驶项目实习第二周的学习与实践成果。

项目方向：基于小车的 RTAB-Map 建图与自主导航

所属小组：第 2 组

本周主要完成 Linux 基础命令练习、Python 基础编程、ROS1 Noetic 环境配置、catkin 工作空间与功能包创建、ROS 节点通信以及 Turtlesim 仿真控制实验。此外，还进行了 ROS Launch 文件、多命名空间及双乌龟仿真实验。

## 2. 开发环境（Development Environment）

| 环境 | 配置 |
|---|---|
| 电脑型号 | Dell Latitude 3450 |
| 宿主系统 | Ubuntu 22.04.5 LTS |
| 容器系统 | Ubuntu 20.04.6 LTS |
| 容器工具 | Docker |
| ROS 版本 | ROS1 Noetic |
| 编程语言 | Python 3 |
| 开发工具 | Visual Studio Code |
| 版本管理 | Git / GitHub |

## 3. 本周任务（Weekly Tasks）

- Task 1：Linux 基础命令练习
- Task 2：Python 基础编程
- Task 3：ROS Noetic 安装与验证
- Task 4：catkin 工作空间与 ROS 节点通信
- Task 5：Turtlesim 仿真与运动控制
- Additional Practice：ROS Launch 文件、多命名空间与双乌龟仿真

## 4. 项目目录（Project Structure）

```text
week2_submit/
├── code/
│   ├── task1/
│   ├── task2/
│   │   ├── hello.py
│   │   └── sum.py
│   └── catkin_ws/
│       └── src/
│           └── beginner_tutorials/
│               ├── CMakeLists.txt
│               ├── package.xml
│               ├── launch/
│               │   └── two_turtles.launch
│               └── scripts/
│                   ├── hello_ros.py
│                   ├── talker.py
│                   ├── listener.py
│                   └── draw_circle.py
├── doc/
│   └── team2_luokaien_week2_draft.md
├── imgs/
└── README.md
```

## 5. 主要程序说明（Source Code）

| 文件名称 | 功能说明 |
|---|---|
| hello.py | 输出 Python 问候语 |
| sum.py | 接收两个整数并计算其和 |
| hello_ros.py | 初始化 ROS 节点并输出日志 |
| talker.py | 向 chatter 话题发布消息 |
| listener.py | 订阅 chatter 话题并接收消息 |
| draw_circle.py | 发布速度指令，控制仿真小乌龟画圆 |
| two_turtles.launch | 启动两个具有不同命名空间的 Turtlesim 仿真实例 |
| CMakeLists.txt | 功能包构建与脚本安装配置 |
| package.xml | 功能包信息与依赖配置 |

## 6. 程序运行方式（Usage）

以下 ROS 命令需要在配置完成的 ROS Noetic 环境中执行。

### 6.1 Python 基础程序

进入 code/task2 目录后执行：

```bash
python3 hello.py
python3 sum.py
```

### 6.2 编译 ROS 工作空间

进入 code/catkin_ws 目录后执行：

```bash
source /opt/ros/noetic/setup.bash
catkin_make
source devel/setup.bash
```

### 6.3 ROS 节点通信

在三个终端中分别运行以下命令。

终端 1：

```bash
roscore
```

终端 2：

```bash
rosrun beginner_tutorials talker.py
```

终端 3：

```bash
rosrun beginner_tutorials listener.py
```

运行自定义节点前，需要在对应终端加载工作空间环境。

### 6.4 查看 ROS 节点通信关系

```bash
rqt_graph
```

### 6.5 Turtlesim 仿真

启动仿真环境：

```bash
rosrun turtlesim turtlesim_node
```

键盘控制：

```bash
rosrun turtlesim turtle_teleop_key
```

Python 程序画圆：

```bash
rosrun beginner_tutorials draw_circle.py
```

运行画圆程序前，需要停止其他速度指令发布节点。

### 6.6 双乌龟仿真与命名空间实验

使用 Launch 文件同时启动两个 Turtlesim 仿真实例：

```bash
roslaunch beginner_tutorials two_turtles.launch
```

查看 ROS 节点：

```bash
rosnode list
```

查看 ROS 话题：

```bash
rostopic list
```

查看节点之间的通信关系：

```bash
rqt_graph
```

实验中使用 `/sim1` 和 `/sim2` 两个命名空间区分不同的仿真实例，并通过各自的 `/turtle1/cmd_vel` 话题发布速度指令，实现不同乌龟的独立运动控制。

## 7. 实验成果（Results）

- 完成 Linux 基础命令练习。
- 完成 Python 基础编程及求和测试。
- 成功配置 ROS Noetic 运行环境。
- 完成 catkin 工作空间和功能包创建。
- 实现 Publisher 与 Subscriber 基础通信。
- 使用 rqt_graph 观察 ROS 通信关系。
- 实现 Turtlesim 键盘控制、话题控制和 Python 画圆。
- 创建 ROS Launch 文件，实现两个 Turtlesim 仿真实例同时启动。
- 使用不同命名空间 `/sim1` 和 `/sim2` 管理仿真节点。
- 使用 rosnode list 和 rostopic list 查看节点与话题信息。
- 通过 ROS 话题实现不同仿真实例的运动控制。

修改后的 talker 和 listener 已通过重新编译与通信验证，发布和订阅结果均符合任务书要求。

## 8. 实验报告与截图（Documentation）

- [第二周实习学习笔记](doc/team2_luokaien_week2_draft.md)
- 实验截图保存在 imgs 目录中。

## 9. 后续学习计划（Future Work）

- 进一步学习 ROS 通信机制。
- 深入学习 Launch 文件、命名空间及话题重映射。
- 学习 SLAM 基础知识。
- 了解 RTAB-Map 建图原理。
- 为后续小车自主导航实验做好准备。