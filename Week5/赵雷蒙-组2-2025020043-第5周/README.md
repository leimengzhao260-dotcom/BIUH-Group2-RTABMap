# Week5｜赵雷蒙｜第2组

本目录是个人仓库应上传的 Week5 内容，不包含教师原始 bag。原 bag 保留在同级教师任务文件夹“项目2_Week5(1)”内。教师给的源数据名：week5_laser.bag。实验在 Windows Python 3.14.10 中实际运行；无外部库依赖。

## 运行
~~~powershell
python code/week5.py --bag "..\项目2_Week5(1)\week5_laser.bag"
~~~
若从其他路径运行，请替换为实际 bag 的地址。重复运行覆盖计算输出，不修改原 bag 或输入表。完成主程序后运行 `python code/revisit_check.py` 可复现教师指定两段的9对回访候选核对。录包读取器支持本包的 ROS1 V2.0 LZ4 独立块、none 和 bz2；不是完整 ROS SDK。此任务的坐标为平面，相关 TF 四元数的 x/y 分量已检查。

## 文件
- team_赵雷蒙_week5_draft.md：初稿记录
- team_赵雷蒙_week5_final.md：详细终稿
- code/：录包解析、投影及配准代码
- data/：本人 Week4 关键帧、录包与采集元数据说明
- images/：真实数据计算图与结果页
- results/task1/：12 束检查记录
- results/task2/：消息/TF 核验、582帧取舍、40个关键帧、原扫描及点表
- results/task3/：基线与单变量复测子目录、对照、故障注入及 Week6 可用边
- results/summary.json、run_log.txt：真实运行结果

[个人仓库 Week5](https://github.com/leimengzhao260-dotcom/work_2025020043/tree/main/Week5) · [组内仓库副本](https://github.com/leimengzhao260-dotcom/BIUH-Group2-RTABMap/tree/main/Week5/%E8%B5%B5%E9%9B%B7%E8%92%99-%E7%BB%842-2025020043-%E7%AC%AC5%E5%91%A8)。任务书要求个人库，组库副本用于组长收集核对；完整作业包由组长统一邮件提交。原始 bag 不进入两个公开仓库。

