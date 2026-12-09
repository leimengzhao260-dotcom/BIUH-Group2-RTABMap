# Week2 实验报告
## 作业链接

[个人 Week2 实验成果目录](https://github.com/leimengzhao260-dotcom/BIUH-Group2-RTABMap/tree/main/Week2/%E9%99%88%E9%A2%A2%E6%9C%97-%E7%BB%842-2025020096-%E7%AC%AC2%E5%91%A8
)

## 1. 本周任务

### 1.1 实验背景

本周实验在 Week1 已完成的 Ubuntu、VSCode、C++ 和 Git 开发环境基础上，进一步学习 Linux 基础操作、Python 编程及 ROS1 Noetic 机器人操作系统。

通过创建 ROS 工作空间、编写通信节点以及控制 Turtlesim 仿真机器人，理解机器人软件系统中的节点、话题、消息、发布者和订阅者之间的关系，为后续 RTAB-Map 建图与自主导航项目建立技术基础。

本报告不仅记录实验结果，同时提供完整的操作流程、执行命令、程序代码、验证方法及常见问题处理方式，以便其他初学者按照报告复现实验。

### 1.2 实验目标

1. 掌握 Linux 文件管理、软件管理和进程管理命令。
2. 掌握 Python 3 基础程序的编写与运行。
3. 完成 ROS1 Noetic 安装及环境配置。
4. 掌握 Catkin 工作空间与 ROS 功能包的创建方法。
5. 理解 Publisher、Subscriber、Topic 和 Message 通信机制。
6. 使用键盘、终端命令及 Python 程序控制 Turtlesim。
7. 学习 Launch 文件与 Namespace 的基本使用。
8. 使用 rqt_graph 和 rqt_plot 分析 ROS 通信关系与消息数据。

### 1.3 实验环境

| 项目 | 实验配置 |
| --- | --- |
| 宿主系统 | macOS |
| 虚拟机软件 | UTM |
| 操作系统 | Ubuntu 20.04.6 LTS |
| 系统架构 | ARM64 / aarch64 |
| Python | 3.8.10 |
| ROS 版本 | ROS1 Noetic |
| ros_comm | 1.17.4 |
| Catkin | 0.8.12 |
| 编辑器 | Visual Studio Code |
| 仿真工具 | Turtlesim |
| 通信可视化 | rqt_graph |
| 数据可视化 | rqt_plot |
| 版本管理 | Git / GitHub |

本实验使用 Apple Silicon Mac，通过 UTM 虚拟机运行 Ubuntu 20.04 ARM64 系统。

所有 ROS 程序均在 Ubuntu 内部运行，而不是直接在 macOS 系统中运行。

ROS Noetic 已结束官方维护，但本次实验仍按照课程要求使用 Ubuntu 20.04 与 ROS Noetic。

### 1.4 实验任务清单

- [x] 任务1：Linux 基础命令练习
- [x] 任务2：Python 基础编程
- [x] 任务3：ROS1 Noetic 安装与验证
- [x] 任务4：Catkin 工作空间与节点通信
- [x] 任务5：Turtlesim 基础运动控制
- [x] 附加题：多乌龟 Launch 与独立控制
- [x] 附加题：rqt_graph 通信可视化
- [x] 附加题：rqt_plot 速度曲线

### 1.5 实验操作约定

为避免初学者在实验过程中混淆不同终端，本报告采用以下操作约定：

| 操作环境 | 用途 |
| --- | --- |
| macOS 终端 | SSH 连接、文件传输 |
| Ubuntu 紫色终端 | Linux 命令、ROS 节点运行 |
| Ubuntu VSCode | 编写 Python、XML、Markdown 文件 |
| GitHub | 保存代码及实验成果 |

除特别说明外，本报告中的 Bash 命令均在 Ubuntu 紫色终端中执行。

打开 Ubuntu 终端的方法：

Ctrl + Alt + T

打开多个终端时，根据实验阶段分别编号为终端1、终端2、终端3等。

需要注意：

- 终端出现 `$` 提示符，表示可以输入新的命令。
- ROS 节点持续运行时，终端可能一直输出信息，也可能没有输出，这不一定代表程序卡死。
- 使用 Ctrl + C 可以停止当前终端中的前台程序。
- 使用 VSCode 编写文件后，必须按 Ctrl + S 保存。
- Linux 文件名区分大小写，Week2 与 week2 不是同一个目录。
- 不要将教程中显示的 `$` 提示符复制到终端中。

### 1.6 作业链接

GitHub 作业链接：https://github.com/chl0412/week2.git


## 2. 实现过程

### 2.1 实验目录准备

#### 步骤1：启动 Ubuntu

在 macOS 中打开 UTM，启动 Week1 已经创建的 Ubuntu 虚拟机。

登录 Ubuntu 后，打开紫色终端。

不需要重新安装 Ubuntu，也不需要重新创建虚拟机。

#### 步骤2：检查系统环境

在 Ubuntu 终端执行：

```bash
lsb_release -a
uname -m
python3 --version
```

预期结果：

- Ubuntu 版本为 20.04。
- 系统架构为 aarch64。
- Python 版本为 Python 3。

本次实验使用 Python 3.8.10。

#### 步骤3：创建实验目录

从零开始复现实验时，执行：

```bash
mkdir -p ~/Week2/task1
mkdir -p ~/Week2/task2
mkdir -p ~/Week2/code
mkdir -p ~/Week2/doc
mkdir -p ~/Week2/imgs

cd ~/Week2
ls
```

目录用途如下：

| 目录 | 用途 |
| --- | --- |
| task1 | Linux 文件管理练习 |
| task2 | Python 基础程序 |
| code | ROS 工作空间及最终代码 |
| doc | Markdown 实验报告 |
| imgs | 实验截图 |

在实验全部结束后，再将 task1 和 task2 移入 code 目录，统一整理提交结构。

如果直接使用本次提交的项目文件，则 task1 和 task2 已经位于 code 目录中，应按照最终目录结构调整路径，不需要再次移动。


### 2.2 任务1：Linux 基础命令练习

#### 2.2.1 文件创建、查看、移动与删除

操作位置：Ubuntu 紫色终端。

进入 Linux 练习目录：

```bash
cd ~/Week2/task1
pwd
ls
```

创建实验文件：

```bash
echo "Hello Linux" > file1.txt
echo "ROS Noetic" >> file1.txt
cat file1.txt
```

创建第二个文件及备份目录：

```bash
touch file2.txt
mkdir -p backup
ls -l
```

复制文件：

```bash
cp file1.txt backup/
```

移动并重命名文件：

```bash
mv file2.txt backup/file2.txt
ls -R
```

删除本次专门创建的测试文件：

```bash
rm backup/file2.txt
ls -R
```

命令解释：

| 命令 | 功能 |
| --- | --- |
| pwd | 显示当前所在目录 |
| ls | 查看目录内容 |
| touch | 创建空文件 |
| mkdir | 创建目录 |
| echo | 输出文本 |
| cat | 查看文件内容 |
| cp | 复制文件 |
| mv | 移动或重命名文件 |
| rm | 删除文件 |
| ls -R | 递归显示子目录内容 |
| > | 将输出写入文件，覆盖原内容 |
| >> | 将输出追加到文件末尾 |

注意：

rm 删除文件后通常不会进入桌面回收站，因此执行前必须确认文件路径，避免误删其他文件。

保存截图：

```bash
gnome-screenshot -f ~/Week2/imgs/01_linux_files.png
```

![Linux文件管理](../imgs/01_linux_files.png)

#### 2.2.2 使用 grep 搜索关键字

在当前终端执行：

```bash
cd ~/Week2/task1
grep -rn "ROS" .
```

其中：

- grep：在文本中搜索指定内容。
- -r：递归搜索当前目录及子目录。
- -n：显示匹配内容所在的行号。
- "ROS"：需要搜索的关键字。
- .：当前目录。

预期结果包含文件路径、行号及匹配文本，例如：

```text
./file1.txt:2:ROS Noetic
./backup/file1.txt:2:ROS Noetic
```

如果没有输出，检查文件中是否存在完全匹配的关键字。

Linux 默认区分大小写，需要忽略大小写时可以使用：

```bash
grep -rni "ros" .
```

保存截图：

```bash
gnome-screenshot -f ~/Week2/imgs/02_linux_grep.png
```

