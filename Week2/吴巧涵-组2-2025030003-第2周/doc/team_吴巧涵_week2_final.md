# Week2 实验报告
https://github.com/leimengzhao260-dotcom/BIUH-Group2-RTABMap/tree/main/Week2/%E5%90%B4%E5%B7%A7%E6%B6%B5-%E7%BB%842-2025030003-%E7%AC%AC2%E5%91%A8


## 1. 本周任务

### 1.1 实验背景

在第一周完成 Ubuntu 操作系统安装、VSCode 开发环境配置以及 Git 基础操作的基础上，本周进一步学习 Linux 常用命令、Python 基础编程以及 ROS1 Noetic 机器人开发框架。

通过创建 ROS 工作空间和功能包，编写发布者与订阅者节点，并完成 Turtlesim 仿真机器人运动控制，理解机器人软件开发的基础流程。

本报告按照实际操作顺序组织内容，提供实验命令、程序代码、操作位置、预期结果及常见问题处理方法，使初学者能够根据报告完成实验。

### 1.2 实验目标

1. 掌握 Linux 文件管理、软件安装和进程管理。
2. 掌握 Python 基础程序编写、输入输出及数据类型转换。
3. 完成 ROS1 Noetic 安装及环境变量配置。
4. 掌握 Catkin 工作空间和 ROS 功能包创建方法。
5. 理解 ROS 节点、话题、发布者和订阅者之间的关系。
6. 使用键盘和终端命令控制 Turtlesim。
7. 编写 Python ROS 节点，实现小乌龟自动画圆。

### 1.3 实验环境

| 项目 | 配置 |
| --- | --- |
| 宿主系统 | macOS |
| 虚拟机软件 | UTM |
| 操作系统 | Ubuntu 20.04 LTS |
| 系统架构 | ARM64（以实际检查为准） |
| 编程语言 | Python 3 |
| ROS 版本 | ROS1 Noetic |
| 开发工具 | Visual Studio Code |
| 构建工具 | Catkin |
| 仿真工具 | Turtlesim |
| 通信可视化工具 | rqt_graph |
| 版本管理 | Git、GitHub |

本次实验在 UTM 虚拟机中的 Ubuntu 系统内完成。ROS Noetic 已结束官方维护，本实验仍根据课程要求使用 Ubuntu 20.04 与 ROS Noetic。

### 1.4 本周任务清单

| 任务 | 实验内容 |
| --- | --- |
| 任务1 | Linux 基础命令练习 |
| 任务2 | Python 基础编程 |
| 任务3 | ROS1 Noetic 安装与验证 |
| 任务4 | Catkin 工作空间及节点通信 |
| 任务5 | Turtlesim 基础运动控制 |

### 1.5 操作环境说明

| 操作位置 | 主要用途 |
| --- | --- |
| macOS 终端 | SSH 连接及文件传输 |
| Ubuntu 紫色终端 | 执行 Linux 命令和 ROS 程序 |
| Ubuntu VSCode | 编写 Python、Markdown 等文件 |
| GitHub | 保存和提交实验成果 |

除特别说明外，所有 Bash 命令均在 Ubuntu 虚拟机内部的紫色终端执行。使用 Ctrl + Alt + T 打开终端。当需要同时运行多个 ROS 程序时，将不同终端编号为终端1、终端2、终端3和终端4。

注意事项：

- 出现 Bash 提示符时，表示终端可以接收新的命令。
- ROS 程序持续输出日志或保持运行而没有新输出，都不一定是异常。
- Ctrl + C 用于停止当前终端中的前台程序。
- 在 VSCode 中编写代码后，使用 Ctrl + S 保存。
- Linux 文件名区分大小写。
- 不要将终端提示符一起复制到命令中。
- 下文代码为可复现参考实现；最终提交时应核对本人实际源码、截图和测试输出。已有实验文件不需要覆盖或重新创建。

### 1.6 作业链接

GitHub 作业链接：https://github.com/wqh123187/week2.git

## 2. 实现过程

### 2.1 实验准备

#### 2.1.1 启动 Ubuntu

在 macOS 中打开 UTM，启动第一周已经安装完成的 Ubuntu 虚拟机。进入 Ubuntu 桌面后，使用 Ctrl + Alt + T 打开终端。本周不需要重新安装操作系统。

#### 2.1.2 检查基础环境

在 Ubuntu 终端执行：

```bash
lsb_release -a
uname -m
python3 --version
code --version
```

上述命令分别用于检查 Ubuntu 系统版本、处理器架构、Python 版本和 VSCode 版本。确认 Ubuntu 为20.04，Python 3 可以正常使用。

#### 2.1.3 创建实验目录

首次进行实验时，在 Ubuntu 终端执行：

```bash
mkdir -p ~/Week2/task1
mkdir -p ~/Week2/task2
mkdir -p ~/Week2/code
mkdir -p ~/Week2/doc
mkdir -p ~/Week2/imgs
cd ~/Week2
ls
```

| 目录 | 用途 |
| --- | --- |
| task1 | Linux 基础练习 |
| task2 | Python 基础程序 |
| code | ROS 工作空间及最终提交代码 |
| doc | Markdown 实验报告 |
| imgs | 实验结果截图 |

如果已经下载整理完成的项目，则 task1 和 task2 位于 code 目录下，不需要重新创建或移动。下文首次实验路径为 ~/Week2/task1 和 ~/Week2/task2；对已整理的项目，相应替换为 ~/Week2/code/task1 和 ~/Week2/code/task2。

### 2.2 任务1：Linux 基础命令练习

#### 2.2.1 文件管理

实验目的：掌握文件创建、读取、复制、移动和删除操作。

操作位置：Ubuntu 紫色终端。以下命令在新建的练习目录执行，不要覆盖已有实验文件。

进入实验目录：

```bash
cd ~/Week2/task1
pwd
```

创建文本文件：

```bash
echo "Hello Linux" > file1.txt
echo "ROS Noetic" >> file1.txt
cat file1.txt
```

预期输出：

```text
Hello Linux
ROS Noetic
```

创建第二个测试文件及备份目录：

```bash
touch file2.txt
mkdir -p backup
ls -l
```

复制第一个文件：

```bash
cp file1.txt backup/
```

移动第二个文件：

```bash
mv file2.txt backup/
ls -R
```

删除本次创建的测试文件并检查：

```bash
rm backup/file2.txt
ls -R
```

| 命令 | 作用 |
| --- | --- |
| pwd | 显示当前目录 |
| cd | 切换目录 |
| ls | 查看目录内容 |
| mkdir | 创建目录 |
| touch | 创建空文件 |
| cat | 查看文本文件 |
| cp | 复制文件 |
| mv | 移动或重命名文件 |
| rm | 删除文件 |
| echo | 输出文本 |
| > | 覆盖写入文件 |
| >> | 追加写入文件 |
| ls -R | 递归显示目录内容 |

