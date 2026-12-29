# Week5 Task3：建立相邻关键帧约束

本目录为仓库归档副本；虚拟机中的运行布局为 `task3/src/register_constraints.py`，输入为 `task2/results/valid_scans.json`，输出在 `task3/results/` 与 `task3/results_threshold_test/`。

## 运行

```bash
python3 ~/Desktop/Week5/task3/src/register_constraints.py
```

## 输入

`../task2/results/valid_scans.json`：任务 2 实车结果，40 个关键帧（`frames` 非空，`source_kind=REAL_OR_EXPORTED`）。

## 输出

- `results/constraints.csv`：39 条相邻约束（40 行 = 表头 + 39 条边）
- `results/pair_<i>_<j>.png`：每对相邻帧的初值/配准后叠合图（39 张）
- `results/run_summary.json`：输入来源、帧数、候选对数、门限与跳过说明
- `results_threshold_test/constraints.csv` 与 39 张叠合图：仅把最近邻距离门限从 0.20 m 改为 0.50 m 的复测
- `results/perturbed_initial_test/`：仅当基准档**全部**边 ACCEPT 时才生成；本次未生成

## 接受条件

`converged=True`；`corr_count >= 5`；`overlap_ratio >= 0.30`（分母为帧 j 的全部点数）；`rmse_m <= 0.05 m`（分母为最终有效对应数）；不满足则在 `reason` 写明原因。

## 实车结果（2026-12-28）

- 40 帧 → 39 条候选边（= 40 − 1）
- 基准 0.20 m：**31 ACCEPT / 8 REJECT**（拒绝全部因 RMSE > 0.05 m）
- 0.50 m 复测：**7 ACCEPT / 32 REJECT**；24 对由 ACCEPT 变 REJECT，0 对由 REJECT 变 ACCEPT；39 对 RMSE 全部增大
- 拒绝的 8 对：9、16、17、18、22、24、29、38
- 人为扰动初值测试：基准并非全部通过，按任务书“若全部通过”条件跳过，`run_summary.json` 已注明
