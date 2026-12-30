# Week5 代码与数据说明

## 环境

- Ubuntu 20.04；Python 3.8.10。
- ROS Noetic `rosbag` 用于读取原始录包；数值与绘图依赖 NumPy 1.17.4、Matplotlib 3.1.2。未使用 SciPy、Gazebo 或 ROS 在线节点。
- `week5_core.py` 为纯 Python 可测试逻辑；ICP 与表格分析脚本可直接用 Python 3 执行。

## 复现

从本目录执行：

```bash
source /opt/ros/noetic/setup.bash
python3 extract_bag.py ../../Week05/Task02/input_private/week5_laser.bag --out data
python3 analyze_week5.py --data data --out results --max-distance 0.50
python3 test_perturbed_init.py
python3 make_c_group_evidence.py
python3 -m unittest discover -s . -p 'test_week5.py' -v
```

原始 bag 不随作业公开。复现者需先将教师/组内提供的原始 `week5_laser.bag` 放到项目本地 `Week05/Task02/input_private/`，再执行提取命令。若只检查已提取的数据，可跳过第一条 Python 提取命令。

最近邻门限复测仅改变该门限：

```bash
python3 -c "from pathlib import Path; from analyze_week5 import register_all,plot_overlay; d=Path('data'); o=Path('results/retest'); f,r,p=register_all(d,o,0.30); plot_overlay(p,o/'overlay.png','ICP retest: nearest-neighbour gate 0.30 m'); print(len(f),len(r),sum(x['decision']=='accept' for x in r))"
```

## 文件

- `extract_bag.py`：从真实 ROS bag 读取 topic、scan、odom、TF；用扫描 header 原始时间配对 odom，并在扫描时刻插值动态雷达外参。
- `analyze_week5.py`：Week4 三束投影、点云刚体 SVD/ICP、候选约束及配准图。
- `week5_core.py`：最近时间、TF 插值、量程合法性等共享函数。
- `test_week5.py`：15 项确定性测试。
- `test_perturbed_init.py`：不改输入数据的人为扰动初值副本拒绝测试。
- `make_c_group_evidence.py`：由真实 bag 提取的审计记录生成 C 组 0–10 s 证据图。
- `data/keyframes.csv`：40 个保留扫描的完整元数据；同目录 `scans/` 每帧含 1000 个原束号及合法/无效标记。
- `data/scan_audit.csv`：582 帧逐帧配对、外参和取舍原因。
- `data/odom_all.csv`、`laser_tf_all.csv`、`tf_static.csv`：可追溯的原始里程计/外参数据。
- `results/baseline/` 与 `results/retest/`：0.50 m 与 0.30 m 最近邻门限的前后独立结果。
- `results/accepted_edges_week6.csv`：仅包含通过的 Week6 位姿图边。

原始 bag 来源为用户提供的 `项目2_Week5.zip` 内 `week5_laser.bag`。采集人和场地未在录包元数据或提供说明中标明，故不猜测。