![grep关键字搜索](../imgs/02_linux_grep.png)

#### 2.2.3 使用 apt 安装软件

本实验以 tree 工具为例，学习 Ubuntu 软件安装及验证。

操作位置：Ubuntu 紫色终端。

更新软件包索引：

```bash
sudo apt update
```

安装 tree：

```bash
sudo apt install -y tree
```

检查软件是否安装：

```bash
tree --version
dpkg -l | grep tree
```

使用 tree 查看目录结构：

```bash
tree -L 2 ~/Week2
```

命令解释：

| 命令 | 功能 |
| --- | --- |
| sudo | 临时以管理员权限执行命令 |
| apt update | 更新软件包索引 |
| apt install | 安装软件及其依赖 |
| -y | 自动确认安装提示 |
| dpkg -l | 查看已安装的软件包 |
| \| | 将前一个命令的输出交给后一个命令 |
| tree -L 2 | 显示两层目录结构 |

首次使用 sudo 时可能需要输入 Ubuntu 登录密码。

输入密码时终端不会显示字符，这是正常现象。

保存截图：

```bash
gnome-screenshot -f ~/Week2/imgs/03_linux_apt.png
```

![apt软件安装与验证](../imgs/03_linux_apt.png)

#### 2.2.4 进程查看与终止

启动一个持续600秒的测试进程：

```bash
sleep 600 &
```

其中：

- sleep 600：等待600秒。
- &：让程序在后台运行，使终端能够继续接收命令。

查看测试进程：

```bash
ps -ef | grep '[s]leep 600'
```

终止刚刚启动的后台进程：

```bash
kill $!
```

注意：这里的 `$!` 表示当前终端最近启动的后台进程编号。

必须确保 kill 与 sleep 在同一个终端中执行，并且期间没有启动其他后台进程。

再次检查：

```bash
ps -ef | grep '[s]leep 600'
```

如果没有匹配结果，说明该测试进程已经结束。

命令解释：

| 命令 | 功能 |
| --- | --- |
| ps | 查看进程 |
| ps -ef | 查看系统进程及详细信息 |
| PID | 进程编号 |
| kill | 向指定进程发送终止信号 |
| $! | 最近启动的后台进程编号 |

保存截图：

```bash
gnome-screenshot -f ~/Week2/imgs/04_linux_process.png
```

![进程查看与终止](../imgs/04_linux_process.png)

#### 2.2.5 Linux 环境变量与常见目录

查看当前 PATH：

```bash
echo $PATH
```

PATH 用于记录终端查找可执行程序的目录。

设置临时环境变量：

```bash
export WEEK2_TEST=hello
echo $WEEK2_TEST
```

预期输出：

```text
hello
```

该环境变量默认只在当前终端及其子进程中有效。

常见 Linux 目录：

| 目录 | 主要用途 |
| --- | --- |
| /home | 普通用户个人目录 |
| /usr | 系统程序、库及资源 |
| /opt | 第三方软件及独立软件环境 |
| /etc | 系统配置文件 |
| ~ | 当前用户的主目录 |

后续 ROS 安装文件位于：

```text
/opt/ros/noetic
```

source 命令用于在当前 Shell 中执行环境配置脚本，后续会通过该命令加载 ROS 环境。


### 2.3 任务2：Python 基础编程

#### 2.3.1 检查 Python 环境

操作位置：Ubuntu 紫色终端。

```bash
python3 --version
```

本次实验环境输出 Python 3.8.10。

本任务只使用 Python 内置功能，不需要安装第三方 Python 库。

#### 2.3.2 编写 Hello Python 程序

进入实验目录：

```bash
cd ~/Week2/task2
code .
```

如果使用已经整理完成的提交目录，则执行：

```bash
cd ~/Week2/code/task2
code .
```

操作位置：Ubuntu VSCode。

在左侧资源管理器中新建 hello.py。

输入以下完整代码：

```python
print("Hello, Python!")
```

按 Ctrl + S 保存。

返回刚才的 Ubuntu 终端：

```bash
python3 hello.py
```

预期输出：

```text
Hello, Python!
```

其中 print() 用于向终端输出信息。

保存截图：

```bash
gnome-screenshot -f ~/Week2/imgs/05_python_hello.png
```

![Python问候语程序](../imgs/05_python_hello.png)

#### 2.3.3 编写两个整数求和程序

在相同目录中新建 sum.py。

输入以下完整代码：

```python
a = int(input("Enter the first integer: "))
b = int(input("Enter the second integer: "))

print("Sum:", a + b)
```

按 Ctrl + S 保存。

代码解释：

| 代码 | 作用 |
| --- | --- |
| input() | 接收用户键盘输入 |
| int() | 将输入字符串转换为整数 |
| a、b | 保存两个整数 |
| a + b | 计算两个整数的和 |
| print() | 输出计算结果 |

由于 input() 默认返回字符串，因此必须使用 int() 将输入转换为整数。

否则输入2和3后直接相加，可能得到字符串23，而不是整数5。

#### 2.3.4 运行第一组测试

操作位置：Ubuntu 紫色终端，确保当前目录包含 sum.py。

```bash
python3 sum.py
```

看到第一个输入提示后输入：

```text
2
```

看到第二个输入提示后输入：

```text
3
```

预期结果：

```text
Enter the first integer: 2
Enter the second integer: 3
Sum: 5
```

#### 2.3.5 运行第二组测试

再次执行：

```bash
python3 sum.py
```

依次输入：

```text
-2
5
```

预期结果：

```text
Enter the first integer: -2
Enter the second integer: 5
Sum: 3
```

两组测试用于验证程序对正整数和负整数的处理能力。

保存两次测试结果：

```bash
gnome-screenshot -f ~/Week2/imgs/06_python_sum.png
```

![Python整数求和测试](../imgs/06_python_sum.png)

#### 2.3.6 常见问题及处理

如果执行 python3 sum.py 后立即返回终端，检查文件内容：

```bash
cat sum.py
```

如果没有显示代码，说明文件可能尚未保存或内容为空。

回到 VSCode 检查代码，并按 Ctrl + S 保存后重新运行。

如果出现：

```text
ValueError
```

检查输入是否为有效整数。

如果出现：

```text
No such file or directory
```

使用以下命令确认当前路径和文件名：

```bash
pwd
ls
```

必须在程序显示输入提示后再输入数字，不能直接在 Bash 提示符后输入数字。


### 2.4 任务3：ROS1 Noetic 安装与配置

#### 2.4.1 ROS 基本概念

ROS（Robot Operating System）是一套机器人软件开发框架。

虽然名称中包含 Operating System，但它并不是用于替代 Ubuntu 的独立操作系统，而是运行在操作系统上的机器人软件开发环境。

ROS 提供：

- 节点管理。
- 节点之间的通信。
- 消息传输机制。
- 功能包组织方式。
- 仿真与调试工具。

本实验使用 ROS1 Noetic。

#### 2.4.2 检查系统兼容性

操作位置：Ubuntu 紫色终端。

```bash
lsb_release -sc
dpkg --print-architecture
```

本次实验输出：

```text
focal
arm64
```

focal 是 Ubuntu 20.04 的发行版代号。

arm64 是本次虚拟机的处理器架构。

检查是否已经存在 ROS：

```bash
ls /opt/ros
```

如果存在 noetic 目录，应先检查已有安装，不需要重复安装。

如果不存在 /opt/ros，则可以继续执行首次安装步骤。

检查已有 ROS 软件源：

```bash
grep -riE 'packages.ros.org|snapshots.ros.org|/ros/ubuntu' /etc/apt/sources.list /etc/apt/sources.list.d/
```

如果已经存在 ROS 软件源，应先检查是否有效，避免重复配置产生签名冲突。

#### 2.4.3 安装准备工具

```bash
sudo apt update
sudo apt install -y curl ca-certificates
```

如果 apt update 出现错误，应先解决软件源或网络问题，不要直接跳过错误继续安装。

#### 2.4.4 配置 ROS 官方软件源

由于 ROS 软件源签名管理方式发生变化，本次实验使用 ros-apt-source 软件包配置 ROS 软件源及签名密钥。

进入工作目录：

```bash
cd ~/Week2
```

下载适用于 Ubuntu 20.04 的软件源配置包：