执行 rm 前必须确认删除目标，避免误删其他文件。rm 删除的文件通常不会进入桌面回收站。

保存实验截图：

```bash
gnome-screenshot -f ~/Week2/imgs/01_linux_files.png
```

![Linux文件管理实验](../imgs/01_linux_files.png)

#### 2.2.2 文件内容搜索

实验目的：使用 grep 在文件及目录中搜索关键字。

操作位置：Ubuntu 紫色终端。

```bash
cd ~/Week2/task1
grep -rn "ROS" .
```

| 参数 | 含义 |
| --- | --- |
| grep | 文本内容搜索 |
| -r | 递归搜索子目录 |
| -n | 显示匹配文本所在行号 |
| ROS | 搜索目标关键字 |
| . | 当前目录 |

预期结果类似：

```text
./file1.txt:2:ROS Noetic
./backup/file1.txt:2:ROS Noetic
```

结果中包含文件路径、匹配行号和对应文本。如果需要忽略大小写，可以使用：

```bash
grep -rni "ros" .
```

如果没有匹配结果，应先使用 cat 检查文件内容。

保存截图：

```bash
gnome-screenshot -f ~/Week2/imgs/02_linux_grep.png
```

![grep递归搜索及行号显示](../imgs/02_linux_grep.png)

#### 2.2.3 apt 软件安装

实验目的：学习 Ubuntu 软件包管理方式。本实验以 tree 软件包为例。

操作位置：Ubuntu 紫色终端。

更新软件包索引并安装 tree：

```bash
sudo apt update
sudo apt install -y tree
```

查看安装结果：

```bash
dpkg -l | grep tree
tree --version
tree -L 2 ~/Week2
```

| 命令 | 作用 |
| --- | --- |
| sudo | 使用管理员权限执行命令 |
| apt update | 更新软件包索引 |
| apt install | 安装软件 |
| -y | 自动确认安装提示 |
| dpkg -l | 查看已安装的软件包 |
| grep | 筛选符合条件的内容 |
| tree | 以树状结构显示目录 |
| -L 2 | 限制显示两层目录 |

其中管道符号 `|` 可以将前一个命令的输出传递给后一个命令。dpkg 输出中以 ii 开头的目标软件包表示已安装。执行 sudo 时可能需要输入 Ubuntu 登录密码，密码输入过程中没有字符显示，属于正常现象。

保存实验截图：

```bash
gnome-screenshot -f ~/Week2/imgs/03_linux_apt.png
```

![apt安装及dpkg验证](../imgs/03_linux_apt.png)

#### 2.2.4 查看和终止进程

实验目的：理解 Linux 进程及进程编号。

操作位置：Ubuntu 紫色终端。

启动一个后台测试进程：

```bash
sleep 600 &
```

sleep 600 表示等待600秒，符号 & 表示让该进程在后台运行。

查看进程：

```bash
ps -ef | grep '[s]leep 600'
```

终端会显示该进程的用户、PID及运行命令。终止测试进程：

```bash
kill $!
```

其中 $! 表示当前终端最近启动的后台进程编号。必须在启动 sleep 的同一个终端中执行，并且期间不要启动其他后台进程。

再次检查：

```bash
ps -ef | grep '[s]leep 600'
```

如果没有该测试进程的匹配结果，说明进程已经终止。也可能看到类似提示：

```text
Terminated sleep 600
```

| 命令 | 作用 |
| --- | --- |
| ps -ef | 显示系统进程信息 |
| PID | 进程编号 |
| sleep | 等待指定时间 |
| kill | 向进程发送终止信号 |
| $! | 最近启动的后台进程编号 |

保存截图：

```bash
gnome-screenshot -f ~/Week2/imgs/04_linux_process.png
```

![进程查看及终止实验](../imgs/04_linux_process.png)

#### 2.2.5 环境变量、权限与系统目录

查看 PATH 环境变量：

```bash
echo $PATH
```

PATH 保存终端搜索可执行程序时使用的目录列表。创建临时环境变量：

```bash
export WEEK2_TEST=hello
echo $WEEK2_TEST
```

预期输出 hello。该变量在当前 Shell 及其子进程中有效。source 命令用于在当前 Shell 中加载配置脚本，后续 ROS 环境配置将使用该命令。

使用 `ls -l` 查看权限，r 表示读取、w 表示写入、x 表示执行。后续将使用 `chmod +x` 为 ROS Python 脚本添加执行权限。

| 目录 | 主要用途 |
| --- | --- |
| /home | 普通用户个人目录 |
| /usr | 系统程序及软件资源 |
| /opt | 第三方软件安装目录 |
| /etc | 系统配置文件 |
| ~ | 当前用户主目录 |

本实验中的 ROS Noetic 安装目录为 /opt/ros/noetic。

### 2.3 任务2：Python 基础编程

#### 2.3.1 检查 Python 环境

操作位置：Ubuntu 紫色终端。

```bash
python3 --version
```

如果能够显示 Python 3 版本，说明 Python 环境可以使用。本任务只使用 Python 内置函数，无需安装第三方库。

#### 2.3.2 编写 hello.py

操作位置：Ubuntu 紫色终端。

```bash
cd ~/Week2/task2
code .
```

如果使用已经整理完成的项目，应进入：

```bash
cd ~/Week2/code/task2
code .
```

操作位置：Ubuntu VSCode。在左侧资源管理器中新建 hello.py 文件，输入代码：

```python
print("Hello, Python!")
```

按 Ctrl + S 保存。返回 Ubuntu 终端，执行：

```bash
python3 hello.py
```

预期输出：

```text
Hello, Python!
```

print() 函数用于将文本或其他数据输出到终端。保存实验截图：

```bash
gnome-screenshot -f ~/Week2/imgs/05_python_hello.png
```

![Python问候语程序](../imgs/05_python_hello.png)

#### 2.3.3 编写 sum.py

操作位置：Ubuntu VSCode。在与 hello.py 相同的目录中新建 sum.py，输入以下程序：

```python
a = int(input("Enter the first integer: "))
b = int(input("Enter the second integer: "))

print("Sum:", a + b)
```

按 Ctrl + S 保存。

| 代码 | 功能 |
| --- | --- |
| input() | 接收键盘输入 |
| int() | 将字符串转换为整数 |
| a | 保存第一个整数 |
| b | 保存第二个整数 |
| a + b | 计算两数之和 |
| print() | 输出计算结果 |

input() 返回的数据默认是字符串。如果不使用 int() 转换数据类型，字符串 "2" 与字符串 "3" 相加会得到 "23"，而不是整数5。

#### 2.3.4 第一组测试

操作位置：Ubuntu 紫色终端。确认文件已经保存：

```bash
cat sum.py
python3 sum.py
```

