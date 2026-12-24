# Week4 实验报告：扫描配对与关键帧选取

> 课程：Week4 任务
> 姓名：蔡锐朗
> 团队：2组
> 日期：2026-12-19
> 个人 GitHub Week4 直达链接：https://github.com/LucasCai393/work_2025020064/tree/main/%E8%94%A1%E9%94%90%E6%9C%97-%E7%BB%842-2025020064-%E7%AC%AC4%E5%91%A8

---

## 一、实验目的

本周实验是“项目 2 · 基于小车的 RTAB-Map 建图与自主导航”的第一周，围绕扫描配对与关键帧选取展开。通过完成任务 1—3，达到以下目标：

1. 根据自己设计的路线和墙面构造两路记录（里程计与激光扫描），为每帧扫描找到同时段的车体位姿；
2. 用最后一个已保留的位置判断位移，说明每帧取舍的依据；
3. 比较两档位移阈值，交付下一周能按扫描编号追溯的建图输入。

本报告涵盖任务 1（按时间配对）、任务 2（关键帧选取）及任务 3（阈值对照）。

---

## 二、实验环境

| 项目 | 内容 |
|---|---|
| 操作系统 | Ubuntu 20.04 |
| Python | Python 3.8.10 |
| 绘图库 | matplotlib 3.1.2 |
| 工作目录 | `~/Week4` |
| 数据文件 | `odom.csv`、`scans.csv`、`paired_scans.csv` |
| 代码文件 | `draw_room_route.py`、`pair_scans.py` |
| 截图存放 | 本报告同级 `images/` 目录 |

---

## 三、任务完成情况总览

| 任务 | 内容 | 状态 |
|---|---|---|
| 任务 1 | 按时间配对 | 已完成 |
| 任务 2 | 按位移选取关键帧 | 已完成 |
| 任务 3 | 比较阈值，提交建图输入 | 已完成 |

---

## 四、任务 1：按时间配对

**任务要求**：自画带尺寸的矩形房间并设计一条含“连续小步平移 → 原地转向 → 再平移”的短路线；按各扫描时刻位置到固定墙面的距离填写 `scans.csv`；编写 `odom.csv` 与 `scans.csv` 两张表（时间为整数毫秒、位置与距离为米、朝向为度，扫描编号唯一、各表内时刻互异）；用 Python 3 逐帧找时间最近的里程计记录，等时差取较早项，绝对时差不超过 100 ms 才接受，按扫描时间升序写出 `paired_scans.csv`，并在报告中记录跳过原因与手工核对。

### 4.1 工作目录与环境检查

在 Ubuntu 终端中创建本周工作目录并确认环境：

```bash
mkdir -p ~/Week4/screenshots
cd ~/Week4
pwd
python3 --version
ls -l
```

- `pwd` 输出 `/home/lenovo/Week4`，说明已进入本周工作目录；
- `python3 --version` 输出 `Python 3.8.10`，满足本周“Python 3”的要求；
- `ls -l` 显示新建的 `screenshots` 目录。

![创建 Week4 工作目录并检查 Python 版本](../imgs/task1_01_setup.png)

场地图需要用 matplotlib 绘制，先确认它是否已安装：

```bash
python3 -c "import matplotlib; print(matplotlib.__version__)"
```

输出 `3.1.2`。随后执行 `sudo apt update` 更新软件源，再安装 `python3-matplotlib`：

```bash
sudo apt install -y python3-matplotlib
```

终端提示 `python3-matplotlib is already the newest version (3.1.2-1ubuntu4)`，说明环境中的 matplotlib 已可满足绘图需要。

![检查 matplotlib 版本并更新软件源](../imgs/task1_02_matplotlib.png)

### 4.2 房间、坐标与路线设计

**房间与原点**：房间为 8 m × 6 m 的矩形，四面墙分别位于 `x = 0`、`x = 8`、`y = 0`、`y = 6`。原点 `(0, 0)` 取房间左下角，`+x` 轴沿下墙向右，`+y` 轴沿左墙向上，朝向 yaw 从 `+x` 轴逆时针为正，单位度。

**路线设计**（起点 `(2.0, 1.0)`，初始朝向 `yaw = 0°`，即车头沿 `+x`）：

| 阶段 | 位置变化 | 朝向 | 里程计记录时刻 (ms) |
|---|---|---|---|
| ① 连续小步平移 | `(2.0, 1.0)` → `(2.6, 1.0)`，每步 0.1 m，共 7 个位姿 | 0° | 0, 100, ..., 600 |
| ② 原地转向 | 位置保持 `(2.6, 1.0)`，yaw 由 0° 转到 90° | 0° → 90° | 起 600 / 止 800 |
| ③ 连续小步平移 | `(2.6, 1.0)` → `(2.6, 1.6)`，每步 0.1 m | 90° | 800, 900, ..., 1400 |

按任务书“转向可只记起止姿态”，原地转向段只记录起止两个姿态：`t = 600 ms` 时 `yaw = 0°`、`t = 800 ms` 时 `yaw = 90°`，中间不插入中间姿态，因此 `odom.csv` 中**没有 700 ms 这一行**，时刻不是逐行连续的。

**场地图**由 `draw_room_route.py` 用 matplotlib 绘制（`dpi=300`，输出 `room_route.png`）：外框为 8 m × 6 m 的房间，左下角标出 `origin (0,0)` 并沿两轴画出 `+x`、`+y` 箭头；蓝色圆点表示沿 `+x` 的连续小步，橙色弧线表示在 `(2.6,1.0)` 的原地转向，绿色圆点表示沿 `+y` 的连续小步，并标注了 `start (2.0,1.0)`、`turn (2.6,1.0)`、`end (2.6,1.6)`。脚本用 `python3 -m py_compile draw_room_route.py` 做语法检查，输出 `compile OK` 后运行生成图片（脚本见附录）。

![场地图与路线：8 m × 6 m 房间、原点与坐标轴、三段路线](../imgs/task1_04_room_route.png)

![安装 matplotlib 后编写 draw_room_route.py 并通过语法检查](../imgs/task1_03_install_draw.png)

### 4.3 测距模型

按任务书：激光雷达与车体原点、轴向重合；朝向 yaw 从 `+x` 逆时针为正；三条光束相对车头分别为左束 `+90°`、前束 `0°`、右束 `−90°`。本实验只沿坐标轴行走，只出现两种朝向：

**（1）yaw = 0°（车头沿 +x）**

| 光束 | 相对车头方向 | 方向向量 | 到墙面的距离 |
|---|---|---|---|
| 左 | 90° | 指向 +y | `r_left = H − y = 6 − y` |
| 前 | 0° | 指向 +x | `r_front = W − x = 8 − x` |
| 右 | −90° | 指向 −y | `r_right = y` |

**（2）yaw = 90°（车头沿 +y）**

| 光束 | 相对车头方向 | 方向向量 | 到墙面的距离 |
|---|---|---|---|
| 左 | 90° | 指向 −x | `r_left = x` |
| 前 | 0° | 指向 +y | `r_front = 6 − y` |
| 右 | −90° | 指向 +x | `r_right = 8 − x` |

扫描时刻往往落在两条里程计记录之间，此时按相邻位姿线性插值求位置。例如 S01 的 `t = 50 ms` 位于 `t = 0` 的 `(2.0,1.0)` 与 `t = 100 ms` 的 `(2.1,1.0)` 之间，位置取中点 `(2.05, 1.0)`，朝向仍为 0°，因此 `r_front = 8 − 2.05 = 5.95 m`。

### 4.4 原表一：odom.csv

表头 `t_ms,x_m,y_m,yaw_deg`；时间为整数毫秒，位置为米，朝向为度。共 **14 行数据**（含表头共 15 行），内容如下：

| t_ms | x_m | y_m | yaw_deg |
|---:|---:|---:|---:|
| 0 | 2.0 | 1.0 | 0 |
| 100 | 2.1 | 1.0 | 0 |
| 200 | 2.2 | 1.0 | 0 |
| 300 | 2.3 | 1.0 | 0 |
| 400 | 2.4 | 1.0 | 0 |
| 500 | 2.5 | 1.0 | 0 |
| 600 | 2.6 | 1.0 | 0 |
| 800 | 2.6 | 1.0 | 90 |
| 900 | 2.6 | 1.1 | 90 |
| 1000 | 2.6 | 1.2 | 90 |
| 1100 | 2.6 | 1.3 | 90 |
| 1200 | 2.6 | 1.4 | 90 |
| 1300 | 2.6 | 1.5 | 90 |
| 1400 | 2.6 | 1.6 | 90 |

其中 0—600 ms 的 7 行对应沿 `+x` 的小步；800 ms 一行是原地转向的结束姿态（起止之间没有中间行）；900—1400 ms 的 6 行对应沿 `+y` 的小步；机器人最终停在 `(2.6, 1.6)`、`yaw = 90°`。

首屏与行数检查：`head -n 5 odom.csv` 显示表头与前四行，`wc -l odom.csv` 输出 `15`，即 14 条里程计记录。

![odom.csv 表头、前四行与行数](../imgs/task1_05_odom_head.png)

### 4.5 原表二：scans.csv

表头 `scan_id,t_ms,r_left_m,r_front_m,r_right_m`；共 **15 条扫描**（含表头共 16 行），扫描编号 `S01`—`S15` 唯一，表内时刻互异：