```bash
curl -fL --retry 3 \
  -o /tmp/ros-apt-source.deb \
  https://github.com/ros-infrastructure/ros-apt-source/releases/download/1.3.0/ros-apt-source_1.3.0.focal_all.deb
```

检查下载文件：

```bash
dpkg-deb --info /tmp/ros-apt-source.deb
```

确认文件能够被识别为 Debian 软件包后执行：

```bash
sudo dpkg -i /tmp/ros-apt-source.deb
```

更新软件包索引：

```bash
sudo apt update
```

检查 ROS Noetic 软件包是否可用：

```bash
apt-cache policy ros-noetic-desktop-full
```

本次实验成功找到 focal/main arm64 软件包。

如果 Candidate 显示为 (none)，说明当前软件源中没有找到可安装版本，需要检查系统版本、软件源及网络连接。

不要在软件源尚未正确配置时继续安装。

#### 2.4.5 安装 ROS Noetic

执行：

```bash
sudo apt install -y ros-noetic-desktop-full
```

该软件包包含 ROS 基础组件及常用图形化、机器人开发和仿真工具。

安装过程需要下载较多软件包，应保持网络连接，并确保虚拟机有足够的磁盘空间。

可以通过以下命令检查剩余空间：

```bash
df -h /
```

安装结束后检查：

```bash
ls /opt/ros/noetic
dpkg -l ros-noetic-desktop-full
```

预期能够找到 ROS Noetic 安装目录，软件包状态显示已经安装。

保存截图：

```bash
gnome-screenshot -f ~/Week2/imgs/07_ros_install.png
```

![ROS Noetic安装](../imgs/07_ros_install.png)

#### 2.4.6 初始化 rosdep

rosdep 用于管理 ROS 功能包所需要的软件依赖。

安装 rosdep：

```bash
sudo apt install -y python3-rosdep
```

首次初始化：

```bash
sudo rosdep init
```

如果提示 rosdep 已经初始化，则无需重复执行初始化操作。

更新依赖数据库：

```bash
rosdep update --include-eol-distros
```

由于 Noetic 已结束官方维护，使用 --include-eol-distros 可以让 rosdep 更新时包含已经结束维护的 ROS 发行版。

注意：

- rosdep init 使用 sudo。
- rosdep update 使用普通用户执行。
- 不建议使用 sudo rosdep update。
- 如果更新过程中发生网络错误，应检查 GitHub 相关资源能否访问。

保存截图：

```bash
gnome-screenshot -f ~/Week2/imgs/08_rosdep.png
```

![rosdep初始化](../imgs/08_rosdep.png)

#### 2.4.7 配置 ROS 环境变量

在当前终端加载 ROS：

```bash
source /opt/ros/noetic/setup.bash
```

检查 ROS 版本：

```bash
rosversion -d
rosversion ros_comm
```

本次实验环境：

```text
noetic
1.17.4
```

查看 ROS 环境变量：

```bash
echo $ROS_DISTRO
echo $ROS_PACKAGE_PATH
```

为了让后续打开的 Bash 终端自动加载 ROS，可以执行：

```bash
grep -qxF 'source /opt/ros/noetic/setup.bash' ~/.bashrc || echo 'source /opt/ros/noetic/setup.bash' >> ~/.bashrc
```

重新加载：

```bash
source ~/.bashrc
```

上述命令会先检查配置是否已经存在，避免重复写入相同内容。

保存截图：

```bash
gnome-screenshot -f ~/Week2/imgs/09_ros_environment.png
```

![ROS环境变量验证](../imgs/09_ros_environment.png)

#### 2.4.8 启动 ROS Master

打开 Ubuntu 终端1。

执行：

```bash
source /opt/ros/noetic/setup.bash
roscore
```

正常启动后应显示类似：

```text
started core service [/rosout]
```

本实验使用的 ROS Master 地址为：

```text
http://ubuntu-robot:11311/
```

roscore 必须保持运行。

没有返回 Bash 提示符属于正常现象，说明 ROS Master 正在运行。

打开另一个终端保存截图：

```bash
gnome-screenshot -d 5 -f ~/Week2/imgs/10_roscore.png
```

在5秒内切换到 roscore 终端。

![ROS Master启动](../imgs/10_roscore.png)

#### 2.4.9 验证 ROS 节点

操作位置：Ubuntu 终端2。

```bash
source /opt/ros/noetic/setup.bash
rosnode list
rostopic list
```

仅启动 roscore 时，通常能够看到：

```text
/rosout
```

话题列表通常包含：

```text
/rosout
/rosout_agg
```

说明终端2可以正常访问 ROS Master。

如果提示无法与 Master 通信，应检查终端1的 roscore 是否仍在运行。

保存截图：

```bash
gnome-screenshot -f ~/Week2/imgs/11_rosnode.png
```

![ROS节点验证](../imgs/11_rosnode.png)


### 2.5 任务4：Catkin 工作空间与功能包

#### 2.5.1 创建 Catkin 工作空间

Catkin 是 ROS1 使用的构建系统，用于组织、编译和配置 ROS 功能包。

操作位置：Ubuntu 终端2。

终端1继续运行 roscore。

创建工作空间：

```bash
mkdir -p ~/Week2/code/catkin_ws/src
cd ~/Week2/code/catkin_ws
source /opt/ros/noetic/setup.bash
catkin_make
```

首次编译成功后执行：

```bash
ls
```

应出现：

```text
build
devel
src
```

目录作用：

| 目录 | 功能 |
| --- | --- |
| src | 保存功能包源代码 |
| build | 保存构建过程中的中间文件 |
| devel | 保存开发环境及生成的运行文件 |

加载工作空间环境：

```bash
source devel/setup.bash
echo $ROS_PACKAGE_PATH
```

本次实验环境包含：

```text
/home/student/Week2/code/catkin_ws/src
```

说明自建工作空间已经被 ROS 识别。

保存截图：

```bash
gnome-screenshot -f ~/Week2/imgs/12_catkin_workspace.png
```

![Catkin工作空间创建与编译](../imgs/12_catkin_workspace.png)

#### 2.5.2 创建 ROS 功能包

操作位置：Ubuntu 终端2。

进入 src 目录：

```bash
cd ~/Week2/code/catkin_ws/src
```

首次创建功能包：

```bash
catkin_create_pkg beginner_tutorials rospy roscpp std_msgs geometry_msgs
```

参数解释：

| 参数 | 作用 |
| --- | --- |
| beginner_tutorials | 功能包名称 |
| rospy | ROS Python 客户端库 |
| roscpp | ROS C++ 客户端库 |
| std_msgs | 标准消息类型 |
| geometry_msgs | 几何与速度消息类型 |

如果功能包已经存在，不需要再次执行创建命令。

创建 Python 脚本目录：

```bash
cd beginner_tutorials
mkdir -p scripts
```

返回工作空间重新构建：

```bash
cd ~/Week2/code/catkin_ws
catkin_make
source devel/setup.bash
```

检查 ROS 是否能够找到功能包：

```bash
rospack find beginner_tutorials
```

预期返回：

```text
/home/student/Week2/code/catkin_ws/src/beginner_tutorials
```

检查目录结构：

```bash
tree -L 2 src/beginner_tutorials
```

主要文件及目录包括：

- CMakeLists.txt
- package.xml
- scripts/
- src/
- include/（创建了 C++ 相关目录时存在）

CMakeLists.txt 负责功能包构建配置。

package.xml 用于描述功能包信息及依赖关系。

保存截图：

```bash
gnome-screenshot -f ~/Week2/imgs/13_ros_package.png
```

![ROS功能包创建](../imgs/13_ros_package.png)

#### 2.5.3 编写 HelloWorld ROS 节点

操作位置：Ubuntu 终端2。

```bash
cd ~/Week2/code/catkin_ws/src/beginner_tutorials/scripts
code .
```

在 VSCode 中新建 hello_ros.py。

输入以下可运行的参考代码：

```python
#!/usr/bin/env python3

import rospy

rospy.init_node("hello_ros")
rospy.loginfo("Hello, ROS!")
rospy.spin()
```

保存文件。

其中：

- 第一行指定使用 Python 3 解释器。
- import rospy 导入 ROS Python 库。
- init_node() 初始化 ROS 节点。
- loginfo() 输出日志信息。
- spin() 保持节点运行，便于观察节点状态。

返回 Ubuntu 终端2，赋予执行权限：