看到第一个输入提示后，输入2并按回车；看到第二个输入提示后，输入3并按回车。

预期结果：

```text
Enter the first integer: 2
Enter the second integer: 3
Sum: 5
```

#### 2.3.5 第二组测试

再次运行：

```bash
python3 sum.py
```

依次输入-2和5。预期结果：

```text
Enter the first integer: -2
Enter the second integer: 5
Sum: 3
```

完成两组测试后保存截图，记录实际结果：

```bash
gnome-screenshot -f ~/Week2/imgs/06_python_sum.png
```

![Python两整数求和实验](../imgs/06_python_sum.png)

#### 2.3.6 实际遇到的问题

在第一次运行 sum.py 时，执行 `python3 sum.py` 后终端没有显示输入提示，而是直接返回 Bash 命令提示符。随后直接输入数字2，出现：

```text
2: command not found
```

通过以下命令检查：

```bash
cat sum.py
```

发现文件没有显示任何程序内容，说明磁盘中的文件为空或未保存有效代码。

解决方法：

1. 在 VSCode 中重新打开 sum.py。
2. 确认程序包含两次 input()、int() 转换及 print()。
3. 按 Ctrl + S 保存。
4. 使用 cat sum.py 检查文件内容。
5. 重新执行 python3 sum.py。
6. 在程序显示输入提示后输入数字。

这说明编写程序与保存程序是两个不同的操作。只有文件内容正确保存后，终端执行的 Python 程序才会包含刚刚编写的代码。

### 2.4 任务3：ROS1 Noetic 安装与配置

#### 2.4.1 ROS 基础概念

ROS 全称 Robot Operating System，是运行于操作系统之上的机器人软件开发框架，提供节点管理、消息通信、功能包管理、仿真和调试工具。ROS 并不直接替代 Ubuntu 操作系统。本实验使用 ROS1 Noetic。

#### 2.4.2 检查操作系统与架构

操作位置：Ubuntu 紫色终端。

```bash
lsb_release -sc
dpkg --print-architecture
```

Ubuntu 20.04 ARM64 环境的预期输出：

```text
focal
arm64
```

检查是否已经安装 ROS：

```bash
ls /opt/ros
```

如果已经存在 noetic 目录，应先验证已有环境，避免重复安装。检查 ROS 软件源：

```bash
grep -riE 'packages.ros.org|snapshots.ros.org|/ros/ubuntu' /etc/apt/sources.list /etc/apt/sources.list.d/
```

如果已有 ROS 软件源，应先确认其是否有效，不要重复添加相互冲突的软件源。

#### 2.4.3 安装准备工具

```bash
sudo apt update
sudo apt install -y curl ca-certificates
```

如果 apt update 出现网络或签名错误，应先解决错误，再继续安装。

#### 2.4.4 配置 ROS 软件源

以下为本课程环境的参考安装方法。首次配置时下载适用于 Ubuntu 20.04 的 ros-apt-source 软件包：

```bash
curl -fL --retry 3 \
  -o /tmp/ros-apt-source.deb \
  https://github.com/ros-infrastructure/ros-apt-source/releases/download/1.3.0/ros-apt-source_1.3.0.focal_all.deb
```

检查安装包：

```bash
dpkg-deb --info /tmp/ros-apt-source.deb
```

确认文件为有效 Debian 软件包后，执行：

```bash
sudo dpkg -i /tmp/ros-apt-source.deb
sudo apt update
```

检查 ROS Noetic 是否存在可安装的软件包：

```bash
apt-cache policy ros-noetic-desktop-full
```

如果 Candidate 显示具体版本号，说明软件包索引已经包含 ROS Noetic。如果显示 (none)，则需要检查软件源及网络连接。如果下载链接发生变化，应从 ROS 官方软件源配置项目的 Releases 页面重新选择 focal 对应的安装包，不要下载其他 Ubuntu 版本的安装包。

#### 2.4.5 安装 ROS Noetic

检查磁盘剩余空间：

```bash
df -h /
```

安装 ROS：

```bash
sudo apt install -y ros-noetic-desktop-full
```

该软件包包含 ROS 基础组件及常用开发、仿真和可视化工具。安装过程应保持网络稳定，并等待终端返回 Bash 命令提示符。安装结束后检查：

```bash
ls /opt/ros/noetic
dpkg -l ros-noetic-desktop-full
```

如果可以查看 noetic 目录及已安装的软件包信息，说明安装步骤已经完成。

保存截图：

```bash
gnome-screenshot -f ~/Week2/imgs/07_ros_install.png
```

![ROS Noetic安装结果](../imgs/07_ros_install.png)

#### 2.4.6 初始化 rosdep

rosdep 用于管理 ROS 功能包依赖。安装 rosdep：

```bash
sudo apt install -y python3-rosdep
```

首次初始化：

```bash
sudo rosdep init
```

如果提示已经初始化，不需要再次创建配置。更新依赖数据库：

```bash
rosdep update --include-eol-distros
```

由于 ROS Noetic 已结束官方维护，使用 --include-eol-distros 将已结束维护的 ROS 发行版纳入更新范围。

注意：rosdep init 使用 sudo，rosdep update 使用普通用户权限；不要随意删除已有的 rosdep 配置。网络连接失败时，应先检查 GitHub 相关资源是否可以访问。

保存截图：

```bash
gnome-screenshot -f ~/Week2/imgs/08_rosdep.png
```

![rosdep初始化及更新](../imgs/08_rosdep.png)

#### 2.4.7 配置 ROS 环境变量

操作位置：Ubuntu 紫色终端。

加载 ROS 环境并查看发行版：

```bash
source /opt/ros/noetic/setup.bash
rosversion -d
```

预期输出 noetic。检查环境变量：

```bash
echo $ROS_DISTRO
echo $ROS_PACKAGE_PATH
```

为了使新打开的 Bash 终端自动加载 ROS 环境，可以执行：

```bash
grep -qxF 'source /opt/ros/noetic/setup.bash' ~/.bashrc || echo 'source /opt/ros/noetic/setup.bash' >> ~/.bashrc
source ~/.bashrc
```

上述命令首先检查配置是否存在，避免向 .bashrc 重复写入相同内容。

保存实验截图：

```bash
gnome-screenshot -f ~/Week2/imgs/09_ros_environment.png
```

![ROS环境变量配置](../imgs/09_ros_environment.png)

#### 2.4.8 启动 roscore

操作位置：Ubuntu 终端1。

```bash
source /opt/ros/noetic/setup.bash
roscore
```

正常情况下会显示：

```text
started core service [/rosout]
```

roscore 启动 ROS Master 及基础通信服务。ROS Master 提供节点注册和通信发现功能。启动 roscore 后，终端不会立即返回 Bash 提示符，这是正常现象。

保持终端1运行。打开 Ubuntu 终端2，执行：

```bash
gnome-screenshot -d 5 -f ~/Week2/imgs/10_roscore.png
```

