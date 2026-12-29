# Week5 蔡锐朗 · 组内归档

- [个人仓库实际作业目录](https://github.com/LucasCai393/work_2025020064/tree/main/%E8%94%A1%E9%94%90%E6%9C%97-%E7%BB%842-2025020064-%E7%AC%AC5%E5%91%A8)
- [当前提交报告（终稿命名）](docs/team_蔡锐朗_week5_final.md)
- [采集记录](docs/collection_record.md) · [手算](docs/hand_calc.md) · [单束复算](docs/recompute_one_beam.md)
- [任务1](codes/README.md) · [任务2与回访](codes/task2/README.md) · [任务3与复测](codes/task3/README.md)

组长归档说明（2026-12-29）：本目录来自作者提供的完整压缩包，保留实验代码、图像、数据和计算结果；仅规范现有报告文件名及仓库导航。原包中仅有一份完整报告，初稿需作者另行提供，不以复制终稿代替。

按任务书，原始录包 `week5_laser.bag` 保留在组内共享位置，不纳入公开仓库。使用时段约0–58.2秒，回访49.0–58.2秒，参照0–9.2秒。复现时请从教师统一录包取得该文件。仓库保留 `codes/task2/data/` 的转换后扫描、里程计与外参文件。

## 本地复现目录提示

原作者的脚本和说明采用虚拟机的 `~/Desktop/Week5` 运行目录，仓库是归档副本。复现时建立该目录，按原 README 的路径放置文件：

- Task1：`codes/project_beams.py` 放在 `task1/src/`；`codes/keyframes.csv`、`codes/room.json` 放在 `task1/data/`；创建 `task1/results/`。
- Task2：`codes/task2/data/` 与 `results/` 放在 `task2/` 下；原始录包放在 `task2/data/week5_laser.bag`；`process_real_scan.py` 放在 `task2/src/`，转换脚本放在 `task2/`；回访脚本按原说明放在 Week5 根目录。转换脚本的 BAG、OUT 含作者本机绝对路径，需改为自己的实际路径。
- Task3：`register_constraints.py` 放在 `task3/src/`，两个结果目录放在 `task3/`。使用 Task2 输出 `task2/results/valid_scans.json`。

此处仅说明归档与复现路径，未修改作者算法或重跑实验。