| scan_id | t_ms | r_left_m | r_front_m | r_right_m |
|---|---|---:|---:|---:|
| S01 | 50 | 5.0 | 5.95 | 1.0 |
| S02 | 100 | 5.0 | 5.9 | 1.0 |
| S03 | 200 | 5.0 | 5.8 | 1.0 |
| S04 | 300 | 5.0 | 5.7 | 1.0 |
| S05 | 400 | 5.0 | 5.6 | 1.0 |
| S06 | 500 | 5.0 | 5.5 | 1.0 |
| S07 | 600 | 5.0 | 5.4 | 1.0 |
| S08 | 800 | 2.6 | 5.0 | 5.4 |
| S09 | 900 | 2.6 | 4.9 | 5.4 |
| S10 | 1000 | 2.6 | 4.8 | 5.4 |
| S11 | 1100 | 2.6 | 4.7 | 5.4 |
| S12 | 1200 | 2.6 | 4.6 | 5.4 |
| S13 | 1300 | 2.6 | 4.5 | 5.4 |
| S14 | 1400 | 2.6 | 4.4 | 5.4 |
| S15 | 1600 | 2.6 | 4.4 | 5.4 |

说明：

- S01 的时刻 `t = 50 ms` 特意安排在 `t = 0` 与 `t = 100 ms` 两条里程计记录的正中间，用于构造**等时差**情形；
- S02—S07 与里程计时刻完全相同（`|dt| = 0`），测距随 `x` 增大而减小（前束 5.9 → 5.4）；
- S08 起朝向变为 90°，测距切换为 `r_left = x`、`r_front = 6 − y`、`r_right = 8 − x`；
- S15 的时刻 `t = 1600 ms` 晚于 odom.csv 的最后一条记录（1400 ms），用于构造**超限**情形。

首屏与行数检查：`head -n 5 scans.csv` 显示表头与前四行，`wc -l scans.csv` 输出 `16`，即 15 条扫描。

![scans.csv 表头、前四行与行数](../imgs/task1_06_scans_head.png)

### 4.6 配对规则与代码实现

**规则**（按任务书）：

1. 扫描按扫描时间 `t_ms` 升序处理；
2. 对每帧扫描，在 `odom.csv` 中找绝对时差 `|t_scan − t_odom|` 最小的里程计记录；若两条记录的绝对时差相同（等时差），取较早的那条，即 `t_odom` 较小者；
3. 只有 `|dt| ≤ 100 ms` 才接受该配对，否则跳过并记录原因；
4. 输出 `paired_scans.csv`，列依次为 `scan_id,scan_t_ms,odom_t_ms,dt_ms,x_m,y_m,yaw_deg,r_left_m,r_front_m,r_right_m`；`dt_ms` 取绝对值，位姿三列取自配到的里程计记录，测距三列取自该扫描记录。

**实现要点**：

| 代码 | 作用 |
|---|---|
| `sorted(scans, key=lambda r: r["t_ms"])` | 按扫描时间升序输出，保证结果有序 |
| `min(odom, key=lambda o: (abs(o["t_ms"] - s["t_ms"]), o["t_ms"]))` | 元组排序键：先比绝对时差，时差相同再比 odom 时刻，实现“等时差取较早项” |
| `if dt <= MAX_DT_MS:` | `<=` 保证恰好等于 100 ms 时也接受（边界包含） |
| `skipped.append((sid, st, ot, dt))` | 记录被跳过的扫描及其最近里程计时刻、时差，用于打印原因 |

**完整代码 `pair_scans.py`**：

```python
import csv
from pathlib import Path

ODOM = Path("odom.csv")
SCANS = Path("scans.csv")
OUT = Path("paired_scans.csv")
MAX_DT_MS = 100

def read_csv(path):
    with path.open(newline="", encoding="utf-8") as f:
        return list(csv.DictReader(f))

def main():
    odom = read_csv(ODOM)
    scans = read_csv(SCANS)

    for r in odom:
        r["t_ms"] = int(r["t_ms"])
        r["x_m"] = float(r["x_m"])
        r["y_m"] = float(r["y_m"])
        r["yaw_deg"] = float(r["yaw_deg"])

    for r in scans:
        r["t_ms"] = int(r["t_ms"])
        r["r_left_m"] = float(r["r_left_m"])
        r["r_front_m"] = float(r["r_front_m"])
        r["r_right_m"] = float(r["r_right_m"])

    paired = []
    skipped = []

    for s in sorted(scans, key=lambda r: r["t_ms"]):
        best = min(
            odom,
            key=lambda o: (abs(o["t_ms"] - s["t_ms"]), o["t_ms"])
        )
        dt = abs(best["t_ms"] - s["t_ms"])

        if dt <= MAX_DT_MS:
            paired.append({
                "scan_id": s["scan_id"],
                "scan_t_ms": s["t_ms"],
                "odom_t_ms": best["t_ms"],
                "dt_ms": dt,
                "x_m": best["x_m"],
                "y_m": best["y_m"],
                "yaw_deg": best["yaw_deg"],
                "r_left_m": s["r_left_m"],
                "r_front_m": s["r_front_m"],
                "r_right_m": s["r_right_m"],
            })
        else:
            skipped.append((s["scan_id"], s["t_ms"], best["t_ms"], dt))

    fields = [
        "scan_id", "scan_t_ms", "odom_t_ms", "dt_ms",
        "x_m", "y_m", "yaw_deg",
        "r_left_m", "r_front_m", "r_right_m"
    ]

    with OUT.open("w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=fields)
        w.writeheader()
        w.writerows(paired)

    print(f"有效配对 {len(paired)} 行 -> {OUT}")
    for sid, st, ot, dt in skipped:
        print(f"跳过 {sid}: scan_t={st}, nearest_odom_t={ot}, dt={dt} > {MAX_DT_MS}")

if __name__ == "__main__":
    main()
```

### 4.7 运行与结果

先用 `python3 -m py_compile pair_scans.py` 做语法检查，输出 `compile OK`。

![pair_scans.py 语法检查](../imgs/task1_07_pair_compile.png)

运行前发现脚本中的函数名被误写成了 `rread_csv`，会导致 `NameError`，于是用 `sed` 统一更正后重新运行：

```bash
sed -i 's/rread_csv/read_csv/g' pair_scans.py
python3 pair_scans.py
```

更正后终端输出：

```text
有效配对 14 行 -> paired_scans.csv
跳过 S15: scan_t=1600, nearest_odom_t=1400, dt=200 > 100
```

这一处调整的原因是函数名拼写不一致（定义与调用不匹配），修正后复测正常：有效配对 14 行，只有 S15 被跳过，与 4.9 节的手工计算一致。

![修正函数名拼写后运行 pair_scans.py：有效配对 14 行，跳过 S15](../imgs/task1_08_pair_run.png)

生成的 `paired_scans.csv` 共 **14 行数据**（含表头 15 行），按扫描时间 `S01 → S14` 升序：

| scan_id | scan_t_ms | odom_t_ms | dt_ms | x_m | y_m | yaw_deg | r_left_m | r_front_m | r_right_m |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| S01 | 50 | 0 | 50 | 2.0 | 1.0 | 0.0 | 5.0 | 5.95 | 1.0 |
| S02 | 100 | 100 | 0 | 2.1 | 1.0 | 0.0 | 5.0 | 5.9 | 1.0 |
| S03 | 200 | 200 | 0 | 2.2 | 1.0 | 0.0 | 5.0 | 5.8 | 1.0 |
| S04 | 300 | 300 | 0 | 2.3 | 1.0 | 0.0 | 5.0 | 5.7 | 1.0 |
| S05 | 400 | 400 | 0 | 2.4 | 1.0 | 0.0 | 5.0 | 5.6 | 1.0 |
| S06 | 500 | 500 | 0 | 2.5 | 1.0 | 0.0 | 5.0 | 5.5 | 1.0 |
| S07 | 600 | 600 | 0 | 2.6 | 1.0 | 0.0 | 5.0 | 5.4 | 1.0 |
| S08 | 800 | 800 | 0 | 2.6 | 1.0 | 90.0 | 2.6 | 5.0 | 5.4 |
| S09 | 900 | 900 | 0 | 2.6 | 1.1 | 90.0 | 2.6 | 4.9 | 5.4 |
| S10 | 1000 | 1000 | 0 | 2.6 | 1.2 | 90.0 | 2.6 | 4.8 | 5.4 |
| S11 | 1100 | 1100 | 0 | 2.6 | 1.3 | 90.0 | 2.6 | 4.7 | 5.4 |
| S12 | 1200 | 1200 | 0 | 2.6 | 1.4 | 90.0 | 2.6 | 4.6 | 5.4 |
| S13 | 1300 | 1300 | 0 | 2.6 | 1.5 | 90.0 | 2.6 | 4.5 | 5.4 |
| S14 | 1400 | 1400 | 0 | 2.6 | 1.6 | 90.0 | 2.6 | 4.4 | 5.4 |

`head -n 1 paired_scans.csv` 显示完整表头，`head -n 5` 显示前四行，`wc -l paired_scans.csv` 输出 `15`，与 14 条配对记录相符。

![paired_scans.csv 表头、前四行与行数](../imgs/task1_09_paired_head.png)

### 4.8 跳过原因

15 条扫描中只有 **S15** 被跳过：

- S15 的扫描时刻为 `t = 1600 ms`；`odom.csv` 的最后一条记录为 `t = 1400 ms`（机器人到达终点后停止，不再产生新的里程计记录）；
- 与 1600 ms 最近的里程计时刻是 1400 ms，绝对时差 `|1600 − 1400| = 200 ms`；
- `200 ms > 100 ms`，超过允许的最大时差，因此 S15 不写入 `paired_scans.csv`，并在终端输出跳过原因：`跳过 S15: scan_t=1600, nearest_odom_t=1400, dt=200 > 100`。

验证：执行

```bash
grep '^S15,' paired_scans.csv || echo "S15 skipped (dt=200ms > 100ms)"
```

由于配对结果中不含 S15，命令输出 `S15 skipped (dt=200ms > 100ms)`。

![验证 S15 不在 paired_scans.csv 中](../imgs/task1_11_s15_skipped.png)

### 4.9 两种时差情形的手工核对

**情形一：等时差（S01，|dt| = 50 ms）**

S01 的扫描时刻为 `t = 50 ms`。`odom.csv` 中相邻的两条记录为 `t = 0` 和 `t = 100`：