```bash
chmod +x hello_ros.py
```

加载 ROS 工作空间：

```bash
source ~/Week2/code/catkin_ws/devel/setup.bash
```

运行节点：

```bash
rosrun beginner_tutorials hello_ros.py
```

预期输出：

```text
[INFO] [...] Hello, ROS!
```

打开 Ubuntu 终端3：

```bash
source /opt/ros/noetic/setup.bash
rosnode list
```

应能够看到：

```text
/hello_ros
/rosout
```

保存截图：

```bash
gnome-screenshot -d 5 -f ~/Week2/imgs/14_hello_ros.png
```

截图完成后，在终端2按 Ctrl + C 停止 hello_ros 节点。

终端1的 roscore 继续运行。

![HelloWorld ROS节点](../imgs/14_hello_ros.png)

#### 2.5.4 理解 ROS 通信机制

ROS 中常见的通信概念如下：

| 概念 | 含义 |
| --- | --- |
| Node | 独立运行的 ROS 程序 |
| Topic | 节点之间传递消息的通道 |
| Message | 通信过程中使用的数据结构 |
| Publisher | 发布消息的节点 |
| Subscriber | 接收消息的节点 |
| ROS Master | 提供节点注册与通信发现机制 |

本次实验通过 chatter 话题实现两个 Python 节点之间的通信。

通信过程：

```text
talker.py
    |
    | 发布 String 消息
    v
/chatter
    |
    | 接收 String 消息
    v
listener.py
```

ROS Master 负责帮助节点相互发现，正常的话题数据通常由发布者直接传输给订阅者。

#### 2.5.5 编写 Publisher 发布者

操作位置：Ubuntu VSCode。

在 scripts 目录中新建 talker.py。

输入：

```python
#!/usr/bin/env python3

import rospy
from std_msgs.msg import String

rospy.init_node("talker", anonymous=True)

pub = rospy.Publisher("chatter", String, queue_size=10)

rate = rospy.Rate(10)

while not rospy.is_shutdown():
    message = "hello world"
    rospy.loginfo(message)
    pub.publish(message)
    rate.sleep()
```

保存文件。

代码解释：

| 代码 | 功能 |
| --- | --- |
| String | ROS 字符串消息类型 |
| init_node() | 初始化节点 |
| anonymous=True | 自动生成唯一节点名称 |
| Publisher() | 创建消息发布者 |
| chatter | 发布消息的话题 |
| queue_size=10 | 发布消息等待发送时使用的队列容量 |
| Rate(10) | 设置循环频率约为10 Hz |
| is_shutdown() | 检查 ROS 节点是否需要退出 |
| publish() | 发布消息 |
| sleep() | 控制循环速度 |

操作位置：Ubuntu 终端2。

```bash
cd ~/Week2/code/catkin_ws/src/beginner_tutorials/scripts
chmod +x talker.py
source ~/Week2/code/catkin_ws/devel/setup.bash
rosrun beginner_tutorials talker.py
```

终端会持续输出：

```text
[INFO] [...] hello world
```

因为发布频率为10 Hz，因此每秒约输出10次。

保持终端2运行。

打开终端3，检查话题：

```bash
rostopic list
rostopic echo /chatter
```

如果正常收到消息，说明发布者运行成功。

验证完成后，在终端3按 Ctrl + C 停止 rostopic echo。

不要停止终端2。

#### 2.5.6 编写 Subscriber 订阅者

操作位置：Ubuntu VSCode。

在 scripts 目录中新建 listener.py。

输入：

```python
#!/usr/bin/env python3

import rospy
from std_msgs.msg import String

def callback(data):
    rospy.loginfo("I heard %s", data.data)

rospy.init_node("listener", anonymous=True)

rospy.Subscriber("chatter", String, callback)

rospy.spin()
```

保存文件。

代码解释：

| 代码 | 功能 |
| --- | --- |
| callback() | 接收消息后执行的回调函数 |
| data.data | 获取 String 消息中的实际内容 |
| Subscriber() | 创建订阅者 |
| chatter | 指定订阅的话题 |
| String | 指定消息类型 |
| callback | 指定消息到达后执行的函数 |
| spin() | 保持订阅节点持续运行 |

发布者与订阅者必须使用相匹配的话题名称和消息类型。

操作位置：Ubuntu 终端3。

```bash
cd ~/Week2/code/catkin_ws/src/beginner_tutorials/scripts
chmod +x listener.py
source ~/Week2/code/catkin_ws/devel/setup.bash
rosrun beginner_tutorials listener.py
```

预期输出：

```text
[INFO] [...] I heard hello world
```

此时终端分工如下：

| 终端 | 运行内容 |
| --- | --- |
| 终端1 | roscore |
| 终端2 | talker.py |
| 终端3 | listener.py |

终端2持续发布消息，终端3持续接收消息。

三个终端均保持运行。

打开终端4保存截图：

```bash
gnome-screenshot -d 5 -f ~/Week2/imgs/15_talker_listener.png
```

在5秒内排列好终端2和终端3，使发送和接收结果同时显示。

![发布者与订阅者通信](../imgs/15_talker_listener.png)

#### 2.5.7 使用 rqt_graph 查看通信关系

操作位置：Ubuntu 终端4。

保持其他三个终端运行。

执行：

```bash
rqt_graph &
```

正常情况下会弹出 ROS 节点通信关系窗口。

将左上角显示模式切换为：

```text
Nodes/Topics (all)
```

点击刷新按钮。

应能够观察到：

```text
talker → /chatter → listener
```

其中：

- 椭圆形表示 ROS 节点。
- 矩形表示 ROS 话题。
- 箭头表示消息传递方向。

使用 Nodes only 模式时，话题也可能直接显示在连接两个节点的箭头上。

如果图中没有 talker 或 listener，应检查对应终端是否仍然运行。

保存截图：

```bash
gnome-screenshot -d 5 -f ~/Week2/imgs/16_rqt_graph.png
```

![ROS节点通信关系](../imgs/16_rqt_graph.png)

#### 2.5.8 配置 CMakeLists.txt

操作位置：Ubuntu 终端4。

关闭 rqt_graph 图形窗口，其他 ROS 节点可以继续运行。

执行：

```bash
code ~/Week2/code/catkin_ws/src/beginner_tutorials/CMakeLists.txt
```

在文件末尾添加：

```cmake
catkin_install_python(PROGRAMS
  scripts/talker.py
  scripts/listener.py
  DESTINATION ${CATKIN_PACKAGE_BIN_DESTINATION}
)
```

注意：

- 不需要删除 CMakeLists.txt 中已有的配置。
- 只添加一次上述代码。
- 文件路径和脚本名称必须正确。

按 Ctrl + S 保存。

在终端4中执行：

```bash
gnome-screenshot -d 5 -f ~/Week2/imgs/17_cmakelists.png
```

切换到 VSCode，使新增配置完整显示。

![CMakeLists配置](../imgs/17_cmakelists.png)

返回终端4：

```bash
cd ~/Week2/code/catkin_ws
catkin_make
source devel/setup.bash
ls devel/lib/beginner_tutorials
```

本次实验成功生成：

```text
listener.py
talker.py
```

说明 Catkin 成功处理了两个 Python 节点的构建配置。

#### 2.5.9 anonymous 节点名称冲突实验

实验目的：理解 ROS 节点名称必须唯一，以及 anonymous=True 的作用。

步骤1：保持终端1的 roscore 和终端2的 talker 运行。

步骤2：在终端3按 Ctrl + C，停止原来的 listener。

步骤3：在 VSCode 中打开 listener.py。

将：

```python
rospy.init_node("listener", anonymous=True)
```

修改为：

```python
rospy.init_node("listener")
```

保存文件。

步骤4：在终端3重新运行第一个 Listener：

```bash
source ~/Week2/code/catkin_ws/devel/setup.bash
rosrun beginner_tutorials listener.py
```

步骤5：在终端4启动第二个 Listener：

```bash
source ~/Week2/code/catkin_ws/devel/setup.bash
rosrun beginner_tutorials listener.py
```

此时不要手动停止终端3。

观察第一个 Listener 是否自动退出。

本次实验观察到：

```text
shutdown request: [/listener]
Reason: new node registered with same name
```

说明第二个 Listener 注册时，由于节点名称相同，第一个 Listener 被关闭。

