# Week 5 实验报告（初稿）

**姓名：** 赵雷蒙　**组别：** 第2组　**学号：** 2025020043  
**实验日期：** 2026-12-28　**个人 GitHub Week5：** [个人仓库](https://github.com/leimengzhao260-dotcom/work_2025020043/tree/main/Week5) · [组内仓库副本](https://github.com/leimengzhao260-dotcom/BIUH-Group2-RTABMap/tree/main/Week5/%E8%B5%B5%E9%9B%B7%E8%92%99-%E7%BB%842-2025020043-%E7%AC%AC5%E5%91%A8)

## 1. 任务与环境
Windows Python 3.14.10 实际运行。Task1使用本人Week4的4个关键帧及6×4 m房间；Task2/3读取老师共享的week5_laser.bag。未启动实体车或虚拟机。

## 2. 操作与证据
- 三束投影：4帧12束全部落在目标墙段，最大偏差0 m；S04左束命中y=4，S09转弯后左束命中x=0。[图](images/task1_S09.svg)｜[CSV](results/task1/beam_checks.csv)。
- 全扫描：582个scan、5540个odom、7568个tf、3个tf_static。两帧缺TF拒绝、540帧位移未达门限、40帧保留。[轨迹](images/task2_trajectory.svg)｜[日志](results/task2/frame_decisions.csv)。
- 配准：40关键帧产生39条相邻约束，0.35 m与0.20 m门限各39条通过；异常初值测试拒绝。[基线](results/task3/baseline_035/edges.csv)｜[复测](results/task3/retest_020/edges.csv)。

## 3. 待核对与完善
补充坐标手算步骤、实际TF链、选帧时差、配准初值方向和质量标准，以及复测图表；采集人、场地按教师12月28日20:35回复可不填；有效扫描0.132–57.999 s，回访重点为0–10 s与49–58.2 s，晚段回到起始邻近区域的计算证据见[回访核对](results/task2/revisit_check.csv)，细节见终稿。终稿对上述计算过程进一步整理，原始实验数据不变。

[运行日志](results/run_log.txt)｜[源码](code/week5.py)

