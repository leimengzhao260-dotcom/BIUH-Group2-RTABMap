# 代码与运行说明（宋美希 第2周）

环境：Ubuntu 20.04.6 LTS（VirtualBox 虚拟机）+ ROS Noetic（ros_comm 1.17.4）+ Python 3.8.10

## 目录
```
code/
├── task2/                       # 任务2 Python 基础
│   ├── hello.py                 # 输出 Hello, Python!
│   └── sum.py                   # 两次 input，int 转换后求和
└── beginner_tutorials/          # 任务4/5 的 ROS 功能包（catkin_ws/src/beginner_tutorials）
    ├── CMakeLists.txt           # 末尾新增 catkin_install_python
    ├── package.xml
    └── scripts/
        ├── hello_ros.py         # 4.3 第一个 ROS 节点
        ├── talker.py            # 4.4 发布者，话题 chatter，10Hz
        ├── listener.py          # 4.4 订阅者
        └── draw_circle.py       # 5.3 让 turtle1 画圆
```

## 运行方法

### 任务2
```bash
cd task2
python3 hello.py
python3 sum.py        # 依次输入两个整数
```

### 任务4/5
```bash
# 1. 放进工作空间并编译
cp -r beginner_tutorials ~/catkin_ws/src/
chmod +x ~/catkin_ws/src/beginner_tutorials/scripts/*.py
cd ~/catkin_ws && catkin_make
source ~/catkin_ws/devel/setup.bash

# 2. 每个命令单独开一个终端
roscore
rosrun beginner_tutorials hello_ros.py
rosrun beginner_tutorials talker.py
rosrun beginner_tutorials listener.py
rqt_graph

# 3. 小乌龟画圆
rosrun turtlesim turtlesim_node
rosrun beginner_tutorials draw_circle.py
```
