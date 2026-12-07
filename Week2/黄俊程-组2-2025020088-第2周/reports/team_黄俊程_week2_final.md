# Week2 实验报告

## 本人当周目录：https://github.com/leimengzhao260-dotcom/BIUH-Group2-RTABMap/tree/main/Week2/%E9%BB%84%E4%BF%8A%E7%A8%8B-%E7%BB%842-2025020088-%E7%AC%AC2%E5%91%A8
## Github仓库地址：https://github.com/ACEtrigger01/G2-huang-juncheng-2025020088


## 1. 实验任务

本周的实验在 week1 装好的 VMware 虚拟机（Ubuntu 20.04）里完成，一共 5 个必做任务：

1. **Linux 基础命令练习**：创建/移动/删除文件，用 `grep -rn` 在文件里搜关键字，用 apt 安装软件并用 `dpkg -l | grep` 验证，用 `ps` 与 `kill` 查看并终止进程。
2. **Python 基础编程练习**：在 `Week2/task2` 目录下写 `hello.py` 和 `sum.py`，在终端运行。
3. **ROS1 Noetic 安装与验证**：安装 ROS Noetic，验证 `roscore`、`rosnode list` 和环境变量。
4. **catkin 工作空间与功能包**：创建 `catkin_ws` 并编译，创建 `beginner_tutorials` 功能包，写 `hello_ros.py`、`talker.py`、`listener.py`，在 CMakeLists.txt 里加 `catkin_install_python`，用 `rqt_graph` 看 talker → /chatter → listener。
5. **Turtlesim 小乌龟**：键盘控制、`rostopic` 查询话题并从终端发速度指令、用 Python 节点画圆。

实验环境：

| 项目 | 版本 |
| --- | --- |
| 虚拟机 | VMware Workstation 17.6.1 |
| 系统 | Ubuntu 20.04.6 LTS（kernel 5.15.0-139-generic，x86_64） |
| Python | 3.8.10（系统自带） |
| ROS | ROS Noetic（ros-noetic-desktop + turtlesim，ros_comm 1.17.4） |

所有代码放在虚拟机的 `~/Week2`（Python 练习）和 `~/catkin_ws`（ROS 工作空间）里，再拷回仓库的 `code/` 目录，截图放在 `img/`。


---

## 2. 实现过程（含主要步骤与截图）

### 2.1 任务 1：Linux 基础命令练习

#### 2.1.1 创建、复制、移动、删除文件

工作目录选在 `~/Week2/linux`，先建一个 `demo` 目录做练习：

```bash
cd ~/Week2/linux && mkdir -p demo && cd demo
touch a.txt b.txt && mkdir sub
cp a.txt sub/a_copy.txt
mv b.txt sub/b_moved.txt
find . | sort
rm -r sub
rm -f a.txt
ls -A | wc -l
```

几个命令的作用我记一下：

- `mkdir -p` 的 `-p` 是"父目录不存在就一起建"，而且目录已存在也不报错；
- `touch` 建空文件，`cp` 复制，`mv` 既能改路径也能改名（`b.txt` → `sub/b_moved.txt` 一次就完成了移动+重命名）；
- `find .` 递归列出文件，配合 `sort` 排序后能一眼看出目录结构变成什么样；
- `rm -r` 删目录要带 `-r`，`rm -f` 删文件不带提示。

删除前 `find` 的输出里能看到 `./sub/a_copy.txt` 和 `./sub/b_moved.txt`，删除后 `ls -A | wc -l` 输出 `0`，说明 `demo` 目录已经清空。

![Linux 创建/复制/移动/删除文件](../imgs/01_linux_file_ops.png)

#### 2.1.2 grep -rn 搜关键字

在 `~/Week2/linux/notes` 下建三个文本文件，其中一个放在子目录 `sub/` 里：

```bash
grep "ROS" notes
grep -n "ROS" notes/note1.txt
grep -rn "ROS" notes
```

三条命令的结果正好说明了这两个参数的区别：

- 第一条**没加 `-r`**，直接在目录 `notes` 上搜，报错 `grep: notes: 是一个目录`——grep 默认只会处理文件，不会自己进目录；
- 第二条加了 `-n`，输出 `1:ROS is a robot operating system`，`1:` 就是**行号**，说明 `-n` 的作用是"显示匹配内容所在的行号"；
- 第三条 `-rn` 一起用，递归进子目录，把 `notes/sub/note3.txt` 里的 `ROS Noetic runs on Ubuntu 20.04` 也找出来了，而且每条前面都带 `文件:行号:`。