在5秒内切换回终端1，使 roscore 启动信息完整显示。

![roscore运行结果](../imgs/10_roscore.png)

#### 2.4.9 验证节点和话题

操作位置：Ubuntu 终端2。

```bash
source /opt/ros/noetic/setup.bash
rosnode list
rostopic list
```

仅运行 roscore 时，节点列表通常包含 /rosout，话题列表通常包含 /rosout 和 /rosout_agg。

| 命令 | 作用 |
| --- | --- |
| roscore | 启动 ROS 核心服务 |
| rosnode list | 查看正在注册的节点 |
| rostopic list | 查看已注册的话题 |
| rosrun | 运行指定功能包中的节点 |
| roslaunch | 根据配置文件启动 ROS 节点 |

如果无法连接 ROS Master，应确认终端1是否仍在运行 roscore。

保存截图：

```bash
gnome-screenshot -f ~/Week2/imgs/11_rosnode.png
```

![ROS节点及话题列表](../imgs/11_rosnode.png)

### 2.5 任务4：Catkin 工作空间与功能包

#### 2.5.1 创建 Catkin 工作空间

Catkin 是 ROS1 的构建系统，用于组织功能包、处理依赖及生成开发环境。

操作位置：Ubuntu 终端2。终端1继续运行 roscore。

```bash
mkdir -p ~/Week2/code/catkin_ws/src
cd ~/Week2/code/catkin_ws
source /opt/ros/noetic/setup.bash
catkin_make
ls
```

正常编译后应包含 build、devel、src。

| 目录 | 作用 |
| --- | --- |
| src | 存放功能包及源代码 |
| build | 存放编译中间文件 |
| devel | 存放开发环境及生成文件 |

加载新工作空间：

```bash
source devel/setup.bash
echo $ROS_PACKAGE_PATH
```

预期路径中包含 /home/student/Week2/code/catkin_ws/src（用户名不同时路径相应变化），说明 ROS 已经能够识别自建工作空间。

保存截图：

```bash
gnome-screenshot -f ~/Week2/imgs/12_catkin_workspace.png
```

![Catkin工作空间编译](../imgs/12_catkin_workspace.png)

#### 2.5.2 创建 ROS 功能包

操作位置：Ubuntu 终端2。

```bash
cd ~/Week2/code/catkin_ws/src
catkin_create_pkg beginner_tutorials rospy roscpp std_msgs geometry_msgs
```

| 参数 | 含义 |
| --- | --- |
| beginner_tutorials | 自定义功能包名称 |
| rospy | Python ROS 客户端库 |
| roscpp | C++ ROS 客户端库 |
| std_msgs | 标准消息类型 |
| geometry_msgs | 几何及速度消息类型 |

如果功能包已经存在，应直接使用已有功能包，不需要重复创建。创建 Python 脚本目录：

```bash
cd beginner_tutorials
mkdir -p scripts
```

返回工作空间，编译并验证功能包：

```bash
cd ~/Week2/code/catkin_ws
catkin_make
source devel/setup.bash
rospack find beginner_tutorials
tree -L 2 src/beginner_tutorials
```

预期返回功能包所在路径。

| 文件或目录 | 作用 |
| --- | --- |
| CMakeLists.txt | 功能包构建配置 |
| package.xml | 功能包信息及依赖 |
| scripts | Python 节点源代码 |
| src | 通常用于 C++ 源代码 |
| include | 通常用于 C++ 头文件 |

保存截图：

```bash
gnome-screenshot -f ~/Week2/imgs/13_ros_package.png
```

![ROS功能包结构](../imgs/13_ros_package.png)

#### 2.5.3 编写 HelloWorld ROS 节点

操作位置：Ubuntu 终端2。

```bash
cd ~/Week2/code/catkin_ws/src/beginner_tutorials/scripts
code .
```

操作位置：Ubuntu VSCode。创建 hello_ros.py，输入以下参考实现：

```python
#!/usr/bin/env python3

import rospy

rospy.init_node("hello_ros")
rospy.loginfo("Hello, ROS!")
rospy.spin()
```

保存文件。

| 代码 | 作用 |
| --- | --- |
| #!/usr/bin/env python3 | 指定 Python 3 解释器 |
| import rospy | 导入 ROS Python 库 |
| init_node() | 初始化节点 |
| loginfo() | 输出 ROS 日志 |
| spin() | 保持节点运行 |

Noetic 的 Python 脚本应使用 Python 3。返回 Ubuntu 终端2，添加执行权限并运行节点：

```bash
chmod +x hello_ros.py
source ~/Week2/code/catkin_ws/devel/setup.bash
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

在 hello_ros 节点保持运行时，应能够找到 /hello_ros 和 /rosout。

保存截图：

```bash
gnome-screenshot -d 5 -f ~/Week2/imgs/14_hello_ros.png
```

截图结束后，在终端2按 Ctrl + C 停止 hello_ros 节点。终端1的 roscore 保持运行。

![HelloWorld ROS节点](../imgs/14_hello_ros.png)

#### 2.5.4 理解 ROS 发布与订阅机制

| 概念 | 含义 |
| --- | --- |
| Node | 执行独立功能的 ROS 程序 |
| Topic | 节点之间传递消息的通道 |
| Message | 节点通信的数据格式 |
| Publisher | 发布消息的节点 |
| Subscriber | 接收消息的节点 |
| ROS Master | 提供节点注册及发现机制 |

本实验通过 /chatter 话题实现两个节点之间的字符串通信。

```text
talker
   |
   | 发布 String 消息
   v
/chatter
   |
   | 接收 String 消息
   v
