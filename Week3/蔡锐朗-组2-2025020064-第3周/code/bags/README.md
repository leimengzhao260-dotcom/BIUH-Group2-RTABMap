# rosbag 录制说明

任务 4 录制的文件为 `car_movement.bag`，其 `rosbag info` 结果如下：

```
path:        car_movement.bag
version:     2.0
duration:    36.7s
size:        686.2 KB
messages:    1540
types:       geometry_msgs/Twist
             nav_msgs/Odometry
             tf2_msgs/TFMessage
topics:      /cmd_vel   69 msgs  : geometry_msgs/Twist
             /odom     735 msgs  : nav_msgs/Odometry
             /tf       736 msgs  : tf2_msgs/TFMessage
```

## 录制命令

```bash
cd ~/Week3/catkin_ws/src/beginner_tutorials
mkdir -p bags && cd bags
rosbag record -O car_movement.bag /cmd_vel /odom /tf
```

录制过程中用 `teleop_twist_keyboard` 控制小车完成“直行 → 转向 → 停车”，按 `Ctrl+C` 结束。

## 回放命令

```bash
rosparam set /use_sim_time true
rosrun rviz rviz          # Fixed Frame = odom，添加 TF 与 Odometry（Keep = 1000）
rosbag play --clock car_movement.bag
```

## 把 bag 放入仓库

bag 文件保存在虚拟机的 `~/Week3/catkin_ws/src/beginner_tutorials/bags/` 下，需要复制到本目录。任选一种方式：

1. **VMware 共享文件夹**：把虚拟机中的 `car_movement.bag` 复制到共享目录，再从 Windows 侧拷贝到 `code/bags/`；
2. **scp（在 Windows 终端执行）**：
   ```powershell
   scp lenovo@<虚拟机IP>:~/Week3/catkin_ws/src/beginner_tutorials/bags/car_movement.bag .
   ```
3. **U 盘 / 拖拽**：把 bag 拖入共享目录后复制。

> 注意：bag 为二进制文件，无法用文本方式重建，必须从实验中实际录制的文件中复制。