所以 `-r` 解决"搜不搜子目录"，`-n` 解决"显不显示行号"，两个参数互不影响。

![grep -rn 搜索关键字](../imgs/02_linux_grep_rn.png)

#### 2.1.3 apt 安装软件并用 dpkg 验证

这里装一个小工具 `figlet`（把文字转成 ASCII 大字），先 `sudo apt install`，再用 `dpkg -l | grep figlet` 确认装上了：

```bash
sudo apt install -y figlet
dpkg -l | grep figlet
figlet ROS Week2
```

`dpkg -l` 输出里那一行是 `ii  figlet  2.2.5-3  amd64  Make large character ASCII banners out of ordinary text`，开头的 `ii` 表示"已安装且配置正常"，后面的版本号也说明 apt 装的就是这个包。最后 `figlet ROS Week2` 能用，说明不只是包记录在案，程序确实能跑。

![apt 安装与 dpkg 验证](../imgs/03_linux_apt_dpkg.png)

#### 2.1.4 ps 与 kill 查看并终止进程

先让 `sleep` 在后台跑，用 `ps -ef` 找到它，再用 `kill` 干掉：

```bash
sleep 1000 &
ps -ef | grep [s]leep
kill %1
ps -ef | grep [s]leep
jobs
```

几点说明：

- `sleep 1000 &` 放到后台，shell 会马上打印作业号和 PID（截图里是 `[1] 32129` 这种）；
- `ps -ef | grep [s]leep` 里方括号的写法是故意的：`[s]leep` 匹配 `sleep`，但 grep 自己的命令行里是 `[s]leep` 字符串，不会匹配自己，所以不用再 `grep -v grep`；
- `kill %1` 是按作业号杀，比手敲 PID 方便；杀掉之后 bash 会打印 `[1]+ 已终止  sleep 1000`；
- 再执行一次 `ps -ef | grep [s]leep` 什么都没输出，`jobs` 也是空的，说明进程确实没了。

![ps 查看与 kill 终止进程](../imgs/04_linux_ps_kill.png)

---

### 2.2 任务 2：Python 基础编程练习

按要求在 `~/Week2/task2` 下写两个脚本。

#### 2.2.1 hello.py

```python
#!/usr/bin/env python3
# hello.py：输出一句问候语
print("Hello, Python!")
```

运行 `python3 hello.py` 输出 `Hello, Python!`：

![hello.py 运行结果](../imgs/05_python_hello.png)

#### 2.2.2 sum.py

`input()` 拿到的永远是字符串，所以要先 `int()` 转成整数再相加，不然 `"2" + "3"` 会变成 `23`：

```python
#!/usr/bin/env python3
# sum.py：读取两个整数并输出它们的和
a = int(input("请输入第一个整数: "))
b = int(input("请输入第二个整数: "))
print("两数之和为:", a + b)
```

`python3 sum.py` 跑了两遍，两组输入和实际输出如下：

| 次数 | 第一个整数 | 第二个整数 | 实际输出 |
| --- | --- | --- | --- |
| 第 1 次 | 2 | 3 | 两数之和为: 5 |
| 第 2 次 | -2 | 5 | 两数之和为: 3 |

负数也没问题，因为 `int()` 本身就支持带符号的字符串。

![sum.py 两组输入与输出](../imgs/06_python_sum.png)

---

### 2.3 任务 3：ROS1 Noetic 安装与验证

#### 2.3.1 安装过程

Ubuntu 20.04 对应的 ROS1 版本就是 Noetic，按官方教程走 apt 安装：

```bash
# 1. 加密钥
curl -sSL https://raw.githubusercontent.com/ros/rosdistro/master/ros.asc | sudo apt-key add -

# 2. 加软件源
echo "deb http://packages.ros.org/ros/ubuntu focal main" | sudo tee /etc/apt/sources.list.d/ros-latest.list

# 3. 更新并安装桌面版
sudo apt update
sudo apt install -y ros-noetic-desktop ros-noetic-turtlesim

# 4. rosdep 初始化
sudo apt install -y build-essential python3-rosdep python3-rosinstall python3-rosinstall-generator python3-wstool
sudo rosdep init
rosdep update

# 5. 把环境变量写进 ~/.bashrc，省得每次开终端都要 source
echo "source /opt/ros/noetic/setup.bash" >> ~/.bashrc
```

