GitHub 作业链接：https://github.com/leimengzhao260-dotcom/BIUH-Group2-RTABMap/tree/main/Week2/%E5%AE%8B%E7%BE%8E%E5%B8%8C-%E7%BB%842-2025030027-%E7%AC%AC2%E5%91%A8

# 第2周实验报告：Linux 基础、Python 基础与 ROS1 入门

- 姓名：宋美希　　组别：第2组　　学号：2025030027
- 实验环境：Ubuntu 20.04.6 LTS（VirtualBox 虚拟机）、ROS Noetic（ros_comm 1.17.4）、Python 3.8.10
- 目录说明：`code/` 存放源码和运行说明，`doc/` 存放本报告，`imgs/` 存放截图，`video/` 存放画圆演示视频

## 本周任务

1. Linux 常用命令：文件操作、grep、apt/dpkg、ps/kill
2. Python 基础：hello.py、sum.py
3. ROS 基础：roscore、rosnode list、ROS 环境变量
4. catkin 工作空间与功能包：catkin_make、beginner_tutorials、hello_ros.py、talker/listener、rqt_graph、anonymous 实验
5. Turtlesim：键盘控制、rostopic pub 控制、编写 draw_circle.py 画圆

---

## 任务1 Linux 常用命令

### 1.1 创建、移动、删除文件

做法：在 `~/Week2/task1` 下用 `touch` 和 `echo` 创建 a.txt，用 `mkdir` 新建 backup 目录，然后用 `mv` 移动、`cp` 复制，最后用 `rm` 和 `rm -r` 删除。

![文件操作](../imgs/t1_1_file_ops.png)

### 1.2 grep -rn

做法：建立 r1.txt 和 sub/r2.txt 两个文件，在当前目录下递归搜索 "ROS"。

- `-r`：递归搜索，会进入子目录（例如 sub/）里的所有文件。
- `-n`：在结果里显示匹配行的行号，输出格式为 `文件名:行号:内容`。
- 第二条命令另外加了 `-i`（忽略大小写），所以多搜到了小写的 `ros`。

![grep -rn](../imgs/t1_2_grep.png)

### 1.3 apt 安装软件，dpkg 验证

做法：用 `sudo apt install -y tree` 安装 tree，再用 `dpkg -l | grep tree` 验证。结果中 `ii  tree  1.8.0-1` 表示已正确安装（ii 即已安装）。最后用 `tree ~/Week2` 实际运行了一次。

![apt install](../imgs/t1_3_apt_install.png)

![dpkg 验证](../imgs/t1_4_dpkg_verify.png)

### 1.4 ps 和 kill

做法：用 `sleep 1000 &` 在后台启动一个进程（PID 18135），用 `ps -ef | grep` 找到它，再用 `kill` 结束它。终端提示 `Terminated`；再次执行 ps 时搜不到该进程，grep 返回值为 1。

![ps kill](../imgs/t1_5_ps_kill.png)

---

## 任务2 Python 基础

代码位于 `code/task2/`。

```python
# hello.py
print("Hello, Python!")
```

```python
# sum.py
a = int(input("请输入第一个整数: "))
b = int(input("请输入第二个整数: "))
print(a + b)
```

`input()` 读入的是字符串，必须先用 `int()` 转换才能做加法。如果不转换，`"2" + "3"` 的结果会是字符串 `"23"`。

| 运行 | 第一次输入 | 第二次输入 | 输出 |
|---|---|---|---|
| 第1次 | 2 | 3 | 5 |
| 第2次 | -2 | 5 | 3 |

![hello.py](../imgs/t2_1_hello.png)

![sum.py](../imgs/t2_2_sum.png)

---

## 任务3 ROS 基础

左边终端运行 `roscore`，可以看到它启动了 master 和 rosout，`ROS_MASTER_URI=http://smx-VirtualBox:11311/`。右边终端运行 `rosnode list`，输出 `/rosout`，说明此时只有 roscore 自带的 rosout 节点。

![roscore 与 rosnode list](../imgs/t3_1_roscore_rosnode.png)

ROS 环境变量：用 `env | grep ROS` 查看，`ROS_DISTRO=noetic`，`ROS_MASTER_URI=http://localhost:11311`，`ROS_PACKAGE_PATH=/opt/ros/noetic/share`。这些变量来自 `~/.bashrc` 中的 `source /opt/ros/noetic/setup.bash`。