实验原理：

两个 ROS 节点不能同时使用相同的完整节点名称正常运行。

设置 anonymous=True 后，ROS 会在节点名称中加入唯一后缀，从而避免多个同名程序发生节点名称冲突。

保存实验截图：

```bash
gnome-screenshot -d 5 -f ~/Week2/imgs/18_anonymous_test.png
```

该命令应在已经退出 Listener 的终端3中执行。

![anonymous节点名称冲突实验](../imgs/18_anonymous_test.png)

步骤6：实验结束后，在终端4按 Ctrl + C，停止第二个 Listener。

步骤7：将 listener.py 恢复为：

```python
rospy.init_node("listener", anonymous=True)
```

保存文件。

步骤8：在终端2按 Ctrl + C，停止 talker。

最终只保留终端1的 roscore 运行。


### 2.6 任务5：Turtlesim 小乌龟基础控制

#### 2.6.1 检查 Turtlesim 环境

操作位置：Ubuntu 空闲终端。

```bash
source /opt/ros/noetic/setup.bash
rospack find turtlesim
```

如果能够返回功能包路径，则不需要重新安装。

如果没有找到 turtlesim，则执行：

```bash
sudo apt install -y ros-noetic-turtlesim
```

Turtlesim 是 ROS 提供的二维机器人仿真工具，可以在没有真实机器人设备的情况下学习机器人运动控制。

#### 2.6.2 启动 Turtlesim

终端1继续运行：

```bash
roscore
```

如果 roscore 已经运行，不需要重复启动。

操作位置：Ubuntu 终端2。

```bash
rosrun turtlesim turtlesim_node
```

正常情况下会弹出蓝色仿真窗口，窗口中央出现一只小乌龟。

终端2保持运行。

#### 2.6.3 键盘控制小乌龟

操作位置：Ubuntu 终端3。

```bash
rosrun turtlesim turtle_teleop_key
```

终端显示：

```text
Reading from keyboard
Use arrow keys to move the turtle.
```

保持终端3获得键盘焦点。

使用方向键控制：

| 按键 | 运动效果 |
| --- | --- |
| 上方向键 | 前进 |
| 下方向键 | 后退 |
| 左方向键 | 左转 |
| 右方向键 | 右转 |

注意：应在键盘控制终端中按方向键，而不是在 Turtlesim 图形窗口中按方向键。

观察小乌龟运动轨迹。

操作位置：Ubuntu 终端4。

```bash
gnome-screenshot -d 5 -f ~/Week2/imgs/19_turtlesim_keyboard.png
```

确保截图同时展示键盘控制终端及运动轨迹。

![Turtlesim键盘控制](../imgs/19_turtlesim_keyboard.png)

截图完成后，在终端3按 Ctrl + C 停止键盘控制。

终端1和终端2继续运行。

#### 2.6.4 查看运动控制话题

操作位置：Ubuntu 终端3。

先重置小乌龟：

```bash
rosservice call /reset
```

该命令将清除原有轨迹并恢复仿真初始状态。

查看当前话题：

```bash
rostopic list
```

重点关注：

```text
/turtle1/cmd_vel
/turtle1/pose
```

其中：

| 话题 | 功能 |
| --- | --- |
| /turtle1/cmd_vel | 接收运动速度指令 |
| /turtle1/pose | 发布小乌龟的位置及朝向信息 |
| /turtle1/color_sensor | 发布当前位置的颜色信息 |

查看速度话题详细信息：

```bash
rostopic info /turtle1/cmd_vel
```

重点确认：

```text
Type: geometry_msgs/Twist
Subscribers:
 * /turtlesim
```

查看 Twist 消息结构：

```bash
rosmsg show geometry_msgs/Twist
```

Twist 包含 linear 和 angular 两部分，分别表示线速度和角速度。

#### 2.6.5 使用终端发送速度指令

操作位置：Ubuntu 终端3。

执行：

```bash
rostopic pub -r 2 /turtle1/cmd_vel geometry_msgs/Twist '{linear: {x: 1.0, y: 0.0, z: 0.0}, angular: {x: 0.0, y: 0.0, z: 0.0}}'
```

命令解释：

| 参数 | 含义 |
| --- | --- |
| rostopic pub | 发布 ROS 消息 |
| -r 2 | 每秒发布两次消息 |
| /turtle1/cmd_vel | 目标速度话题 |
| geometry_msgs/Twist | 消息类型 |
| linear.x = 1.0 | 设置前进速度 |
| angular.z = 0.0 | 不发生转向 |

正常情况下，小乌龟沿直线运动。

操作位置：Ubuntu 终端4。

```bash
gnome-screenshot -d 5 -f ~/Week2/imgs/20_turtlesim_topic.png
```

确保截图显示速度发布命令及运动轨迹。

![ROS话题速度控制](../imgs/20_turtlesim_topic.png)

截图完成后，在终端3按 Ctrl + C 停止速度发布。

如果持续发送速度指令，小乌龟可能到达仿真窗口边界。

此时可能出现：

```text
Oh no! I hit the wall!
```

该提示代表小乌龟碰到了仿真边界，不代表 ROS 系统发生故障。

#### 2.6.6 使用 Python 控制小乌龟画圆

实验目的：通过自行编写 ROS Python 节点实现自动运动控制。

首先确认终端3已经停止上一节的 rostopic pub 命令，避免多个发布者同时控制同一个速度话题。

操作位置：Ubuntu 终端3。

重置仿真：

```bash
rosservice call /reset
```

进入脚本目录：

```bash
cd ~/Week2/code/catkin_ws/src/beginner_tutorials/scripts
code .
```

在 VSCode 中新建 draw_circle.py。

输入以下代码：

```python
#!/usr/bin/env python3

import rospy
from geometry_msgs.msg import Twist

rospy.init_node("draw_circle")

pub = rospy.Publisher(
    "/turtle1/cmd_vel",
    Twist,
    queue_size=10
)

rate = rospy.Rate(10)

vel = Twist()

vel.linear.x = 1.0
vel.angular.z = 1.0

while not rospy.is_shutdown():
    pub.publish(vel)
    rate.sleep()
```

按 Ctrl + S 保存。

代码解释：

| 代码 | 功能 |
| --- | --- |
| Twist | ROS 速度消息类型 |
| init_node() | 创建运动控制节点 |
| Publisher() | 创建速度指令发布者 |
| /turtle1/cmd_vel | 小乌龟的速度控制话题 |
| Twist() | 创建速度消息对象 |
| linear.x | 前进速度 |
| angular.z | 转向角速度 |
| Rate(10) | 设置发送频率 |
| publish() | 发送运动控制指令 |

圆周运动原理：

当机器人同时具有非零线速度和角速度时，可以形成圆周运动。

理论转弯半径：

R = v / ω

其中：

- R 表示转弯半径。
- v 表示线速度。
- ω 表示角速度。

本次实验设置：

```text
linear.x = 1.0
angular.z = 1.0
```

因此理论转弯半径为1个仿真长度单位。

操作位置：Ubuntu 终端3。

```bash
chmod +x draw_circle.py
source ~/Week2/code/catkin_ws/devel/setup.bash
rosrun beginner_tutorials draw_circle.py
```

运行期间终端没有持续输出日志是正常现象。

此时观察 Turtlesim 窗口，小乌龟应自动进行圆周运动。

等待形成完整圆形轨迹。

操作位置：Ubuntu 终端4。

```bash
gnome-screenshot -d 5 -f ~/Week2/imgs/21_turtlesim_circle.png
```

![Python节点自动画圆](../imgs/21_turtlesim_circle.png)

截图完成后，在终端3按 Ctrl + C 停止画圆程序。

如果不继续附加题，可以依次停止 Turtlesim 和 roscore。

如果继续进行附加题，则保留 roscore，并关闭单乌龟仿真节点。


### 2.7 附加题：多乌龟 Launch 与独立控制

#### 2.7.1 实验目的

通过 Launch 文件同时启动两个 Turtlesim 实例，为不同实例设置独立命名空间，并验证两个仿真机器人可以分别接收速度指令。

本实验进一步使用 rqt_graph 分析通信关系，使用 rqt_plot 绘制线速度指令曲线。

本题属于选做拓展，不影响前五项必做任务。

#### 2.7.2 理解 Launch 与 Namespace

