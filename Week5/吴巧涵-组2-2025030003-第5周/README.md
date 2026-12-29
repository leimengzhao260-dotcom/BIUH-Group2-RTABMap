# Week5 从关键帧得到相邻扫描约束

本目录为 Week5 个人提交材料，按 `code/`、`doc/`、`imgs/` 组织。

- 代码、运行说明与数据/结果：[`code/README.md`](code/README.md)
- 报告：
  - 终稿：[`doc/team_吴巧涵_week5_final.md`](doc/team_吴巧涵_week5_final.md)
  - 草稿：[`doc/team_吴巧涵_week5_draft.md`](doc/team_吴巧涵_week5_draft.md)
  - 按姓名-组号-学号-周次格式：[`doc/吴巧涵-组2-2025030003-第5周.md`](doc/吴巧涵-组2-2025030003-第5周.md)
- 小组 A 证据：[`imgs/groupA_corner_check.png`](imgs/groupA_corner_check.png) 与 [`doc/groupA_evidence.md`](doc/groupA_evidence.md)
- 图片目录：[`imgs/`](imgs/)

## 本周关键结果

- 任务1：读取本人 Week4 的 4 个 0.30 m 档关键帧，投影 12 束，全部通过目标墙与墙段检查。
- 任务2：实车 bag 共 582 帧扫描、5540 条里程计；2 帧在扫描时刻没有可用激光 TF，最终保留 40 个关键帧；有效处理时段 0.131729512–57.999100070 s。
- 任务3：40 个关键帧形成 39 条相邻候选约束；基准 0.30 m 门限与复测 0.15 m 门限均通过 39 条；人为异常初值测试被拒绝。
- 小组 A：K006/K007 两帧相邻扫描拟合到同一墙角，odom 系墙角估计相差约 0.042 m。

## 原始录包

原始文件名为 `week5_laser.bag`，**不放入仓库**。本人本机保存在 `~/Documents/Week5_shared/week5_laser.bag`；运行时用 `--bag` 指定。采集人、场地按王老师回复不填写。

个人仓库 Week5 直达：<https://github.com/wqh123187/week5/tree/main/Week5>
