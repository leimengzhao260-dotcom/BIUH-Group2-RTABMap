# Week4 扫描配对与关键帧选取

本目录为 Week4 提交材料，按提交规范分为三个目录：

```text
.
├── code/    # 输入表、Python 代码、运行结果和复测数据
├── doc/     # 实操文档（Markdown 四段式实验报告）
└── imgs/    # 报告插图
```

- 实验报告：[`doc/吴巧涵-组2-2025030003-第4周.md`](doc/吴巧涵-组2-2025030003-第4周.md)
  - 同时按本周任务书命名保留了 [`doc/team_吴巧涵_week4_draft.md`](doc/team_吴巧涵_week4_draft.md) 与 [`doc/team_吴巧涵_week4_final.md`](doc/team_吴巧涵_week4_final.md)。
- 代码与数据说明：[`code/README.md`](code/README.md)
- 最终 0.30 m 档关键帧输入：[`code/results/keyframes.csv`](code/results/keyframes.csv)（4 条数据行）
- 图片：[`imgs/01_room_route.png`](imgs/01_room_route.png)、[`imgs/02_keyframes_compare.png`](imgs/02_keyframes_compare.png)

本周任务：自设计房间和路线，生成里程计表与扫描表，完成最近时间配对（平局取较早、绝对时差不超过 100 ms），并以最后保留帧为参照比较 0.50 m 和 0.30 m 两档位移阈值。