Launch 文件用于集中配置及启动多个 ROS 节点。

Namespace（命名空间）用于组织节点和话题名称，避免不同机器人实例使用相同的完整名称。

如果两个 Turtlesim 实例直接使用相同的节点名称及速度话题，可能发生名称冲突或控制混淆。

本次采用两个独立命名空间：

```text
/sim1
/sim2
```

Remap（话题重映射）可以修改节点使用的话题名称。

本次实验通过 namespace 完成话题隔离，不需要额外编写 remap 配置，也不需要修改单乌龟画圆程序。

#### 2.7.3 创建 Launch 文件

首先调整终端状态：

| 终端 | 状态 |
| --- | --- |
| 终端1 | roscore 保持运行 |
| 终端2 | 停止单乌龟仿真 |
| 终端3 | 停止 draw_circle.py |
| 终端4 | 保持空闲 |

操作位置：Ubuntu 终端2。

```bash
cd ~/Week2/code/catkin_ws/src/beginner_tutorials
mkdir -p launch
cd launch
code .
```

在 VSCode 中新建：

```text
multi_turtles.launch
```

输入以下完整代码：

```xml
<launch>

    <group ns="sim1">
        <node pkg="turtlesim"
              type="turtlesim_node"
              name="turtlesim"
              output="screen"/>
    </group>

    <group ns="sim2">
        <node pkg="turtlesim"
              type="turtlesim_node"
              name="turtlesim"
              output="screen"/>
    </group>

</launch>
```

按 Ctrl + S 保存。

代码解释：

| 标签或属性 | 功能 |
| --- | --- |
| launch | Launch 文件根标签 |
| group | 对节点配置进行分组 |
| ns | 设置命名空间 |
| pkg | 指定 ROS 功能包 |
| type | 指定可执行程序 |
| name | 指定 ROS 节点名称 |
| output="screen" | 将节点日志显示在终端 |

#### 2.7.4 启动两个 Turtlesim 实例

操作位置：Ubuntu 终端2。

```bash
source ~/Week2/code/catkin_ws/devel/setup.bash
roslaunch beginner_tutorials multi_turtles.launch
```

预期出现两个独立的 Turtlesim 图形窗口。

保持 Launch 程序运行。

操作位置：Ubuntu 终端3。

```bash
rosnode list
rostopic list
```

应能够找到以下节点：

```text
/sim1/turtlesim
/sim2/turtlesim
```

以及以下速度话题：

```text
/sim1/turtle1/cmd_vel
/sim2/turtle1/cmd_vel
```

如果还存在旧的 /turtlesim 节点，应先确认它是否仍然运行：

```bash
rosnode ping -c 1 /turtlesim
```

如果旧节点确实仍然运行，可以使用：

```bash
rosnode kill /turtlesim
```

注意不要关闭 /sim1/turtlesim 或 /sim2/turtlesim。

再次查看节点列表。

操作位置：Ubuntu 终端4。

```bash
gnome-screenshot -d 5 -f ~/Week2/imgs/22_multi_turtles_launch.png
```

将两个仿真窗口并排放置。

![Launch启动双乌龟](../imgs/22_multi_turtles_launch.png)

#### 2.7.5 独立控制第一只乌龟

操作位置：Ubuntu 终端3。

执行：

```bash
rostopic pub -r 2 /sim1/turtle1/cmd_vel geometry_msgs/Twist '{linear: {x: 1.0}, angular: {z: 1.0}}'
```

预期现象：

- sim1 开始进行圆周运动。
- sim2 保持静止。

两个图形窗口不一定按照 sim1、sim2 的顺序排列，因此应根据实际运动结果识别对应实例。

操作位置：Ubuntu 终端4。

```bash
gnome-screenshot -d 5 -f ~/Week2/imgs/23_sim1_control.png
```

![sim1独立控制](../imgs/23_sim1_control.png)

截图完成后，在终端3按 Ctrl + C 停止速度发布。

#### 2.7.6 独立控制第二只乌龟

操作位置：Ubuntu 终端3。

执行：

```bash
rostopic pub -r 2 /sim2/turtle1/cmd_vel geometry_msgs/Twist '{linear: {x: 1.0}, angular: {z: 0.0}}'
```

预期现象：

- sim1 停止运动。
- sim2 沿直线运动。

第一只乌龟可能在最后一条速度指令失效前短暂继续运动，随后停止。

操作位置：Ubuntu 终端4。

```bash
gnome-screenshot -d 5 -f ~/Week2/imgs/24_sim2_control.png
```

![sim2独立控制](../imgs/24_sim2_control.png)

截图完成后，在终端3按 Ctrl + C 停止速度发布。

通过分别向两个不同话题发送速度指令，可以验证两个仿真实例的独立控制能力。

#### 2.7.7 双乌龟通信可视化

本阶段需要同时运行两个速度发布者。

操作位置：Ubuntu 终端3。

重置 sim1：

```bash
rosservice call /sim1/reset
```

持续发送速度指令：

```bash
rostopic pub -r 2 /sim1/turtle1/cmd_vel geometry_msgs/Twist '{linear: {x: 1.0}, angular: {z: 1.0}}'
```

保持终端3运行。

操作位置：Ubuntu 终端4。

重置 sim2：

```bash
rosservice call /sim2/reset
```

持续发送速度指令：

```bash
rostopic pub -r 2 /sim2/turtle1/cmd_vel geometry_msgs/Twist '{linear: {x: 2.0}, angular: {z: 1.0}}'
```

保持终端4运行。

本实验设置不同线速度，使两只乌龟形成不同半径的圆形轨迹。

打开新的 Ubuntu 终端5。

执行：

```bash
rqt_graph &
```

在图形窗口中选择：

```text
Nodes/Topics (all)
```

点击刷新按钮。

预期通信关系：

```text
速度发布者1
    |
    v
/sim1/turtle1/cmd_vel
    |
    v
/sim1/turtlesim


速度发布者2
    |
    v
/sim2/turtle1/cmd_vel
    |
    v
/sim2/turtlesim
```

两个速度发布者具有独立的话题连接。

如果关系图太小，可以最大化 rqt_graph 窗口，使节点及话题名称更加清晰。

操作位置：Ubuntu 终端5。

```bash
gnome-screenshot -d 5 -f ~/Week2/imgs/25_multi_rqt_graph.png
```

![双乌龟通信关系](../imgs/25_multi_rqt_graph.png)

#### 2.7.8 使用 rqt_plot 绘制速度曲线

关闭 rqt_graph 图形窗口，但保留其他正在运行的 ROS 节点及速度发布者。

操作位置：Ubuntu 终端5。

执行：

```bash
rqt_plot /sim1/turtle1/cmd_vel/linear/x &
```

正常情况下会弹出 rqt_plot 窗口。

如果没有自动显示曲线，手动执行以下操作：

1. 在 Topic 输入框输入：

```text
/sim1/turtle1/cmd_vel/linear/x
```

2. 点击输入框右侧绿色加号。
3. 确认 autoscroll 已勾选。
4. 最大化 rqt_plot 窗口。

绘制对象是 sim1 速度控制消息中的 linear.x 字段。

横轴表示时间，纵轴表示线速度指令数值。

当速度发布者设置：

```text
linear.x = 1.0
```

理论上应得到位于1.0附近的水平曲线。

注意：此处绘制的是发布的线速度指令，而不是通过传感器测量得到的实际运动速度。

本次实验过程中，rqt_plot 初始窗口尺寸较小，绘图区被严重压缩，无法正常观察曲线。

通过手动添加完整话题并最大化窗口，最终成功显示数值为1.0的水平速度曲线。

如果希望额外验证速度变化，可以在终端3停止原来的发布命令，再执行：

```bash
rostopic pub -r 2 /sim1/turtle1/cmd_vel geometry_msgs/Twist '{linear: {x: 2.0}, angular: {z: 1.0}}'
```

观察速度指令由1.0变化为2.0的过程。

该变速操作属于补充验证，不是完成本题的必要条件。

如果曲线仍未显示，可以在空闲终端检查实际消息：

```bash
rostopic echo -n 3 /sim1/turtle1/cmd_vel/linear/x
```

如果能够读取速度值，说明消息发布正常，应继续检查绘图界面及订阅设置。

保存最终截图：

```bash
gnome-screenshot -d 5 -f ~/Week2/imgs/26_multi_rqt_plot.png
```

