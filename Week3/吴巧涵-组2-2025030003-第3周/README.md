# Week3 实验材料

本目录是 Week3 的个人提交材料，按任务组织如下：

| 目录/文件 | 内容 |
| --- | --- |
| `srv/` | `AddTwoInts.srv` 服务定义 |
| `scripts/` | Week3 服务、位姿 TF 和静态传感器 TF 的 Python 节点 |
| `launch/` | 静态 TF、Turtlesim+TF 以及 Gazebo 四轮车启动文件；`launch/rviz/` 为任务 3/4 的 RViz 配置 |
| `urdf/` | 四轮车模型 `week3_car.urdf` |
| `worlds/` | 保存的简单场景 `week3.world` |
| `bags/` | 实际录制的运动数据 `week3_drive.bag` |
| `images/` | 任务 1～4 的运行截图 |
| `frames.pdf` | 任务 2 生成的 TF 树 PDF |
| `team_吴巧涵_week3_final.md` | 最终实验报告 |

文件夹顶层的 `package.xml` 与 `CMakeLists.txt` 是修改后的 `beginner_tutorials` 功能包配置；运行时工作空间位于 `~/Week2/code/catkin_ws`。

## 复现方法

```bash
source /opt/ros/noetic/setup.bash
source ~/Week2/code/catkin_ws/devel/setup.bash

# 任务1
roscore
rosrun beginner_tutorials add_two_ints_server.py
rosrun beginner_tutorials add_two_ints_client.py 12 30

# 任务2/3
rosparam set /use_sim_time false
rosrun turtlesim turtlesim_node
rosrun beginner_tutorials pose_to_tf.py
roslaunch ~/Week3/launch/tf_static.launch
rosrun teleop_twist_keyboard teleop_twist_keyboard.py /cmd_vel:=/turtle1/cmd_vel _speed:=1.0 _turn:=1.0
rosrun rviz rviz -d ~/Week3/launch/rviz/odom.rviz

# 任务4
roslaunch ~/Week3/launch/gazebo_week3.launch gui:=false
rosrun teleop_twist_keyboard teleop_twist_keyboard.py _speed:=0.3 _turn:=0.8
rosbag record -O ~/Week3/bags/week3_drive.bag /cmd_vel /odom /tf /tf_static
rosbag info ~/Week3/bags/week3_drive.bag
rosparam set /use_sim_time true
rosrun rviz rviz -d ~/Week3/launch/rviz/replay.rviz
rosbag play --clock ~/Week3/bags/week3_drive.bag
```

`teleop_twist_keyboard` 按键：`i` 前进、`,` 后退、`j`/`l` 左/右转、`k` 停车。任务 3 的两张 RViz 对比图使用同一 TF 状态，分别启动 `launch/rviz/odom.rviz` 与 `launch/rviz/base_link.rviz`。

详细运行过程、核对结果和问题处理见 `team_吴巧涵_week3_final.md`。
