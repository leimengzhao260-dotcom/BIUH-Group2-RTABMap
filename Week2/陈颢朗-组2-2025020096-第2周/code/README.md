# Week2 实验代码运行说明

## 1. 开发环境

- Ubuntu 20.04.6 LTS (ARM64)
- ROS1 Noetic
- Python 3.8.10
- Visual Studio Code
- Catkin

## 2. Python 基础程序

在 Week2 目录下执行：

```bash
cd code/task2
python3 hello.py
python3 sum.py
```

## 3. ROS 工作空间编译

在 Week2 目录下执行：

```bash
cd code/catkin_ws
source /opt/ros/noetic/setup.bash
catkin_make
source devel/setup.bash
```

## 4. ROS 节点通信

终端1：

```bash
roscore
```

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

## 5. Turtlesim 自动控制

保持 roscore 运行，停止之前的通信实验节点。

终端2：

```bash
rosrun turtlesim turtlesim_node
```

终端3：

```bash
source ~/Week2/code/catkin_ws/devel/setup.bash
rosrun beginner_tutorials draw_circle.py
```

## 6. 附加题：多乌龟控制

先停止单乌龟仿真及画圆节点。

```bash
source ~/Week2/code/catkin_ws/devel/setup.bash
roslaunch beginner_tutorials multi_turtles.launch
```

两个实例的速度控制话题：

- /sim1/turtle1/cmd_vel
- /sim2/turtle1/cmd_vel

通信与数据可视化工具：

```bash
rqt_graph
rqt_plot
```

## 7. 说明

运行命令假设项目位于 ~/Week2。

build 和 devel 为 Catkin 自动生成的目录，
无需上传，下载源码后重新编译即可。