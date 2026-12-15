# 第3周实验报告：ROS 服务、TF、RViz 与 Gazebo

[个人仓库 Week3 目录](https://github.com/shanyunlai123/work_2023010104/tree/main/Week3) · [组库个人目录](https://github.com/leimengzhao260-dotcom/BIUH-Group2-RTABMap/tree/main/Week3/%E5%8D%95%E8%BF%90%E6%9D%A5-%E7%BB%842-2023010104-%E7%AC%AC3%E5%91%A8)

**姓名：单运来｜学号：2023010104｜组别：组2｜周次：第3周｜状态：draft**

## 1. 实验环境

使用 Ubuntu 20.04、Python 3、ROS 1 Noetic、Catkin、Graphviz、RViz 与 Gazebo Classic 11。沿用 beginner_tutorials 包名，在独立工作空间添加本周配置，未改动上周工作区。ROS Master 使用独立本机端口 11431，任务 2–3 使用系统时间，任务 4 使用模拟时间。[构建记录](results/catkin.txt) · [复现说明](README.md)

## 2. Python 服务与客户端

[AddTwoInts.srv](srv/AddTwoInts.srv) 定义两个 int64 请求字段 a、b 和一个 int64 响应字段 sum。[CMakeLists.txt](CMakeLists.txt) 与 [package.xml](package.xml) 配置生成代码。客户端等待 /add_two_ints 并发出请求，常驻服务端计算结果后回传。

    rosrun beginner_tutorials add_two_ints_server.py
    # 另开终端
    rosrun beginner_tutorials add_two_ints_client.py 18 24
    rosrun beginner_tutorials add_two_ints_client.py -7 2
    rosrun beginner_tutorials add_two_ints_client.py 0 0
    rosservice type /add_two_ints

结果分别为 42、−5、0。另测 int64 最大值加 1，服务端拒绝超范围结果，客户端报告错误。[服务端源码](scripts/add_two_ints_server.py) · [客户端源码](scripts/add_two_ints_client.py) · [实际输出](results/service-client.txt)

![终端日志回看，显示求和实测结果](images/01-service.png)

## 3. Turtlesim 三维 TF 与 RViz

[启动文件](launch/turtle_tf.launch) 启动单实例 Turtlesim。[动态节点](scripts/pose_to_tf.py) 订阅 /turtle1/pose，以第一帧 X/Y 为平移原点，使用乌龟偏航角和当前 ROS 时间戳发布 odom → base_link。[静态节点](scripts/sensor_frames.py) 使用 tf2_ros 发布四条固定安装边。方向键通过伪终端交给标准 Turtlesim 键盘节点。

| 父坐标系 | 子坐标系 | XYZ（m） | RPY（°） |
| --- | --- | --- | --- |
| base_link | laser | (0.16, 0, 0.22) | (0, 0, 0) |
| base_link | imu_link | (0, 0, 0.10) | (0, 0, 0) |
| base_link | camera_link | (0.20, 0, 0.30) | (0, 0, 0) |
| camera_link | camera_optical_frame | (0, 0, 0) | (−90, 0, −90) |

相机光学 +X 指向右（车体 −Y），+Y 指向下（车体 −Z），+Z 指向前（车体 +X）。[ROS REP 103](https://github.com/ros-infrastructure/rep/blob/master/rep-0103.rst)

    roslaunch beginner_tutorials turtle_tf.launch
    rosrun turtlesim turtle_teleop_key
    rosrun tf tf_echo odom base_link
    rosrun tf tf_echo odom camera_optical_frame
    rosrun tf tf_echo base_link camera_link
    rosrun tf2_tools view_frames.py

[TF 树 PDF](frames.pdf) 由 view_frames.py 生成，展示了 odom 根节点和五条边。odom → base_link → camera_link → camera_optical_frame 是从里程计到光学帧的查询路径。雷达、IMU 和相机安装节点各只有一个直接父节点。

| 查询 | 运动前 XYZ（m） | 运动后 XYZ（m） |
| --- | --- | --- |
| odom → base_link | (0.000, 0.000, 0.000) | (3.278, 1.325, 0.000) |
| odom → camera_optical_frame | (0.200, 0.000, 0.300) | (3.450, 1.428, 0.300) |

运动前后，世界参考下的车体和光学帧一起改变。车体到相机安装帧的变换保持为 (0.20, 0, 0.30)。[全部 tf_echo 实际输出](results/tf-before-after.txt)

![Turtlesim 键盘实测轨迹](images/02-turtle-keys.png)

### RViz 坐标系对照

在 [odom 配置](rviz/odom.rviz) 中，以 odom 为 Fixed Frame，车体和相机随运动改变全局位置。在 [base_link 配置](rviz/base.rviz) 中，视图跟随车体，因而 camera_link 与 base_link 保持固定安装关系。两张图都启用 TF 和以 camera_link 为 Reference Frame 的 Axes。

![RViz 固定参考为 odom](images/03-rviz-odom.png)

![RViz 固定参考为 base_link](images/03-rviz-base.png)

[RViz 中 TF 随键盘输入变化的录屏](videos/03-rviz-turtle-motion.webm)

## 4. Gazebo 四轮车与 RViz 回放

以 Gazebo 空世界为模板保存 [week3.world](worlds/week3.world)，内置平面、光源和固定参照物，避免运行时下载世界模型。[四轮 URDF](urdf/week3.urdf) 定义底盘、左右各两个车轮和四个连续轮关节，并包含可视、碰撞、质量和惯性。用 [vehicle.launch](launch/vehicle.launch) 的 world_name 重新加载世界及车模；skid steer 插件接收 /cmd_vel，发布 /odom 和 odom → base_link，robot_state_publisher 发布静态安装边。

    roslaunch beginner_tutorials vehicle.launch
    rosrun teleop_twist_keyboard teleop_twist_keyboard.py _speed:=0.45 _turn:=0.8 _repeat_rate:=10 _key_timeout:=0.8
    rostopic echo -n 1 /clock
    rosbag record -O week3-motion.bag /cmd_vel /odom /tf /tf_static
    # 停止 Gazebo、键盘、录包和位姿发布，保持 roscore
    rosparam set /use_sim_time true
    rosrun rviz rviz -d rviz/replay.rviz
    rosbag play --clock bags/week3-motion.bag

实验用伪终端向键盘节点输入 i 前进、逗号键后退、j 转向、k 停车。录制时 /clock 来自 Gazebo，回放时由 rosbag play --clock 按包内消息时间生成。/cmd_vel 保存线速度和角速度指令，/odom 保存估计位姿与速度，/tf 保存动态位姿，/tf_static 保存静态安装变换。[键盘节点说明](https://github.com/ros-teleop/teleop_twist_keyboard)

[实际录包](bags/week3-motion.bag) 有 23.531 秒、2058 条消息，其中 /cmd_vel 173 条、/odom 942 条、/tf 942 条、/tf_static 1 条。包中包含正向、反向、转向及全零指令。累计里程计路径 2.751 m，航向变化范围约 1.950 rad。[rosbag info](results/bag-info.txt) · [测量结果](results/bag-measurements.txt) · [车体位姿与仿真时钟](results/vehicle-odom-before-after.txt)

![已重载场景中的 Gazebo 四轮车](images/04-gazebo-car.png)
![控制运行后车体在场景中的位置](images/04-gazebo-motion.png)

[Gazebo 键盘控制录屏](videos/04-gazebo-keyboard.webm)

关闭 Gazebo 后留用同一次回放验证中的 ROS Master，逐个核对 Gazebo 与位姿发布已停止。RViz 设 odom 为 Fixed Frame，显示 TF 和 /odom，Keep 为 120。关闭协方差显示以免 Gazebo 写入的大方差遮挡轨迹。成功观察到直行和转向形成的历史位姿轴。[回放与进程退出日志](results/replay-verification.txt) · [RViz 回放配置](rviz/replay.rviz)

![关闭 Gazebo 后，在 RViz 以 odom 为参考回放](images/04-rviz-bag-replay.png)

[RViz 录包回放视频](videos/04-rviz-bag-replay.webm)

## 5. 问题处理与完成情况

首次解包键盘节点时未把包目录加入 ROS_PACKAGE_PATH，首份诊断包缺少 /cmd_vel。修正查包路径后才重新录制正式 bag。初版轮胎侧向摩擦过大，虽录到转向指令，车体航向跨度却仅约 0.015 rad。降低横向摩擦并保持纵向抓地后，转向实测通过。ROS Master 可能残留已退出节点的注册项，回放前用节点通信探测确认 Gazebo 已离线。应用截图取自本机实际窗口，服务截图为真实日志回看。公开运行记录保留关键原文，重复退出诊断及进度刷新已折叠，完整原始记录留在本地。

正式任务书的四项验收均通过。旧参考手册另有 C++ 话题与双乌龟跟随示例，正式任务书未将它们列为本周选做项。由本实验可见，只检查速度指令存在还不足以证明车体运动，需进一步核对里程计位姿和回放轨迹。