![线速度指令实时曲线](../imgs/26_multi_rqt_plot.png)

#### 2.7.9 结束 ROS 实验

完成截图后，按照以下顺序结束程序：

| 操作位置 | 操作 |
| --- | --- |
| rqt_plot 窗口 | 点击关闭按钮 |
| 终端3 | Ctrl + C，停止 sim1 速度发布 |
| 终端4 | Ctrl + C，停止 sim2 速度发布 |
| 终端2 | Ctrl + C，停止 Launch 仿真 |
| 终端1 | 最后按 Ctrl + C，停止 roscore |

先停止控制节点和仿真程序，再停止 ROS Master，可以避免不必要的通信异常。


### 2.8 实验成果整理

#### 2.8.1 检查源代码

进入 Week2 目录：

```bash
cd ~/Week2
```

查看 Python 和 Launch 源文件：

```bash
find . -name "*.py" -o -name "*.launch"
```

其中 build 和 devel 目录中的部分 Python 文件为 Catkin 自动生成文件，不属于需要手动维护的源代码。

本次需要保留的主要源文件：

| 文件 | 用途 |
| --- | --- |
| hello.py | Python 问候语输出 |
| sum.py | 两个整数求和 |
| hello_ros.py | HelloWorld ROS 节点 |
| talker.py | Publisher |
| listener.py | Subscriber |
| draw_circle.py | 自动圆周运动控制 |
| multi_turtles.launch | 多乌龟启动配置 |
| CMakeLists.txt | 功能包构建配置 |
| package.xml | 功能包信息与依赖 |

检查 ROS 脚本执行权限：

```bash
cd ~/Week2/code/catkin_ws/src/beginner_tutorials
ls -l scripts/
```

本次实验四个 ROS Python 脚本均具有执行权限。

检查节点初始化设置：

```bash
grep -n init_node scripts/*.py
```

确认 talker 和 listener 已经设置 anonymous=True。

检查构建配置：

```bash
tail -n 8 CMakeLists.txt
```

确认 catkin_install_python 配置存在。

#### 2.8.2 检查实验截图

执行：

```bash
cd ~/Week2
ls -1 imgs
ls -1 imgs/*.png | wc -l
```

本次共保存26张编号为01至26的 PNG 实验截图。

该数量为本报告使用的证据组织方案，并不是老师规定必须提交26张图片。

#### 2.8.3 统一提交目录

首次整理时执行：

```bash
cd ~/Week2
mv -n task1 task2 code/
```

如果 task1 和 task2 已经位于 code 目录中，则跳过上述操作。

检查目录：

```bash
ls
tree -L 2 code
```

最终提交结构：

```text
Week2/
├── code/
│   ├── README.md
│   ├── task1/
│   │   ├── file1.txt
│   │   └── backup/
│   ├── task2/
│   │   ├── hello.py
│   │   └── sum.py
│   └── catkin_ws/
│       └── src/
│           └── beginner_tutorials/
│               ├── CMakeLists.txt
│               ├── package.xml
│               ├── scripts/
│               │   ├── hello_ros.py
│               │   ├── talker.py
│               │   ├── listener.py
│               │   └── draw_circle.py
│               └── launch/
│                   └── multi_turtles.launch
├── doc/
│   └── Markdown实验报告
└── imgs/
    ├── 01_linux_files.png
    ├── ...
    └── 26_multi_rqt_plot.png
```

上图只展示主要提交文件，省略部分功能包自动创建的辅助目录。

build 和 devel 为 Catkin 本地构建产物，不需要上传至 GitHub。

重新下载源代码后，可以通过 catkin_make 重新生成这些目录。

README.md 用于说明实验所需环境、编译方法及节点运行顺序。

Markdown 文件位于 doc 目录中，截图位于同级的 imgs 目录中，因此图片应使用以下相对路径格式：

```text
../imgs/图片文件名.png
```

不要使用仅在当前电脑有效的绝对路径。


## 3. 结果展示

### 3.1 Linux 基础命令实验结果

| 验证项目 | 预期结果 | 实验结果 |
| --- | --- | --- |
| 文件创建 | 成功生成文件 | 已完成 |
| 文件复制与移动 | 文件出现在指定目录 | 已完成 |
| 文件删除 | 指定测试文件被删除 | 已完成 |
| grep 搜索 | 显示文件路径及匹配行号 | 已完成 |
| apt 安装 | 成功安装并验证软件包 | 已完成 |
| ps 与 kill | 能够查看并终止测试进程 | 已完成 |

通过实验掌握了 Linux 文件管理、软件安装及进程管理的基本流程。

### 3.2 Python 基础编程结果

| 测试项目 | 输入 | 预期输出 | 记录结果 |
| --- | --- | --- | --- |
| hello.py | 无 | Hello, Python! | Hello, Python! |
| sum.py 测试1 | 2、3 | 5 | 5 |
| sum.py 测试2 | -2、5 | 3 | 3 |

两组求和测试用于验证程序能够处理正整数和负整数。

对应实验截图为05和06。

### 3.3 ROS 安装与工作空间结果

| 验证项目 | 实验结果 |
| --- | --- |
| Ubuntu 架构 | ARM64 |
| ROS 发行版 | Noetic |
| ros_comm 版本 | 1.17.4 |
| Catkin 版本 | 0.8.12 |
| ROS Master | 成功启动 |
| rosnode list | 能够获取节点列表 |
| Catkin 工作空间 | 成功创建 |
| catkin_make | 成功执行 |
| ROS 功能包 | 能够通过 rospack 查找 |

本次实验验证了 Apple Silicon Mac 上的 Ubuntu 20.04 ARM64 虚拟机能够运行本周所需的 ROS Noetic 环境。

### 3.4 ROS 通信实验结果

| 验证项目 | 实验结果 |
| --- | --- |
| HelloWorld 节点 | 正常运行 |
| talker | 持续发布 hello world |
| listener | 持续接收并输出消息 |
| 通信话题 | /chatter |
| 消息类型 | std_msgs/String |
| 发布频率设置 | 10 Hz |
| rqt_graph | 显示发布者与订阅者通信 |
| CMakeLists.txt | 成功完成构建配置 |
| anonymous 实验 | 同名节点发生冲突，原节点退出 |

![发布者与订阅者通信结果](../imgs/15_talker_listener.png)

![ROS通信关系图](../imgs/16_rqt_graph.png)

删除 anonymous=True 后，第二个同名 Listener 节点注册时，第一个 Listener 收到关闭请求并退出。

实验结束后已恢复 anonymous=True。

### 3.5 Turtlesim 运动控制结果

| 控制方式 | 指令或程序 | 预期效果 |
| --- | --- | --- |
| 键盘控制 | turtle_teleop_key | 手动控制运动 |
| 终端控制 | rostopic pub | 直线运动 |
| Python 控制 | draw_circle.py | 圆周运动 |

速度控制话题：

```text
/turtle1/cmd_vel
```

消息类型：

```text
geometry_msgs/Twist
```

Python 自动控制程序设置的线速度为1.0，角速度为1.0，理论转弯半径为1个仿真长度单位。

本实验没有对圆形轨迹进行实际半径测量，因此不将理论半径作为测量结果。

![小乌龟自动画圆结果](../imgs/21_turtlesim_circle.png)

### 3.6 附加题结果

两个 Turtlesim 实例的配置如下：

| 项目 | sim1 | sim2 |
| --- | --- | --- |
| 命名空间 | /sim1 | /sim2 |
| 节点名称 | /sim1/turtlesim | /sim2/turtlesim |
| 速度话题 | /sim1/turtle1/cmd_vel | /sim2/turtle1/cmd_vel |
| 位置话题 | /sim1/turtle1/pose | /sim2/turtle1/pose |
| 消息类型 | geometry_msgs/Twist | geometry_msgs/Twist |

通过分别向两个实例发送速度指令，验证不同命名空间下的仿真机器人能够独立接收控制信息。

同时通过 rqt_graph 观察两个实例各自的通信链路。

![双乌龟仿真结果](../imgs/22_multi_turtles_launch.png)

![双乌龟通信关系](../imgs/25_multi_rqt_graph.png)

rqt_plot 绘制的目标字段为：

```text
/sim1/turtle1/cmd_vel/linear/x
```

