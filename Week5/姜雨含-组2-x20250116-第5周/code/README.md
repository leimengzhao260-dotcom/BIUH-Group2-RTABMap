# Week5 运行说明

环境：Ubuntu 20.04、ROS Noetic、Python 3、NumPy、SciPy 和 Matplotlib。

将共享录包 `week5_laser.bag` 放到本 `code` 文件夹；录包不上传到 GitHub。
在本作业文件夹中运行：

```bash
source /opt/ros/noetic/setup.bash
python3 code/task1_project.py
python3 code/task2_scans.py
python3 code/task3_icp.py
python3 code/task3_rejection_test.py
python3 code/check_revisit.py
python3 code/compare_revisit_scans.py
```

输入 `keyframes.csv` 与脚本在同一文件夹。运行产生的表格在 `code/results`，图片在 `imgs`。复测数据分别在 `code/results/retest_before` 和 `code/results/retest_after`。录包时间核对及相邻扫描选择参见报告。
