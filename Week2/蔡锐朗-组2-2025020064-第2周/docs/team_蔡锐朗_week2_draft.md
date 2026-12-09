**GitHub 作业目录：** [本人 Week 2 作业目录](https://github.com/leimengzhao260-dotcom/BIUH-Group2-RTABMap/tree/main/Week2/%E8%94%A1%E9%94%90%E6%9C%97-%E7%BB%842-2025020064-%E7%AC%AC2%E5%91%A8)

# Week2 实验报告：Linux 基础、Python 开发环境、ROS1 Noetic 安装与 Turtlesim 入门

> 课程：Week2 任务
> 姓名：蔡锐朗
> 团队：2组
> 日期：2026-12-05
> 仓库地址：https://github.com/LucasCai393/work_2025020064

---

## 一、实验目的

本周实验围绕 Linux 基础操作、Python 3 开发环境、ROS1 Noetic 安装与入门、catkin 工作空间与功能包、发布者/订阅者通信、Turtlesim 仿真控制以及 launch 文件入门展开。通过完成任务 1—5，达到以下目标：

1. 掌握 Linux 常用文件、权限、进程和软件安装命令；
2. 能检查 Python 3 环境并运行简单 Python 脚本；
3. 完成 ROS1 Noetic 安装验证，理解 ROS 基础结构；
4. 创建工作空间与功能包，编写 HelloWorld、talker、listener 节点；
5. 运行并控制 turtlesim，通过话题发送速度指令并用 Python 程序画圆；
6. 了解 launch 文件、命名空间与话题重映射的基本用途。

---

## 二、实验环境

| 项目 | 内容 |
|---|---|
| 操作系统 | Ubuntu 20.04 |
| Python | Python 3.8.10（`python3 --version` 实测） |
| ROS 版本 | ROS1 Noetic |
| 工作空间 | `~/catkin_ws` |
| 功能包 | `beginner_tutorials` |
| 终端 | Ubuntu Terminal |
| 截图工具 | Ubuntu 系统截图工具 |
| 图文存放 | 截图统一存放于本仓库 `蔡锐朗_组2_2025020064_第2周/imgs/` 目录 |

---

## 三、任务完成情况总览

| 任务 | 内容 | 状态 |
|---|---|---|
| 任务 1 | Linux 基础命令练习 | 已完成（1-1 至 1-4） |
| 任务 2 | Python 基础编程练习 | 已完成（2-1 至 2-3） |
| 任务 3 | ROS1 安装验证 | 已完成（3-1 至 3-4） |
| 任务 4 | catkin 工作空间与功能包 | 已完成（4-1 至 4-4） |
| 任务 5 | Turtlesim 小乌龟基础 | 已完成（5-1 至 5-3） |
| 附加题 | 多乌龟 launch + rqt_graph | 选做，未完成 |

---

## 四、任务 1：Linux 基础命令练习

### 任务 1-1：Linux 文件创建、移动与删除

**实验目的**：练习 `mkdir`、`touch`、`ls -l`、`mv`、`rm`、`rmdir` 等常用文件与目录操作命令，观察文件状态变化，并通过命令的报错信息理解其使用约束。

**操作过程**：

**（1）创建实验目录并进入**

```bash
cd ~/Desktop
mkdir task1
cd task1
```

执行 `mkdir task1` 后，桌面上出现名为 `task1` 的文件夹；`cd task1` 进入该目录后，终端提示符由 `lenovo@ubuntu:~/Desktop$` 变为 `lenovo@ubuntu:~/Desktop/task1$`。

![使用 mkdir 在桌面创建 task1 目录](../imgs/task1_01_mkdir.png)

**（2）创建文件并查看属性**

```bash
touch A_01.txt
ls -l
```

`touch` 用于新建空文件（文件已存在时则更新其时间戳）。`ls -l` 输出的内容为：

```text
-rw-rw-r-- 1 lenovo lenovo 0 Dec  5 01:13 A_01.txt
```

其中首字符 `-` 表示这是普通文件（目录则为 `d`），`rw-rw-r--` 表示所有者、所属组和其他用户的读/写/执行权限，`0` 表示文件大小为 0 字节，说明 `touch` 只创建了空文件。

![touch 创建 A_01.txt 并使用 ls -l 查看文件属性](../imgs/task1_02_touch.png)

在文件管理器中打开 `task1` 目录，也能看到刚刚创建的 `A_01.txt`，说明命令行的操作结果与图形界面完全一致。

![文件管理器中查看 task1 目录下的 A_01.txt](../imgs/task1_03_filemanager.png)

`ls -l` 的完整输出与文件属性如下：

![ls -l 显示文件权限、大小和修改时间](../imgs/task1_04_ls_l.png)

**（3）创建子目录并移动文件**

先创建子目录：

```bash
mkdir subfile
```

![使用 mkdir 创建 subfile 子目录](../imgs/task1_05_mkdir_subfile.png)

文件管理器中同样可以看到新建的 `subfile` 文件夹与 `A_01.txt` 并存：

![文件管理器中查看 task1 目录下的 subfile 与 A_01.txt](../imgs/task1_06_filemanager_subfile.png)

接下来执行移动操作：

```bash
mv task1.txt subfile/
mv A_01.txt subfile/
ls -l
ls -l subfile
```

第一次 `mv task1.txt subfile/` 时，终端报错：

```text
mv: cannot stat 'task1.txt': No such file or directory
```

原因是实际创建的文件名为 `A_01.txt`，`task1.txt` 并不存在，属于文件名写错。改用正确的文件名 `mv A_01.txt subfile/` 后命令执行成功，没有输出（Linux 中“没有输出”通常就代表执行成功）。

![mv 移动文件：先因文件名错误报错，后使用正确文件名成功](../imgs/task1_07_mv.png)

移动后再次查看：

```text
drwxrwxr-x 2 lenovo lenovo 4096 Dec  5 01:19 subfile      # ls -l 的结果
-rw-rw-r-- 1 lenovo lenovo    0 Dec  5 01:13 A_01.txt     # ls -l subfile 的结果
```

可见 `task1` 目录下只剩 `subfile` 子目录，而 `A_01.txt` 已经出现在 `subfile` 内部，说明 `mv` 对文件执行的是“移动”而不是“复制”。

![ls -l 与 ls -l subfile 验证文件已被移动到子目录](../imgs/task1_08_ls_after_mv.png)

**（4）删除文件与目录**

```bash
cd ~/Week2/task1
mkdir demo
echo "hello linux" > demo/a.txt
ls -l demo
rm demo/b.txt
rmdir demo
ls
```

- `echo "hello linux" > demo/a.txt` 利用输出重定向把字符串写入文件，`ls -l demo` 显示 `a.txt` 大小为 12 字节，说明写入成功；
- `rm demo/b.txt` 报错 `rm: cannot remove 'demo/b.txt': No such file or directory`，因为目录中只有 `a.txt`；
- `rmdir demo` 报错 `rmdir: failed to remove 'demo': Directory not empty`，因为 `rmdir` 只能删除**空目录**，而 `demo` 中还有 `a.txt`。

![删除操作演示：rm 删除不存在的文件、rmdir 删除非空目录均报错](../imgs/task1_09_rm_rmdir.png)

正确的删除顺序是先删文件再删空目录，或直接递归删除：

```bash
rm demo/a.txt
rmdir demo
# 或者一步完成
rm -r demo
```

**小结**：`mkdir` 建目录、`touch` 建空文件、`mv` 移动/改名、`rm` 删文件、`rmdir` 删空目录；删除前应先用 `ls` 确认路径和文件名，删除目录时要注意“目录非空”这一限制。

### 任务 1-2：使用 grep -rn 在文件内容中搜索关键字

**实验目的**：掌握 `grep` 的递归搜索与行号显示功能，理解 `-r`、`-n` 两个选项的作用。

**操作过程**：

先在 `~/Week2/task1` 下准备测试目录和文本文件：

```bash
mkdir -p grep_test/subdir
cat > grep_test/note.txt <<'EOF'
Ros is a robot system.
Turtlesim is a ROS package.
Linux command practice.
EOF
cat grep_test/note.txt
```

`cat` 用于把文件内容打印到终端，用于确认文件写入正确。随后执行递归搜索：

```bash
grep -rn "ROS" grep_test
```

输出形式为：

```text
grep_test/note.txt:1:Ros is a robot system.Turtlesim is a ROS package. Linux command practice.
```

![使用 grep -rn "ROS" 在 grep_test 目录中递归搜索关键字](../imgs/task1_10_grep_rn.png)

**选项作用说明**：

| 选项 | 含义 | 在本例中的效果 |
|---|---|---|
| `-r` | 递归（recursive）搜索，进入目录及其所有子目录逐个文件查找 | `grep` 会扫描整个 `grep_test` 目录（包括 `subdir`），而不只是当前目录下的文件 |
| `-n` | 显示匹配内容所在的行号（line number） | 输出中的 `:1:` 即为行号，表示该内容位于 `note.txt` 第 1 行 |

输出的整体格式为 **`文件路径:行号:匹配到的整行内容`**：`grep_test/note.txt` 是文件路径，`1` 是行号，后面是包含关键字的那一整行。若不加 `-n`，则只会输出 `文件名:内容`，无法直接定位到具体行；若不加 `-r` 而去搜索一个目录，`grep` 会提示 `Is a directory`，必须加 `-r` 才能进入目录内部查找。

此外，`grep` 默认**区分大小写**，所以搜索 `"ROS"` 时，只有大写形式的 `ROS` 会被匹配，`Ros` 不会命中；若需忽略大小写可加 `-i` 选项。日常排查代码或日志时，`grep -rn "关键字" 目录` 是最常用的组合之一。

### 任务 1-3：使用 apt 安装软件并用 dpkg 验证

**实验目的**：掌握 `apt` 安装软件包的流程，并学会用 `dpkg -l | grep` 验证软件是否真正安装成功。

**操作过程**：

**（1）第一次安装失败（网络问题）**

```bash
sudo apt install cowsay
```

终端连续出现 `Err:1 http://us.archive.ubuntu.com/ubuntu focal/universe ... Temporary failure resolving 'ubuntu-mirror-1.ps6.canonical.com'`、`Could not connect to ubuntu-mirror-1.ps6.canonical.com:80 (113: No route to host)` 以及 `E: Failed to fetch ...`、`E: Unable to fetch some archives` 等错误，最后一条命令

```bash
dpkg -l | grep cowsay
```

没有任何输出，说明 `cowsay` 并未安装成功。

![apt 安装 cowsay 失败：域名解析失败、无法连接软件源](../imgs/task1_11_apt_fail.png)

分析：报错关键词是 `Temporary failure resolving` 和 `No route to host`，属于**域名解析/网络连接**问题，而不是软件包不存在。因此先排查虚拟机网络：

```bash
ping -c 4 www.baidu.com
```

结果为 `4 packets transmitted, 4 received, 0% packet loss`，说明虚拟机可以正常上网，问题出在 Ubuntu 默认软件源（`us.archive.ubuntu.com`）的解析与访问上。

**（2）重新安装并验证**

网络确认正常后，改为安装体积更小的 `tree` 命令：

```bash
sudo apt update
sudo apt install -y tree
```

安装过程依次完成 `Reading package lists`、`Building dependency tree`、`The following NEW packages will be installed: tree`、`Unpacking tree`、`Setting up tree`，最后回到命令提示符，说明安装成功。

![ping 测试网络正常后，使用 apt install -y tree 成功安装](../imgs/task1_12_apt_tree.png)

用 `dpkg` 验证：

```bash
dpkg -l | grep tree
```

输出中包含：

```text
ii  tree   1.8.0-1   amd64   displays an indented directory tree, in color
```

![使用 dpkg -l | grep tree 验证 tree 已安装](../imgs/task1_13_dpkg_verify.png)

**验证方法说明**：`dpkg -l` 列出系统中所有已安装的 deb 包；配合 `grep` 过滤包名即可确认是否装上。每行第一列的两位状态码含义为：第一位 `i` 表示期望状态是“安装”，第二位 `i` 表示当前状态是“已安装且配置完成”，所以看到 `ii` 就说明该软件已正确安装；如果是 `rc` 则表示已卸载但残留配置文件。

随后直接运行 `tree`，输出 `0 directories, 0 files`，说明命令可以正常使用（当前 `~/Desktop` 目录下确实没有子目录和文件）。

### 任务 1-4：使用 ps 与 kill 查看并终止进程

**实验目的**：掌握查看进程信息与终止进程的方法，理解后台运行、PID 与信号的关系。

**操作过程**：

**（1）让进程在后台运行**

```bash
sleep 600 &
```

`sleep 600` 表示休眠 600 秒，末尾的 `&` 让它在后台运行。终端立即返回并输出：

```text
[1] 4226
```

其中 `[1]` 是作业号（job number），`4226` 是该进程的 PID（进程号）。以后台方式启动可以避免终端被长时间占用。

**（2）查看进程**

```bash
ps -ef | grep sleep | grep -v grep
```

输出为：

```text
lenovo   4226   2755   0 04:03 pts/0   00:00:00 sleep 600
```

![使用 ps -ef | grep sleep 查看后台 sleep 进程](../imgs/task1_14_ps.png)

各列含义依次为：`UID`（用户名，lenovo）、`PID`（进程号，4226）、`PPID`（父进程号，2755）、`C`（CPU 占用率）、`STIME`（启动时间）、`TTY`（所在终端）、`TIME`（累计 CPU 时间）、`CMD`（启动命令）。管道中的 `grep -v grep` 用于**排除 grep 命令自身**，否则搜索结果里会多出一行 `grep sleep` 的进程，干扰观察。若不加 `grep -v grep`，可以看到多出来的一行正是当前正在执行的 `grep` 进程。

**（3）终止进程**

```bash
kill 4226
```

`kill` 默认发送 `SIGTERM`（15 号信号），请求进程正常退出。执行后 shell 输出：

```text
[1]+  Terminated              sleep 600
```

表示作业号为 1 的后台进程已被终止。再次执行 `ps -ef | grep sleep | grep -v grep`，没有任何输出，说明该进程已经不存在。

![使用 kill 4226 终止进程后，ps 查询已无该进程](../imgs/task1_15_kill.png)

**小结**：`&` 让命令在后台运行，`ps -ef` 查看全部进程的详细信息，`grep` 用于筛选目标进程，`grep -v grep` 排除自身干扰，`kill PID` 终止指定进程；若进程不响应 `SIGTERM`，可进一步使用 `kill -9 PID` 强制结束。

### 任务 1-5：任务 1 遇到的问题与小结

**遇到的问题**：

1. **路径切换错误**：在 `~/Desktop/task1` 目录中再次执行 `cd task1`，终端连续报 `bash: cd: task1: No such file or directory`。原因是当前已在 `task1` 内部，相对路径 `task1` 会继续向下查找并不存在的子目录。解决方法是用 `cd ~` 回到主目录，再用 `mkdir -p Week2/task1` 重新建立并进入目标路径，或用 `pwd` 先确认当前位置。
2. **`mv` 报 `cannot stat`**：要移动的文件名写成 `task1.txt`，与实际文件名 `A_01.txt` 不一致。用 `ls` 确认文件名后重新执行即可。
3. **`rmdir` 删不掉目录**：报 `Directory not empty`，因为目录内还有 `a.txt`。需先 `rm` 文件再 `rmdir`，或直接 `rm -r`。
4. **`apt` 安装失败**：报 `Temporary failure resolving`，属于软件源域名解析问题；先用 `ping` 确认网络，再重试或更换镜像源即可。

**命令小结**：

| 命令 | 作用 | 本次实验中的用途 |
|---|---|---|
| `mkdir` | 创建目录（`-p` 可递归创建） | 创建 `task1`、`subfile`、`demo`、`grep_test/subdir` |
| `touch` | 创建空文件 / 更新时间戳 | 创建 `A_01.txt` |
| `ls -l` | 以长格式查看目录内容 | 查看文件权限、大小、时间，验证移动结果 |
| `mv` | 移动或重命名文件 | 把 `A_01.txt` 移入 `subfile/` |
| `rm` | 删除文件（`-r` 递归删除目录） | 删除文件、理解“文件不存在”的报错 |
| `rmdir` | 删除空目录 | 理解“目录非空不可删”的报错 |
| `grep -rn` | 递归搜索并显示行号 | 在 `grep_test` 中搜索关键字 `ROS` |
| `apt install` | 安装软件包 | 安装 `tree`（`cowsay` 因网络失败） |
| `dpkg -l \| grep` | 查看并过滤已安装软件包 | 验证 `tree` 安装成功 |
| `ps -ef` | 查看全部进程详细信息 | 查看后台 `sleep` 进程 |
| `kill` | 向进程发送信号（默认 TERM） | 终止 PID 为 4226 的 `sleep` 进程 |
| `ping` | 测试网络连通性 | 排查 `apt` 失败原因 |

---

## 五、任务 2：Python 基础编程练习

**实验目的**：检查 Ubuntu 自带的 Python 3 版本，在 `~/Week2` 下新建 `task2` 目录保存脚本，练习 `print()` 输出、`input()` 输入与 `int()` 类型转换，并能在终端运行自己编写的 `.py` 文件。

### 任务 2-1：检查 Python 3 版本并创建 task2 目录

在终端中先确认 Python 3 是否可用：

```bash
python3 --version
```

输出为 `Python 3.8.10`，说明 Ubuntu 20.04 已预装 Python 3，可以直接编写并运行脚本；任务要求只使用 Python 内置功能，因此不需要安装任何第三方库。

随后按照任务要求在 `~/Week2` 下建立 `task2` 文件夹：

```bash
cd Week2
mkdir -p ~/Week2/task2
cd ~/Week2/task2
```

![python3 版本检查、创建 task2 目录并首次运行 hello.py](../imgs/task2_02_hello_run.png)

从截图中可以看到，第一次创建时把目录名误写成了 `--task2`，紧接着执行 `cd ~/Week2/task2` 时报 `bash: cd: /home/lenovo/Week2/task2: No such file or directory`；改用 `mkdir -p ~/Week2/task2` 重新创建后，`cd ~/Week2/task2` 正常进入，提示符变为 `lenovo@ubuntu:~/Week2/task2$`。

### 任务 2-2：编写并运行 hello.py

在 `task2` 目录中用 `nano` 新建并编辑 `hello.py`：

```bash
nano hello.py
```

编辑器中输入的内容为：

```python
print("Hello world")
```

按 `Ctrl+O` 保存（回车确认文件名）、`Ctrl+X` 退出后，执行：

```bash
python3 hello.py
```

终端输出：

```text
Hello world
```

运行结果同样可以在任务 2-1 的截图中看到（`python3 hello.py` 之后打印 `Hello world`，随后回到提示符）。

![使用 nano 编辑 hello.py，内容为 print("Hello world")](../imgs/task2_01_nano_hello.png)

**说明**：`print()` 是 Python 的内置输出函数，括号内的字符串会被原样打印到终端。任务书中的示例文案为 `Hello, Python!`，本次脚本中写的是 `Hello world`，两者只是字符串内容不同，`print()` 的用法与验证目的完全一致；若需与任务书文字严格一致，把引号内的内容改为 `Hello, Python!` 后重新运行即可。

### 任务 2-3：编写并运行 sum.py

同样用 `nano` 新建 `sum.py`：

```bash
nano sum.py
```

脚本内容为：

```python
first = int(input("Please send the first number:"))
second = int(input("Please send the second number:"))
total = first + second
print("The total is:", total)
```

**代码说明**：

1. `input("...")` 会先打印提示语，再等待键盘输入，其**返回值始终是字符串**；
2. `int(...)` 把输入的字符串转换为整数，这样才能参与算术运算；
3. `first + second` 完成两数相加，`print("The total is:", total)` 先输出提示文字再输出结果（逗号会自动补一个空格）。

运行脚本：

```bash
python3 sum.py
```

**第一次运行**：依次输入 `2` 和 `3`，实际输出为：

```text
Please send the first number:2
Please send the second number:3
The total is: 5
```

![运行 sum.py，依次输入 2 和 3，输出 The total is: 5](../imgs/task2_03_sum_2_3.png)

**第二次运行**：再次执行 `python3 sum.py`，依次输入 `-2` 和 `5`：

```text
Please send the first number:-2
Please send the second number:5
The total is: 3
```

![再次运行 sum.py，依次输入 -2 和 5，输出 The total is: 3](../imgs/task2_04_sum_-2_5.png)

两次运行的输入与输出汇总如下：

| 运行次数 | 第一个数 | 第二个数 | 实际输出 |
|---|---|---|---|
| 第一次 | 2 | 3 | `The total is: 5` |
| 第二次 | -2 | 5 | `The total is: 3` |

两组结果均与预期一致，说明 `input()` 读取、`int()` 转换与加法运算都正确；`int()` 也能正确处理负数，因此第二次输入 `-2` 时结果为 `3`。

### 任务 2-4：任务 2 遇到的问题与小结

**遇到的问题**：

1. **目录名误写成 `--task2`**：执行 `mkdir -p --task2` 后再 `cd ~/Week2/task2` 报 `No such file or directory`。原因是目录名多了两个连字符，实际路径与目标路径不一致；用 `mkdir -p ~/Week2/task2` 重新创建后恢复正常。可用 `ls ~/Week2` 核对目录名。
2. **`input()` 的结果不能直接相加**：`input()` 返回字符串，若直接执行 `"2" + "3"` 会得到 `"23"` 而不是 `5`，必须先经过 `int()` 转换。
3. **`nano` 的保存与退出**：`Ctrl+O` 写入文件（回车确认文件名），`Ctrl+X` 退出；未保存就运行脚本会得到旧内容或空文件。

**小结**：本任务完成了 Python 3 环境检查、`task2` 目录创建以及 `hello.py`、`sum.py` 两个脚本的编写与运行，掌握了 `print()` 输出、`input()` 输入、`int()` 类型转换和 `python3 文件名.py` 的运行方式。

---

## 六、任务 3：ROS1 安装验证

**实验目的**：验证 ROS1 Noetic 已正确安装并可正常运行，掌握 `roscore`、`rosnode list` 的基本用法，能够查看并解释 ROS 的关键环境变量。

### 任务 3-1：检查虚拟机网络接口

启动 ROS 之前，先用 `ip addr` 查看虚拟机的网络接口状态，确认网卡工作正常：

```bash
ip addr
```

输出中包含两个接口：

- `1: lo`：本地回环接口，地址为 `inet 127.0.0.1/8`，状态为 `<LOOPBACK,UP,LOWER_UP>`；
- `2: ens33`：VMware 虚拟网卡，状态为 `<BROADCAST,MULTICAST,UP,LOWER_UP>`、`state UP`，`mtu 1500`，MAC 地址为 `00:0c:29:33:45:b0`。

![使用 ip addr 查看 lo 与 ens33 网络接口状态](../imgs/task3_01_ip_addr.png)

`UP` 与 `LOWER_UP` 表示网卡已启用且链路连通。ROS 的 master 与各节点默认通过本机回环地址（127.0.0.1）或主机名通信，因此 `lo` 接口必须处于开启状态；`ens33` 正常则保证虚拟机可以访问外部软件源。

### 任务 3-2：启动 roscore

新开一个终端，执行：

```bash
roscore
```

启动过程中终端依次输出：

```text
started roslaunch server http://ubuntu:36761/
ros_comm version 1.17.4

SUMMARY
========

PARAMETERS
 * /rosdistro: noetic
 * /rosversion: 1.17.4

NODES

auto-starting new master
process[master]: started with pid [26478]
ROS_MASTER_URI=http://ubuntu:11311/

setting /run_id to 160b3c30-f0b1-11f1-9064-058379050aa4
process[rosout-1]: started with pid [26488]
started core service [/rosout]
```

**输出解读**：

- `started roslaunch server http://ubuntu:36761/`：roslaunch 服务已启动，`36761` 是本次运行随机分配的端口；
- `SUMMARY → PARAMETERS` 中的 `/rosdistro: noetic`、`/rosversion: 1.17.4`：说明当前运行的正是 ROS Noetic 版本，且 ros_comm 版本为 1.17.4；
- `auto-starting new master` 与 `process[master]: started with pid [26478]`：自动启动了 ROS master，进程号为 26478；
- `ROS_MASTER_URI=http://ubuntu:11311/`：master 的访问地址，`11311` 是 ROS 的默认端口；
- `process[rosout-1]: started with pid [26488]` 与 `started core service [/rosout]`：日志节点 rosout 已启动，核心服务就绪。

出现 `started core service [/rosout]` 后，终端会停在此处不再返回提示符，这是正常现象，表示 roscore 正在前台持续运行；需要退出时按 `Ctrl+C`。

![roscore 启动成功，显示 ROS_MASTER_URI、master 与 rosout 核心服务](../imgs/task3_02_roscore.png)

### 任务 3-3：使用 rosnode list 查看节点

**保持 roscore 所在终端不关闭**，另开一个终端执行：

```bash
rosnode list
```

输出为：

```text
/rosout
```

![使用 rosnode list 查看当前节点，结果为 /rosout](../imgs/task3_03_rosnode_list.png)

`rosnode list` 会列出所有已向 master 注册的节点。此时仅启动了 roscore，没有运行其他功能包，因此列表中只有 `/rosout` 一个节点，它负责收集并发布系统的日志信息。

该命令能够正常返回结果，说明新开的终端已正确连接到 master（`ROS_MASTER_URI` 生效），ROS 的节点注册与通信链路工作正常。若 roscore 未启动，`rosnode list` 会提示 `ERROR: Unable to communicate with master!`。

### 任务 3-4：查看 ROS 环境变量

在同一终端中查看 ROS 发行版环境变量：

```bash
echo $ROS_DISTRO
```

输出为：

```text
noetic
```

![使用 echo $ROS_DISTRO 确认 ROS 发行版为 noetic](../imgs/task3_04_env.png)

`ROS_DISTRO` 记录当前 ROS 发行版名称，其值为 `noetic`，说明系统加载的是 ROS Noetic 环境。该变量由 `/opt/ros/noetic/setup.bash` 设置，如果新开终端后 `roscore`、`rosnode` 等命令提示“找不到命令”，通常就是没有执行 `source`。可在 `~/.bashrc` 末尾加入：

```bash
source /opt/ros/noetic/setup.bash
```

这样每个新终端都会自动加载 ROS 环境。与 ROS 相关的另外两个重要变量是 `ROS_MASTER_URI`（master 地址，默认 `http://localhost:11311`）和 `ROS_PACKAGE_PATH`（功能包搜索路径），可用 `printenv | grep ROS` 一次性查看。

### 任务 3-5：任务 3 小结

| 验证项 | 使用的命令 | 实际结果 |
|---|---|---|
| 网络接口 | `ip addr` | `lo`（127.0.0.1）与 `ens33` 均处于 `UP` 状态 |
| ROS 启动 | `roscore` | ros_comm 1.17.4，`/rosdistro: noetic`，master（PID 26478）与 rosout（PID 26488）启动成功 |
| 节点列表 | `rosnode list` | `/rosout` |
| 发行版变量 | `echo $ROS_DISTRO` | `noetic` |

四项结果均符合预期，说明 ROS1 Noetic 安装完整、环境变量配置正确，master 与节点之间的通信正常，为后续任务 4 的工作空间与功能包操作做好了准备。

---

## 七、任务 4：catkin 工作空间与功能包

**实验目的**：掌握 catkin 工作空间的创建与编译流程，学会用 `catkin_create_pkg` 创建功能包并理解 `src`、`include`、`scripts` 等目录的分工；编写 Python 版 HelloWorld 节点，以及基于 `chatter` 话题的发布者 talker 与订阅者 listener，理解 ROS 的节点、话题与消息通信机制。

### 任务 4-1：创建 catkin 工作空间并编译

创建工作空间并执行首次编译：

```bash
mkdir -p ~/Desktop/catkin_ws/src
cd ~/Desktop/catkin_ws
catkin_make
```

`catkin_make` 第一次运行时会自动创建 `build`、`devel` 目录，并在 `src` 下生成指向 `/opt/ros/noetic/share/catkin/cmake/toplevel.cmake` 的符号链接（输出中的 `Creating symlink ".../src/CMakeLists.txt" pointing to ".../toplevel.cmake"`），随后调用 CMake 配置并编译。

输出首先给出工作空间的目录划分：

- `Base path: /home/lenovo/Desktop/catkin_ws`
- `Source space: /home/lenovo/Desktop/catkin_ws/src`
- `Build space: /home/lenovo/Desktop/catkin_ws/build`
- `Devel space: /home/lenovo/Desktop/catkin_ws/devel`
- `Install space: /home/lenovo/Desktop/catkin_ws/install`

配置阶段显示 `-- The C compiler identification is GNU 9.4.0`、`-- Check for working CXX compiler: /usr/bin/c++ -- works`，说明正确识别到系统安装的 GCC 9.4.0 编译器。

![首次执行 catkin_make，显示工作空间目录划分与 CMake 配置过程](../imgs/task4_01_catkin_make.png)

编译阶段继续输出 `Found PythonInterp: /usr/bin/python3 (found version "3.8.10")`、`Found Python nosetests3`、`catkin 0.8.12`、`BUILD_SHARED_LIBS is on`，随后是 `Configuring done`、`Generating done`、`Build files have been written to: .../build`，最后执行 `make -j2 -l2` 完成构建并回到提示符。由于此时工作空间中还没有任何源码，编译过程很快结束，说明工作空间环境搭建成功。

### 任务 4-2：创建功能包 beginner_tutorials

```bash
cd ~/Desktop/catkin_ws
source devel/setup.bash
catkin_create_pkg beginner_tutorials rospy roscpp std_msgs
ls
```

- `source devel/setup.bash`：把当前工作空间叠加到 ROS 环境中（overlay），之后 `rosrun`、`rospack`、`rosmsg` 才能找到这个空间里的功能包与消息；
- `catkin_create_pkg`：第一个参数是功能包名，后面依次为依赖包，`rospy` 为 Python 接口，`roscpp` 为 C++ 接口，`std_msgs` 提供 `String` 等标准消息类型。

终端输出显示自动生成了包的基本文件：

```text
Created file beginner_tutorials/package.xml
Created file beginner_tutorials/CMakeLists.txt
Created folder beginner_tutorials/include/beginner_tutorials
Created folder beginner_tutorials/src
Successfully created files in /home/lenovo/Desktop/catkin_ws/src/beginner_tutorials.
```

`ls` 的结果为 `beginner_tutorials  build  devel  src`，说明功能包已经放进工作空间的 `src` 目录。

![catkin_make 完成，source devel/setup.bash 后用 catkin_create_pkg 创建功能包](../imgs/task4_02_catkin_make_and_pkg.png)

功能包的目录分工为：`src` 存放 C++ 源文件，`include` 存放头文件，`package.xml` 记录包名、版本与依赖，`CMakeLists.txt` 定义编译规则；Python 节点不在默认生成范围内，需要自行创建 `scripts` 目录存放。

### 任务 4-3：编写并运行 HelloWorld 节点

进入功能包，创建 `scripts` 目录并编写 `hello_ros.py`：

```bash
cd ~/catkin_ws/src/beginner_tutorials
mkdir -p scripts
cd scripts
nano hello_ros.py
chmod +x hello_ros.py
```

节点内容为：

```python
#!/usr/bin/env python3
import rospy

if __name__ == '__main__':
    rospy.init_node('hello_ros')
    rospy.loginfo("Hello, ROS!")
```

三个要点：

1. 首行 shebang 必须写 `python3`。Noetic 默认使用 Python 3，若写成 `python` 会因找不到解释器而无法运行；
2. `chmod +x` 为脚本添加可执行权限，否则 `rosrun` 会提示 `Permission denied`；
3. `rospy.init_node('hello_ros')` 向 master 注册节点，`rospy.loginfo()` 会同时把日志输出到终端、日志文件与 `/rosout` 话题。

运行节点：

```bash
rosrun beginner_tutorials hello_ros.py
```

输出为 `[INFO] [1796607440.486608]: Hello, ROS!`，随后返回提示符，说明节点成功启动并执行完毕。

![创建 hello_ros.py、chmod 加执行权限后运行，输出 Hello, ROS!](../imgs/task4_03_hello_ros.png)

> 说明：4-1、4-2 的截图中工作空间位于 `~/Desktop/catkin_ws`，4-3、4-4 的截图中提示符为 `~/catkin_ws`。两处目录结构与命令完全一致（`src`、`build`、`devel` 及功能包内部布局相同），下文以截图中的实际路径为准。

### 任务 4-4：发布者与订阅者

**（1）编写 talker.py 与 listener.py**

两个脚本同样放在功能包的 `scripts` 目录下。

`talker.py`（发布者）：

```python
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

`listener.py`（订阅者）：

```python
#!/usr/bin/env python3
import rospy
from std_msgs.msg import String


def callback(data):
    rospy.loginfo(rospy.get_caller_id() + "I heard: %s", data.data)


def listener():
    rospy.init_node('listener', anonymous=True)
    rospy.Subscriber('chatter', String, callback)
    rospy.spin()


if __name__ == '__main__':
    listener()
```

**关键概念说明**：

| 语句 | 作用 |
|---|---|
| `rospy.Publisher('chatter', String, queue_size=10)` | 在 `chatter` 话题上发布 `std_msgs/String` 类型的消息 |
| `queue_size=10` | 订阅者处理不过来时最多缓存 10 条消息，超过后丢弃最旧的，避免内存无限增长 |
| `rospy.Rate(10)` 与 `rate.sleep()` | 控制循环频率为 10 Hz，即每 0.1 s 发布一次 |
| `rospy.is_shutdown()` | 按下 `Ctrl+C` 后返回 `True`，循环退出，节点正常结束 |
| `rospy.Subscriber('chatter', String, callback)` | 订阅 `chatter` 话题，每收到一条消息就调用一次 `callback` |
| `rospy.spin()` | 让节点保持挂起，持续等待回调，直到收到退出信号 |

`rospy.loginfo()` 会同时写入终端、`~/.ros/log` 下的日志文件和 `/rosout` 话题，所以 talker 与 listener 的日志都能被 `rqt_console` 等工具统一查看。

**（2）在 CMakeLists.txt 末尾添加 catkin_install_python**

```cmake
catkin_install_python(PROGRAMS
  scripts/talker.py
  scripts/listener.py
  DESTINATION ${CATKIN_PACKAGE_BIN_DESTINATION}
)
```

该语句把两个 Python 脚本安装到 `devel`/`install` 空间的 `lib/beginner_tutorials` 目录，并自动设置可执行权限。虽然直接 `rosrun` 运行 `scripts` 下的文件也能工作，但按任务要求写入 `CMakeLists.txt` 后再编译，属于规范做法，`catkin_make install` 之后同样可以正常运行。

![在 CMakeLists.txt 末尾添加 catkin_install_python，安装 talker.py 与 listener.py](../imgs/task4_04_cmakelists.png)

**（3）三个终端分别运行节点**

| 终端 | 命令 | 作用 |
|---|---|---|
| 终端 1 | `roscore` | 启动 ROS master |
| 终端 2 | `rosrun beginner_tutorials talker.py` | 发布 `hello world <时间戳>` |
| 终端 3 | `rosrun beginner_tutorials listener.py` | 接收并打印 `I heard: hello world <时间戳>` |

运行后，talker 每 0.1 s 打印一次 `hello world 1796608054.057250` 形式的日志，listener 同步打印 `I heard: hello world 1796608054.057250`，两边的时间戳一一对应，说明消息通过 `chatter` 话题正确传递。

![talker 与 listener 同时运行，发布与接收的消息一一对应](../imgs/task4_05_talker_listener.png)

将两个终端上下排列可以更清楚地观察：上方窗口持续输出 talker 的 `hello world ...`，下方窗口持续输出 listener 的 `[/listener_12252_1796608187499I heard: hello world ...]`。节点名中的 `_12252_1796608187499` 是 `anonymous=True` 自动添加的 PID 与时间戳后缀，用于避免同名节点冲突。

![两个终端上下排列：上方为 talker 发布，下方为 listener 接收](../imgs/task4_06_two_terminals.png)

**（4）rqt_graph 通信关系图**

按任务要求，还需用 `rqt_graph` 观察节点与话题的连接关系：

```bash
rosrun rqt_graph rqt_graph
```

运行后得到节点与话题的连接图：

- 左侧椭圆为发布者节点 `/talker_18453_1796608351682`；
- 中间的箭头旁标注话题名 `/chatter`；
- 右侧椭圆为订阅者节点 `/listener_12252_1796608187499`，箭头由 `/chatter` 指向它，表示消息的流向。

节点名后缀 `_18453_1796608351682`、`_12252_1796608187499` 由 `anonymous=True` 自动生成，避免多次启动时节点重名。图中只显示节点与话题的拓扑（视图为 `Nodes only`），看不到具体消息内容，但足以说明 talker 通过 `chatter` 向 listener 单向传递消息的关系。

![rqt_graph 显示的通信关系：talker 经 /chatter 向 listener 发布消息](../imgs/task4_07_rqt_graph.png)

**（5）关于 anonymous=True（一句话说明）**

删掉 listener 中的 `anonymous=True` 后再启动第二个 listener，两个节点会重名（都叫 `/listener`），ROS master 会关闭先启动的那个节点，因此**第一个 listener 会被强制退出（终端显示 shutdown），只有后启动的节点继续接收消息**。

### 任务 4-5：任务 4 遇到的问题与小结

**遇到的问题**：

1. **`rosrun` 提示找不到功能包**：新建包后未执行 `source devel/setup.bash`，当前终端的环境变量中没有该工作空间的路径。解决方法是先 `source` 再运行，或把 `source ~/catkin_ws/devel/setup.bash` 写入 `~/.bashrc`。
2. **`rosrun` 报 `Permission denied`**：Python 脚本没有执行权限，需 `chmod +x xxx.py`。
3. **脚本首行写成 `python`**：Noetic 只有 `python3`，shebang 必须为 `#!/usr/bin/env python3`，否则报解释器不存在。
4. **节点重名**：两个同名节点同时运行会互相顶替，使用 `anonymous=True` 可自动生成唯一节点名。

**小结**：

| 环节 | 命令 | 结果 |
|---|---|---|
| 工作空间编译 | `catkin_make` | 生成 `build`、`devel`，编译成功 |
| 创建功能包 | `catkin_create_pkg beginner_tutorials rospy roscpp std_msgs` | 生成 `package.xml`、`CMakeLists.txt`、`include`、`src` |
| HelloWorld 节点 | `rosrun beginner_tutorials hello_ros.py` | 输出 `[INFO] Hello, ROS!` |
| 发布/订阅 | `talker.py` + `listener.py` | talker 发布 `hello world`，listener 打印 `I heard: hello world` |
| 通信可视化 | `rqt_graph` | talker 经 `/chatter` 向 listener 单向发布 |

通过本任务，掌握了 catkin 工作空间“创建—编译—source—建包—写节点—运行”的完整流程，理解了发布者/订阅者模型中话题、消息类型、`queue_size` 与节点命名的含义，为任务 5 中通过话题控制 turtlesim 打下了基础。

---

## 八、任务 5：Turtlesim 小乌龟基础

**实验目的**：掌握 turtlesim 仿真节点的启动与键盘控制；学会用 `rostopic list`、`rostopic info` 查找并确认速度话题及其消息类型；能通过 `rostopic pub` 从终端发送速度指令；编写 Python 节点向 `/turtle1/cmd_vel` 周期发布 `Twist` 消息，使小乌龟画出圆形轨迹。

### 任务 5-1：键盘控制小乌龟

先启动 ROS master：

```bash
roscore
```

新开一个终端启动仿真节点：

```bash
rosrun turtlesim turtlesim_node
```

终端输出 `Starting turtlesim with node name /turtlesim` 与 `Spawning turtle [turtle1] at x=[5.544445], y=[5.544445], theta=[0.000000]`，同时弹出蓝色背景的仿真窗口，窗口中央出现一只小乌龟。

再开第三个终端运行键盘控制节点：

```bash
rosrun turtlesim turtle_teleop_key
```

终端提示：

```text
Reading from keyboard
---------------------------
Use arrow keys to move the turtle. 'q' to quit.
```

**保持该终端拥有焦点**，用方向键即可控制小乌龟前进、后退、左转、右转，仿真窗口中会沿运动方向留下白色轨迹。松开方向键后乌龟还会继续运动一小段距离，这是因为 `turtle_teleop_key` 在按键松开后仍会按固定频率发布一段时间的速度指令。

![turtlesim 仿真窗口与 turtle_teleop_key 键盘控制终端](../imgs/task5_01_teleop.png)

完成键盘控制后按 `Ctrl+C` 退出 teleop 节点，但**保留 turtlesim 窗口**，继续完成 5-2。

### 任务 5-2：查看话题并从终端控制小乌龟

**（1）查看话题列表**

```bash
rostopic list
```

输出为：

```text
/rosout
/rosout_agg
/turtle1/cmd_vel
/turtle1/color_sensor
/turtle1/pose
```

各话题含义：

| 话题 | 作用 |
|---|---|
| `/turtle1/cmd_vel` | **速度控制话题**，turtlesim 订阅该话题来驱动机器人运动 |
| `/turtle1/pose` | 小乌龟的当前位置与朝向（`x`、`y`、`theta`），由 turtlesim 发布 |
| `/turtle1/color_sensor` | 颜色传感器数据 |
| `/rosout`、`/rosout_agg` | ROS 的日志话题 |

**（2）查看话题详情**

```bash
rostopic info /turtle1/cmd_vel
```

输出为：

```text
Type: geometry_msgs/Twist

Publishers: None

Subscribers:
 * /turtlesim (http://ubuntu:42123/)
```

由此可知：该话题的消息类型为 **`geometry_msgs/Twist`**；此时键盘控制节点已退出，所以发布者为 `None`；订阅者是 `/turtlesim` 节点，说明仿真窗口正是通过订阅这个话题来接收速度指令的。

**（3）从终端发布速度指令**

```bash
rostopic pub -r 2 /turtle1/cmd_vel geometry_msgs/Twist '{linear: {x: 1.0, y: 0.0, z: 0.0}, angular: {x: 0.0, y: 0.0, z: 0.0}}'
```

参数说明：

- `-r 2`：以 2 Hz 的频率重复发布；若不加 `-r`，则只发送一条消息，乌龟只动一下；
- `linear.x = 1.0`：沿乌龟自身朝向以 1 m/s 前进；
- `angular.z = 0.0`：不转向，因此轨迹是一条直线。

执行后小乌龟向前直线运动并留下轨迹，直到撞到边界。此时仿真窗口持续输出警告：

```text
[WARN] [1796610573.201123780]: Oh no! I hit the wall! (Clamping from [x=4.285686, y=-0.015875])
```

`Clamping` 表示 turtlesim 把越界的坐标限制在有效范围内，属于正常保护机制。按 `Ctrl+C` 停止发布。

![rostopic list / info 查看话题，并用 rostopic pub 持续发送速度指令](../imgs/task5_02_rostopic_pub.png)

**任务书要求填写的两项**：

- 速度话题的完整名称：**`/turtle1/cmd_vel`**
- 消息类型：**`geometry_msgs/Twist`**

### 任务 5-3：用 Python 程序控制小乌龟画圆

**（1）编写 draw_circle.py**

进入任务 4 创建的功能包，在 `scripts` 目录下新建节点：

```bash
cd ~/catkin_ws/src/beginner_tutorials/scripts
nano draw_circle.py
chmod +x draw_circle.py
```

程序内容：

```python
#!/usr/bin/env python3
import rospy
from geometry_msgs.msg import Twist


def draw_circle():
    rospy.init_node('draw_circle')
    pub = rospy.Publisher('/turtle1/cmd_vel', Twist, queue_size=10)
    rate = rospy.Rate(10)

    vel = Twist()
    vel.linear.x = 1.0    # 前进速度
    vel.angular.z = 1.0   # 转向角速度

    while not rospy.is_shutdown():
        pub.publish(vel)
        rate.sleep()


if __name__ == '__main__':
    try:
        draw_circle()
    except rospy.ROSInterruptException:
        pass
```

**原理**：同时给定非零的线速度 `v` 与角速度 `ω`，乌龟的运动轨迹为半径 `r = v / ω = 1.0 / 1.0 = 1.0` 的圆，绕行一周所需时间 `T = 2π / ω ≈ 6.28 s`；节点以 10 Hz 的频率持续发布速度指令，因此轨迹连续平滑。这与 5-2 中 `angular.z = 0` 的直线运动形成对比。

**（2）运行时的报错与解决**

第一次直接运行 `rosrun beginner_tutorials draw_circle.py` 时报错：

```text
[rospack] Error: package 'beginner_tutorials' not found
```

原因是当前终端尚未加载 catkin 工作空间的环境变量。先 `source` 再运行即可：

```bash
source ~/catkin_ws/devel/setup.bash
rosrun beginner_tutorials draw_circle.py
```

![首次运行提示找不到功能包，source 工作空间后正常运行](../imgs/task5_04_pkg_not_found.png)

**（3）运行结果**

确认 5-2 中的 `rostopic pub` 已经用 `Ctrl+C` 停止，保持 turtlesim 窗口运行，执行节点后小乌龟一边前进一边转弯，在窗口中画出完整的圆形轨迹。

![draw_circle.py 运行后小乌龟画出的圆形轨迹](../imgs/task5_05_circle.png)

### 任务 5-4：任务 5 遇到的问题与小结

**遇到的问题**：

1. **重复启动 roscore**：已有 master 在运行时再次执行 `roscore`，终端报 `roscore cannot run as another roscore/master is already running`。一个 ROS 系统中只能有一个 master，直接使用已在运行的那个即可。
2. **`rosrun` 提示找不到功能包**：新开的终端没有执行 `source devel/setup.bash`，环境变量中没有该工作空间，重新 `source` 后恢复。
3. **turtlesim_node 启动报 `Error in XmlRpcClient::writeRequest: write error (Connection refused)`**：master 未运行或已退出，节点无法向 master 注册；应先确认 `roscore` 正常运行。
4. **`[rosrun] Couldn't find executable ...`**：可执行文件名输入有误（例如把 `turtlesim_node` 误分成两个词），`rosrun 包名 可执行文件名` 两部分都必须准确。
5. **乌龟撞墙**：用 `rostopic pub` 持续发布前进指令时乌龟会一直走到边界，仿真窗口用 `Clamping` 把坐标限制在有效区域，属正常现象，停止发布即可。

![启动 turtlesim 过程中出现的连接失败与命令错误提示](../imgs/task5_03_run_errors.png)

**小结**：

| 环节 | 命令 / 文件 | 结果 |
|---|---|---|
| 启动仿真 | `rosrun turtlesim turtlesim_node` | 生成 `/turtlesim` 节点与 `turtle1` |
| 键盘控制 | `rosrun turtlesim turtle_teleop_key` | 方向键控制移动，留下运动轨迹 |
| 话题查询 | `rostopic list`、`rostopic info /turtle1/cmd_vel` | 共 5 个话题，类型 `geometry_msgs/Twist`，订阅者 `/turtlesim` |
| 终端控制 | `rostopic pub -r 2 ...` | 直线前进，撞墙后触发 Clamping |
| 程序画圆 | `draw_circle.py`（v=1.0，ω=1.0） | 画出半径约 1 m 的圆形轨迹 |

通过本任务，理解了 turtlesim 的工作方式：订阅 `/turtle1/cmd_vel` 的 `Twist` 消息 → 根据线速度与角速度更新位姿 → 在 `/turtle1/pose` 上发布新位置。同时也掌握了用 `rostopic` 查看和调试话题、用 Python 节点周期性发布消息的方法，印证了 ROS 中“节点 + 话题 + 消息类型”的解耦通信思想。

---

## 九、实验总结

**（1）完成情况回顾**

| 任务 | 主要内容 | 状态 |
|---|---|---|
| 任务 1 | Linux 文件操作、`grep -rn`、apt 安装、`ps`/`kill` | 完成 |
| 任务 2 | Python 3 环境检查、hello.py、sum.py | 完成 |
| 任务 3 | ROS Noetic 验证、`roscore`、`rosnode list`、环境变量 | 完成 |
| 任务 4 | catkin 工作空间、功能包、HelloWorld、talker/listener、`rqt_graph` | 完成 |
| 任务 5 | turtlesim 键盘控制、`rostopic` 话题控制、Python 画圆 | 完成 |
| 附加题 | 多乌龟 launch、`rqt_graph`/`rqt_plot` | 未完成（选做） |

**（2）知识与技能收获**

Linux 部分，从只会用图形界面，到能够熟练使用 `mkdir`、`touch`、`ls -l`、`mv`、`rm`、`rmdir` 管理文件，用 `grep -rn` 在目录中递归查找关键字，用 `apt` 安装软件并通过 `dpkg -l` 验证，用 `ps -ef` 与 `kill` 管理进程，也理解了权限位、绝对路径与相对路径、管道与重定向这些操作系统的基本概念。

Python 部分，掌握了 `print()` 输出、`input()` 读取输入以及 `int()` 类型转换，认识到 `input()` 返回的始终是字符串，必须先转换再参与运算；同时学会了用 `nano` 编辑脚本、用 `python3 文件名.py` 运行。

ROS 部分，从环境验证到完整跑通一条通信链路：`roscore` 启动 master 与 rosout → `catkin_make` 编译工作空间 → `catkin_create_pkg` 创建功能包 → 编写节点 → `rosrun` 运行 → `rostopic` 查看与调试 → `rqt_graph` 可视化拓扑 → turtlesim 仿真控制。对“工作空间 / 功能包 / 节点 / 话题 / 消息”之间的层次关系有了直观认识，也理解了 `source` 加载环境与 overlay 机制为什么必不可少。

**（3）问题排查的方法**

这一周遇到的报错很多，但事后看基本都能归入几类，排查思路也逐渐清晰：

- **命令找不到**：多半是环境变量问题，检查是否 `source` 了 ROS 或工作空间，必要时 `echo $ROS_DISTRO`、`echo $PATH` 确认；
- **找不到功能包 / 找不到文件**：先用 `pwd`、`ls` 确认当前路径与文件名，再检查工作空间是否已加载；
- **Permission denied**：检查 `chmod +x` 与文件权限位；
- **Connection refused / Unable to communicate with master**：master 没启动或已退出，先确保 `roscore` 在运行；
- **网络相关失败**（`Temporary failure resolving`）：先用 `ping` 判断是网络问题还是软件源问题。

排查时坚持“一个终端只跑一个进程”，把变量隔离清楚；每一步都截图记录，事后复盘时能准确还原当时的操作与报错。

**（4）不足与改进方向**

- 附加题（多乌龟 launch、命名空间、`rqt_plot`）尚未完成，对 launch 文件、命名空间与话题重映射还停留在概念层面，计划在后续实验中补做；
- 实验中曾出现工作空间路径混用（`~/Desktop/catkin_ws` 与 `~/catkin_ws`），今后应固定一个路径，避免重复配置环境；
- `hello.py` 的输出文案与任务书示例不完全一致，说明动手前应更仔细地核对任务要求；
- 对 ROS 的调试工具（`rqt_console`、`rqt_plot`、`rosbag`）还不熟悉，后续会结合实际项目继续学习。

**（5）结语**

本次实验从最基础的 Linux 命令开始，一步步搭建 Python 与 ROS 开发环境，最终完成了节点间基于话题的通信和 turtlesim 的自动控制。过程中虽然被网络、路径、权限、节点重名等问题反复打断，但正是这些报错让我真正理解了环境变量、工作空间与节点通信的机制。相比“照着步骤点下一步”，能读懂报错并独立定位问题，是这一周最大的收获，也为后续的机器人编程课程打下了基础。