安装时一共新装了 676 个软件包，`/opt/ros/noetic` 装上之后根分区从 11G 占到 14G（整块盘 20G，还剩 4.5G，所以没敢装带 Gazebo 的 `desktop-full`，用 `desktop` 完全够本任务了）。

#### 2.3.2 roscore 启动

三个终端里先开 `roscore`（终端标题会变成 `roscore http://ubuntu:11311/`）：

![roscore 启动](../imgs/07_ros_roscore.png)

输出里几个关键信息：`ros_comm version 1.17.4`、`/rosdistro: noetic`、`/rosversion: 1.17.4`，`process[master]` 和 `process[rosout-1]` 都起来了，最后一行 `started core service [/rosout]` 说明 master 已经就绪。

#### 2.3.3 rosnode list

另开一个终端看节点：

```bash
rosnode list
rosnode ping -c 1 /rosout
```

只有一个 `/rosout`（这是 roscore 自带的日志节点），`rosnode ping` 能收到 XMLRPC 回应并且能算出往返时间，说明节点通信是通的。

![rosnode list 与 rosnode ping](../imgs/08_ros_rosnode_list.png)

#### 2.3.4 ROS 环境变量

```bash
echo $ROS_DISTRO
echo $ROS_MASTER_URI
echo $ROS_PACKAGE_PATH
env | grep ^ROS_ | sort
```

结果：

- `ROS_DISTRO=noetic`
- `ROS_MASTER_URI=http://localhost:11311`（节点靠它找 master）
- `ROS_PACKAGE_PATH=/opt/ros/noetic/share`
- 另外还有 `ROS_ETC_DIR`、`ROS_PYTHON_VERSION=3`、`ROS_VERSION=1` 等

这些变量都是 `source /opt/ros/noetic/setup.bash` 时写进来的，所以不 source 直接敲 `roscore` 会提示找不到命令。

![ROS 环境变量](../imgs/09_ros_env.png)

---

### 2.4 任务 4：CATKIN 工作空间与功能包

#### 2.4.1 创建 catkin_ws 并编译

```bash
mkdir -p ~/catkin_ws/src
cd ~/catkin_ws/src && catkin_init_workspace
cd ~/catkin_ws
catkin_make
```

`catkin_init_workspace` 会在 `src/` 下建一个指向 `/opt/ros/noetic/share/catkin/cmake/toplevel.cmake` 的符号链接，`catkin_make` 第一次跑相当于 cmake + make 两步：先打印 base/source/build/devel/install 五条路径，然后检测编译器、找 Python 解释器、写 Makefile，最后执行 `make -j8 -l8`。因为这时候 `src/` 里还没有功能包，所以 make 没有目标要编译，直接就结束了。

![catkin_ws 创建与 catkin_make](../imgs/10_catkin_make.png)

#### 2.4.2 创建功能包

```bash
cd ~/catkin_ws/src
catkin_create_pkg beginner_tutorials std_msgs rospy roscpp
ls -R beginner_tutorials
```

生成的目录里有 `CMakeLists.txt`、`package.xml`、`include/beginner_tutorials`、`src`，依赖 `std_msgs rospy roscpp` 已经写进 package.xml 了。

![创建 beginner_tutorials 功能包](../imgs/11_ros_pkg_create.png)

#### 2.4.3 HelloWorld 节点

在 `scripts/` 下写 `hello_ros.py`：

```python
#!/usr/bin/env python3
# hello_ros.py：最简单的 ROS 节点，打印 Hello World
import rospy


def main():
    rospy.init_node('hello_ros')
    rospy.loginfo("Hello World!")
    rospy.loginfo("Hello, ROS Noetic!")


if __name__ == '__main__':
    try:
        main()
    except rospy.ROSInterruptException:
        pass
```

`chmod +x scripts/hello_ros.py` 之后 `rosrun beginner_tutorials hello_ros.py`，输出两行 `[INFO] ...: Hello World!` 和 `Hello, ROS Noetic!`。`rospy.loginfo` 会同时打到终端、`~/.ros/log/` 里的日志文件和 `/rosout` 话题上，所以格式是 `[INFO] [时间戳]: 内容`。

![hello_ros 节点运行](../imgs/12_hello_ros_node.png)

#### 2.4.4 发布者与订阅者

`talker.py`：用 `rospy.Publisher('chatter', String, queue_size=10)` 建发布者，`rospy.Rate(10)` 控制 10Hz，循环里 `publish` 并检查 `rospy.is_shutdown()`：

