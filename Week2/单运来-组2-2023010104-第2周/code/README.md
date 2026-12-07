# 第2周复现说明

需要 Ubuntu 20.04、Python 3、ROS 1 Noetic、catkin、Turtlesim 和 rqt_graph。以下路径从本目录开始。执行交互命令前打开相应终端，持续节点以 Ctrl+C 停止。

## Python

```bash
cd python
python3 hello.py
printf '2\n3\n' | python3 sum.py
printf '%s\n' -2 5 | python3 sum.py
```

## ROS

把功能包复制到临时工作空间，再构建并叠加该工作空间。

```bash
source /opt/ros/noetic/setup.bash
ws=$(mktemp -d /tmp/week02-catkin.XXXXXX)
mkdir "$ws/src"
cp -a ros/beginner_tutorials "$ws/src/"
(cd "$ws" && timeout -k 5s 90s catkin_make -j2 -DPYTHON_EXECUTABLE=/usr/bin/python3)
source "$ws/devel/setup.bash"
```

在用于实验的各终端加载同一工作空间，并设置 `ROS_MASTER_URI=http://127.0.0.1:11422` 和 `ROS_IP=127.0.0.1`。确保该端口空闲，在第一个终端运行 `timeout -k 5s -s INT 15m roscore -p 11422`。

- 运行 `rosnode list` 与 `rosrun beginner_tutorials hello_ros.py`。另开两个终端分别运行 talker 和 listener，用 `rostopic info /chatter` 及 `rqt_graph` 检查连接。
- 运行 `rosrun turtlesim turtlesim_node`，另开终端运行 `rosrun turtlesim turtle_teleop_key`，按方向键并退出键盘节点。
- 在同一仿真窗口测试话题控制。用 `rostopic list` 和 `rostopic info /turtle1/cmd_vel` 查询话题。
- 用 `timeout -k 2s -s INT 3s rostopic pub -r 2 /turtle1/cmd_vel geometry_msgs/Twist '{linear: {x: 1.0}, angular: {z: 0.0}}'` 发布前进速度。发布结束后用 `rosservice call /reset` 清除前一阶段轨迹。
- 用 `timeout -k 2s -s INT 8s rosrun beginner_tutorials draw_circle.py` 绘制圆形轨迹。

`results/` 按任务保存实测输出。

## 附加题：多乌龟与可视化

从本目录运行以下命令。需要桌面会话和 ROS Noetic 的 rqt_plot、rqt_graph、Turtlesim 组件。验证程序另用本机端口 11423，并清理本次创建的进程。复现输出写入临时目录。

```bash
source /opt/ros/noetic/setup.bash
out=$(mktemp -d /tmp/week02-multi-reproduce.XXXXXX)
timeout -k 10s 100s /usr/bin/python3 verification/verify_multi_turtle.py \
  --launch ros/beginner_tutorials/launch/multi_turtle.launch \
  --results "$out/results" --images "$out/imgs"
```