listener
```

发布者和订阅者需要使用相互匹配的话题名称与消息类型。ROS Master 帮助发布者和订阅者发现彼此，话题数据通常直接在节点之间传输。

#### 2.5.5 编写 talker.py 发布者

操作位置：Ubuntu VSCode。在 scripts 目录中新建 talker.py，输入：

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

按 Ctrl + S 保存。

| 代码 | 含义 |
| --- | --- |
| String | ROS 字符串消息类型 |
| anonymous=True | 为节点生成唯一名称 |
| Publisher() | 创建消息发布者 |
| chatter | 话题名称 |
| queue_size=10 | 发布端异步发送队列大小 |
| Rate(10) | 设置约10 Hz循环频率 |
| is_shutdown() | 检查节点是否需要退出 |
| publish() | 发送消息 |
| loginfo() | 输出 ROS 日志 |
| sleep() | 控制循环频率 |

queue_size 用于限制等待发送的消息数量。当通信出现积压时，队列大小会影响待发送消息的缓存。rospy.loginfo() 可以将日志输出到终端，并通过 ROS 日志系统记录及发布到 /rosout。

#### 2.5.6 编写 listener.py 订阅者

操作位置：Ubuntu VSCode。在相同 scripts 目录中新建 listener.py，输入：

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

按 Ctrl + S 保存。

| 代码 | 作用 |
| --- | --- |
| callback() | 接收消息后的回调函数 |
| data.data | 获取字符串消息内容 |
| Subscriber() | 创建订阅者 |
| chatter | 订阅目标话题 |
| String | 指定消息类型 |
| callback | 指定消息处理函数 |
| spin() | 保持节点运行并接收消息 |

#### 2.5.7 添加执行权限

操作位置：Ubuntu 终端2。

```bash
cd ~/Week2/code/catkin_ws/src/beginner_tutorials/scripts
chmod +x talker.py listener.py
ls -l
```

检查文件权限中是否包含 x。如果 Python 脚本没有执行权限，rosrun 可能无法运行对应文件。

#### 2.5.8 配置 CMakeLists.txt

操作位置：Ubuntu 终端2。

```bash
code ~/Week2/code/catkin_ws/src/beginner_tutorials/CMakeLists.txt
```

在 VSCode 中打开该文件，在末尾添加：

```cmake
catkin_install_python(PROGRAMS
  scripts/talker.py
  scripts/listener.py
  DESTINATION ${CATKIN_PACKAGE_BIN_DESTINATION}
)
```

不要删除原有配置，也不要重复添加相同代码。按 Ctrl + S 保存。返回 Ubuntu 终端2，重新编译：

```bash
cd ~/Week2/code/catkin_ws
catkin_make
source devel/setup.bash
ls devel/lib/beginner_tutorials
```

预期包含 listener.py 和 talker.py。

保存 CMakeLists.txt 配置截图：

```bash
gnome-screenshot -d 5 -f ~/Week2/imgs/17_cmakelists.png
```

在5秒内切换到 VSCode，使新增配置完整显示。

![CMakeLists构建配置](../imgs/17_cmakelists.png)

#### 2.5.9 运行发布者与订阅者

本阶段需要三个终端同时运行。

| 终端 | 运行内容 |
| --- | --- |
| 终端1 | roscore |
| 终端2 | talker.py |
| 终端3 | listener.py |

如果终端1已经运行 roscore，不需要重复启动。

操作位置：Ubuntu 终端2。

```bash
source ~/Week2/code/catkin_ws/devel/setup.bash
rosrun beginner_tutorials talker.py
```

预期持续输出：

```text
[INFO] [...] hello world
```

保持终端2运行。

操作位置：Ubuntu 终端3。

```bash
source ~/Week2/code/catkin_ws/devel/setup.bash
rosrun beginner_tutorials listener.py
```

预期持续输出：

```text
[INFO] [...] I heard hello world
```

发布者每秒约发布10次消息，订阅者持续接收并输出内容。由于两个节点都需要持续运行，因此终端不断输出属于正常现象。

打开 Ubuntu 终端4，保存截图：

```bash
gnome-screenshot -d 5 -f ~/Week2/imgs/15_talker_listener.png
```

在5秒内排列好终端2和终端3，使发送和接收信息同时显示。

![Publisher和Subscriber通信](../imgs/15_talker_listener.png)

#### 2.5.10 使用 rqt_graph 查看通信关系

操作位置：Ubuntu 终端4。终端1、终端2及终端3继续运行。

```bash
source /opt/ros/noetic/setup.bash
rqt_graph &
```

打开通信可视化窗口。可以选择 Nodes only 或 Nodes/Topics (all) 模式，点击刷新按钮，观察 talker 与 listener 之间的通信关系。

预期能够看到：

```text
talker → /chatter → listener
```

rqt_graph 中的节点名称可能包含匿名节点自动生成的数字后缀。椭圆表示 ROS 节点，矩形表示话题，箭头表示消息传递方向。Nodes only 模式下，话题名称也可能直接显示于箭头上。

如果图中没有对应节点，应检查发布者和订阅者是否仍在运行。如果 rqt_graph 命令不存在，可安装 `ros-noetic-rqt-graph` 后重新运行。

保存截图：

```bash
gnome-screenshot -d 5 -f ~/Week2/imgs/16_rqt_graph.png
```

![ROS节点通信关系图](../imgs/16_rqt_graph.png)

#### 2.5.11 anonymous 节点名称冲突实验

实验目的：理解 ROS 节点名称唯一性以及 anonymous=True 的作用。

首先关闭 rqt_graph 窗口。终端1的 roscore 和终端2的 talker 保持运行。

步骤1：在终端3按 Ctrl + C，停止正在运行的 listener。

步骤2：在 VSCode 中打开 listener.py。找到：

```python
rospy.init_node("listener", anonymous=True)
```

临时修改为：

```python
rospy.init_node("listener")
```

按 Ctrl + S 保存。

步骤3：在 Ubuntu 终端3重新启动第一个 Listener：

```bash
source ~/Week2/code/catkin_ws/devel/setup.bash
rosrun beginner_tutorials listener.py
```

步骤4：在 Ubuntu 终端4启动第二个 Listener：

```bash
source ~/Week2/code/catkin_ws/devel/setup.bash
rosrun beginner_tutorials listener.py
```

观察终端3，不要手动停止第一个 Listener。正常情况下，第一个 Listener 会收到类似的关闭请求：

```text
shutdown request: [/listener]
Reason: new node registered with same name
```

第二个 Listener 继续接收消息。这是因为两个 Listener 使用了相同的完整节点名称。

如果两个终端一直同时输出，没有出现名称冲突，应检查 listener.py 是否真正删除了 anonymous=True，并且是否已经保存修改。可以在空闲终端执行：

```bash
rosnode list
```

如果出现两个带不同数字后缀的 Listener 节点，说明匿名节点机制仍在生效。实验中曾观察到两个 Listener 同时持续接收消息，需要检查匿名配置及文件保存状态。

保存节点冲突实验截图：

```bash
gnome-screenshot -d 5 -f ~/Week2/imgs/18_anonymous_test.png
```

该命令可以在已经退出 Listener 的终端3执行；如果终端3仍在运行，则使用另一空闲终端保存。提交前核对实际截图是否记录了名称冲突现象。

![ROS节点重名实验](../imgs/18_anonymous_test.png)

任务书要求的现象说明：删除 listener.py 中的 anonymous=True 后，再启动第二个同名 Listener，新的节点会替代原节点，使第一个 Listener 收到关闭请求并退出。实际观察结果应与本人实验记录核对。

步骤5：停止当前运行的 Listener，将 listener.py 恢复为：

```python
rospy.init_node("listener", anonymous=True)
```

保存文件。

步骤6：如需反向验证，重新在终端3和终端4运行 Listener。此时预期两个 Listener 可以同时接收消息，因为它们具有不同的节点名称。

验证完成后，分别停止两个 Listener，再停止 talker。保持终端1的 roscore 运行，以便继续 Turtlesim 实验。

### 2.6 任务5：Turtlesim 基础运动控制

#### 2.6.1 检查 Turtlesim 安装情况

操作位置：Ubuntu 空闲终端。

```bash
source /opt/ros/noetic/setup.bash
rospack find turtlesim
```

如果能够显示功能包路径，说明 Turtlesim 已经安装。如果没有找到功能包，执行：

```bash
sudo apt install -y ros-noetic-turtlesim
```

Turtlesim 是 ROS 提供的二维仿真工具，可以通过图形窗口观察机器人运动及控制效果。

#### 2.6.2 启动 Turtlesim

终端1继续运行 roscore。操作位置：Ubuntu 终端2。

```bash
source /opt/ros/noetic/setup.bash
rosrun turtlesim turtlesim_node
```

正常情况下会出现蓝色仿真窗口，中央显示一只小乌龟。终端2保持运行，不要关闭仿真窗口。

#### 2.6.3 键盘控制

操作位置：Ubuntu 终端3。

```bash
source /opt/ros/noetic/setup.bash
rosrun turtlesim turtle_teleop_key
```

正常情况下终端显示：

```text
Reading from keyboard
Use arrow keys to move the turtle.
```

点击终端3，使其获得键盘焦点。

| 按键 | 功能 |
| --- | --- |
| 上方向键 | 前进 |
| 下方向键 | 后退 |
| 左方向键 | 左转 |
| 右方向键 | 右转 |

应在运行 turtle_teleop_key 的终端中按方向键，而不是在图形窗口中操作。观察小乌龟移动并形成运动轨迹。

操作位置：Ubuntu 终端4。

```bash
gnome-screenshot -d 5 -f ~/Week2/imgs/19_turtlesim_keyboard.png
```

在5秒内排列好键盘控制终端及 Turtlesim 窗口。

![Turtlesim键盘控制实验](../imgs/19_turtlesim_keyboard.png)

完成后在终端3按 Ctrl + C，停止键盘控制。终端1和终端2继续运行。

#### 2.6.4 查看运动控制话题

操作位置：Ubuntu 终端3。

重置仿真并查看当前话题：

```bash
rosservice call /reset
rostopic list
```

重点检查 /turtle1/cmd_vel 和 /turtle1/pose。

| 话题 | 作用 |
| --- | --- |
| /turtle1/cmd_vel | 接收速度控制指令 |
| /turtle1/pose | 发布当前位置及朝向 |
| /turtle1/color_sensor | 发布当前位置颜色信息 |

查看速度话题信息：

```bash
rostopic info /turtle1/cmd_vel
```

预期包含：

```text
Type: geometry_msgs/Twist
Subscribers:
 * /turtlesim
