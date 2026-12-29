# Week5 实验报告：从关键帧到相邻扫描约束

[个人 GitHub Week5 仓库](https://github.com/Jelena10000/Week5)

## 1. 实验内容

本周在 Week4 的结果基础上，主要完成三项任务：

1. 将关键帧的左、前、右三束测距投影到自绘房间中。
2. 处理实车激光扫描，与里程计进行时间配对并选取关键帧。
3. 对相邻关键帧进行扫描配准，计算并检查相对位姿约束。

实验环境为 Ubuntu 20.04、ROS Noetic 和 Python 3。

## 2. 任务一：三束测距投影

### 2.1 思路与过程

继续使用 Week4 自绘的房间：长 4 m、宽 3 m，左下角为原点，
x 轴向右、y 轴向上，逆时针为角度正方向。

读取 0.30 m 档 `keyframes.csv`，共 5 帧。每帧分别计算左、
前、右三束的方向角，再根据测距求出终点。

左、前、右相对车头的角度分别为 +90°、0°、−90°。
代码先将车头角与束角相加，再转换成弧度：

```python
angle = math.radians(yaw + offset)
dx, dy = math.cos(angle), math.sin(angle)

end_x = x + distance * dx
end_y = y + distance * dy
```

接着根据射线方向计算首先碰到的墙，
检查命中点到墙面的距离及其是否落在墙段内。

完整程序见 `code/task1_project.py`。

### 2.2 投影结果与验算

程序处理了 5 帧，得到 15 条逐束检查记录。
本组数据的墙面偏差均显示为 0.0 m，命中点均落在对应墙段上。

![任务一：房间和三束测距投影](../imgs/task1_projection.png)

手算检查：

- S05：位置 `(2, 1)`，朝向 0°。左束为 90°，距离 2 m，
  终点是 `(2, 3)`，位于上墙。
- S07：位置 `(2, 1.3)`，朝向 90°。左束为 180°，距离 2 m，
  终点是 `(0, 1.3)`，位于左墙。

手算与检查表一致。小车转弯后，“左侧”在房间中的方向也发生了变化。

逐束表：`code/results/task1_wall_check.csv`。手算记录保存在 `doc` 文件夹。

## 3. 任务二：实车全扫描处理

### 3.1 思路与录包检查

使用提供的 `week5_laser.bag`，录包时长约 58.2 秒，包含：

- `/scan`：582 条激光扫描；
- `/odom`：5540 条里程计；
- `/tf`：7568 条动态变换消息；
- `/tf_static`：3 条静态变换消息。

第一条扫描的坐标系为 `laser_frame`，
里程计参考系为 `odom`，车体系为 `base_link`。
录包动态 TF 中存在车体与雷达的变换。

先按扫描原始时间戳查找最近的里程计；时间差相同时取较早记录，
超过 100 ms 时跳过。时间配对的核心判断如下：

```python
odom = min(
    candidates,
    key=lambda m: (
        abs(m.header.stamp.to_nsec() - scan_ns),
        m.header.stamp.to_nsec()
    )
)

odom_ns = odom.header.stamp.to_nsec()
dt_ms = abs(odom_ns - scan_ns) / 1_000_000

if dt_ms > 100:
    row.update(decision="skip", reason="time_over_100ms")
```

### 3.2 有效扫描与关键帧

处理每条扫描时，剔除非有限值和量程外读数，保留有效端点及原束号。
随后在扫描时刻查询雷达到车体的变换，将有效点转换到车体系。

选帧时保留首个有效帧，之后与最后一个保留帧比较平面位移，
达到 0.30 m 才保留：

```python
distance = math.hypot(p.x - last_kept[0], p.y - last_kept[1])

keep = distance >= 0.30 or math.isclose(
    distance, 0.30, rel_tol=0.0, abs_tol=1e-9
)
```

完整程序见 `code/task2_scans.py`。

处理结果如下：

| 结果 | 数量 |
|---|---:|
| 保留关键帧 | 40 |
| 因位移不足 0.30 m 跳过 | 540 |
| 因扫描时刻查不到变换跳过 | 2 |
| 扫描总数 | 582 |

![任务二逐帧检查结果](../imgs/task2_check.png)

逐帧记录、关键帧表、车体系扫描点和外参分别保存在
`code/results/task2_frame_log.csv`、`code/results/task2_keyframes.csv`、
`code/results/task2_points.csv` 和 `code/results/task2_transforms.csv`。

### 3.3 原始数据回查和手算

选取扫描编号 2 的第 103 束，回查录包：

```text
原始距离 ≈ 11.886 m
起始角 ≈ -3.1416 rad
角度增量 ≈ 0.0062895 rad

束角 = -3.1416 + 103 × 0.0062895
     ≈ -2.4938 rad
```

该帧雷达相对车体的平移约为 `(0.19, 0, 0.25)` m，
偏航约为 0.06 rad。手算得到车体系坐标约为
`(-8.841, -7.728, 0.25)` m，与程序输出一致。

### 3.4 问题处理

程序第一次载入 TF 时出现消息类型警告。
检查发现，录包读取出的变换对象与 TF 库使用的标准消息类型不同。

将变换转换成标准消息类型后重新运行，警告消失。
修改前后的逐帧表、关键帧表、扫描点和外参文件比较后均相同。

## 4. 任务三：相邻关键帧配准

### 4.1 思路与代码

按保留顺序取相邻旧帧 i 和新帧 j，将 j 中的点变换到 i。
先由里程计位姿计算相对位姿作为初值，再通过最近邻建立对应点，
筛除距离超限的点，并迭代求解平面刚体变换。

初值的计算方向为：

```python
initial = np.linalg.inv(pose_matrix(old)) @ pose_matrix(new)
```

最近邻和距离筛选的主要代码为：

```python
moved = transform_points(source, matrix)
distances, indices = cKDTree(target).query(moved, k=1)
mask = distances <= gate
```

程序使用对应点求解刚体旋转和平移，反复更新变换；
迭代变化量达到设定条件时停止，最多迭代 50 次。

完整程序见 `code/task3_icp.py`。

### 4.2 约束结果与验算

40 个关键帧形成 39 条相邻候选约束，
符合“候选行数等于关键帧数减一”的要求。

本次暂定接受条件为：迭代收敛、有效对应数不少于 30、
重叠比例不低于 0.30，且 RMSE 不高于 0.20 m。
在这些条件下，39 条候选约束均通过。

重叠比例以新帧有效点数为分母。约束表保存在
`code/results/task3_constraints.csv`。

以下为旧帧 2 和新帧 85 的初值与配准结果：

![配准前：里程计初值](../imgs/task3_initial.png)

![0.50 m 门限下的配准结果](../imgs/task3_gate_050.png)

### 4.3 单变量复测

选择同一对帧，只把最近邻距离门限从 0.50 m 改为 0.30 m：

| 门限 | 有效对应数 | 重叠比例 | RMSE |
|---|---:|---:|---:|
| 0.50 m | 538 | 约 0.994 | 约 0.0735 m |
| 0.30 m | 528 | 约 0.976 | 约 0.0531 m |

门限收紧后，较远的对应点被排除，对应数减少，剩余点的 RMSE 降低。
需要同时看对应数、重叠比例和残差，不能只用 RMSE 判断配准质量。

![0.30 m 门限复测结果](../imgs/task3_gate_030.png)

复测前后图片和统计分别保存在 `code/results/retest_before`
与 `code/results/retest_after`。

### 4.4 拒绝逻辑检查

由于 39 条原始候选约束均通过暂定条件，
另取第一对帧，将初值人为增加 100 m，单独检查拒绝逻辑。

程序找到 0 个有效对应点，结果为拒绝。没有对应点时 RMSE 无法计算。
测试结果见 `code/results/task3_rejection_test.json`，
测试没有修改原始约束表。

![人为扰动后的拒绝测试](../imgs/task3_check.png)

## 5. 运行方法

将共享录包 `week5_laser.bag` 放在本作业的 `code` 文件夹，
在 Ubuntu 终端依次运行：

```bash
source /opt/ros/noetic/setup.bash
# 先进入本作业文件夹，例如：cd ~/Week5
python3 code/task1_project.py
python3 code/task2_scans.py
python3 code/task3_icp.py
python3 code/task3_rejection_test.py
```

录包采集人、场地、有效时段及回访段尚待向组长确认。

## 6. 总结与反思

本周从三束测距的投影开始，逐步处理实车扫描和相邻帧配准。
通过转弯前后的手算，我理解了车头方向改变后，
同一束相对方向在房间坐标系中的指向也会改变。

实车数据处理比手工数据多了时间戳、坐标系和外参检查。
程序运行成功后，还需要回到录包核对原始测距和束号，
并查看跳过原因，才能知道结果是怎样得到的。

配准复测中，收紧距离门限降低了残差，也减少了对应点。
因此质量判断需要结合叠合图、对应数量和残差一起看。
本次接受条件是暂定的，仍需结合实际场地进一步判断。