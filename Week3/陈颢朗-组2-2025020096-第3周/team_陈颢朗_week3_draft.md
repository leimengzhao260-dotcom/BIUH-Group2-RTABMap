# Week3 实验报告（草稿）

[组库个人目录](https://github.com/leimengzhao260-dotcom/BIUH-Group2-RTABMap/tree/main/Week3/%E9%99%88%E9%A2%A2%E6%9C%97-%E7%BB%842-2025020096-%E7%AC%AC3%E5%91%A8) · [个人仓库目录](https://github.com/chl0412/week3/tree/main/Week3/%E9%99%88%E9%A2%A2%E6%9C%97-%E7%BB%842-2025020096-%E7%AC%AC3%E5%91%A8)

陈颢朗 · 组 2 · 2025020096

## 1. 本周任务

沿用 Week2 的 Ubuntu 20.04.6、ROS Noetic 和 `beginner_tutorials`，先验证求和服务，再通过 Turtlesim 检查相机安装与车体运动的关系，最后在 Gazebo 驾驶四轮车并单独回放。

## 2. 实现过程

| 环节 | 操作 | 核对结果 |
| --- | --- | --- |
| ROS 服务 | 客户端向 `/add_two_ints` 发送两组整数 | 服务端分别返回 42 和 −11，拒绝溢出后仍能处理 0 + 0 |
| 动态 TF | 记录首帧，按 ↑、←、↑，停车后读取位姿 | 车体到达 (1.148, 1.819, 0) m，偏航 2.016 rad |
| 静态 TF | 比对传感器相对直接父系的读数 | 相机始终在车体前方 0.20 m、上方 0.30 m |
| 仿真与回放 | 用键盘节点驾驶，停止 Gazebo 后运行 `rosbag play --clock` | 录得 2,100 条消息，回放中可以辨认两次转向和末段倒车 |

用 `catkin_make -j2` 构建功能包。运行 `sensors.launch` 后，分别以 `odom` 和 `base_link` 为固定系查看相机。录包结束后遇到 Gazebo 退出异常，确认进程已结束，再清理失效节点登记并回放。

## 3. 结果展示

[TF 树](./frames.pdf) 中，`odom → base_link → camera_link → camera_optical_frame` 构成相机分支。切换到车体参考系后，车体与相机的轴向保持一致。相机光学系的 X、Y、Z 轴依次向右、向下、向前。

![以 odom 为参考系](./imgs/01_odom.png)

![以 base_link 为参考系](./imgs/02_base_link.png)

[车模](./urdf/week3.urdf.xacro) 使用四轮滑移转向插件，控制输入为 `/cmd_vel`。仿真记录的 `/odom` 和 `/tf` 各有 953 帧。Gazebo 退出时出现异常，确认进程结束并清理失效登记后，用同一份 [录包](./bags/week3.bag) 完成了两次回放。

![Gazebo 中的四轮车](./imgs/03_gazebo.png)

![回放终点与历史轨迹](./imgs/05_replay.png)

## 4. 感悟心得

末段倒车时，车头方向基本不变，车体沿原路返回。判断倒车需要同时查看位置变化和线速度符号。下周计划对比空场景和加载车模后的退出日志，排查异常原因。复现命令、直接父系的全部读数和核对过程见[最终报告](team_陈颢朗_week3_final.md)。