- 与 `t = 0` 的时差：`|50 − 0| = 50 ms`；
- 与 `t = 100` 的时差：`|100 − 50| = 50 ms`。

两者绝对时差相等，按“等时差取较早项”的规则应选 `t = 0` 的里程计记录，位姿为 `(2.0, 1.0, 0°)`，`dt_ms = 50`。`paired_scans.csv` 第一行为 `S01,50,0,50,2.0,1.0,0.0,5.0,5.95,1.0`，与手算一致（`odom_t_ms = 0` 而不是 100）。

用如下 Python 片段手算两个候选时差：

```python
scan_t = 50
for t in [0, 100]:
    print("odom_t =", t, " |dt| =", abs(t - scan_t))
```

输出：

```text
odom_t = 0  |dt| = 50
odom_t = 100  |dt| = 50
```

![手工计算 S01 的两个候选时差：均为 50 ms](../imgs/task1_10_tie_manual.png)

**情形二：超限（S15，|dt| = 200 ms）**

S15 的扫描时刻为 `t = 1600 ms`；`odom.csv` 的最后两条记录为 `t = 1300` 与 `t = 1400`：

- 与 `t = 1400` 的时差：`|1600 − 1400| = 200 ms`；
- 与 `t = 1300` 的时差：`|1600 − 1300| = 300 ms`。

最小绝对时差为 `200 ms`，超过 100 ms 的上限，因此不配对、跳过，与程序输出 `nearest_odom_t=1400, dt=200 > 100` 一致。

**其余情形**：S02—S14 的扫描时刻与 `odom.csv` 中对应记录完全相同，`|dt| = 0 ms`，属于正常接受情形。因此有效配对数为 `1（S01）+ 13（S02—S14）= 14` 行，与程序输出一致。

### 4.10 测距数据的手工核对

为确认 `scans.csv` 中的测距确实按墙面距离公式得到，抽查两帧（与 4.3 节公式对应）：

**S01（t = 50 ms，位置 (2.05, 1.0)，yaw = 0°）**

- 左：`H − y = 6.0 − 1.0 = 5.0 m`
- 前：`W − x = 8.0 − 2.05 = 5.95 m`
- 右：`y = 1.0 m`

**S08（t = 800 ms，位置 (2.6, 1.0)，yaw = 90°）**

- 左：`x = 2.6 m`
- 前：`H − y = 6.0 − 1.0 = 5.0 m`
- 右：`W − x = 8.0 − 2.6 = 5.4 m`

手算脚本：

```python
W, H = 8.0, 6.0

# S01: 扫描时刻 (2.05, 1.0), yaw=0
x, y = 2.05, 1.0
print("S01 yaw=0 -> left,front,right =", H-y, W-x, y)

# S08: 扫描时刻 (2.6, 1.0), yaw=90
x, y = 2.6, 1.0
print("S08 yaw=90 -> left,front,right =", x, H-y, W-x)
```

输出：

```text
S01 yaw=0 -> left,front,right = 5.0 5.95 1.0
S08 yaw=90 -> left,front,right = 2.6 5.0 5.4
```

与 `scans.csv` 中 S01、S08 两行以及 `paired_scans.csv` 对应行完全相同。

![用 Python 按墙面公式手算 S01 与 S08 的测距](../imgs/task1_12_range_manual.png)

### 4.11 文件清单与小结

本周目录中的文件（`ls -l`）：

| 文件 | 说明 | 大小 |
|---|---|---:|
| `draw_room_route.py` | 场地图与路线绘图脚本 | 2534 B |
| `room_route.png` | 场地图（300 dpi） | 153344 B |
| `odom.csv` | 里程计记录，14 行数据 | 227 B |
| `scans.csv` | 激光扫描记录，15 行数据 | 348 B |
| `pair_scans.py` | 按时间配对脚本 | 2017 B |
| `paired_scans.csv` | 配对结果，14 行数据 | 642 B |

![文件清单及大小](../imgs/task1_13_file_list.png)

另外检查了 `screenshots` 目录，此时为空（实验截图统一存放在本报告同级 `images/` 目录中）。

![screenshots 目录检查](../imgs/task1_14_screenshots_dir.png)

**任务 1 小结**：

| 核对项 | 结果 |
|---|---|
| 房间与路线 | 8 m × 6 m 房间，原点 (0,0)，起点 (2.0,1.0)，+x 小步 → 原地转向 0°→90° → +y 小步，终点 (2.6,1.6) |
| 原表 | `odom.csv` 14 行、`scans.csv` 15 行，编号唯一、表内时刻互异 |
| 配对规则 | 最近邻按绝对时差；等时差取较早；`dt ≤ 100 ms` 才接受 |
| 配对结果 | 14 行（S01—S14），按扫描时间升序 |
| 跳过 | 仅 S15：`t=1600 ms`，最近 `odom_t=1400 ms`，`dt=200 ms > 100 ms` |
| 等时差核对 | S01：`|50−0| = |100−50| = 50`，取较早的 `odom_t=0`，`dt=50` |
| 超限核对 | S15：`|1600−1400| = 200 > 100`，跳过 |
| 测距核对 | S01（yaw=0）与 S08（yaw=90）的手算结果与表内数据一致 |

通过本任务，完成了从自建房间与路线、构造两路记录到按时间最近邻配对的完整流程，理解了“两路消息时刻不同步”时的处理方法，以及等时差取较早项、超限跳过的判断依据。数据中还包含了 `t=50 ms`（等时差）、`t=1600 ms`（超限）等边界情形，为后续任务 2、任务 3 的位移选帧与阈值对照提供了可核对的输入。

---

## 五、任务 2：按位移选取关键帧

**任务要求**：保留第一条有效配对；其后每帧与**最后保留的帧**比较平面距离，达到 0.50 米就保留整行；记录当前编号、参照编号、实际距离和判断；检查连续小步及原地转向段的参照是否正确并说明判断依据；写清位移边界比较的精度，并给出一段手算对照。

### 5.1 选帧规则与边界精度

输入为任务 1 生成的 `paired_scans.csv`（14 行，S01—S14，已按扫描时间升序）。选帧规则如下：

1. 第一条有效配对直接保留（S01），作为初始参照帧；
2. 其后每一帧计算与**最后保留帧**的平面距离 `d = hypot(x − x_ref, y − y_ref)`，只比较 `x`、`y`，不比较 `yaw`；
3. `d ≥ 0.50 m` 就保留整行，并把参照帧更新为当前帧；否则跳过，参照帧保持不变；
4. 每一帧都写一条记录：`scan_id,ref_scan_id,distance_m,decision`。

**位移边界的比较精度**：任务书规定“达到 0.50 米就保留”，即 0.50 本身也是可保留的**闭区间边界**。而浮点运算可能出现 `0.49999999999999994` 这类误差，若只用 `d > 0.50` 判断，恰好等于阈值的帧可能被误判为未达到；若只用 `d >= 0.50`，又可能因极小的舍入误差把略小于阈值的帧误判为达到。因此代码采用“大于阈值，或与阈值之差在容差内”的写法：

```python
THRESHOLD = 0.50
TOL = 1e-9

def reaches_threshold(dist):
    return dist > THRESHOLD or math.isclose(
        dist, THRESHOLD, rel_tol=0.0, abs_tol=TOL
    )
```

- `dist > THRESHOLD`：明显超过 0.50 的帧直接保留；
- `math.isclose(dist, 0.50, rel_tol=0.0, abs_tol=1e-9)`：与阈值的差的绝对值不超过 `1e-9` 时视为“恰好达到阈值”，同样保留；
- `rel_tol=0.0` 表示不使用相对容差，只使用绝对容差 `1e-9`（米），与阈值量级（0.50 m）和坐标精度（0.1 m）相比足够小，不会把明显小于 0.50 的距离误判为达到。

本数据中 S06 与参照帧 S01 的距离恰好是 0.5 m，正好落在边界上，下面 5.6 节会用手算与 `isclose` 验证。

### 5.2 选帧代码 select_keyframes_050.py

完整代码如下：

```python
import csv
import math
from pathlib import Path

IN_FILE = Path("paired_scans.csv")
LOG_FILE = Path("selection_log_050.csv")
KEY_FILE = Path("keyframes_050.csv")
THRESHOLD = 0.50
TOL = 1e-9

def read_paired(path):
    with path.open(newline="", encoding="utf-8") as f:
        rows = list(csv.DictReader(f))
    for r in rows:
        r["scan_t_ms"] = int(r["scan_t_ms"])
        r["odom_t_ms"] = int(r["odom_t_ms"])
        r["dt_ms"] = int(r["dt_ms"])
        r["x_m"] = float(r["x_m"])
        r["y_m"] = float(r["y_m"])
        r["yaw_deg"] = float(r["yaw_deg"])
        r["r_left_m"] = float(r["r_left_m"])
        r["r_front_m"] = float(r["r_front_m"])
        r["r_right_m"] = float(r["r_right_m"])
    return rows

def reaches_threshold(dist):
    return dist > THRESHOLD or math.isclose(
        dist, THRESHOLD, rel_tol=0.0, abs_tol=TOL
    )

def main():
    rows = sorted(read_paired(IN_FILE), key=lambda r: r["scan_t_ms"])
    if not rows:
        print("paired_scans.csv 为空")
        return

    kept = []
    ref = None
    logs = []

    for r in rows:
        if ref is None:
            kept.append(r)
            logs.append({
                "scan_id": r["scan_id"],
                "ref_scan_id": "NONE",
                "distance_m": "0.000",
                "decision": "KEEP(first)",
            })
            ref = r
            continue

        dist = math.hypot(r["x_m"] - ref["x_m"], r["y_m"] - ref["y_m"])
        keep = reaches_threshold(dist)

        logs.append({
            "scan_id": r["scan_id"],
            "ref_scan_id": ref["scan_id"],
            "distance_m": f"{dist:.6f}",
            "decision": "KEEP" if keep else "SKIP",
        })

        if keep:
            kept.append(r)
            ref = r

    with LOG_FILE.open("w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(
            f,
            fieldnames=["scan_id", "ref_scan_id", "distance_m", "decision"]
        )
        w.writeheader()
        w.writerows(logs)

    fields = list(rows[0].keys())
    with KEY_FILE.open("w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=fields)
        w.writeheader()
        w.writerows(kept)

    print(f"逐帧记录 -> {LOG_FILE} ({len(logs)} 行)")
    print(f"0.50m 关键帧 -> {KEY_FILE} ({len(kept)} 行)")
    print("保留编号:", ", ".join(r["scan_id"] for r in kept))

if __name__ == "__main__":
    main()
```

