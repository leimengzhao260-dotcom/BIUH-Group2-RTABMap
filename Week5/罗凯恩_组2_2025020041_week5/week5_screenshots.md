# Week 5 实训操作截图附录

- 项目 2：基于小车的 RTAB-Map 建图与自主导航
- 姓名：罗凯恩（第 2 组）

本附录为实际操作过程的照片记录，作为正式报告的补充证据。截图保留原始拍摄内容；部分终端信息受拍摄范围限制，完整数值以 CSV、日志与正式报告为准。程序直接输出的 SVG 图仍保留在原有路径，不以照片替代。

## 一、任务 1：模拟坐标投影

**图 A1　投影程序运行成功（3 个关键帧、9 束、9 条 PASS）**

![图 A1：投影程序输出](images/01_projection_result.webp)

**图 A2　等比例房间内的三束激光投影预览**

![图 A2：三束投影效果](images/02_beam_projection.webp)

## 二、环境准备与实际调试

**图 A3　共享录包与 Python 虚拟环境准备**

![图 A3：录包文件与虚拟环境](images/03_bag_and_venv.webp)

**图 A4　默认镜像未找到 rosbags 发行版**

![图 A4：镜像安装失败](images/04_pip_mirror_error.webp)

**图 A5　改用 PyPI 后安装成功**

![图 A5：依赖安装成功](images/05_pip_install_success.webp)

**图 A6　通用读取途径受到 Windows 安全保护拦截**

![图 A6：系统提示](images/06_windows_security_notice.webp)

此后改用 ROS1 专用读取器，不需要关闭系统安全保护。

**图 A7　读取过程中出现 TFMessage 类型 KeyError**

![图 A7：类型错误](images/07_tf_type_error.webp)

通过注册录包内实际消息定义解决。

## 三、任务 2：读取真实激光和里程计

**图 A8　ROS1 录包核查完成并保存 bag_inspection.txt**

![图 A8：录包核查](images/08_bag_inspection.webp)

**图 A9　原始扫描、里程计和雷达安装外参核验**

![图 A9：外参核验](images/09_tf_inspection.webp)

**图 A10　真实扫描处理结果及人工复算样例**

![图 A10：有效关键帧与单束复算](images/10_real_scan_result.webp)

**图 A11　0.30 m 位移选帧及动态 TF 查询统计**

![图 A11：选帧日志](images/11_real_scan_summary.webp)

完整统计见 [task2_summary.txt](task2/task2_summary.txt)。本次共保留 40 个关键帧，2 帧因扫描时刻缺少 TF 而跳过，540 帧因位移不足而跳过。

## 四、任务 3：ICP 相邻帧约束

**图 A12　基准与复测完成，以及独立人为异常初值被拒绝**

![图 A12：ICP 程序输出](images/12_icp_run.webp)

**图 A13　0.30 m 基准组叠合图实际预览**

![图 A13：基准图](images/13_icp_baseline.webp)

**图 A14　0.15 m 单变量复测叠合图实际预览**

![图 A14：复测图](images/14_icp_retest.webp)

**图 A15　两组实验约束数量与质量阈值核查**

![图 A15：最终约束核查](images/15_icp_summary.webp)

两组均获得 39 条 ACCEPT 约束。质量门限属于本次实验设置，不代表外部真值精度。完整统计见 [task3_summary.txt](task3/task3_summary.txt)。正式的 Week 6 输入仍为基准组 [accepted_edges.csv](task3/baseline/accepted_edges.csv)。

## 五、B组协作核对

![图 A16：通道及行驶轨迹核对](images/group_b_evidence.png)

根据王老师最新说明，采集人及场地无需填写。