```

如果此时 Publishers 显示 None，说明没有节点正在发送速度指令，并不表示程序异常。

查看消息结构：

```bash
rosmsg show geometry_msgs/Twist
```

Twist 消息包括 linear（线速度）和 angular（角速度）。对于平面移动的小乌龟，本实验重点使用 linear.x 和 angular.z。

可以使用以下命令读取一条位置消息：

```bash
rostopic echo -n 1 /turtle1/pose
```

| 字段 | 含义 |
| --- | --- |
| x | 横向位置 |
| y | 纵向位置 |
| theta | 当前朝向 |
| linear_velocity | 当前线速度 |
| angular_velocity | 当前角速度 |

该命令用于帮助理解位置反馈信息。

#### 2.6.5 使用终端控制小乌龟

操作位置：Ubuntu 终端3。

执行教师任务书提供的速度控制命令：

```bash
rostopic pub -r 2 /turtle1/cmd_vel geometry_msgs/Twist '{linear: {x: 1.0, y: 0.0, z: 0.0}, angular: {x: 0.0, y: 0.0, z: 0.0}}'
```

| 参数 | 含义 |
| --- | --- |
| rostopic pub | 发布 ROS 话题消息 |
| -r 2 | 每秒发布两次 |
| /turtle1/cmd_vel | 小乌龟速度控制话题 |
| geometry_msgs/Twist | 速度消息类型 |
| linear.x = 1.0 | 设置前进速度 |
| angular.z = 0.0 | 保持当前朝向，不主动转向 |

正常情况下，小乌龟沿直线运动。

操作位置：Ubuntu 终端4。

```bash
gnome-screenshot -d 5 -f ~/Week2/imgs/20_turtlesim_topic.png
```

确保终端速度指令及小乌龟运动轨迹清晰显示。

![终端话题速度控制](../imgs/20_turtlesim_topic.png)

截图完成后，在终端3按 Ctrl + C 停止速度发布。如果持续发布前进指令，小乌龟可能到达仿真窗口边缘。因此出现碰撞边界提示时，应首先停止速度发布，而不是重新安装 ROS。

#### 2.6.6 编写 Python 自动画圆程序

实验目的：通过 Python ROS 节点周期性发布速度指令，实现机器人自动运动控制。

操作位置：Ubuntu 终端3。确认之前的 rostopic pub 已经停止。重置小乌龟并进入功能包脚本目录：

```bash
rosservice call /reset
cd ~/Week2/code/catkin_ws/src/beginner_tutorials/scripts
code .
```

操作位置：Ubuntu VSCode。新建 draw_circle.py，输入以下程序：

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

| 代码 | 作用 |
| --- | --- |
| Twist | ROS 速度消息类型 |
| init_node() | 初始化运动控制节点 |
| Publisher() | 创建速度消息发布者 |
| /turtle1/cmd_vel | 目标速度控制话题 |
| Twist() | 创建速度消息对象 |
| linear.x | 前进线速度 |
| angular.z | 转向角速度 |
| Rate(10) | 设置发送频率 |
| publish() | 发送速度控制消息 |

运动原理：当小乌龟的线速度和角速度均为非零常量时，小乌龟会一边前进一边转向，从而形成圆形运动轨迹。理论转弯半径 R = v / ω，其中 R 为转弯半径，v 为线速度，ω 为角速度。当线速度和角速度均设置为1.0时，理论半径为1个仿真长度单位，完整一圈约需 2π 秒。本实验没有进行实际半径测量。

#### 2.6.7 运行画圆程序

操作位置：Ubuntu 终端3。

```bash
chmod +x draw_circle.py
source ~/Week2/code/catkin_ws/devel/setup.bash
rosrun beginner_tutorials draw_circle.py
```

由于该程序没有设置持续输出日志的代码，终端没有不断打印文字属于正常现象。应直接观察 Turtlesim 窗口中的运动状态。

当小乌龟形成完整圆形轨迹后，使用 Ubuntu 终端4保存截图：

```bash
gnome-screenshot -d 5 -f ~/Week2/imgs/21_turtlesim_circle.png
```

![Python节点自动绘制圆形轨迹](../imgs/21_turtlesim_circle.png)

本次实验观察到完整的圆形运动轨迹，说明 Python 节点能够通过 ROS 话题控制 Turtlesim。

#### 2.6.8 结束实验

| 操作位置 | 操作内容 |
| --- | --- |
| 终端3 | Ctrl+C，停止画圆节点 |
| 终端2 | Ctrl+C，停止 Turtlesim |
| 终端1 | Ctrl+C，停止 roscore |

先停止运动控制程序，再停止仿真程序，最后停止 ROS Master。保存截图后，不需要重新执行全部实验。

### 2.7 实验文件整理

#### 2.7.1 检查主要源文件

操作位置：Ubuntu 紫色终端。

```bash
cd ~/Week2
find code/catkin_ws/src -name "*.py"
```

ROS 功能包中应包含 hello_ros.py、talker.py、listener.py、draw_circle.py。Python 基础练习还应包含 hello.py、sum.py。

检查 ROS 脚本执行权限及 listener.py 是否恢复匿名节点配置：

```bash
ls -l code/catkin_ws/src/beginner_tutorials/scripts/
grep -n init_node code/catkin_ws/src/beginner_tutorials/scripts/listener.py
```

确认其中包含 anonymous=True。

#### 2.7.2 规范化提交目录

如果 task1 和 task2 仍然位于 Week2 根目录，执行：

```bash
cd ~/Week2
mv -n task1 task2 code/
```

如果已经完成移动，则跳过该步骤。检查：

```bash
ls
tree -L 2 code
```

最终主要目录结构：

```text
Week2/
├── code/
│   ├── README.md
│   ├── task1/
│   │   └── Linux实验文件
│   ├── task2/
│   │   ├── hello.py
│   │   └── sum.py
│   └── catkin_ws/
│       └── src/
│           └── beginner_tutorials/
│               ├── CMakeLists.txt
│               ├── package.xml
│               └── scripts/
│                   ├── hello_ros.py
│                   ├── talker.py
│                   ├── listener.py
│                   └── draw_circle.py
├── doc/
│   └── Markdown实验报告
└── imgs/
    └── 实验结果截图