**实现要点**：

| 代码 | 作用 |
|---|---|
| `sorted(read_paired(IN_FILE), key=lambda r: r["scan_t_ms"])` | 按扫描时间升序读入，与配对表顺序一致 |
| `ref` 变量与 `if ref is None:` 分支 | 第一条有效配对直接保留，标记为 `KEEP(first)`、参照为 `NONE` |
| `dist = math.hypot(r["x_m"] - ref["x_m"], r["y_m"] - ref["y_m"])` | 用两个位置的坐标差求平面距离，不使用 `yaw` |
| `if keep: kept.append(r); ref = r` | **只有保留当前帧才更新参照帧**；跳过时 `ref` 保持不变 |
| `f"{dist:.6f}"` | 逐帧记录中距离保留 6 位小数，便于核对 |
| `fields = list(rows[0].keys())` | 关键帧文件的表头与 `paired_scans.csv` 完全一致，整行写出 |

### 5.3 运行结果

先用 `python3 -m py_compile select_keyframes_050.py` 做语法检查，输出 `compile OK`。

![select_keyframes_050.py 语法检查](../imgs/task2_01_compile.png)

运行：

```bash
python3 select_keyframes_050.py
```

终端输出：

```text
逐帧记录 -> selection_log_050.csv (14 行)
0.50m 关键帧 -> keyframes_050.csv (3 行)
保留编号: S01, S06, S13
```

14 条有效配对逐帧判断后，保留 3 个关键帧：**S01、S06、S13**。

![运行 select_keyframes_050.py：逐帧记录 14 行，保留 S01、S06、S13](../imgs/task2_02_run.png)

### 5.4 逐帧记录 selection_log_050.csv

表头 `scan_id,ref_scan_id,distance_m,decision`，共 14 行，覆盖全部 14 条有效配对：

| scan_id | ref_scan_id | distance_m | decision |
|---|---|---:|---|
| S01 | NONE | 0.000 | KEEP(first) |
| S02 | S01 | 0.100000 | SKIP |
| S03 | S01 | 0.200000 | SKIP |
| S04 | S01 | 0.300000 | SKIP |
| S05 | S01 | 0.400000 | SKIP |
| S06 | S01 | 0.500000 | KEEP |
| S07 | S06 | 0.100000 | SKIP |
| S08 | S06 | 0.100000 | SKIP |
| S09 | S06 | 0.141421 | SKIP |
| S10 | S06 | 0.223607 | SKIP |
| S11 | S06 | 0.316228 | SKIP |
| S12 | S06 | 0.412311 | SKIP |
| S13 | S06 | 0.509902 | KEEP |
| S14 | S13 | 0.100000 | SKIP |

![查看 selection_log_050.csv 的逐帧记录](../imgs/task2_03_selection_log.png)

### 5.5 关键帧文件 keyframes_050.csv

命令行 `head -n 1 keyframes_050.csv` 显示表头与 `paired_scans.csv` 完全相同：

```text
scan_id,scan_t_ms,odom_t_ms,dt_ms,x_m,y_m,yaw_deg,r_left_m,r_front_m,r_right_m
```

`cat keyframes_050.csv` 输出 3 行关键帧数据：

| scan_id | scan_t_ms | odom_t_ms | dt_ms | x_m | y_m | yaw_deg | r_left_m | r_front_m | r_right_m |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| S01 | 50 | 0 | 50 | 2.0 | 1.0 | 0.0 | 5.0 | 5.95 | 1.0 |
| S06 | 500 | 500 | 0 | 2.5 | 1.0 | 0.0 | 5.0 | 5.5 | 1.0 |
| S13 | 1300 | 1300 | 0 | 2.6 | 1.5 | 90.0 | 2.6 | 4.5 | 5.4 |

`wc -l keyframes_050.csv` 输出 `4`，即表头 1 行 + 关键帧 3 行，与“保留 3 行”一致。

![关键帧文件表头](../imgs/task2_04_key_header.png)

![查看 keyframes_050.csv 的 3 行关键帧](../imgs/task2_05_keyframes.png)

![wc -l 验证关键帧文件为 4 行（3 条记录）](../imgs/task2_06_wc.png)

### 5.6 手算对照与边界精度验证

选三帧做手算，覆盖“恰好达到阈值”“明显超过阈值”“小于阈值”三种情况：

**（1）S06：恰好达到阈值（边界）**

S06 的位姿为 `(2.5, 1.0)`，参照帧 S01 为 `(2.0, 1.0)`：

`d = hypot(2.5 − 2.0, 1.0 − 1.0) = hypot(0.5, 0) = 0.5 m`

`0.5` 正好等于阈值 0.50，按“达到即保留”应判为 KEEP。用 `math.isclose(0.5, 0.50, rel_tol=0.0, abs_tol=1e-9)` 验证，返回 `True`，与逐帧记录中 `S06,S01,0.500000,KEEP` 一致。

**（2）S13：明显超过阈值**

S13 的位姿为 `(2.6, 1.5)`，参照帧是 S06（`(2.5, 1.0)`）：

`d = hypot(2.6 − 2.5, 1.5 − 1.0) = hypot(0.1, 0.5) = √0.26 ≈ 0.5099019514 m`

大于 0.50，判为 KEEP，与记录 `S13,S06,0.509902,KEEP` 及关键帧文件包含 S13 一致。

**（3）S08：小于阈值**

S08 的位姿为 `(2.6, 1.0)`，参照帧为 S06（`(2.5, 1.0)`）：

`d = hypot(0.1, 0) = 0.1 m`（浮点显示为 `0.10000000000000009`）

远小于阈值，判为 SKIP，与记录 `S08,S06,0.100000,SKIP` 一致。

手算脚本输出如下，其中 `isclose 0.50: True` 验证了边界判定：

```text
S06 dist = 0.5
isclose 0.50: True
S13 dist = 0.5099019513592785
keep S13: True
S08 dist = 0.10000000000000009
keep S08: False
```

![手算对照：S06 恰好 0.5（isclose 为 True）、S13 超过阈值、S08 小于阈值](../imgs/task2_08_boundary_manual.png)

### 5.7 连续小步与原地转向段的参照检查

任务书要求检查连续小步及原地转向段的参照是否正确，据此对逐帧记录逐段核对：

| 段落 | 帧 | 参照 | 依据（是否合理） |
|---|---|---|---|
| 连续小步（+x） | S02—S05 | S01 | 期间没有新帧被保留，参照应一直是 S01；距离 0.1、0.2、0.3、0.4 依次递增且都 < 0.50，判 SKIP，正确 |
| 连续小步（+x） | S06 | S01 | 距离恰为 0.500000，达到阈值 → KEEP；保留后参照由 S01 更新为 S06 |
| 连续小步（+x） | S07 | S06 | 参照已更新为刚保留的 S06；S07 位于 (2.6,1.0)，与 S06 (2.5,1.0) 相距 0.1 < 0.50 → SKIP |
| 原地转向段 | S08 | S06 | S08 是转向结束姿态（yaw=90°），但位置 (2.6,1.0) 与 S07 相同；选帧只用位移，`hypot(0.1,0)=0.1` → SKIP，**没有因为朝向变化 90° 而保留**，符合“朝向留给下周投影、选帧只用位移”的要求 |
| 连续小步（+y） | S09—S12 | S06 | S06 仍为最后保留帧，距离 0.141421、0.223607、0.316228、0.412311 均 < 0.50 → SKIP |
| 连续小步（+y） | S13 | S06 | 距离 0.509902 ≥ 0.50 → KEEP，参照更新为 S13 |
| 连续小步（+y） | S14 | S13 | 参照为刚保留的 S13，距离 0.1 < 0.50 → SKIP |

用 `grep` 抽查这些行的参照关系与 `paired_scans.csv` 的对应记录：

```bash
grep -E '^(S01|S02|S03|S04|S05|S06|S07|S08|S13),' selection_log_050.csv
grep -E '^(S07|S08),' paired_scans.csv
```

前者确认 S02—S05 的参照均为 S01、S06 为 KEEP、S07 与 S08 的参照均为 S06、S13 为 KEEP；后者给出 S07（`2.6,1.0,0.0`）与 S08（`2.6,1.0,90.0`）两行的位姿，可见二者位置相同、只有朝向相差 90°，因此 S08 被跳过是“只按位移选帧”的正确结果。

![grep 核对逐帧记录中的参照关系以及 S07、S08 的配对位姿](../imgs/task2_07_grep.png)

**结论**：逐帧记录中，除 S01 的参照为 `NONE` 外，其余每一帧的参照都是“当时最后保留的帧”（S02—S06 参照 S01，S07—S12 参照 S06，S14 参照 S13），参照只在 `KEEP` 时更新；连续小步段与原地转向段的参照均正确，转向段没有产生不应有的关键帧。

### 5.8 任务 2 小结