实际观察到线速度指令曲线稳定在1.0。

该结果与程序设置的恒定线速度一致。

![速度曲线结果](../imgs/26_multi_rqt_plot.png)

### 3.7 实验证据索引

| 编号 | 截图名称 | 验证内容 |
| --- | --- | --- |
| 01 | 01_linux_files.png | Linux 文件管理 |
| 02 | 02_linux_grep.png | grep 搜索 |
| 03 | 03_linux_apt.png | apt 软件安装 |
| 04 | 04_linux_process.png | 进程管理 |
| 05 | 05_python_hello.png | Python 问候语 |
| 06 | 06_python_sum.png | Python 求和 |
| 07 | 07_ros_install.png | ROS Noetic 安装 |
| 08 | 08_rosdep.png | rosdep 初始化 |
| 09 | 09_ros_environment.png | ROS 环境变量 |
| 10 | 10_roscore.png | ROS Master |
| 11 | 11_rosnode.png | ROS 节点列表 |
| 12 | 12_catkin_workspace.png | Catkin 工作空间 |
| 13 | 13_ros_package.png | ROS 功能包 |
| 14 | 14_hello_ros.png | HelloWorld ROS 节点 |
| 15 | 15_talker_listener.png | 节点通信 |
| 16 | 16_rqt_graph.png | 通信可视化 |
| 17 | 17_cmakelists.png | 构建配置 |
| 18 | 18_anonymous_test.png | 节点重名实验 |
| 19 | 19_turtlesim_keyboard.png | 键盘控制 |
| 20 | 20_turtlesim_topic.png | 话题速度控制 |
| 21 | 21_turtlesim_circle.png | 自动画圆 |
| 22 | 22_multi_turtles_launch.png | 双乌龟启动 |
| 23 | 23_sim1_control.png | sim1 独立控制 |
| 24 | 24_sim2_control.png | sim2 独立控制 |
| 25 | 25_multi_rqt_graph.png | 双乌龟通信图 |
| 26 | 26_multi_rqt_plot.png | 速度曲线 |


## 4. 感悟心得

### 4.1 本周收获

与 Week1 主要进行开发环境搭建不同，本周开始接触机器人软件系统中的实际通信机制和运动控制。

通过 Linux 基础实验，我进一步理解了文件路径、软件包管理、进程管理及环境变量的重要性。

通过 Python 编程实验，我掌握了简单程序的输入、数据类型转换、计算及输出流程。

通过 ROS 通信实验，我理解了机器人系统并不一定由一个大型程序独立完成所有任务，而是可以由多个不同功能的节点组成。

例如，一个节点负责获取传感器数据，一个节点负责处理数据，另一个节点负责发布运动控制指令。

这些节点可以通过统一的话题与消息类型进行通信。

Turtlesim 实验让我认识到机器人运动可以通过程序发布速度指令进行控制，而不需要依赖人工持续操作。

附加题进一步展示了命名空间在多机器人系统中的作用。

### 4.2 实验问题与解决方法

#### 问题1：ROS 安装环境与硬件架构

本次使用 Apple Silicon Mac，与传统 x86 Ubuntu 计算机的硬件架构不同。

安装前需要确认 Ubuntu 发行版及软件包架构。

通过检查 focal 和 arm64，选择适用于 Ubuntu 20.04 的 ROS 软件包。

最终成功安装并运行 ROS Noetic。

经验总结：

安装机器人开发工具前，必须先检查操作系统版本、处理器架构及软件依赖，不能直接假设其他计算机的安装方法完全适用。

#### 问题2：ROS 程序持续运行

在运行 roscore、talker 和 listener 时，终端不会立即返回 Bash 提示符。

这是因为 ROS 节点正在持续运行，而不是程序发生卡死。

通过打开多个独立终端，分别运行 Master、发布者、订阅者及验证命令，完成了正常通信。

经验总结：

需要理解前台进程、后台进程及终端之间的关系。

#### 问题3：ROS 节点名称冲突

删除 listener.py 中的 anonymous=True 后，两个 Listener 使用相同的节点名称。

实验中出现：

```text
new node registered with same name
```

原 Listener 节点被关闭。

通过恢复 anonymous=True，避免后续运行时出现同名节点冲突。

经验总结：

ROS 节点命名不是简单的程序文件命名，而是通信系统中的重要标识。

#### 问题4：Turtlesim 碰撞边界

在持续发布速度指令时，Turtlesim 出现：

```text
Oh no! I hit the wall!
```

原因是小乌龟运动到仿真窗口边界。

该现象不属于 ROS 安装或程序语法错误。

通过停止速度发布或调用 reset 服务，可以恢复实验状态。

经验总结：

机器人运动控制需要考虑运动空间、速度及边界条件。

#### 问题5：rqt_graph 图形过小

双乌龟通信实验中，rqt_graph 初始窗口较小，通信链路虽然存在，但部分节点名称难以观察。

通过调整窗口尺寸，可以改善通信关系的显示效果。

经验总结：

实验截图不仅需要证明程序运行成功，还应保证关键参数和结果清晰可读。

#### 问题6：rqt_plot 未正常显示曲线

启动 rqt_plot 后，初始窗口中无法正常观察曲线。

首先检查发布者仍在持续发送速度指令，并确认所绘制的话题为：

```text
/sim1/turtle1/cmd_vel/linear/x
```

随后手动添加话题，并最大化 rqt_plot 窗口。

最终成功观察到数值为1.0的水平速度曲线。

经验总结：

当可视化工具没有显示预期结果时，应分别检查数据源、话题订阅及图形界面，而不是直接判断 ROS 通信失败。

### 4.3 关键知识总结

| 知识点 | 本周理解 |
| --- | --- |
| Linux | 提供机器人程序运行与管理环境 |
| Python | 用于编写 ROS 节点及控制逻辑 |
| ROS Master | 帮助节点注册与发现 |
| Node | 独立运行的软件功能单元 |
| Topic | 节点之间的消息传输通道 |
| Publisher | 发送消息 |
| Subscriber | 接收消息 |
| Message | 规定通信数据结构 |
| Catkin | ROS 功能包构建系统 |
| Launch | 集中启动多个节点 |
| Namespace | 隔离不同节点与话题名称 |
| Remap | 改变节点使用的名称或话题映射 |
| rqt_graph | 分析节点通信关系 |
| rqt_plot | 分析消息数值变化 |
| Overlay | 将自建工作空间叠加到已有 ROS 环境中 |

通过 source 加载自建工作空间的 devel/setup.bash，使 ROS 能够查找到本实验创建的 beginner_tutorials 功能包，这体现了工作空间叠加的基本用途。

### 4.4 下周学习计划

1. 继续熟悉 ROS 基础命令及功能包结构。
2. 提高独立编写 Python ROS 节点的能力。
3. 学习机器人坐标系、TF 与 TF2 的基本概念。
4. 了解传感器数据与 ROS 消息类型之间的关系。
5. 根据教师后续安排，学习 SLAM 建图、机器人定位与自主导航。
6. 逐步了解 RTAB-Map 的基本工作流程。

以上为个人学习计划，具体实训任务以教师后续发布的任务书为准。

### 4.5 待解决问题

- 进一步提高独立编写和调试 ROS 节点的能力。
- 理解更复杂的多节点通信机制。
- 学习如何处理真实传感器数据。
- 理解机器人定位、坐标变换及地图构建之间的关系。
- 确认后续 RTAB-Map 项目使用的软件版本与实际硬件环境。
- 在重新构建的工作空间中进一步验证提交代码的可复现性。

### 4.6 参考资料

1. 教师提供的 Week2 任务书。
2. ROS Noetic 官方文档：
   https://wiki.ros.org/noetic
3. ROS 软件源配置项目：
   https://github.com/ros-infrastructure/ros-apt-source
4. ROS Noetic Ubuntu 安装参考：
   https://wiki.ros.org/noetic/Installation/Ubuntu
5. ROS 官方教程：
   https://wiki.ros.org/ROS/Tutorials
6. Python 官方教程：
   https://docs.python.org/zh-cn/3/tutorial/

本周实验完成了从 Linux 基础操作、Python 编程、ROS 安装到节点通信、单机器人控制及多机器人仿真的完整学习流程。

这些内容为后续 RTAB-Map 建图与自主导航项目提供了基础开发环境和通信控制知识。v