```python
#!/usr/bin/env python3
# talker.py：发布者，向 /chatter 话题循环发布字符串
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

`listener.py`：`rospy.Subscriber('chatter', String, callback)` 注册回调，最后 `rospy.spin()` 让程序停在那里等消息：

```python
#!/usr/bin/env python3
# listener.py：订阅者，收到 /chatter 的消息后打印出来
import rospy
from std_msgs.msg import String


def callback(data):
    rospy.loginfo("I heard: [%s]", data.data)


def listener():
    rospy.init_node('listener', anonymous=True)
    rospy.Subscriber('chatter', String, callback)
    rospy.spin()


if __name__ == '__main__':
    listener()
```

`queue_size=10` 的意思是：发布者发得比订阅者处理得快的时候，最多缓存 10 条，超出的就丢掉最早的那些，防止消息无限堆积把内存吃满。

三个终端分别跑 `roscore`、`rosrun beginner_tutorials talker.py`、`rosrun beginner_tutorials listener.py`，左边 talker 一直在打 `hello world <时间戳>`，右下 listener 同步打出 `I heard: [hello world <时间戳>]`，两边的数字是对得上的。

![talker 与 listener 运行](../imgs/13_talker_listener.png)

`rqt_graph` 显示的连接关系就是 `talker → /chatter → listener`（节点名后面的数字是因为 `anonymous=True` 会自动加后缀）：

![rqt_graph 节点连接关系](../imgs/14_rqt_graph.png)

CMakeLists.txt 末尾加的 `catkin_install_python`：

```cmake
# ---------------------------------------------------------------
# 安装 Python 脚本：让 rosrun/安装后的节点都能直接执行
catkin_install_python(PROGRAMS
  scripts/hello_ros.py
  scripts/talker.py
  scripts/listener.py
  DESTINATION ${CATKIN_PACKAGE_BIN_DESTINATION}
)
```

加完之后再 `catkin_make`，脚本会被复制到 `devel/lib/beginner_tutorials/` 下，`rosrun` 找的就是这个位置。

![CMakeLists.txt 新增部分](../imgs/15_cmakelists_python.png)

**关于 `anonymous=True` 的一句话说明**：把它删掉以后节点名就固定成 `/listener`，再开第二个 listener 时，ROS master 会让新节点顶掉旧的，第一个 listener 会收到 `shutdown request: [/listener] Reason: new node registered with same name` 然后自己退出（我在虚拟机里实际试了一遍，确实是这样）。

---

### 2.5 任务 5：Turtlesim 小乌龟

#### 2.5.1 键盘控制

```bash
roscore                                # 终端 1
rosrun turtlesim turtlesim_node        # 终端 2，弹出蓝色画布
rosrun turtlesim turtle_teleop_key     # 终端 3，终端要一直保持焦点
```

teleop 的那个终端会打印 `Reading from keyboard / Use arrow keys to move the turtle. 'q' to quit.`，按方向键小乌龟就会动。我按"前进 → 左转 → 前进 → 左转……"的顺序走了一圈，画出来一个接近正方形的轨迹：

![Turtlesim 键盘控制](../imgs/16_turtlesim_teleop.png)

#### 2.5.2 查看话题并从终端控制小乌龟

先看有哪些话题：

```bash
rostopic list
```

能看到 `/rosout`、`/rosout_agg`、`/turtle1/cmd_vel`、`/turtle1/color_sensor`、`/turtle1/pose`。再查速度话题的详情：

```bash
rostopic info /turtle1/cmd_vel
```

**速度话题的完整名称是 `/turtle1/cmd_vel`，消息类型是 `geometry_msgs/Twist`**，订阅者是 `/turtlesim` 节点（截图里 `Publishers: None` 是因为我这时候已经把 teleop 节点 Ctrl+C 掉了，正好对应任务书"退出键盘控制、保留仿真窗口"的要求）。

![话题列表与 /turtle1/cmd_vel 的信息](../imgs/17_turtlesim_topic_info.png)

然后用 `rostopic pub` 直接往这个话题发速度指令，`-r 2` 表示每秒发 2 次：

```bash
rostopic pub -r 2 /turtle1/cmd_vel geometry_msgs/Twist \
  '{linear: {x: 1.0, y: 0.0, z: 0.0}, angular: {x: 0.0, y: 0.0, z: 0.0}}'