| 核对项 | 结果 |
|---|---|
| 输入 | `paired_scans.csv` 14 行（S01—S14） |
| 选帧规则 | 首帧保留；其后与最后保留帧比平面距离，`d ≥ 0.50 m` 保留，参照只在保留时更新 |
| 边界精度 | `dist > 0.50` 或 `math.isclose(dist, 0.50, rel_tol=0.0, abs_tol=1e-9)`，恰好等于阈值也保留 |
| 逐帧记录 | `selection_log_050.csv` 14 行，含当前编号、参照编号、距离、判断 |
| 关键帧 | `keyframes_050.csv` 3 行：S01、S06、S13，表头与配对表一致 |
| 手算对照 | S06 距离 0.5（isclose 为 True，KEEP）、S13 距离 0.509902（KEEP）、S08 距离 0.1（SKIP），与记录一致 |
| 参照检查 | 连续小步段参照正确；原地转向段仅朝向变化、位置不变，未产生关键帧，符合“选帧只用位移”的要求 |

通过本任务，掌握了“以最后保留帧为参照、按平面位移保留关键帧”的选帧方法，理解了参照帧只在保留时更新这一关键点，也通过 S06 的 0.5 m 边界验证了浮点阈值的比较精度处理方法。保留的 S01、S06、S13 三帧将作为下一周建图投影的输入。

---

## 六、任务 3：比较阈值，提交建图输入

**任务要求**：从同一份配对表的首行重新开始，改用 0.30 m 阈值再做一遍关键帧选取；对照 0.50 m 与 0.30 m 两档的数量、位置分布和取舍差异；核查恰好等于阈值的边界，避免浮点误差影响判断；把 0.30 m 档的完整记录写入 `keyframes.csv`（表头、单位和排序与配对表一致）；最后按编号分别回查一条保留记录和一条已配对但跳过的记录，指出两张原表的对应行及参照帧。

### 6.1 0.30 m 档的规则与代码

规则与任务 2 完全相同，只是把阈值改为 `0.30`，命令改用 `select_keyframes_030.py`，输出为 `selection_log_030.csv` 与 `keyframes.csv`：

- 从 `paired_scans.csv` 的**首行**重新开始，与 0.50 m 档互不影响；
- 第一条有效配对 S01 直接保留；
- 其后每帧与最后保留帧比较平面距离 `d = hypot(Δx, Δy)`；
- `d ≥ 0.30 m` 保留整行并更新参照，否则跳过；
- 边界同样用 `dist > THRESHOLD or math.isclose(dist, THRESHOLD, rel_tol=0.0, abs_tol=1e-9)` 判断，恰好 0.30（含 1e-9 容差）也保留。

**完整代码 `select_keyframes_030.py`**：

```python
import csv
import math
from pathlib import Path

IN_FILE = Path("paired_scans.csv")
LOG_FILE = Path("selection_log_030.csv")
KEY_FILE = Path("keyframes.csv")
THRESHOLD = 0.30
TOL = 1e-9

def read_paired(path):
    with path.open(newline="", encoding="utf-8") as f:
        rows = list(csv.DictReader(f))
    for r in rows:
        r["scan_t_ms"] = int(r["scan_t_ms"])
        r["odom_t_ms"] = int(r["odom_t_ms"])
        r["dt_ms"] = int(r["dt_ms"])
        r["x_m"] = float(r["x_m"])
        r["y_m"] = float(r["y_m"])
        r["yaw_deg"] = float(r["yaw_deg"])
        r["r_left_m"] = float(r["r_left_m"])
        r["r_front_m"] = float(r["r_front_m"])
        r["r_right_m"] = float(r["r_right_m"])
    return rows

def reaches_threshold(dist):
    return dist > THRESHOLD or math.isclose(
        dist, THRESHOLD, rel_tol=0.0, abs_tol=TOL
    )

def main():
    rows = sorted(read_paired(IN_FILE), key=lambda r: r["scan_t_ms"])
    if not rows:
        print("paired_scans.csv 为空")
        return

    kept = []
    ref = None
    logs = []

    for r in rows:
        if ref is None:
            kept.append(r)
            logs.append({
                "scan_id": r["scan_id"],
                "ref_scan_id": "NONE",
                "distance_m": "0.000",
                "decision": "KEEP(first)",
            })
            ref = r
            continue

        dist = math.hypot(r["x_m"] - ref["x_m"], r["y_m"] - ref["y_m"])
        keep = reaches_threshold(dist)

        logs.append({
            "scan_id": r["scan_id"],
            "ref_scan_id": ref["scan_id"],
            "distance_m": f"{dist:.6f}",
            "decision": "KEEP" if keep else "SKIP",
        })

        if keep:
            kept.append(r)
            ref = r

    with LOG_FILE.open("w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(
            f,
            fieldnames=["scan_id", "ref_scan_id", "distance_m", "decision"]
        )
        w.writeheader()
        w.writerows(logs)

    fields = list(rows[0].keys())
    with KEY_FILE.open("w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=fields)
        w.writeheader()
        w.writerows(kept)

    print(f"逐帧记录 -> {LOG_FILE} ({len(logs)} 行)")
    print(f"0.30m 关键帧 -> {KEY_FILE} ({len(kept)} 行)")
    print("保留编号:", ", ".join(r["scan_id"] for r in kept))

if __name__ == "__main__":
    main()
```

### 6.2 运行结果与逐帧记录

先用 `python3 -m py_compile select_keyframes_030.py` 做语法检查，输出 `compile OK`；再运行：

```bash
python3 select_keyframes_030.py
```

终端输出：

```text
逐帧记录 -> selection_log_030.csv (14 行)
0.30m 关键帧 -> keyframes.csv (5 行)
保留编号: S01, S04, S07, S11, S14
```

![select_keyframes_030.py 语法检查](../imgs/task3_01_compile.png)

![运行 select_keyframes_030.py：逐帧记录 14 行，关键帧 5 行，保留 S01、S04、S07、S11、S14](../imgs/task3_02_run.png)

逐帧记录 `selection_log_030.csv` 共 14 行，覆盖全部有效配对：

| scan_id | ref_scan_id | distance_m | decision |
|---|---|---:|---|
| S01 | NONE | 0.000 | KEEP(first) |
| S02 | S01 | 0.100000 | SKIP |
| S03 | S01 | 0.200000 | SKIP |
| S04 | S01 | 0.300000 | KEEP |
| S05 | S04 | 0.100000 | SKIP |
| S06 | S04 | 0.200000 | SKIP |
| S07 | S04 | 0.300000 | KEEP |
| S08 | S07 | 0.000000 | SKIP |
| S09 | S07 | 0.100000 | SKIP |
| S10 | S07 | 0.200000 | SKIP |
| S11 | S07 | 0.300000 | KEEP |
| S12 | S11 | 0.100000 | SKIP |
| S13 | S11 | 0.200000 | SKIP |
| S14 | S11 | 0.300000 | KEEP |

可以看到 0.30 m 档下，S04、S07、S11、S14 四帧的距离都是 `0.300000`，全部在边界上被保留；参照帧依次在每次保留后更新（S01 → S04 → S07 → S11）。

![查看 selection_log_030.csv 的逐帧记录](../imgs/task3_03_selection_log.png)

### 6.3 关键帧文件 keyframes.csv

`cat keyframes.csv` 显示表头与 `paired_scans.csv` 完全一致（排序也与配对表相同，按扫描时间升序），内容为：

| scan_id | scan_t_ms | odom_t_ms | dt_ms | x_m | y_m | yaw_deg | r_left_m | r_front_m | r_right_m |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| S01 | 50 | 0 | 50 | 2.0 | 1.0 | 0.0 | 5.0 | 5.95 | 1.0 |
| S04 | 300 | 300 | 0 | 2.3 | 1.0 | 0.0 | 5.0 | 5.7 | 1.0 |
| S07 | 600 | 600 | 0 | 2.6 | 1.0 | 0.0 | 5.0 | 5.4 | 1.0 |
| S11 | 1100 | 1100 | 0 | 2.6 | 1.3 | 90.0 | 2.6 | 4.7 | 5.4 |
| S14 | 1400 | 1400 | 0 | 2.6 | 1.6 | 90.0 | 2.6 | 4.4 | 5.4 |

`wc -l keyframes.csv` 输出 `6`，即表头 1 行 + 关键帧 5 行。每行都带有 `scan_t_ms` 与 `odom_t_ms` 双时间戳、位姿与三束测距，下一周可直接按 `scan_id` 回查原始记录。

![查看 keyframes.csv：表头 + 5 行关键帧](../imgs/task3_04_keyframes.png)

![wc -l 验证 keyframes.csv 为 6 行（5 条记录）](../imgs/task3_05_wc.png)

### 6.4 等于阈值的边界核查

0.30 m 档保留的四帧距离都恰好等于阈值，用 Python 手算核查如下：

```text
S04 vs S01: d=0.300000, keep=True
S06 vs S04: d=0.200000, keep=False
S07 vs S04: d=0.300000, keep=True
S11 vs S07: d=0.300000, keep=True
S14 vs S11: d=0.300000, keep=True
```

具体距离：

- S04 `(2.3,1.0)` 对 S01 `(2.0,1.0)`：`hypot(0.3, 0) = 0.3` → KEEP；
- S06 `(2.5,1.0)` 对 S04：`hypot(0.2, 0) = 0.2` → SKIP；
- S07 `(2.6,1.0)` 对 S04：`hypot(0.3, 0) = 0.3` → KEEP；
- S11 `(2.6,1.3)` 对 S07 `(2.6,1.0)`：`hypot(0, 0.3) = 0.3` → KEEP；
- S14 `(2.6,1.6)` 对 S11 `(2.6,1.3)`：`hypot(0, 0.3) = 0.3` → KEEP。

由于 `0.3` 在二进制浮点中不能精确表示，`hypot(0.3, 0)` 的结果可能显示为 `0.30000000000000004`；代码用 `math.isclose(dist, 0.30, rel_tol=0.0, abs_tol=1e-9)` 把这种微小偏差视为“等于阈值”，因此四帧全部正确判为 KEEP，不会因为浮点误差漏掉边界帧。若只用 `dist > 0.30` 判断，这些帧会被误判为 SKIP。

![边界核查：四帧距离 0.300000，keep=True；对照 S06 的 0.2 判 False](../imgs/task3_06_boundary_manual.png)

