**GitHub 作业目录：** [本人 Week 2 作业目录](https://github.com/leimengzhao260-dotcom/BIUH-Group2-RTABMap/tree/main/Week2/%E7%94%B0%E4%BD%B3%E7%9D%BF-%E7%BB%842-2025010007-%E7%AC%AC2%E5%91%A8)

# Week2 实验报告

## 1. 实验任务
本次实验主要包含以下内容：
1. **Linux 基础命令**：练习文件管理、权限修改、软件安装、进程查看与终止，以及常用搜索命令（grep）。
2. **Python 基础编程**：编写并运行 `hello.py` 和 `sum.py`，实现输出与输入求和控制。
3. **ROS1 安装与验证**：在 Ubuntu 20.04 上安装 ROS Noetic，并验证 `roscore`、`rosnode` 及环境变量。
4. **CATKIN 工作空间与功能包**：创建工作空间，编写并运行 HelloWorld 节点，实现发布者（talker）与订阅者（listener）的通信。
5. **Turtlesim 小乌龟**：实现键盘控制、通过终端向 `/turtle1/cmd_vel` 发布速度指令，以及编写 Python 节点控制小乌龟画圆。

---

## 2. 实现过程（含主要步骤与截图）

### 2.1 任务 1：Linux 基础命令
- **文件管理与搜索**：使用 `mkdir`、`touch`、`mv` 创建、移动文件；使用 `echo` 写入内容，用 `grep -rn "ROS" .` 搜索关键字。
  - *说明：`-r` 表示递归搜索子目录，`-n` 表示显示匹配行的行号。*
- **权限管理**：使用 `touch` 创建文件，`ls -l` 查看初始权限，使用 `chmod +x` 增加执行权限。
 ![ls](../imgs/ls-cat.png)
- **软件安装与进程管理**：使用 `sudo apt install` 尝试安装软件；使用 `sleep 1000 &` 启动后台进程，通过 `ps aux | grep sleep` 查找到进程号，最后使用 `kill -9` 终止进程。
  ![sudo](../imgs/sudo.png)
  ![sleep](../imgs/kill-sleep.png)
- **目录含义记录**：
  - `/home`：普通用户主目录。
  - `/usr`：系统级应用程序目录。
  - `/opt`：额外安装的可选应用程序目录。
  - `/etc`：系统全局配置文件目录。

### 2.2 任务 2：Python 基础编程
- 使用 `python3 --version` 检查环境。
- 编写 `hello.py`，输出 `Hello, Python!`。
 ![hellopy](../imgs/hello.png)
- 编写 `sum.py`，使用 `input()` 和 `int()` 读取两个整数并求和。
  ![sum](../imgs/sum.png)
  - **求和程序两组测试记录：**
    - 输入 `2` 和 `3`，输出 `两数之和为: 5`。
    - 输入 `-2` 和 `5`，输出 `两数之和为: 3`。

### 2.3 任务 3：ROS1 安装验证
- 执行 `roscore` 成功启动核心服务。
 ![roscore](../imgs/roscore.png)
- 新开终端执行 `rosnode list` 查看节点。
 ![resnode_list](../imgs/rosnode-list.png)
- 执行 `printenv | grep ROS` 查看环境变量。
 ![ros](../imgs/ros.png)

### 2.4 任务 4：CATKIN 工作空间与功能包
- 使用 `mkdir -p ~/catkin_ws/src` 创建工作空间，并使用 `catkin_make` 编译成功。
![catkin_ws](../imgs/catkin_ws.png)
- 使用 `catkin_create_pkg beginner_tutorials rospy std_msgs` 创建功能包。
![catkin_make](../imgs/catkin_make.png)
- **HelloWorld 节点**：在 `scripts` 下编写 `hello_ros.py`，添加 `#!/usr/bin/env python3` 首行，`chmod +x` 加权限后运行成功。
![4.2_4.3截图](../imgs/4.2_4.3.png)
- **发布者与订阅者**：
  - `talker.py` 源码：
    ```python
    #!/usr/bin/env python3
    import rospy
    from std_msgs.msg import String

    def talker():
        pub = rospy.Publisher('chatter', String, queue_size=10)
        rospy.init_node('talker', anonymous=True)
        rate = rospy.Rate(10)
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
  - `listener.py` 源码：
    ```python
    #!/usr/bin/env python3
    import rospy
    from std_msgs.msg import String

    def callback(data):
        rospy.loginfo(rospy.get_caller_id() + " I heard %s", data.data)

    def listener():
        rospy.init_node('listener', anonymous=True)
        rospy.Subscriber("chatter", String, callback)
        rospy.spin()

    if __name__ == '__main__':
        listener()
    ```
  - 修改 `CMakeLists.txt`，在末尾添加了 `catkin_install_python(...)` 代码。
   ![add txt](../imgs/add-txt.png)
  - 分别开启三个终端运行，成功看到发送和接收画面。
   ![talker](../imgs/talker.png)
   ![listener](../imgs/listener.png)
  - 使用 `rqt_graph` 查看通信连接图。
   ![rqt_graph](../imgs/talker-listener.png)
- **问题解答**：删掉 listener 里的 `anonymous=True` 后再开第二个 listener，第一个会怎样？
  > **答**：会发生节点重名冲突。ROS 中不允许存在同名节点，启动第二个时会自动将第一个 listener 踢下线（顶替）。

### 2.5 任务 5：Turtlesim 小乌龟基础
- **键盘控制**：运行 `turtlesim_node` 和 `turtle_teleop_key`，通过方向键控制小乌龟。
  ![turtle1](../imgs/turtle1.png)
- **终端话题控制**：使用 `rostopic pub -r 2 /turtle1/cmd_vel ...` 发送速度指令。
  - *速度话题完整名称*：`/turtle1/cmd_vel`
  - *消息类型*：`geometry_msgs/Twist`
  ![turtle2](../imgs/turtle2.png)
- **Python 程序画圆**：编写 `draw_circle.py`，向速度话题循环发布 `linear.x = 1.0` 和 `angular.z = 1.0` 的指令，使小乌龟画圆。
  - `draw_circle.py` 源码：
    ```python
    #!/usr/bin/env python3
    import rospy
    from geometry_msgs.msg import Twist

    def draw_circle():
        rospy.init_node('draw_circle_node', anonymous=True)
        pub = rospy.Publisher('/turtle1/cmd_vel', Twist, queue_size=10)
        rate = rospy.Rate(10) # 10hz
        
        vel_msg = Twist()
        vel_msg.linear.x = 1.0
        vel_msg.angular.z = 1.0

        while not rospy.is_shutdown():
            pub.publish(vel_msg)
            rate.sleep()

    if __name__ == '__main__':
        try:
            draw_circle()
        except rospy.ROSInterruptException:
            pass
    ```
  ![turtle](../imgs/turtle.png)

---

## 3. 遇到的问题与解决方法

1. **虚拟机网络中断与 DNS 解析失败**：
   - **问题**：在最初安装 ROS 和后续使用 `apt` 时，终端反复报错 `Temporary failure in name resolution`，导致无法下载软件包。
   - **解决**：通过查阅资料，发现是宿主机开启代理软件导致 VMware 的 NAT 网络 DNS 配置失效。通过在 VMware 中“还原默认网络设置”，并手动配置 Ubuntu 的 DNS，重启后网络恢复正常。
2. **找不到 ROS 包 (`package 'beginner_tutorials' not found`)**：
   - **问题**：刚刚创建好功能包并试图 `rosrun` 时，系统提示找不到包。
   - **解决**：由于新建包后当前终端的环境变量没有更新。执行 `source ~/catkin_ws/devel/setup.bash` 重新加载环境后解决。
3. **运行 Python 节点报语法错误 (`import: command not found`)**：
   - **问题**：运行自己写的脚本时，系统把 Python 代码当成了 Linux 命令执行。
   - **解决**：因为删除了脚本第一行的 `#!/usr/bin/env python3`。在文件头部补上该 Shebang 声明后恢复正常。

---

## 4. 总结与心得
通过本周的实训，我从零开始搭建了 ROS1 Noetic 的开发环境，这不仅是敲击命令的过程，更是排错能力的锻炼。最深的体会有两点：一是**环境变量配置的重要性**，无论是 ROS 核心的 `source`，还是自定义工作空间的 `source`，只要没配好，系统就会找不到包；二是**基本通信逻辑的理解**，通过 `talker` 和 `listener` 的交互，以及小乌龟的“话题发布”，我真正明白了节点（Node）和话题（Topic）的运作方式。虽然过程中遇到了很多网络和环境报错，但一步步排查解决后，看到小乌龟成功画出圆圈的那一刻，非常有成就感。