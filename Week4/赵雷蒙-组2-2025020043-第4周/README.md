# Week4 · 扫描配对与关键帧选取

**赵雷蒙 · 第 2 组 · 个人提交**

先读[实验报告终稿](reports/team_赵雷蒙_week4_final.md)。本实验为合成数据离线验证，无需 ROS 或实体车。

| 路径 | 内容 |
|---|---|
| [reports/](reports/) | 实验报告终稿 |
| [images/](images/) | 房间路线图、两档实际决策图 |
| [data/](data/) | 原始 odom.csv 与 scans.csv |
| [code/](code/) | 配对、选帧、验证源代码 |
| [results/](results/) | 配对表、两档记录、边界复测和终端输出 |
| [results/keyframes.csv](results/keyframes.csv) | 下周投影直接使用的 0.30 m 档（4 行数据） |

Windows PowerShell：依次执行 `py -3 code/week4.py` 与 `py -3 code/verify.py`。Linux/macOS 把 `py -3` 换成 `python3`。