```

`linear.x = 1.0`、`angular.z = 0` 就是只前进不转弯，小乌龟从画布中心往右走出一条直线，走完 Ctrl+C 停止发布：

![rostopic pub 发布速度指令与直线轨迹](../imgs/18_turtlesim_rostopic_pub.png)

#### 2.5.3 用 Python 程序画圆

在功能包的 `scripts/` 下写 `draw_circle.py`，用 `rospy` + `geometry_msgs.msg.Twist` 周期性发速度：

```python
#!/usr/bin/env python3
# draw_circle.py：让 turtlesim 一边前进一边转向，画出圆形轨迹
import rospy
from geometry_msgs.msg import Twist


def draw_circle():
    rospy.init_node('draw_circle', anonymous=True)
    pub = rospy.Publisher('/turtle1/cmd_vel', Twist, queue_size=10)
    rate = rospy.Rate(10)  # 10 Hz
    vel = Twist()
    vel.linear.x = 2.0    # 前进速度 v
    vel.angular.z = 1.0   # 转向角速度 w，圆半径 r = v / w = 2.0
    while not rospy.is_shutdown():
        pub.publish(vel)
        rate.sleep()


if __name__ == '__main__':
    try:
        draw_circle()
    except rospy.ROSInterruptException:
        pass
```

关键是 `linear.x` 和 `angular.z` 都不能是 0：只前进是直线，只转向是原地打转，两个都非零才是圆，半径 `r = v / ω`。任务书里举例是两个都取 1.0（半径 1.0），我先用 1.0 试了一下圆有点小，改成 `v = 2.0、ω = 1.0`（半径 2.0）后轨迹更明显，下面的截图就是这组参数。确认 `rostopic pub` 已经停掉之后再 `rosrun beginner_tutorials draw_circle.py`，小乌龟画出一个完整的圆：

![draw_circle.py 画出的圆形轨迹](../imgs/19_draw_circle.png)

---

## 3. 遇到的问题与解决方法

### 3.1 虚拟机开不起来，提示"虚拟机似乎正在使用中"

上次实验结束的时候虚拟机不是正常关机的，`D:\virtual machine` 下留了 `Ubuntu 64 位.vmx.lck`、`Ubuntu 64 位.vmdk.lck` 和 `*.vmem.lck` 三个锁目录，还有一个 8G 的 `.vmem` 文件，VMware 认为这台虚拟机还在运行。

解决：确认没有 `vmware-vmx.exe` 进程之后，把这三个 `.lck` 目录和残留的 `.vmem` 删掉，再启动就正常了。（正常关机不会出现这个，属于上次强制关机的后遗症。）

### 3.2 开机后屏幕是黑的，或者停在锁屏

第一次连上虚拟机截图出来是一张纯黑图，查了一下 `xset q` 显示 `Monitor is Off`——虚拟显示器进了 DPMS 省电，而且 GNOME 的自动锁屏还开着（`idle-delay` 是 300 秒）。

解决：用 `xset s off -dpms` 和 `xset dpms force on` 把显示器唤醒，再用 `xdotool` 敲密码解锁。之后做实验期间把锁屏临时关掉，做完再改回去，不然每次截图都是锁屏界面。

### 3.3 虚拟机的时区是 America/Los_Angeles，时间对不上

`timedatectl` 一看时区是 `America/Los_Angeles (PST, -0800)`，右上角显示的时间比北京时间慢 16 个小时（安装系统时选的是美国镜像，时区没改）。

解决：

```bash
sudo timedatectl set-timezone Asia/Shanghai
sudo timedatectl set-ntp true
```

改完之后 `Local time` 就是 CST 了，后面截图右上角的时间才和实际对得上。

### 3.4 ROS 软件源没生效（`sudo tee` 把密码吃掉了）

第一次加源用的是 `echo "deb ..." | sudo tee /etc/apt/sources.list.d/ros-latest.list`，结果 `apt-get update` 之后 `apt-cache policy ros-noetic-desktop` 还是找不到包，源文件是空的。

原因：这条命令是在一个用 `echo 密码 | sudo -S ...` 的非交互脚本里执行的，`sudo -S` 从标准输入读密码，把管道里的 `deb ...` 那一行当成密码读走了，`tee` 什么也没收到。

解决：先把内容写到 `/tmp/ros-latest.list`，再 `sudo cp` 到 `/etc/apt/sources.list.d/`，绕开管道的标准输入冲突。

### 3.5 apt 被 dpkg 锁卡住

装 ROS 的 `apt-get install` 还在跑的时候，我又在另一个终端 `apt install tree`，终端一直打印：

```
正在等待缓存锁：无法获得锁 /var/lib/dpkg/lock-frontend。锁正由进程 ... (apt-get) 持有
```

解决：等 ROS 装完再装别的包。apt/dpkg 是全局加锁的，同一时间只能有一个安装任务，赶时间也没用。

### 3.6 `catkin_install_python` 明明没加，脚本却以为加过了

一开始用 `grep -q "catkin_install_python" CMakeLists.txt` 判断有没有加过，结果一直跳过不追加。后来 `grep -n` 一看，catkin 生成的模板里本来就有一行被注释掉的示例：

```cmake
# catkin_install_python(PROGRAMS scripts/myscript
```

解决：判断条件改成匹配行首的 `^catkin_install_python`（也就是没被注释的那种），再追加就不会误判了。

### 3.7 键盘控制时小乌龟撞墙

第一次用方向键乱按，小乌龟一路冲到了右上角，终端里刷了一堆 `Oh no! I hit the wall! (Clamping from ...)`，轨迹也不好看。

原因：turtlesim 的世界只有 11.09 × 11.09，速度是 2.0，按方向键的时间太长就会撞墙。解决：改成"前进 8 次 → 左转 8 次"这样一小段一小段地走，走一个边长 2 左右的方形，就不会出界了。

### 3.8 节点报 `master may not be running yet`

画圆的时候 `rosrun beginner_tutorials draw_circle.py` 一直输出 `Unable to register with master node [http://localhost:11311]: master may not be running yet`。

原因：我为了清理终端窗口把所有终端都关了，而 `roscore` 就跑在其中一个终端里，等于把 master 一起关掉了，turtlesim 和节点都连不上。

解决：节点一律在 master 之后启动，`roscore` 放在单独的终端里不要关；万一关了，重新 `roscore` 再重启 turtlesim 和各节点就行。

### 3.9 rqt_graph 里节点名太长

因为 `anonymous=True`，节点名是 `/talker_42346_1796607750057` 这种带随机数的形式，在 rqt_graph 里特别长，窗口一大图就被缩得很小看不清。

解决：把 rqt_graph 窗口调小一点（或者取消 Fit），节点就能看清了；节点名长本身是正常的，就是为了让同一个程序能同时开多个实例。

---

## 4. 总结与心得

这周的量比上周大不少，基本是"Linux → Python → ROS 安装 → 工作空间 → 小乌龟"一条线走下来，每一步都卡着下一步，前面装不好后面全做不了。

Linux 命令这部分其实之前零散用过，但这次是第一次系统地理解 `grep -r` 和 `grep -n` 的分工、`ps -ef | grep [x]` 这种方括号写法、还有 apt 和 dpkg 的区别（apt 是下载安装，dpkg 是查本地已装的包）。这些命令看着简单，但真在终端里一条条敲的时候才发现细节挺多。

ROS 安装是最耗时的一段，主要不是难，是等：676 个包、3G 左右的磁盘，中间还要 `rosdep init/update`。装的时候踩了两个坑（sudo tee 吃密码、dpkg 全局锁），也让我意识到写脚本的时候 `sudo -S` 和管道混用是个很隐蔽的问题。

真正理解 ROS 的通信模型是在 talker/listener 那一步。一开始觉得 `Publisher`、`Subscriber`、`queue_size`、`rospy.spin()` 这些概念很抽象，跑起来看到左边一直打 `hello world`、右下同步打 `I heard: [...]`，再用 `rqt_graph` 看到 `talker → /chatter → listener` 那条线，才反应过来"话题"其实就是个带名字的管道。`anonymous=True` 那个实验也挺有意思，两个同名节点真的会打架，旧的直接被顶掉，这个比看文档印象深刻。

Turtlesim 是最好玩的部分，也是把前面学的东西用上的地方：`rostopic list/info` 找话题、`rostopic pub` 手动发速度、最后写 Python 节点用 `linear.x` 和 `angular.z` 画圆。画圆那个 `r = v/ω` 的关系自己推一遍就懂了——只给线速度是直线，只给角速度是原地转，两个都给才是圆。

总的来说这周把 ROS 的"骨架"摸了一遍：master、node、topic、package、workspace 这几个东西现在能串起来了。后面如果要做多乌龟、launch、rqt_plot 这些，思路应该会清楚很多。