```

README.md 提供实验环境、编译方式以及程序运行顺序。Catkin 的 build 和 devel 目录属于本地构建产物，不需要上传至 GitHub；工作空间 src/CMakeLists.txt 如果是指向系统安装目录的自动生成软链接，也可排除，但必须保留功能包内部的 CMakeLists.txt。从 GitHub 下载源代码后，可以使用 catkin_make 重新生成构建目录。所有命令应以实际项目所在位置为准。

#### 2.7.3 Markdown 图片路径

实验报告位于 doc 目录，截图位于 imgs 目录，因此使用以下格式引用截图：

```text
../imgs/图片文件名.png
```

其中 ../ 表示返回上一级目录，imgs 表示进入截图目录，最后一部分为图片文件名。应通过 VSCode 打开完整 Week2 工作区，再使用 Ctrl + Shift + V 预览 Markdown 文件。如果图片无法显示，首先检查图片是否存在、文件名是否匹配以及工作区是否正确打开。

## 3. 结果展示

### 3.1 Linux 基础操作

| 实验项目 | 预期及记录情况 |
| --- | --- |
| 文件创建与管理 | 可以创建、复制、移动及删除测试文件 |
| grep 搜索 | 显示关键字匹配结果及行号 |
| apt 软件安装 | 通过 dpkg 查询软件安装情况 |
| ps 进程查看 | 显示指定测试进程 |
| kill 进程终止 | 测试进程正常结束 |

实验过程截图对应01至04。通过文件管理和进程管理练习，了解了 Linux 终端中常用命令的基本使用方法。

### 3.2 Python 基础程序

hello.py 输出结果：

```text
Hello, Python!
```

sum.py 两组测试：

| 测试编号 | 第一个整数 | 第二个整数 | 预期输出 | 实际输出 |
| --- | --- | --- | --- | --- |
| 测试1 | 2 | 3 | 5 | 提交前根据实际结果填写 |
| 测试2 | -2 | 5 | 3 | 提交前根据实际结果填写 |

通过两组测试检查整数输入、类型转换和加法运算功能。

![Python求和结果](../imgs/06_python_sum.png)

### 3.3 ROS 安装及环境配置

| 验证项目 | 预期结果 |
| --- | --- |
| ROS 发行版 | noetic |
| ROS 安装目录 | /opt/ros/noetic |
| ROS Master | 正常启动 |
| rosnode list | 显示节点列表 |
| ROS 环境变量 | 能够加载 Noetic 环境 |

![roscore启动验证](../imgs/10_roscore.png)

### 3.4 Catkin 工作空间及节点通信

Catkin 工作空间中包含 src、build 和 devel 目录。beginner_tutorials 功能包用于存放本次编写的 ROS Python 节点。

| 项目 | 结果或验证目标 |
| --- | --- |
| talker | 发布 hello world |
| listener | 接收并输出 hello world |
| 通信话题 | /chatter |
| 消息类型 | std_msgs/String |
| 程序设定频率 | 10 Hz |
| CMakeLists.txt | 配置 Python 节点构建 |
| rqt_graph | 展示节点及话题关系 |

![发布者与订阅者运行](../imgs/15_talker_listener.png)

![通信可视化结果](../imgs/16_rqt_graph.png)

anonymous=True 用于为节点名称添加唯一后缀。删除该参数后，如果两个节点以相同的完整名称注册，先启动的节点将收到关闭请求。该现象的实际观察记录需结合本人截图确认。

### 3.5 Turtlesim 运动控制

| 控制方式 | 使用工具 | 运动结果 |
| --- | --- | --- |
| 键盘控制 | turtle_teleop_key | 根据方向键移动 |
| 终端话题控制 | rostopic pub | 根据速度指令移动 |
| Python 程序控制 | draw_circle.py | 形成圆形运动轨迹 |

速度话题完整名称：

```text
/turtle1/cmd_vel
```

消息类型：

```text
geometry_msgs/Twist
```

画圆程序通过同时设置非零线速度和角速度，使小乌龟持续前进并转向。最终观察到完整圆形轨迹。

![Turtlesim自动画圆最终结果](../imgs/21_turtlesim_circle.png)

### 3.6 实验截图索引

| 编号 | 文件名 | 实验内容 |
| --- | --- | --- |
| 01 | 01_linux_files.png | 文件管理 |
| 02 | 02_linux_grep.png | 关键字搜索 |
| 03 | 03_linux_apt.png | 软件包安装 |
| 04 | 04_linux_process.png | 进程管理 |
| 05 | 05_python_hello.png | Python问候语 |
| 06 | 06_python_sum.png | Python整数求和 |
| 07 | 07_ros_install.png | ROS安装 |
| 08 | 08_rosdep.png | rosdep配置 |
| 09 | 09_ros_environment.png | ROS环境变量 |
| 10 | 10_roscore.png | ROS Master |
| 11 | 11_rosnode.png | 节点列表 |
| 12 | 12_catkin_workspace.png | Catkin工作空间 |
| 13 | 13_ros_package.png | ROS功能包 |
| 14 | 14_hello_ros.png | HelloWorld节点 |
| 15 | 15_talker_listener.png | 发布与订阅 |
| 16 | 16_rqt_graph.png | 通信关系图 |
| 17 | 17_cmakelists.png | CMake配置 |
| 18 | 18_anonymous_test.png | 节点名称冲突 |
| 19 | 19_turtlesim_keyboard.png | 键盘运动控制 |
| 20 | 20_turtlesim_topic.png | 速度话题控制 |
| 21 | 21_turtlesim_circle.png | 自动画圆 |

以上为本报告使用的截图命名及组织方案，提交前应确认各截图均为本人实验结果。

## 4. 感悟心得

### 4.1 实验收获

通过本周实验，我进一步熟悉了 Ubuntu 终端的基本操作，并理解了 Linux 文件路径、软件包管理、进程管理以及环境变量在开发过程中的作用。

在 Python 基础编程中，我认识到程序编写、文件保存和终端执行是相互关联但又独立的步骤。在 ROS 实验中，我学习了如何创建工作空间和功能包，理解了发布者、订阅者、话题及消息之间的关系。

通过 Turtlesim 实验，我发现机器人控制不仅可以通过键盘完成，还可以通过终端发布消息或编写程序实现自动运动。这使我对机器人软件系统中的通信机制和控制流程有了更加直观的认识。

### 4.2 实验问题及解决方法

#### 问题1：Python 程序执行后没有输出

现象：执行 python3 sum.py 后，程序直接结束，没有出现输入提示。随后输入数字2时，终端出现 `2: command not found`。

原因分析：通过 cat sum.py 检查发现，磁盘中的文件没有有效程序内容。可能是在编辑器中编写代码后没有正确保存。

解决方法：重新打开文件，补充完整程序，按 Ctrl + S 保存，并通过 cat 检查文件内容后重新运行。

经验：执行程序前应确认文件已经保存。终端提示符与程序输入提示具有不同含义。

#### 问题2：ROS 终端持续输出

现象：运行 talker.py 和 listener.py 后，终端持续输出 hello world 及 I heard hello world，没有返回 Bash 提示符。

原因分析：发布者设置了持续运行的循环，订阅者使用 rospy.spin() 保持运行，因此这属于正常现象。

解决方法：使用多个独立终端分别运行 roscore、talker 和 listener，在空闲终端执行检查及截图命令。需要停止时，在对应终端按 Ctrl + C。

经验：不能将所有持续运行的程序都判断为卡死，应根据程序的设计目的判断运行状态。

#### 问题3：Listener 节点名称冲突实验

现象：启动第二个 Listener 时，第一个 Listener 没有停止，两个 Listener 同时持续输出。

原因分析：如果仍然设置 anonymous=True，两个节点将获得不同名称，因此不会发生重名冲突；也需要检查修改后的文件是否已保存。

解决方法：检查 listener.py 中的 init_node() 配置，保存文件后重新启动节点，并通过 rosnode list 检查实际节点名称。完成冲突实验后恢复 anonymous=True。最终是否出现预期关闭请求需根据本人实验记录确认。

经验：ROS 节点名称是系统中的重要标识。相同程序文件可以创建不同节点，但完整节点名称不能发生冲突。

#### 问题4：自动控制程序没有持续打印日志

现象：运行 draw_circle.py 后，终端可能没有持续输出文字。

原因分析：该程序主要负责向速度话题发送消息，没有设置每次循环输出日志。

解决方法：通过 Turtlesim 窗口中的运动轨迹判断控制结果，而不是仅依赖终端文字输出。必要时可以通过 rostopic echo 检查速度消息。最终观察到小乌龟形成圆形轨迹。

经验：判断程序是否正常运行，需要结合程序功能、通信状态及实际输出结果。

### 4.3 关键知识总结

| 知识点 | 理解 |
| --- | --- |
| Linux | 提供机器人软件运行与管理环境 |
| Python | 用于编写 ROS 节点及控制程序 |
| ROS Master | 提供节点注册及发现机制 |
| Node | 执行独立功能的 ROS 程序 |
| Publisher | 发布消息 |
| Subscriber | 接收消息 |
| Topic | 消息传递通道 |
| Message | 规定节点通信的数据格式 |
| Catkin | ROS1 功能包构建系统 |
| Workspace | 组织及构建 ROS 功能包的工作空间 |
| source | 将配置加载至当前 Shell |
| Overlay | 将自建工作空间叠加到已有 ROS 环境 |
| Launch | 通过配置文件集中启动 ROS 节点 |
| Namespace | 对节点及话题名称进行分类和隔离 |
| Remap | 修改节点使用的名称或话题映射 |
| rqt_graph | 查看节点及话题通信关系 |
| Twist | 描述线速度与角速度的消息类型 |

通过本周实验，我理解了机器人系统可以由多个具有独立功能的节点组成，各节点通过统一的消息格式及话题进行通信。Launch、Namespace 和 Remap 在本报告中仅作为课程知识概念介绍，不涉及多乌龟实操。

### 4.4 后续学习计划

1. 继续熟悉 Linux 常用命令。
2. 提高独立编写 Python 程序的能力。
3. 熟悉 ROS 工作空间及功能包结构。
4. 加深对 ROS 节点通信和消息类型的理解。
5. 根据后续课程安排学习机器人传感器、定位及运动控制。

### 4.5 待解决问题

- 提高独立分析终端报错的能力。
- 更加熟练地使用 ROS 常用命令。
- 深入理解节点之间的消息传输过程。
- 提高独立编写和调试机器人控制节点的能力。
- 进一步验证源代码在重新构建工作空间后的运行情况。

### 4.6 参考资料

1. 教师提供的 Week2 任务书。
2. ROS 官方教程：https://wiki.ros.org/ROS/Tutorials
3. ROS Noetic 安装参考：https://wiki.ros.org/noetic/Installation/Ubuntu
4. ROS 软件源配置项目：https://github.com/ros-infrastructure/ros-apt-source
5. Python 官方教程：https://docs.python.org/zh-cn/3/tutorial/

本周实验涵盖 Linux 基础操作、Python 编程、ROS 开发环境配置、节点通信及 Turtlesim 自动控制，为后续机器人项目开发建立基础。

# Catkin generated files
code/catkin_ws/build/
code/catkin_ws/devel/
code/catkin_ws/install/
code/catkin_ws/.catkin_workspace
code/catkin_ws/src/CMakeLists.txt

# Python cache
__pycache__/
*.pyc

# IDE configuration
.vscode/

# System files
.DS_Store

# Logs
*.log