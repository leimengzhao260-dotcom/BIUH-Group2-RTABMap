# Week3 代码说明

本目录按照任务书要求，把 Week3 各任务的源码与仿真文件集中存放：

```
code/
├── CMakeLists.txt              # beginner_tutorials 功能包构建配置（含服务生成）
├── package.xml                 # 功能包依赖（message_generation / message_runtime）
├── srv/
│   └── AddTwoInts.srv          # 任务 1：两整数求和服务接口
├── scripts/
│   ├── add_two_int_server.py   # 任务 1：服务端
│   ├── add_two_int_client.py   # 任务 1：客户端
│   ├── pose_to_tf.py           # 任务 2：odom -> base_link 动态 TF
│   └── static_tf.py            # 任务 2：传感器静态 TF
├── urdf/
│   └── week3_car.urdf          # 任务 4：四轮车模型（含 skid_steer_drive 插件）
├── worlds/
│   └── week3.world             # 任务 4：Gazebo 场景
├── launch/
│   └── week3_car.launch        # 任务 4：启动 Gazebo + 车模 + 键盘控制
└── bags/
    └── README.md               # 任务 4：rosbag 录制说明
```

## 使用方式

把本目录的内容对应放入功能包 `beginner_tutorials` 中：

```bash
cp -r code/srv code/scripts code/urdf code/worlds code/launch ~/Week3/catkin_ws/src/beginner_tutorials/
cp code/CMakeLists.txt code/package.xml ~/Week3/catkin_ws/src/beginner_tutorials/
chmod +x ~/Week3/catkin_ws/src/beginner_tutorials/scripts/*.py
cd ~/Week3/catkin_ws && catkin_make
```

## 说明

- `srv/`、`scripts/add_two_int_client.py`、`package.xml`、`CMakeLists.txt` 的内容来自实验截图；
- `scripts/add_two_int_server.py`、`pose_to_tf.py`、`static_tf.py`、`urdf/`、`worlds/`、`launch/` 按报告描述重建，功能与实验过程一致，可替换为虚拟机中的原始文件；
- `bags/car_movement.bag`（约 686 KB）是二进制录包，需从虚拟机中复制后放入本目录，详见 `bags/README.md`。
