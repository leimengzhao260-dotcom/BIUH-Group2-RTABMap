# Week5：从关键帧得到相邻扫描约束（宋美希 · 组2 · 2025030027）

报告：[reports/team_宋美希_week5_final.md](reports/team_宋美希_week5_final.md)（终稿）、[reports/team_宋美希_week5_draft.md](reports/team_宋美希_week5_draft.md)（草稿）

## 目录

| 目录 | 内容 |
|---|---|
| `code/` | `export_bag.py`（ROS Noetic 内导出录包）、`common.py`、`task1_projection.py`、`task2_real_scan.py`、`revisit_scan_check.py`（回访段激光核对）、`task3_constraints.py` |
| `data/` | `week4_keyframes_0.30m.csv`（本人 Week4 0.30 m 档关键帧，原样复制）；`bag_export/`（从录包导出的可重读扫描、里程计、外参 CSV） |
| `results/task1/` | `beam_check.csv` 逐束检查表 |
| `results/task2/` | `time_frame_check.csv`、`frame_log.csv`、`keyframes_real.csv`、`keyframe_points.csv`、`beam_recompute_example.txt`、`revisit_check.csv`、`revisit_scan_check.txt` |
| `results/task3/` | `gate_0.30m/`（复测前）、`gate_0.10m/`（复测后，交 Week6）、`perturbed_init_gate_0.10m/`（人为扰动初值副本） |
| `images/` | 报告引用的全部图 |

## 原始录包

- 文件名：`week5_laser.bag`（教师统一录制的 DT-mini 实车录包，58.2 s，1,886,850 字节，MD5 `84fb8a2a8b1a57e0c760ff50c289314c`），来自组内共享的 `项目2_Week5.zip`，**不上传仓库**。
- 使用时段：全段读取；有效时段 0.129–57.997 s（扫描原戳相对录包起点，前 2 帧缺激光外参）。
- 本地放置：Ubuntu 20.04 + ROS Noetic 虚拟机里放到任意目录，例如 `~/w5/week5_laser.bag`。

## 复现

```bash
# 1) 虚拟机（ROS Noetic）：导出录包，生成 data/bag_export/
source /opt/ros/noetic/setup.bash
python3 code/export_bag.py ~/w5/week5_laser.bag data/bag_export
```

```powershell
# 2) Windows + Python 3（numpy、scipy、matplotlib），在 code/ 目录下运行
cd code
python task1_projection.py
python task2_real_scan.py
python revisit_scan_check.py
python task3_constraints.py --gate 0.30 --out gate_0.30m
python task3_constraints.py --gate 0.10 --out gate_0.10m
python task3_constraints.py --gate 0.10 --out perturbed_init_gate_0.10m --perturb
```

仓库里已经带有 `data/bag_export/`，所以不装 ROS 也可以直接从第 2 步开始复现。