### 6.5 两档阈值对照

为比较 0.50 m 与 0.30 m 两档的取舍差异，编写 `compare_thresholds.py`：分别读取两个关键帧文件的 `scan_id` 集合，再遍历 `paired_scans.csv` 逐行标注两档是否保留以及差异类别，输出 `threshold_comparison.csv`。

**代码 `compare_thresholds.py`**：

```python
import csv
from pathlib import Path

def read_ids(path):
    with Path(path).open(newline="", encoding="utf-8") as f:
        return [r["scan_id"] for r in csv.DictReader(f)]

ids_050 = set(read_ids("keyframes_050.csv"))
ids_030 = set(read_ids("keyframes.csv"))

rows = []
with Path("paired_scans.csv").open(newline="", encoding="utf-8") as f:
    for r in csv.DictReader(f):
        sid = r["scan_id"]
        in_030 = sid in ids_030
        in_050 = sid in ids_050
        if in_030 and in_050:
            diff = "BOTH"
        elif in_030:
            diff = "ONLY_030"
        elif in_050:
            diff = "ONLY_050"
        else:
            diff = "NEITHER"
        rows.append({
            "scan_id": sid,
            "x_m": r["x_m"],
            "y_m": r["y_m"],
            "yaw_deg": r["yaw_deg"],
            "keep_030": "YES" if in_030 else "NO",
            "keep_050": "YES" if in_050 else "NO",
            "diff": diff,
        })

with Path("threshold_comparison.csv").open("w", newline="", encoding="utf-8") as f:
    w = csv.DictWriter(
        f,
        fieldnames=["scan_id", "x_m", "y_m", "yaw_deg", "keep_030", "keep_050", "diff"]
    )
    w.writeheader()
    w.writerows(rows)

print("0.30m 数量:", len(ids_030), "编号:", sorted(ids_030))
print("0.50m 数量:", len(ids_050), "编号:", sorted(ids_050))
print("仅0.30保留:", sorted(ids_030 - ids_050))
print("仅0.50保留:", sorted(ids_050 - ids_030))
print("两档都保留:", sorted(ids_030 & ids_050))
print("对照表 -> threshold_comparison.csv")
```

**运行结果**：

```text
0.30m 数量: 5 编号: ['S01', 'S04', 'S07', 'S11', 'S14']
0.50m 数量: 3 编号: ['S01', 'S06', 'S13']
仅0.30保留: ['S04', 'S07', 'S11', 'S14']
仅0.50保留: ['S06', 'S13']
两档都保留: ['S01']
对照表 -> threshold_comparison.csv
```

![运行 compare_thresholds.py 得到两档数量与编号差异](../imgs/task3_07_compare_run.png)

**两档对照表 `threshold_comparison.csv`**：

| scan_id | x_m | y_m | yaw_deg | keep_030 | keep_050 | diff |
|---|---:|---:|---:|---|---|---|
| S01 | 2.0 | 1.0 | 0.0 | YES | YES | BOTH |
| S02 | 2.1 | 1.0 | 0.0 | NO | NO | NEITHER |
| S03 | 2.2 | 1.0 | 0.0 | NO | NO | NEITHER |
| S04 | 2.3 | 1.0 | 0.0 | YES | NO | ONLY_030 |
| S05 | 2.4 | 1.0 | 0.0 | NO | NO | NEITHER |
| S06 | 2.5 | 1.0 | 0.0 | NO | YES | ONLY_050 |
| S07 | 2.6 | 1.0 | 0.0 | YES | NO | ONLY_030 |
| S08 | 2.6 | 1.0 | 90.0 | NO | NO | NEITHER |
| S09 | 2.6 | 1.1 | 90.0 | NO | NO | NEITHER |
| S10 | 2.6 | 1.2 | 90.0 | NO | NO | NEITHER |
| S11 | 2.6 | 1.3 | 90.0 | YES | NO | ONLY_030 |
| S12 | 2.6 | 1.4 | 90.0 | NO | NO | NEITHER |
| S13 | 2.6 | 1.5 | 90.0 | NO | YES | ONLY_050 |
| S14 | 2.6 | 1.6 | 90.0 | YES | NO | ONLY_030 |

![查看两档对照表 threshold_comparison.csv](../imgs/task3_08_comparison_csv.png)

**对照分析**：

| 维度 | 0.30 m 档 | 0.50 m 档 |
|---|---|---|
| 关键帧数量 | 5 帧 | 3 帧 |
| 保留编号 | S01、S04、S07、S11、S14 | S01、S06、S13 |
| 位置分布 | 沿 +x：(2.0,1.0)、(2.3,1.0)、(2.6,1.0)；沿 +y：(2.6,1.3)、(2.6,1.6) | 沿 +x：(2.0,1.0)、(2.5,1.0)；沿 +y：(2.6,1.5) |
| 间距 | 每保留一帧恰好前进 0.3 m（0.30 的整数倍步进），分布均匀、更密 | 相邻保留帧间距约 0.50 m（S01→S06 为 0.50，S06→S13 为 0.5099） |
| 仅本档保留 | S04、S07、S11、S14 | S06、S13 |
| 两档都保留 | S01 | S01 |
| 转向段 | S08（yaw 90°、位置不变）仍为 SKIP | S08 也为 SKIP |

**取舍差异的原因**：

- 0.50 m 档跨得大：S01 之后要走到 (2.5,1.0) 的 S06 才达到 0.5 m，所以 S04（0.3）、S07（0.6，但从 S06 看仅 0.1）等都不会成为 0.50 档的关键帧；随后 S13 从 S06 (2.5,1.0) 出发距离 0.5099 m 被保留。
- 0.30 m 档更密：S04、S07 依次以 0.3 m 被保留；参照更新到 S07 后，S11、S14 再各以 0.3 m 被保留。原本 0.50 档保留的 S06、S13 在 0.30 档下分别只是参照 S04、S11 的 0.2 m，所以被跳过。
- 两档都从同一张 `paired_scans.csv` 的首行独立开始；共同保留的只有首帧 S01。转向段 S08 在两档下都因为与参照位置相同（0.000 m，0.30 档下参照 S07，0.50 档下参照 S06）而被跳过，说明朝向不参与选帧。
- 0.30 m 档的数量（5 帧）多于 0.50 m 档（3 帧），位置更密，下一周投影时应按 0.30 m 档的 5 个关键帧进行。

### 6.6 按编号回查：保留记录与跳过记录

任务书要求“按编号分别回查一条保留记录和一条已配对但跳过的记录，指出两张原表的对应行及参照帧”。下面以 **S04（保留，参照 S01）** 与 **S08（已配对但跳过，参照 S07）** 为例，用 `grep` 在两个关键帧相关记录、配对表与两张原表之间逐层回查。

**（1）保留记录 S04（0.30 m 档）**

```bash
grep '^S04,' keyframes.csv
grep '^S04,' selection_log_030.csv
grep '^S04,' paired_scans.csv
grep '^S04,' scans.csv
grep '^300,' odom.csv
grep '^S01,' keyframes_050.csv
```

输出：

```text
S04,300,300,0,2.3,1.0,0.0,5.0,5.7,1.0
S04,S01,0.300000,KEEP
S04,300,300,0,2.3,1.0,0.0,5.0,5.7,1.0
S04,300,5.0,5.7,1.0
300,2.3,1.0,0
S01,50,0,50,2.0,1.0,0.0,5.0,5.95,1.0
```

回查链路：

- `keyframes.csv` 中的 S04 整行与 `paired_scans.csv` 的 S04 行完全相同（`scan_t_ms=300`、`odom_t_ms=300`、`dt_ms=0`、位姿 `(2.3,1.0,0°)`、测距 `5.0/5.7/1.0`）；
- 该行的位姿与 `odom.csv` 的 `t_ms=300` 行一致：`300,2.3,1.0,0`；
- 该行的测距与 `scans.csv` 的 S04 行一致：`S04,300,5.0,5.7,1.0`；
- 在 `selection_log_030.csv` 中，S04 的判断是 `KEEP`，参照帧为 **S01**，距离 `0.300000 m`；
- 参照帧 S01 在 `keyframes.csv` / `paired_scans.csv` 中的位姿为 `(2.0,1.0,0°)`，距离验证：`hypot(2.3−2.0, 1.0−1.0) = 0.3`。

![回查 S04 保留记录：keyframes、selection_log_030、paired_scans、scans、odom 逐表对应](../imgs/task3_09_trace_S04.png)

**（2）已配对但跳过的记录 S08（0.30 m 档）**

```bash
grep '^S08,' keyframes.csv || echo "(not in keyframes.csv)"
grep '^S08,' selection_log_030.csv
grep '^S08,' paired_scans.csv
grep '^S08,' scans.csv
grep '^800,' odom.csv
grep '^S07,' keyframes.csv
grep '^S07,' paired_scans.csv
grep '^S07,' scans.csv
grep '^600,' odom.csv
```

输出：

```text
(not in keyframes.csv)
S08,S07,0.000000,SKIP
S08,800,800,0,2.6,1.0,90.0,2.6,5.0,5.4
S08,800,2.6,5.0,5.4
800,2.6,1.0,90
S07,600,600,0,2.6,1.0,0.0,5.0,5.4,1.0
S07,600,600,0,2.6,1.0,0.0,5.0,5.4,1.0
S07,600,5.0,5.4,1.0
600,2.6,1.0,0
```

回查链路：