![ROS 环境变量](../imgs/t3_2_ros_env.png)

---

## 任务4 catkin 工作空间与发布/订阅

### 4.1 创建工作空间并 catkin_make

```bash
mkdir -p ~/catkin_ws/src && cd ~/catkin_ws/
catkin_make
echo 'source ~/catkin_ws/devel/setup.bash' >> ~/.bashrc && source ~/.bashrc
```

编译完成后生成 build、devel、src 三个目录。执行 source 之后，`ROS_PACKAGE_PATH` 的最前面多了 `/home/smx/catkin_ws/src`。

![catkin_make](../imgs/t4_1_catkin_make.png)

### 4.2 创建功能包 beginner_tutorials

```bash
cd ~/catkin_ws/src
catkin_create_pkg beginner_tutorials std_msgs rospy roscpp
cd ~/catkin_ws && catkin_make
```

`rospack find beginner_tutorials` 能找到包的路径，说明功能包创建成功。

![创建功能包](../imgs/t4_2_create_pkg.png)

### 4.3 hello_ros.py

```python
#!/usr/bin/env python3
import rospy

if __name__ == '__main__':
    rospy.init_node('hello_ros')
    rospy.loginfo("Hello, ROS!")
```

脚本刚创建时权限是 `-rw-------`，没有执行权限；执行 `chmod +x` 后变成 `-rwx--x--x`，之后用 `rosrun beginner_tutorials hello_ros.py` 运行成功，输出 `[INFO] ...: Hello, ROS!`。

![hello_ros](../imgs/t4_3_hello_ros.png)

### 4.4 发布者 talker 与订阅者 listener

源码位于 `code/beginner_tutorials/scripts/`。

```python
# talker.py
#!/usr/bin/env python3
import rospy
from std_msgs.msg import String


def talker():
    pub = rospy.Publisher('chatter', String, queue_size=10)
    rospy.init_node('talker', anonymous=True)
    rate = rospy.Rate(10)  # 10 Hz
    while not rospy.is_shutdown():
        hello_str = "hello world %s" % rospy.get_time()
        rospy.loginfo(hello_str)
        pub.publish(hello_str)
        rate.sleep()


if __name__ == '__main__':
    try:
        talker()
    except rospy.ROSInterruptException:
        pass
```

```python
# listener.py
#!/usr/bin/env python3
import rospy
from std_msgs.msg import String


def callback(data):
    rospy.loginfo(rospy.get_caller_id() + " I heard: [%s]", data.data)


def listener():
    rospy.init_node('listener', anonymous=True)
    rospy.Subscriber('chatter', String, callback)
    rospy.spin()


if __name__ == '__main__':
    listener()
```

在 CMakeLists.txt 末尾新增以下内容：

```cmake
## Week2: install python scripts
catkin_install_python(PROGRAMS
  scripts/hello_ros.py
  scripts/talker.py
  scripts/listener.py
  scripts/draw_circle.py
  DESTINATION ${CATKIN_PACKAGE_BIN_DESTINATION}
)
```

![CMakeLists 新增部分](../imgs/t4_4a_cmakelists.png)

运行结果：左边 talker 以 10Hz 打印 `hello world <时间戳>`，右边 listener 打印 `I heard: [hello world <时间戳>]`，两边时间戳一一对应。

![talker 与 listener](../imgs/t4_4b_talker_listener.png)

rqt_graph：`/talker_xxx` 通过话题 `/chatter` 指向 `/listener_xxx`。节点名后面带有随机数字，这是 `anonymous=True` 的效果。

![rqt_graph](../imgs/t4_4c_rqt_graph.png)

**anonymous 实验**：把 listener.py 改成 `rospy.init_node('listener')`（去掉 `anonymous=True`），然后开两个 listener。第二个启动后，第一个打印 `shutdown request: [/listener] Reason: new node registered with same name` 并退出（见截图右上角）。

一句话说明：**ROS 中节点名必须唯一，不加 anonymous=True 时两个 listener 都叫 /listener，后启动的会把先启动的同名节点挤掉；加上 anonymous=True 后节点名会自动追加随机后缀，多个 listener 就能同时运行。**

![anonymous 实验](../imgs/t4_4d_anonymous.png)

