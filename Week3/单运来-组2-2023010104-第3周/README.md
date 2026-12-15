# Week3 复现说明

需要 Ubuntu 20.04、ROS 1 Noetic、Gazebo Classic 11、turtlesim、tf2_tools、Graphviz、RViz、gazebo_ros、gazebo_plugins、robot_state_publisher 和 teleop_twist_keyboard。课堂实测使用软件包解包后的键盘节点，不涉及系统安装。若键盘包未通过系统安装，可运行 apt-get download ros-noetic-teleop-twist-keyboard，把下载的 .deb 用 dpkg-deb -x 解到临时目录，再把其中的 opt/ros/noetic/share 加入 ROS_PACKAGE_PATH，用 python3 执行解包目录里的 teleop_twist_keyboard.py。

从本目录创建独立 catkin 工作空间。

    week3_package=$PWD
    ws=$(mktemp -d /tmp/week3-catkin.XXXXXX)
    mkdir -p "$ws/src"
    ln -s "$week3_package" "$ws/src/beginner_tutorials"
    source /opt/ros/noetic/setup.bash
    (cd "$ws" && timeout -k 5s 120s catkin_make -j2 -DPYTHON_EXECUTABLE=/usr/bin/python3)
    source "$ws/devel/setup.bash"
    export ROS_MASTER_URI=http://127.0.0.1:11431 ROS_IP=127.0.0.1

各终端加载同一工作空间及环境。在第一个终端运行 timeout -k 5s -s INT 20m roscore -p 11431。按报告任务顺序运行。回放时保留 Master，先关闭 Gazebo 及机器人状态发布，再设置模拟时钟并播放录包。
