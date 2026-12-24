# Week4 · 扫描配对与关键帧选取

**罗凯恩 · 第 2 组 · 2025020041**

[实验报告终稿](reports/team_罗凯恩_week4_final.md) · [草稿](reports/team_罗凯恩_week4_draft.md) · [个人库原始 ZIP](https://github.com/undoe4862kkkrzt/work_2025020041/blob/main/week4.zip)

| 目录 | 内容 |
|---|---|
| data/ | odom.csv 与 scans.csv 原始数据 |
| code/ | 配对、两档选帧、浮点精度测试源码 |
| results/ | 配对表、逐帧记录、两档对照及 keyframes.csv |
| images/ | 房间路线图与实操截图 |
| reports/ | 实验草稿及终稿 |

从本作业目录运行 `python code/pairing.py`、`python code/keyframe_selection.py 0.50`、`python code/keyframe_selection.py 0.30`、`python code/precision_test.py`。Windows PowerShell 用 `Copy-Item results/keyframes_030.csv results/keyframes.csv` 更新下周输入。本目录为组库收件副本，仅整理文件、更新路径，不替代个人正式 Week4/ 提交。