实验结束后已把 listener.py 恢复为 `anonymous=True`。

---

## 任务5 Turtlesim

### 5.1 键盘控制

分别运行 `rosrun turtlesim turtlesim_node` 和 `rosrun turtlesim turtle_teleop_key`，在 teleop 终端里用方向键控制小乌龟，留下折线轨迹。

![键盘控制](../imgs/t5_1_teleop.png)

### 5.2 用 rostopic 发布速度命令

- 速度话题全名：`/turtle1/cmd_vel`
- 消息类型：`geometry_msgs/Twist`（linear 表示线速度，angular 表示角速度，各有 x/y/z 三个分量）
- 订阅者是 `/turtlesim`；`/turtle1/pose` 发布乌龟当前的 x、y、theta 和速度

![rostopic info](../imgs/t5_2a_rostopic_info.png)

```bash
rosservice call /reset
rostopic pub -r 2 /turtle1/cmd_vel geometry_msgs/Twist '{linear: {x: 1.0, y: 0.0, z: 0.0}, angular: {x: 0.0, y: 0.0, z: 0.0}}'
```

`-r 2` 表示以 2Hz 的频率重复发布。乌龟以 1.0 的线速度向正前方（x 方向）直线前进。按 Ctrl+C 停止后查看 pose：x 从 5.54 走到了 9.54，y 保持 5.54 不变，theta 为 0。

![rostopic pub 轨迹](../imgs/t5_2b_rostopic_pub.png)

### 5.3 draw_circle.py 画圆

```python
#!/usr/bin/env python3
import rospy
from geometry_msgs.msg import Twist


def draw_circle():
    rospy.init_node('draw_circle', anonymous=True)
    pub = rospy.Publisher('/turtle1/cmd_vel', Twist, queue_size=10)
    rate = rospy.Rate(10)  # 10 Hz
    vel = Twist()
    vel.linear.x = 1.0   # 线速度 1.0 m/s
    vel.angular.z = 1.0  # 角速度 1.0 rad/s -> 半径 1.0 的圆
    rospy.loginfo("draw_circle: linear.x=%.1f angular.z=%.1f", vel.linear.x, vel.angular.z)
    while not rospy.is_shutdown():
        pub.publish(vel)
        rate.sleep()


if __name__ == '__main__':
    try:
        draw_circle()
    except rospy.ROSInterruptException:
        pass
```

原理：线速度 v 和角速度 ω 同时不为零时，乌龟做圆周运动，半径 r = v / ω = 1.0。转一圈需要 2π/ω ≈ 6.28 秒。

![画圆轨迹](../imgs/t5_3_draw_circle.png)

演示视频：[../video/draw_circle.mp4](../video/draw_circle.mp4)（20 秒屏幕录制）

---

## 结果总结

| 任务 | 结果 |
|---|---|
| 1 Linux 命令 | 文件操作、grep -rn、apt 安装 tree 并用 dpkg 验证、ps/kill 均完成 |
| 2 Python | hello.py 输出正确；sum.py 输入 2、3 得 5，输入 -2、5 得 3 |
| 3 ROS 基础 | roscore 正常启动，rosnode list 显示 /rosout，环境变量正确 |
| 4 catkin/话题 | 工作空间与功能包创建成功，talker/listener 正常通信，rqt_graph 关系正确，anonymous 实验现象符合预期 |
| 5 Turtlesim | 键盘控制、rostopic pub 直线运动、draw_circle.py 画出半径为 1 的圆 |

## 心得

1. ROS 的核心是“节点 + 话题”：发布者和订阅者互不知道对方，只要话题名和消息类型一致就能通信，rqt_graph 能很直观地看到这种关系。
2. 节点名必须唯一。anonymous 实验让我第一次亲眼看到同名节点被“踢掉”，以后需要同时运行多个同类节点时要注意命名或命名空间。
3. 容易踩的坑：Python 脚本必须 `chmod +x`，并且 shebang 要写 `python3`；新建工作空间后要 `source devel/setup.bash`，否则 rosrun 找不到包。
4. 控制乌龟本质上就是往 `/turtle1/cmd_vel` 发 `Twist` 消息。手动用 rostopic pub 发和写代码发效果一样，代码可以更方便地做周期性控制（比如画圆）。
