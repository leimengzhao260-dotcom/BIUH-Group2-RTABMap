# 第2周实验报告

[第2组 Week2 个人作业目录](https://github.com/leimengzhao260-dotcom/BIUH-Group2-RTABMap/tree/main/Week2/%E5%8D%95%E8%BF%90%E6%9D%A5-%E7%BB%842-2023010104-%E7%AC%AC2%E5%91%A8)

**姓名：单运来｜学号：2023010104｜组别：组2｜周次：第2周｜状态：draft**

## 1. 实验任务

练习 Linux 文件、权限、软件包及进程管理，编写两个 Python 脚本，验证 ROS Noetic、catkin 工作空间和话题通信，并用三种方式控制单实例 Turtlesim。附加题用 Launch 启动两个命名空间下的 Turtlesim 实例，验证独立控制并观察通信图与速度曲线。

## 2. 实验环境

Ubuntu 20.04.6 LTS（x86_64）、Python 3.8.10、ROS 1 Noetic、catkin 0.8.12、Turtlesim 0.10.3、rqt_graph。沿用系统已有 Noetic 安装和 rosdep 配置。独立主节点使用本机回环地址和端口 11422，catkin 在临时工作空间构建。

## 3. 实验操作与结果

### 任务 1：Linux 基础

在临时目录创建、移动和删除文件，用 `chmod 640` 设置读写权限。执行 `grep -rn ROS practice`，返回 `practice/moved.txt:2:ROS Noetic`。`-r` 递归搜索目录，`-n` 显示匹配行号。用 `ps` 找到本次启动的 `sleep` 进程，发送 `kill` 后复查，进程已退出。以下命令在新建临时目录中复现。

```bash
cd "$(mktemp -d)"
mkdir practice
printf 'first\nROS Noetic\n' > practice/notes.txt
mv practice/notes.txt practice/moved.txt
grep -rn ROS practice
chmod 640 practice/moved.txt
ls -l practice
rm practice/moved.txt
ls -la practice
sleep 25 &
pid=$!
ps -p "$pid" -o pid,stat,args
kill "$pid"
wait "$pid" 2>/dev/null || true
ps -p "$pid" -o pid,stat,args
```

在 Ubuntu 终端实际执行安装与查询。APT 历史记录的安装命令为 `apt install -y sl`，并记录新装 `sl:amd64 (5.02-1)`。安装日志记录了解包与配置，独立复核的 `dpkg -l sl` 显示 `ii sl 5.02-1 amd64`。

```bash
sudo -v && (
  set -o pipefail
  sudo apt install -y sl &&
  dpkg -l sl
) 2>&1 | tee Week02/Task01/results/apt-install.txt
```

复核时执行 `dpkg -l | grep -E '^ii[[:space:]]+sl[[:space:]]'`，同样返回已安装的 `sl 5.02-1 amd64`。

[实际安装日志](../code/results/Task01/apt-install.txt)

![本人手机拍摄的 APT 实装过程及 dpkg 验证](../screenshots/01-apt-install-phone.jpg)

![APT 安装日志回看及当前 dpkg 验证](../screenshots/01-apt-install.png)

![文件管理、权限与 grep 的实际命令输出](../screenshots/01-files.png)
![进程终止、软件包查询和 APT 预演输出](../screenshots/01-process.png)

### 任务 2：Python 基础

[hello.py](../code/python/hello.py) 输出 `Hello, Python!`。[sum.py](../code/python/sum.py) 两次调用 `input()`，把输入转换为整数后求和。测试通过标准输入提供两组数据。从交付目录的 `code/python/` 执行以下命令。

```bash
python3 --version
python3 hello.py
printf '2\n3\n' | python3 sum.py
printf '%s\n' -2 5 | python3 sum.py
```

| 第一项 | 第二项 | 实际输出 |
| --- | --- | --- |
| 2 | 3 | 5 |
| -2 | 5 | 3 |

![Python 版本和问候语](../screenshots/02-hello.png)
![两组求和输入与实际结果](../screenshots/02-sum.png)

### 任务 3：ROS Noetic 验证

启动 `roscore`，`rosnode list` 返回 `/rosout`。变量显示 `ROS_DISTRO=noetic`、`ROS_VERSION=1` 和 `ROS_PYTHON_VERSION=3`。系统已有 rosdep 的 `20-default.list`。主节点在独立终端运行，查询终端加载同一环境。

```bash
source /opt/ros/noetic/setup.bash
export ROS_MASTER_URI=http://127.0.0.1:11422 ROS_IP=127.0.0.1
# 主节点终端
timeout -k 5s -s INT 15m roscore -p 11422
# 查询终端（同样执行前两行）
timeout 5s rosnode list
printenv ROS_DISTRO ROS_VERSION ROS_PYTHON_VERSION ROS_MASTER_URI
```

![roscore 启动记录](../screenshots/03-roscore.png)
![ROS 节点与环境变量](../screenshots/03-environment.png)

### 任务 4：catkin 与发布订阅

`catkin_make` 成功构建 `beginner_tutorials`，`catkin_install_python` 为四个 Python 节点生成入口。通过 `source devel/setup.bash` 叠加工作空间后，`rosrun` 启动 HelloWorld 节点并打印 `Hello, ROS Noetic!`。

talker 以 10 Hz 向 `/chatter` 发布 `std_msgs/String`，listener 回调打印 `I heard: [hello world ...]`。在临时验证副本里去掉 `anonymous=True` 后，第二个同名 listener 注册时，第一个收到 `new node registered with same name` 的关闭请求并退出。

![catkin 编译与功能包](../screenshots/04-build.png)
![catkin_install_python 配置](../screenshots/04-cmake.png)
![ROS HelloWorld](../screenshots/04-hello.png)
![talker、listener 与 chatter 实测输出](../screenshots/04-communication.png)
![rqt_graph 的发布订阅关系](../screenshots/04-rqt-graph.png)

构建命令为 `catkin_make -j2 -DPYTHON_EXECUTABLE=/usr/bin/python3`。功能包依赖 `rospy`、`std_msgs` 和 `geometry_msgs`，节点脚本具有执行权限并使用 Python 3 shebang。复现时在主节点、发布者和订阅者各自的终端加载同一工作空间，再运行以下节点与查询命令。

```bash
timeout 7s rosrun beginner_tutorials hello_ros.py
timeout -k 3s -s INT 2m rosrun beginner_tutorials talker.py
timeout -k 3s -s INT 2m rosrun beginner_tutorials listener.py
timeout 5s rostopic info /chatter
timeout 5s rostopic echo -n 1 /chatter
```

### 任务 5：Turtlesim

1. 启动单实例 Turtlesim，将方向键序列通过伪终端送入 `turtle_teleop_key`。采集前后位姿后向键盘控制进程发出退出信号。键盘操作使位置从约 `(5.54, 5.54)` 变为 `(8.39, 6.30)`，航向从 `0` 变为 `0.512 rad`。随后的话题查询仍列出了 teleop 的注册项，发布直线指令前测得线速度和角速度已归零。
2. 使用 `rostopic info` 确认 `/turtle1/cmd_vel` 的消息类型为 `geometry_msgs/Twist`，订阅者为 `/turtlesim`。用 `rostopic pub -r 2` 发送直线前进指令，限时结束后核对 `/turtle1/pose`。位置从约 `(8.81, 6.53)` 变为 `(11.09, 8.01)`，航向保持 `0.512 rad`。
3. 重置画布后，通过 [draw_circle.py](../code/ros/beginner_tutorials/scripts/draw_circle.py) 以 10 Hz 发布 `linear.x=1.0` 和 `angular.z=1.0`，记录圆形轨迹、实际 Twist 和连续位姿。

关键控制命令如下。复现时先启动 Turtlesim，在另一个终端使用方向键，退出键盘控制后再发布速度。结束直线发布并清除画布后启动画圆节点。

```bash
timeout -k 3s -s INT 2m rosrun turtlesim turtlesim_node
timeout -k 3s -s INT 30s rosrun turtlesim turtle_teleop_key
timeout 5s rostopic list
timeout 5s rostopic info /turtle1/cmd_vel
timeout -k 2s -s INT 3s rostopic pub -r 2 /turtle1/cmd_vel geometry_msgs/Twist \
  '{linear: {x: 1.0, y: 0.0, z: 0.0}, angular: {x: 0.0, y: 0.0, z: 0.0}}'
timeout 5s rostopic echo -n 1 /turtle1/pose
timeout 5s rosservice call /reset
timeout -k 2s -s INT 8s rosrun beginner_tutorials draw_circle.py
```

![键盘控制命令和位姿](../screenshots/05-keyboard-terminal.png)
![键盘控制轨迹](../screenshots/05-keyboard-path.png)
![话题查询、发布命令与位姿](../screenshots/05-topic-terminal.png)
![直线速度指令对应轨迹](../screenshots/05-topic-path.png)
![Python 节点绘制的圆形轨迹](../screenshots/05-circle.png)

### 附加题：多乌龟 Launch、rqt_graph 与 rqt_plot

[Launch 源码](../code/ros/beginner_tutorials/launch/multi_turtle.launch) 用两个 `group ns` 分别启动 `/sim1/turtlesim` 和 `/sim2/turtlesim`。两者的相对资源名随命名空间解析，分别使用 `/sim1/turtle1/cmd_vel` 和 `/sim2/turtle1/cmd_vel`。两路消息类型均为 `geometry_msgs/Twist`。

从交付目录的 `code/` 运行验证脚本可复现实验。脚本启动独立 ROS 主节点，发出两路速度指令，查询前后位姿，检查话题与实时速度值，并保存截图。

```bash
source /opt/ros/noetic/setup.bash
out=$(mktemp -d /tmp/week02-multi-reproduce.XXXXXX)
timeout -k 10s 100s /usr/bin/python3 verification/verify_multi_turtle.py \
  --launch ros/beginner_tutorials/launch/multi_turtle.launch \
  --results "$out/results" --images "$out/imgs"
```

先向 `sim1` 以 5 Hz 单独发布 `linear.x=1.0`，再停止该发布，向 `sim2` 单独发布 `linear.x=0.7`。实测 `sim1` 单独控制时移动 `2.8160` 个仿真单位，`sim2` 单独控制时移动 `1.9600` 个仿真单位，两次未受指令的实例位移均为 `0.0000`。随后让两个发布节点同时运行，rqt_graph 显示每个发布节点经各自的速度话题连接到对应的 Turtlesim。

rqt_plot 订阅 `/sim1/turtle1/cmd_vel/linear/x`。依次发送 `0.25`、`0.85`、`0.40`，并用 `rostopic echo -n 1` 核对实际收到的数值。曲线显示三个速度平台。换档间斜线是 rqt_plot 连接相邻采样点的显示效果。独立控制由两路位姿的前后差值验证。

![sim1 Turtlesim 应用窗口与运动轨迹](../screenshots/06-sim1.png)
![sim2 Turtlesim 应用窗口与运动轨迹](../screenshots/06-sim2.png)
![分别控制两只乌龟的命令和实测位移](../screenshots/06-control.png)
![两路发布节点、速度话题和 Turtlesim 的连接](../screenshots/06-rqt-graph.png)
![sim1 收到的线速度指令随时间的变化](../screenshots/06-rqt-plot.png)

[验证脚本](../code/verification/verify_multi_turtle.py) · [完整运行记录](../code/results/Task06/multi-turtle.txt)

### 实验视频

在独立 ROS 主节点上补录了两段真实的 Turtlesim 应用窗口画面。原有截图和实测记录继续保留。

- [任务 5：直线话题控制与 Python 节点画圆（14 秒）](../videos/05-turtlesim-straight-and-circle.webm)
- [附加题：两只乌龟分别接受速度指令（约 9 秒）](../videos/06-multi-turtle-independent-control.webm)。左侧为 sim1，右侧为 sim2。
- [补录过程与节点退出记录](../code/results/video/recording.txt)

## 4. 问题及处理

- 沙箱限制 X11 与本机 XML-RPC 监听，获批后使用隔离端口运行 ROS 实验。持续进程使用超时和退出清理。
- APT 由本人在本机管理员终端执行。手机实拍记录了原终端的安装命令、安装输出与 dpkg 验证。另附日志回看图，可对照 APT 历史和当前查询结果。
- 文本证据图来自实际输出的桌面回看窗口。Turtlesim 与 rqt_graph 图片直接截取对应应用窗口。

## 5. 完成情况与心得

任务 1–5 和附加题均有运行验证和对应记录。catkin 沿用恢复的功能包，截图记录现有包结构和成功编译。键盘控制通过 PTY 输入，文本日志回看截图记录实际命令和输出。launch 可集中启动节点，namespace 用于分组解析相对资源名，remap 用于重新映射接口名称。独立工作空间和主节点便于区分本次实验产生的节点、话题和轨迹；用位姿记录和实际窗口交叉核对控制结果。

[复现说明](../code/README.md) · [实测日志](../code/results/)