- S08 已配对（在 `paired_scans.csv` 与 `scans.csv` 中均有对应行），但**不在** `keyframes.csv` 中，说明它被跳过；
- `selection_log_030.csv` 中 S08 的判断为 `SKIP`，参照帧为 **S07**，距离 `0.000000 m`；
- S08 的位姿 `(2.6,1.0,90°)` 来自 `odom.csv` 的 `t_ms=800` 行 `800,2.6,1.0,90`；测距 `2.6/5.0/5.4` 来自 `scans.csv` 的 S08 行；
- 参照帧 S07 在 `keyframes.csv` / `paired_scans.csv` 中为 `(2.6,1.0,0°)`，对应 `odom.csv` 的 `t_ms=600` 行 `600,2.6,1.0,0`、`scans.csv` 的 S07 行 `S07,600,5.0,5.4,1.0`；
- 距离验证：S08 与 S07 的位置完全相同 `(2.6,1.0)`，`hypot(0,0) = 0.000000 m < 0.30 m`，所以跳过；虽然 S08 的 yaw 已转为 90°，但选帧只用位移，朝向不影响结果。

> 说明：S04 的回查有终端截图（上图）；S08 的 `grep` 命令是在虚拟机 `~/Week4` 中实际执行得到的输出（文本如上），因截图未覆盖该条，这里以命令输出文本给出。

### 6.7 复测记录

完成两档对照与回查后，又在 `~/Week4` 重新做了一次语法检查并重跑 0.30 m 档（截图记录）：

```bash
python3 -m py_compile select_keyframes_030.py && echo "compile OK"
python3 select_keyframes_030.py
```

复测输出与首次完全一致：

```text
逐帧记录 -> selection_log_030.csv (14 行)
0.30m 关键帧 -> keyframes.csv (5 行)
保留编号: S01, S04, S07, S11, S14
```

复测原因：完成两档对照与回查后，为确认脚本重新编译后仍能稳定复现关键帧结果，重新执行了一次运行。复测前后结果一致：逐帧记录均为 14 行、关键帧均为 5 行，保留编号均为 S01、S04、S07、S11、S14。

![重新检查编译并复测 select_keyframes_030.py](../imgs/task3_10_mkdir_compile.png)

![复测运行输出与首次一致：14 行记录、5 行关键帧](../imgs/task3_11_rerun.png)

再次查看 `selection_log_030.csv` 与 `keyframes.csv` 的内容，确认复测后文件未被破坏、表头仍与配对表一致：

![复测后再次查看 selection_log_030.csv 与 keyframes.csv](../imgs/task3_12_log_keyframes.png)

### 6.8 任务 3 小结

| 核对项 | 0.30 m 档 | 0.50 m 档 |
|---|---|---|
| 输入 | `paired_scans.csv` 14 行（同一份，从首行独立开始） | 同左 |
| 阈值 | 0.30 m，边界用 `isclose(abs_tol=1e-9)` | 0.50 m，边界同法 |
| 数量 | 5 帧 | 3 帧 |
| 关键帧 | S01、S04、S07、S11、S14（写入 `keyframes.csv`） | S01、S06、S13 |
| 文件行数 | `keyframes.csv` 6 行（含表头） | `keyframes_050.csv` 4 行（含表头） |
| 边界核查 | S04、S07、S11、S14 均为 0.300000 → KEEP；S06 的 0.2 → SKIP | S06 为 0.500000 → KEEP；S13 0.509902 → KEEP |
| 差异 | 仅 0.30 保留：S04、S07、S11、S14 | 仅 0.50 保留：S06、S13 |
| 回查 | 保留 S04（参照 S01）；跳过 S08（参照 S07，距离 0.000） | — |

通过本任务，完成了 0.30 m 档的独立选帧与两档阈值对照，理解了阈值越小关键帧越密、参照帧随之变化的规律；核查了恰好等于阈值的边界并说明浮点容差的处理；同时按编号打通了 `keyframes.csv` → `selection_log` → `paired_scans.csv` → `scans.csv` / `odom.csv` 的完整回查链路。`keyframes.csv` 中的 5 个关键帧（S01、S04、S07、S11、S14）将作为下一周建图投影的输入。

---

## 七、实验总结

### 7.1 任务完成情况回顾

| 任务 | 输入 | 输出 | 状态 |
|---|---|---|---|
| 任务 1 按时间配对 | `odom.csv`（14 条）、`scans.csv`（15 条） | `paired_scans.csv`（14 行） | 已完成 |
| 任务 2 按位移选帧（0.50 m） | `paired_scans.csv` | `selection_log_050.csv`（14 行）、`keyframes_050.csv`（3 行） | 已完成 |
| 任务 3 阈值对照与回查（0.30 m） | `paired_scans.csv`、`keyframes_050.csv` | `selection_log_030.csv`（14 行）、`keyframes.csv`（5 行）、`threshold_comparison.csv`（14 行） | 已完成 |

**交付文件一览**：

| 文件 | 数据行数 | 说明 |
|---|---:|---|
| `odom.csv` | 14 | 里程计原表（t_ms, x_m, y_m, yaw_deg） |
| `scans.csv` | 15 | 激光扫描原表（scan_id, t_ms, r_left_m, r_front_m, r_right_m） |
| `paired_scans.csv` | 14 | 按时间配对结果，S15 因超限跳过 |
| `selection_log_050.csv` | 14 | 0.50 m 档逐帧记录 |
| `keyframes_050.csv` | 3 | 0.50 m 档关键帧：S01、S06、S13 |
| `selection_log_030.csv` | 14 | 0.30 m 档逐帧记录 |
| `keyframes.csv` | 5 | 0.30 m 档关键帧：S01、S04、S07、S11、S14 |
| `threshold_comparison.csv` | 14 | 两档逐帧对照（keep_030 / keep_050 / diff） |

### 7.2 遇到的问题与解决方法

#### 7.2.1 环境与工具

| 现象 | 原因 | 解决方法 |
|---|---|---|
| `apt update` 输出多条 `W: Target Packages ... is configured multiple times in /etc/apt/sources.list.d/ros-latest.list:1 and .../ros1-latest.list:1` | 软件源列表被重复配置（ROS 官方源与镜像源各写了一次） | 只是警告，不影响 `apt update` 与后续使用；如需彻底消除，可只保留其中一个 `.list` 文件 |
| 不确定 matplotlib 是否可用 | 需要绘制场地图 | 先用 `python3 -c "import matplotlib; print(matplotlib.__version__)"` 检查，确认已装 3.1.2；再用 `apt install` 复核（已是最新版） |
| `pair_scans.py` 运行前发现函数名误写为 `rread_csv` | 定义与调用名字拼写不一致，运行会报 `NameError` | 用 `sed -i 's/rread_csv/read_csv/g' pair_scans.py` 统一改正；重新运行后有效配对 14 行、S15 跳过，结果与手算一致 |
| 担心脚本有语法错误 | 多次修改脚本 | 每个脚本运行前先 `python3 -m py_compile xxx.py`（`draw_room_route.py`、`pair_scans.py`、`select_keyframes_050.py`、`select_keyframes_030.py` 均通过） |

#### 7.2.2 任务 1：按时间配对

| 问题 | 原因 / 表现 | 解决方法 |
|---|---|---|
| 两路消息时刻不同步 | S01 的扫描时刻为 50 ms，落在 `odom.csv` 的 0 ms 与 100 ms 两条记录之间 | 不按行号对应，而是按 `|t_scan − t_odom|` 找最近邻；S01 配对到 `t=0` 的位姿 `(2.0,1.0,0°)`；其测距用扫描时刻的插值位置 `(2.05,1.0)` 计算 |
| 等时差如何取舍 | S01 距 0 ms 与 100 ms 都是 50 ms | `min` 的排序键写成 `(|dt|, t_odom)`：时差相同时取较早的 `t=0`，S01 输出 `odom_t_ms=0, dt_ms=50` |
| 超限帧的处理 | S15 扫描于 1600 ms，最近的里程计是 1400 ms，`dt=200 ms` | 超过 100 ms 上限，不写入 `paired_scans.csv`，并在终端打印 `跳过 S15: ... dt=200 > 100`；用 `grep '^S15,'` 验证文件中确实没有 S15 |
| 原地转向导致里程计时刻不连续 | 转向只记起止姿态，`odom.csv` 中 600 ms 后直接是 800 ms（没有 700 ms 行） | 配对一律按时间戳查找，不假设“相邻行固定差 100 ms”；扫描 S08 的时刻 800 ms 正好对上 800 ms 的转向结束位姿（yaw=90°） |
| 测距公式随朝向改变 | yaw=0° 与 yaw=90° 时左/前/右三束对应的墙面不同 | 分别列出两套公式（yaw=0：左 `6−y`、前 `8−x`、右 `y`；yaw=90：左 `x`、前 `6−y`、右 `8−x`），并用 S01、S08 手算与表内数据核对 |

#### 7.2.3 任务 2：0.50 m 档选帧

| 问题 | 原因 / 表现 | 解决方法 |
|---|---|---|
| 距离恰好等于阈值 | S06 与参照 S01 的距离正好 0.5 m；浮点运算可能得到 `0.49999999999999994` | 判定写成 `dist > 0.50 or math.isclose(dist, 0.50, rel_tol=0.0, abs_tol=1e-9)`；S06 的 `isclose` 为 True，正确判为 KEEP |
| 参照帧应该用哪一帧 | 若拿“上一帧”而不是“最后保留帧”作参照，距离会偏小、关键帧会变多 | 维护 `ref` 变量，只有 `KEEP` 时才执行 `ref = r`；日志显示 S07—S12 的参照都是最后保留的 S06 |
| 原地转向段会不会多选帧 | S08 的 yaw 由 0° 变为 90°，但位置 `(2.6,1.0)` 与 S07 相同 | 选帧只用位移 `hypot(Δx,Δy)`，不看朝向；S08 距离 0.1 m（0.50 档）判 SKIP，符合“朝向留给下周投影”的要求 |
| 距离显示与完整值不一致 | 日志中 `distance_m` 只显示 6 位小数（S13 显示 0.509902，完整值为 `0.5099019513592785`；S08 显示 0.1，浮点为 `0.10000000000000009`） | 6 位小数只用于展示，判断时使用完整的浮点值与 `isclose`；手算时同时给出完整值确认判断不变 |

#### 7.2.4 任务 3：0.30 m 档对照与回查

