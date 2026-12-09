# Week2 实验代码运行说明

## 1. 实验环境

- Ubuntu 20.04 LTS
- ROS1 Noetic
- Python 3
- Visual Studio Code
- Catkin

## 2. Python 基础程序

在 Ubuntu 终端执行：

```bash
cd ~/Week2/code/task2
python3 hello.py
python3 sum.py
```

## 3. Catkin 工作空间编译

```bash
cd ~/Week2/code/catkin_ws
source /opt/ros/noetic/setup.bash
catkin_make
source devel/setup.bash
```

## 4. HelloWorld ROS 节点

终端1：

```bash
source /opt/ros/noetic/setup.bash
roscore
```

终端2：

```bash
source ~/Week2/code/catkin_ws/devel/setup.bash
rosrun beginner_tutorials hello_ros.py
```

验证完成后，在终端2按 Ctrl+C，
保持终端1运行。

## 5. ROS 发布者与订阅者

终端2：

```bash
source ~/Week2/code/catkin_ws/devel/setup.bash
rosrun beginner_tutorials talker.py
```

终端3：

```bash
source ~/Week2/code/catkin_ws/devel/setup.bash
rosrun beginner_tutorials listener.py
```

终端4：

```bash
source /opt/ros/noetic/setup.bash
rqt_graph
```

通信实验结束后，关闭 rqt_graph，
停止 talker 和 listener，保留 roscore。

## 6. Turtlesim 键盘控制

终端2：

```bash
source /opt/ros/noetic/setup.bash
rosrun turtlesim turtlesim_node
```

终端3：

```bash
source /opt/ros/noetic/setup.bash
rosrun turtlesim turtle_teleop_key
```

在终端3中使用方向键控制小乌龟。

## 7. Python 自动画圆

保持 Turtlesim 和 roscore 运行。

在终端3按 Ctrl+C 停止键盘控制，然后执行：

```bash
rosservice call /reset
source ~/Week2/code/catkin_ws/devel/setup.bash
rosrun beginner_tutorials draw_circle.py
```

观察小乌龟的圆形运动轨迹。

实验结束后依次停止画圆节点、
Turtlesim 和 roscore。

## 8. 文件说明

- task1：Linux 基础命令实验文件。
- task2：Python 基础程序。
- catkin_ws/src：ROS 功能包源代码。
- build、devel：本地编译生成目录，无需提交。

以上命令假设项目位于 ~/Week2。
下载源代码后，需要使用 catkin_make 重新构建。