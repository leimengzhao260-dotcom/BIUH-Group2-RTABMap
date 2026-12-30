# Week5 code｜从关键帧得到相邻扫描约束

## 依赖

- Python 3.8+（本次运行环境 Python 3.13.13，Windows x64）。
- `numpy`、`matplotlib`（作图）；其余只用标准库。
- **不需要安装 ROS、rosbag、rosbags 或 scipy**。`bag_reader.py` 是本次报告自带的最小 ROSBAG V2.0 读取器，含纯 Python 的 LZ4 帧/块解压，并解析 `LaserScan`、`Odometry`、`TFMessage`。

## 输入放在哪里

| 输入 | 位置 | 说明 |
| --- | --- | --- |
| Week4 的 0.30 m 关键帧表 | `data/week4_keyframes_030.csv` | 从 `../week4_report/result/keyframes.csv` 原样复制，24 行；SHA256 与原件一致 |
| 房间尺寸 | `data/room.json` | 8 m × 6 m，左下角为原点，+x 向右、+y 向上 |
| 实车录包 | `../../项目2_Week5/week5_laser.bag`（个人仓库默认相对位置；共享目录中的原文件，不复制进仓库） | 1,886,850 字节，SHA256 `961d101e…8fcea8`；从组内副本或其他目录运行时用环境变量 `WEEK5_BAG` 或脚本参数 `--bag` 指定 |

原始录包是教师统一组织 DT-mini 录制的共享实车数据，**没有**被改写或复制到本目录。解包后得到的数据（40 帧关键帧的 20,620 个有效束点）在 `result/scans/`，外参在 `result/extrinsics.json`，Task3 只重读这些文件，不再依赖录包。

## 一键复现

在 `week5_report/` 目录执行：

```bash
python code/run_all.py
```

脚本固定 `cwd=week5_report/`。若录包不在这里的默认相对位置，先设置：

```bash
# Windows PowerShell
$env:WEEK5_BAG = "D:\path\to\week5_laser.bag"
# Ubuntu
export WEEK5_BAG=/path/to/week5_laser.bag
python code/run_all.py
```

也可分步执行（同样在 `week5_report/` 下）：

```bash
python code/task1_project.py --out-dir result
python code/task2_keyframes.py --out-dir result
python code/task3_register.py --gate 0.10 --out-dir result/icp_before_gate_0.10 --write-trace
cp result/icp_before_gate_0.10/constraints.csv result/constraints.csv
python code/task3_register.py --gate 0.20 --out-dir result/icp_retest_gate_0.20
python code/retest_compare.py
python code/perturb_test.py
python code/make_figures.py
python code/verify_outputs.py
```

## 脚本对应关系

| 脚本 | 作用 | 主要输出 |
| --- | --- | --- |
| `bag_reader.py` | 读取 ROSBAG V2.0 + LZ4，解出三种消息；保留双纳秒戳 | 被 `task2_keyframes.py` 调用 |
| `week5_lib.py` | SE(2)、离线 TF 树与扫描时刻插值、最近邻、2D Kabsch/SVD ICP、质量判定 | 公共库 |
| `task1_project.py` | 任务1：24 帧 × 左/前/右三束投影、选先碰到的墙、偏差与墙段检查 | `result/task1_beams.csv`（72行）、`task1_handcheck.csv`、`task1_summary.txt` |
| `task2_keyframes.py` | 任务2：话题/帧名/外参核验，最近里程计配对，TF 时刻查询，量程过滤，0.30 m 选帧，转换并保存点云 | `task2_topic_check.csv`、`task2_tf_edges.csv`、`task2_frame_log.csv`、`task2_keyframes.csv`、`extrinsics.json/.csv`、`scans/K*.csv`、`scans_manifest.csv`、`task2_spotcheck.json`、`task2_summary.txt` |
| `task3_register.py` | 任务3：读回 `result/` 的关键帧表与点云，按相邻帧做 ICP；门限为唯一可变参数 | 指定目录下 `constraints.csv`、`summary.txt/json`、可选 `convergence_trace.csv` |
| `retest_compare.py` | 比较门限 0.10 m 与 0.20 m 两次运行，验证其余配置一致 | `result/retest_compare.csv`、`retest_summary.txt` |
| `perturb_test.py` | 条件满足时的拒绝逻辑测试：只对**副本**的里程计初值人为加 `dx=+0.60 m, dy=0, dyaw=+0.30 rad` | `result/perturb_test/` 全部带 SYNTHETIC 标记 |
| `make_figures.py` | 生成报告引用的 10 张主图 + 39 张逐边叠合图 | `images/` |
| `verify_outputs.py` | 自动核对行数、原因、选择回放、重读点云坐标、约束判定等 | `result/validation.txt` |
| `start_segment_crosscheck.py` | 补充材料：实车录包 0–10 s 起点段的扫描/里程计交叉核对 | `start_0_10s_crosscheck/`（逐帧日志、事件表、指标表、4 张图、README） |

## 任务3 的关键约定

- 相对位姿 `T_i_j` 把新帧 j 在 `base_j` 下的点变换到旧帧 i 的 `base_i`：`p_i = Rz(yaw)·p_j + (x, y)`。
- 初值由两帧最近里程计位姿构造：`T_i_j = T_odom_base_i^{-1} · T_odom_base_j`。
- 每个外层迭代：用当前 `T` 变换 j 的全部有效点 → 在 i 的点中找最近邻 → 只保留距离 ≤ `gate` 的对应 → 用 2D SVD/Kabsch 解刚体增量 → 左乘更新 `T`。
- 收敛：单次增量平移 `<1e-6 m` **且** 旋转 `<1e-7 rad`；最多 50 次。若某次有效对应 `<100` 立即停止并判失败。
- 最终质量在**最后位姿**重新计算：有效对应数为距离 ≤ gate 的 j 点数；`overlap = 有效对应数 / 新帧 j 的有效点数`；`RMSE = sqrt(sum d_k^2 / 有效对应数)`，单位米。分母随行保存在 `overlap_denominator`、`rmse_denominator`。
- 接受条件：收敛；对应数 ≥100；overlap ≥0.60；RMSE ≤0.06 m；相对里程计初值的修正平移 ≤0.15 m 且偏航 ≤5°。
- 基线最近邻门限 `gate=0.10 m`，单变量复测只改为 `0.20 m`。