| 问题 | 原因 / 表现 | 解决方法 |
|---|---|---|
| 能否沿用 0.50 m 档的参照与保留状态 | 各档必须从同一张配对表的首行独立开始 | `select_keyframes_030.py` 重新读取 `paired_scans.csv`，`ref` 从 `None` 开始；输出写入 `keyframes.csv`，与 `keyframes_050.csv` 互不影响 |
| 0.30 m 档边界帧很多 | S04、S07、S11、S14 四帧距离都恰好为 0.300000 m；若只用 `dist > 0.30` 会全部被误判为 SKIP | 同样使用 `>` + `math.isclose(..., abs_tol=1e-9)`；手算脚本输出 `d=0.300000, keep=True`，四帧全部保留 |
| 两档保留结果各不相同 | 阈值越小保留越密 | 0.30 档 5 帧（S01、S04、S07、S11、S14），0.50 档 3 帧（S01、S06、S13）；`compare_thresholds.py` 生成逐行对照表，标出 ONLY_030 / ONLY_050 / BOTH |
| 同一帧在两档下的参照帧不同 | S08 在 0.50 档参照 S06（距离 0.1），在 0.30 档参照 S07（距离 0.000） | 回查时先确认查的是哪一档，再用该档的 `selection_log` 找参照帧；报告的回查示例分别给出 S04（保留，参照 S01）和 S08（跳过，参照 S07） |
| 如何从关键帧回查原始记录 | 只有 `scan_id` 无法核对时间与测距 | 关键帧整行保留 `scan_t_ms`、`odom_t_ms`、`dt_ms` 与位姿、测距，表头、单位、排序与配对表一致；用 `grep` 在 `keyframes → selection_log → paired_scans → scans/odom` 逐表定位，S04 与 S08 的对应行均能一一对上 |
| 复测结果是否稳定 | 担心脚本改动后输出变化 | 重新 `py_compile` 并重跑 `select_keyframes_030.py`，复测前后均为 14 行记录、5 行关键帧，编号 S01、S04、S07、S11、S14 一致 |

### 7.3 主要收获

**时间配对**方面，体会到两路传感器数据“不同步”是常态：扫描时刻可以落在两条里程计记录之间，必须按绝对时差找最近邻，而不是按行号对应；等时差时要取较早项，还要处理超过最大允许时差的数据（S15）。同时，设计数据时刻意安排了 50 ms（等时差）与 1600 ms（超限）两种边界情形，并用 Python 片段和表格逐一手工核对，验证了程序输出。

**关键帧选取**方面，最大的收获是“参照帧是最后保留的帧”这一规则：只有保留当前帧时才更新参照，否则后续距离都会基于错误基准。另一个重点是边界比较：0.50 m 与 0.30 m 两个阈值都出现了“恰好等于阈值”的帧（S06 的 0.5、0.30 档的四帧 0.3），浮点误差会让简单的 `>` 漏掉这些帧，用 `math.isclose(..., abs_tol=1e-9)` 才能既严格又稳健。此外，也确认了选帧只看位移、不看朝向——原地转向的 S08 在两档下都因位置不变而被跳过。

**阈值对照与可追溯性**方面，通过两份独立运行的结果与逐行对照表，直观看到了 0.30 m 档（5 帧）比 0.50 m 档（3 帧）更密、位置分布更均匀，也理解了较低阈值带来的“更密集建图输入”与较高阈值“更精简关键帧”之间的取舍。回查时，从关键帧的 `scan_id` 出发，能沿 `selection_log` → `paired_scans.csv` → `scans.csv` / `odom.csv` 找到每一列的来源，双时间戳与完整表头是能够追溯的前提。

**验证习惯**方面，逐步形成了“先编译检查、再运行、再手算抽查、最后用 grep 回查”的流程：`py_compile` 提前发现语法问题，手算核对程序结果，`grep` 验证文件里实际写了什么，复测确认输出可重复。这些步骤对本次数据的正确性判断起到了关键作用。

### 7.4 不足与改进方向

1. **数据规模较小且为手工设计**：本周的里程计与扫描均为按房间、路线手工构造的 14/15 条记录，后续可改用真实小车在 RTAB-Map 实验中录制的数据，检验算法在噪声、丢帧、时间抖动下的表现。
2. **两个阈值脚本重复**：`select_keyframes_050.py` 与 `select_keyframes_030.py` 只有阈值和输出文件名不同，可改为通过命令行参数（如 `--threshold 0.30`）传入，减少重复代码。
3. **未使用朝向信息**：选帧只按平面位移，转向时位置不变不会产生关键帧；下周的投影步骤需要结合 `yaw_deg` 处理朝向，需进一步设计。
4. **自动化测试不足**：目前主要靠手算与 `grep` 验证，可把等时差、超限、恰好等于阈值等边界用例写成 pytest 单元测试，防止后续改动引入回归。
5. **环境待整理**：`apt` 的重复源警告尚未清理；后续可整理 `sources.list.d`，只保留一个 ROS 源。

### 7.5 本周任务总结

本次 Week4 实验围绕“扫描配对与关键帧选取”完成了三个层层递进的任务：任务 1 用自己设计的 8 m × 6 m 房间与路线构造了 `odom.csv`（14 条）与 `scans.csv`（15 条）两路记录，按时间最近邻（等时差取较早、绝对时差 ≤ 100 ms）成功配出 14 条有效记录，并跳过超限的 S15；任务 2 以“最后保留帧”为参照、按 0.50 m 阈值选出 S01、S06、S13 三帧，验证了恰好等于 0.5 m 的边界帧 S06 能被正确保留；任务 3 从同一份配对表首行独立出发，以 0.30 m 阈值选出 S01、S04、S07、S11、S14 五帧，完成两档数量与位置分布的对照，并对保留记录 S04、跳过记录 S08 完成了从 `keyframes.csv` 到两张原表的完整回查。

最终交付的 `keyframes.csv` 共 5 个关键帧（表头与配对表一致、按扫描时间升序），每个关键帧都带有扫描时刻、里程计时刻、时间差、位姿与三束测距，可作为下一周 RTAB-Map 建图投影的输入；通过 S06、S04 等边界帧验证了浮点阈值比较的稳健性，通过 S04/S08 的回查验证了整套数据的可追溯性。至此，Week4 的任务 1—3 全部完成。

---

> 说明：本报告已完成 Week4 任务 1—3 及实验总结的全部内容。

---

## 附录：绘图脚本 draw_room_route.py

```python
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle
import numpy as np

W, H = 8.0, 6.0

fig, ax = plt.subplots(figsize=(10, 7.5))
ax.add_patch(Rectangle((0, 0), W, H, fill=False, linewidth=2))
ax.set_xlim(-0.9, W + 0.9)
ax.set_ylim(-0.9, H + 0.9)
ax.set_aspect("equal")
ax.set_xlabel("x (m)")
ax.set_ylabel("y (m)")
ax.set_title("Room 8 m x 6 m, origin (0,0), route")
ax.grid(True, linestyle="--", alpha=0.3)

# 坐标轴
ax.annotate("", xy=(W + 0.5, 0), xytext=(0, 0),
            arrowprops=dict(arrowstyle="->", lw=2))
ax.annotate("", xy=(0, H + 0.5), xytext=(0, 0),
            arrowprops=dict(arrowstyle="->", lw=2))
ax.text(W + 0.55, 0.1, "+x")
ax.text(0.1, H + 0.55, "+y")

# 原点
ax.plot(0, 0, "ko")
ax.text(0.12, -0.35, "origin (0,0)")

# 房间尺寸标注
ax.annotate("", xy=(W, -0.45), xytext=(0, -0.45),
            arrowprops=dict(arrowstyle="<->"))
ax.text(W / 2, -0.75, "8 m", ha="center")
ax.annotate("", xy=(-0.45, H), xytext=(-0.45, 0),
            arrowprops=dict(arrowstyle="<->"))
ax.text(-0.80, H / 2, "6 m", va="center", rotation=90)

# 路线：+x 连续小步
x_steps = np.linspace(2.0, 2.6, 7)
y_steps = np.full_like(x_steps, 1.0)
ax.plot(x_steps, y_steps, "o-", color="tab:blue",
        markersize=5, label="small steps +x")

# 原地转向 0 -> 90 deg 示意弧线
turn_x, turn_y = 2.6, 1.0
theta = np.linspace(0, np.pi / 2, 30)
arc_r = 0.22
ax.plot(turn_x + arc_r * np.cos(theta),
        turn_y + arc_r * np.sin(theta),
        color="tab:orange", lw=2)
ax.annotate("", xy=(turn_x, turn_y + arc_r + 0.05),
            xytext=(turn_x + 0.12, turn_y + arc_r - 0.03),
            arrowprops=dict(arrowstyle="->", color="tab:orange", lw=2))
ax.text(turn_x + 0.30, turn_y + 0.05,
        "in-place turn 0->90 deg", color="tab:orange")

# 路线：+y 连续小步
y_steps2 = np.linspace(1.0, 1.6, 7)
x_steps2 = np.full_like(y_steps2, 2.6)
ax.plot(x_steps2, y_steps2, "o-", color="tab:green",
        markersize=5, label="small steps +y")

# 方向箭头
ax.annotate("", xy=(2.55, 1.0), xytext=(2.05, 1.0),
            arrowprops=dict(arrowstyle="->", lw=2, color="tab:blue"))
ax.annotate("", xy=(2.6, 1.55), xytext=(2.6, 1.05),
            arrowprops=dict(arrowstyle="->", lw=2, color="tab:green"))

# 关键点
ax.text(1.95, 0.72, "start (2.0,1.0)")
ax.text(2.68, 0.95, "turn (2.6,1.0)")
ax.text(2.68, 1.65, "end (2.6,1.6)")
ax.legend(loc="upper right")

plt.tight_layout()
plt.savefig("room_route.png", dpi=300)
print("saved room_route.png")
```
