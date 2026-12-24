# Week4 实验报告：扫描配对与关键帧选取

- 项目：基于小车的 RTAB-Map 建图与自主导航
- 姓名：zhang yu
- 学号:2023010219
- 日期：2026-12-22
- 工作目录：`~/cpp_test/Week4`

---

## 一、实验准备与运行方式

### 1.1 目录结构

```text
Week4/
├── data/odom.csv
├── data/scans.csv
├── scripts/pair_scans.py
├── scripts/select_keyframes.py
├── results/paired_scans.csv
├── results/skipped_scans.csv
├── results/keyframe_log_050.csv
├── results/keyframes_050.csv
├── results/keyframe_log_030.csv
├── results/keyframes.csv
```

### 1.2 运行命令

```bash
cd ~/cpp_test/Week4

# 任务 1：按时间配对
python3 scripts/pair_scans.py

# 任务 2：0.50 m 阈值选帧
python3 scripts/select_keyframes.py \
  --threshold 0.50 \
  --keyframes results/keyframes_050.csv \
  --log results/keyframe_log_050.csv

# 任务 3：0.30 m 阈值选帧，生成下周建图输入
python3 scripts/select_keyframes.py \
  --threshold 0.30 \
  --keyframes results/keyframes.csv \
  --log results/keyframe_log_030.csv
```

---

## 二、任务 1：按时间配对

### 2.1 房间与路线设计

矩形房间尺寸：

- `x ∈ [0, 6] m`，向右为 `+x`
- `y ∈ [0, 4] m`，向上为 `+y`
- 原点 `O(0, 0)` 在左下角
- 雷达与车体原点、轴向重合
- 左、前、右三束相对车头分别为 `90°、0°、-90°`
- 车头朝向从 `+x` 逆时针为正，单位度

路线：

1. 起点 `(0.5, 0.5)`，朝 `+x`，`yaw = 0°`；
2. 沿 `+x` 连续小步从 `0.5` 到 `1.6`，每步 `0.1 m`；
3. 在 `(1.6, 0.5)` 原地转向 `0° → 90°`；
4. 沿 `+y` 从 `(1.6, 0.5)` 到 `(1.6, 1.0)`，每步 `0.1 m`。

测距公式：

- 朝 `+x` 时：

```text
r_left  = 4 - y
r_front = 6 - x
r_right = y
```

- 朝 `+y` 时：

```text
r_left  = x
r_front = 4 - y
r_right = 6 - x
```

场地图与路线：

![场地图与路线](../images/task1_room_route.png)

### 2.2 两张原表

`data/odom.csv` 字段：`t_ms,x_m,y_m,yaw_deg`

```csv
t_ms,x_m,y_m,yaw_deg
1000,0.5,0.5,0
1200,0.5,0.5,0
1300,0.6,0.5,0
1400,0.7,0.5,0
1500,0.8,0.5,0
1600,0.9,0.5,0
1700,1.0,0.5,0
1800,1.1,0.5,0
1900,1.2,0.5,0
2000,1.3,0.5,0
2100,1.4,0.5,0
2200,1.5,0.5,0
2300,1.6,0.5,0
2500,1.6,0.5,90
2600,1.6,0.6,90
2700,1.6,0.7,90
2800,1.6,0.8,90
2900,1.6,0.9,90
3000,1.6,1.0,90
```

`data/scans.csv` 字段：`scan_id,t_ms,r_left_m,r_front_m,r_right_m`

```csv
scan_id,t_ms,r_left_m,r_front_m,r_right_m
1,850,3.5,5.5,0.5
2,1100,3.5,5.5,0.5
3,1300,3.5,5.4,0.5
4,1400,3.5,5.3,0.5
5,1500,3.5,5.2,0.5
6,1600,3.5,5.1,0.5
7,1700,3.5,5.0,0.5
8,1800,3.5,4.9,0.5
9,1900,3.5,4.8,0.5
10,2000,3.5,4.7,0.5
11,2100,3.5,4.6,0.5
12,2200,3.5,4.5,0.5
13,2300,3.5,4.4,0.5
14,2400,3.5,4.4,0.5
15,2500,1.6,3.5,4.4
16,2600,1.6,3.4,4.4
17,2700,1.6,3.3,4.4
18,2800,1.6,3.2,4.4
19,2900,1.6,3.1,4.4
20,3000,1.6,3.0,4.4
```

设计说明：

- 各表内时刻互异，`scan_id` 唯一；
- 时间均为整数毫秒，位置和距离为米，朝向为度；
- 故意安排超限、等时差、后续阈值边界三类情况。

### 2.3 配对代码

文件：`scripts/pair_scans.py`

```python
#!/usr/bin/env python3
import csv
from pathlib import Path

MAX_DT_MS = 100

PAIRED_FIELDS = [
    "scan_id", "scan_t_ms", "odom_t_ms", "dt_ms",
    "x_m", "y_m", "yaw_deg",
    "r_left_m", "r_front_m", "r_right_m",
]
SKIPPED_FIELDS = [
    "scan_id", "scan_t_ms", "nearest_odom_t_ms", "dt_ms", "reason",
]

def read_csv(path):
    with open(path, newline="", encoding="utf-8") as f:
        return list(csv.DictReader(f))

def write_csv(path, fieldnames, rows):
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    with open(path, "w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(rows)

def main():
    base = Path(__file__).resolve().parent.parent
    odom = read_csv(base / "data" / "odom.csv")
    scans = read_csv(base / "data" / "scans.csv")

    odom.sort(key=lambda r: int(r["t_ms"]))
    scans.sort(key=lambda r: int(r["t_ms"]))

    paired = []
    skipped = []

    for s in scans:
        scan_t = int(s["t_ms"])
        # 绝对时差最小；平局取 odom 时刻较早者
        best = min(
            odom,
            key=lambda o: (abs(int(o["t_ms"]) - scan_t), int(o["t_ms"]))
        )
        odom_t = int(best["t_ms"])
        dt = abs(odom_t - scan_t)

        if dt <= MAX_DT_MS:
            paired.append({
                "scan_id": s["scan_id"],
                "scan_t_ms": s["t_ms"],
                "odom_t_ms": best["t_ms"],
                "dt_ms": str(dt),
                "x_m": best["x_m"],
                "y_m": best["y_m"],
                "yaw_deg": best["yaw_deg"],
                "r_left_m": s["r_left_m"],
                "r_front_m": s["r_front_m"],
                "r_right_m": s["r_right_m"],
            })
        else:
            skipped.append({
                "scan_id": s["scan_id"],
                "scan_t_ms": s["t_ms"],
                "nearest_odom_t_ms": best["t_ms"],
                "dt_ms": str(dt),
                "reason": f"nearest |dt|={dt} ms > {MAX_DT_MS} ms",
            })

    paired.sort(key=lambda r: int(r["scan_t_ms"]))
    write_csv(base / "results" / "paired_scans.csv", PAIRED_FIELDS, paired)
    write_csv(base / "results" / "skipped_scans.csv", SKIPPED_FIELDS, skipped)

    print(f"paired rows: {len(paired)}")
    print(f"skipped rows: {len(skipped)}")

if __name__ == "__main__":
    main()
```

### 2.4 运行结果

![任务1运行结果](../images/task1_room_route.png)

输出：

```text
paired rows: 19
skipped rows: 1
```

`results/skipped_scans.csv`：

```csv
scan_id,scan_t_ms,nearest_odom_t_ms,dt_ms,reason
1,850,1000,150,nearest |dt|=150 ms > 100 ms
```

`results/paired_scans.csv` 前 4 列为 `scan_id,scan_t_ms,odom_t_ms,dt_ms`，再接位姿三列和测距三列，按扫描时间升序排列：

```csv
scan_id,scan_t_ms,odom_t_ms,dt_ms,x_m,y_m,yaw_deg,r_left_m,r_front_m,r_right_m
2,1100,1000,100,0.5,0.5,0,3.5,5.5,0.5
3,1300,1300,0,0.6,0.5,0,3.5,5.4,0.5
4,1400,1400,0,0.7,0.5,0,3.5,5.3,0.5
5,1500,1500,0,0.8,0.5,0,3.5,5.2,0.5
6,1600,1600,0,0.9,0.5,0,3.5,5.1,0.5
7,1700,1700,0,1.0,0.5,0,3.5,5.0,0.5
8,1800,1800,0,1.1,0.5,0,3.5,4.9,0.5
9,1900,1900,0,1.2,0.5,0,3.5,4.8,0.5
10,2000,2000,0,1.3,0.5,0,3.5,4.7,0.5
11,2100,2100,0,1.4,0.5,0,3.5,4.6,0.5
12,2200,2200,0,1.5,0.5,0,3.5,4.5,0.5
13,2300,2300,0,1.6,0.5,0,3.5,4.4,0.5
14,2400,2300,100,1.6,0.5,0,3.5,4.4,0.5
15,2500,2500,0,1.6,0.5,90,1.6,3.5,4.4
16,2600,2600,0,1.6,0.6,90,1.6,3.4,4.4
17,2700,2700,0,1.6,0.7,90,1.6,3.3,4.4
18,2800,2800,0,1.6,0.8,90,1.6,3.2,4.4
19,2900,2900,0,1.6,0.9,90,1.6,3.1,4.4
20,3000,3000,0,1.6,1.0,90,1.6,3.0,4.4
```

### 2.5 跳过原因与两种时差手工核对

**1. 等时差核对**

`scan_id = 2`，`scan_t = 1100 ms`：

- 到 `odom t=1000 ms`：`|1000 - 1100| = 100 ms`
- 到 `odom t=1200 ms`：`|1200 - 1100| = 100 ms`

两种时差相同，按规则取较早项 `1000 ms`。`dt = 100 ms <= 100 ms`，接受配对。

**2. 超限跳过核对**

`scan_id = 1`，`scan_t = 850 ms`：

- 到 `odom t=1000 ms`：`|1000 - 850| = 150 ms`
- `150 ms > 100 ms`，超出允许范围，跳过，不写入 `paired_scans.csv`，只记录在 `skipped_scans.csv`。

---

## 三、任务 2：按位移选取关键帧（0.50 m）

### 3.1 选帧规则

- 保留第一条有效配对；
- 其后每帧与**最后保留的帧**比较平面距离；
- 距离达到 `0.50 m` 就保留整行，并更新参照帧；
- 只有保留当前帧才更新参照，跳过帧不更新参照；
- 朝向 `yaw_deg` 不参与选帧，只用位移。

### 3.2 选帧代码

文件：`scripts/select_keyframes.py`

```python
#!/usr/bin/env python3
import argparse
import csv
import math
from pathlib import Path

EPS = 1e-9

KEYFRAME_FIELDS = [
    "scan_id", "scan_t_ms", "odom_t_ms", "dt_ms",
    "x_m", "y_m", "yaw_deg",
    "r_left_m", "r_front_m", "r_right_m",
]

LOG_FIELDS = [
    "current_scan_id", "current_scan_t_ms",
    "ref_scan_id", "ref_scan_t_ms",
    "distance_m", "threshold_m",
    "decision", "reason",
]

def read_csv(path):
    with open(path, newline="", encoding="utf-8") as f:
        return list(csv.DictReader(f))

def write_csv(path, fieldnames, rows):
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    with open(path, "w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(rows)

def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--threshold", type=float, required=True)
    parser.add_argument("--keyframes", required=True)
    parser.add_argument("--log", required=True)
    args = parser.parse_args()

    base = Path(__file__).resolve().parent.parent
    rows = read_csv(base / "results" / "paired_scans.csv")

    last = None
    kept = []
    log_rows = []

    for row in rows:
        if last is None:
            ref = row
            distance = 0.0
            keep = True
            reason = "first valid pair"
        else:
            ref = last
            distance = math.hypot(
                float(row["x_m"]) - float(ref["x_m"]),
                float(row["y_m"]) - float(ref["y_m"]),
            )
            keep = distance >= args.threshold - EPS
            reason = (
                "keep: distance >= threshold (incl. boundary tolerance)"
                if keep else
                "skip: distance < threshold"
            )

        if keep:
            kept.append(row)
            last = row

        log_rows.append({
            "current_scan_id": row["scan_id"],
            "current_scan_t_ms": row["scan_t_ms"],
            "ref_scan_id": ref["scan_id"],
            "ref_scan_t_ms": ref["scan_t_ms"],
            "distance_m": f"{distance:.9f}",
            "threshold_m": f"{args.threshold:.2f}",
            "decision": "KEEP" if keep else "SKIP",
            "reason": reason,
        })

    write_csv(base / args.keyframes, KEYFRAME_FIELDS, kept)
    write_csv(base / args.log, LOG_FIELDS, log_rows)

    print(f"threshold={args.threshold:.2f} kept={len(kept)} log={len(log_rows)}")

if __name__ == "__main__":
    main()
```

### 3.3 0.50 m 运行结果

运行：

```bash
python3 scripts/select_keyframes.py \
  --threshold 0.50 \
  --keyframes results/keyframes_050.csv \
  --log results/keyframe_log_050.csv
```

输出：

```text
threshold=0.50 kept=4 log=19
```

`results/keyframes_050.csv`：

```csv
scan_id,scan_t_ms,odom_t_ms,dt_ms,x_m,y_m,yaw_deg,r_left_m,r_front_m,r_right_m
2,1100,1000,100,0.5,0.5,0,3.5,5.5,0.5
7,1700,1700,0,1.0,0.5,0,3.5,5.0,0.5
12,2200,2200,0,1.5,0.5,0,3.5,4.5,0.5
20,3000,3000,0,1.6,1.0,90,1.6,3.0,4.4
```

### 3.4 逐帧记录与连续小步、原地转向参照检查

逐帧记录见 `results/keyframe_log_050.csv`。关键段说明：

- 首条有效配对 `scan_id=2` 直接保留，参照为自身；
- `scan_id=3~6` 参照 `2`，距离分别为 `0.1、0.2、0.3、0.4 m`，均小于 `0.50 m`，跳过，参照保持 `2`；
- `scan_id=7` 与参照 `2` 距离恰好 `0.50 m`，保留，参照更新为 `7`；
- `scan_id=8~11` 参照 `7`，距离 `0.1~0.4 m`，跳过；
- `scan_id=12` 与参照 `7` 距离恰好 `0.50 m`，保留，参照更新为 `12`；
- `scan_id=13、14、15、16、17、18、19` 参照 `12`，距离 `0.1~0.4 m`，跳过；
- `scan_id=20` 与参照 `12` 距离恰好 `0.50 m`，保留。

原地转向段检查：

- `scan_id=14` 的 `scan_t=2400`，与 odom `2300`、`2500` 等时差，取较早 `2300`，位姿 `(1.6, 0.5, 0°)`；
- `scan_id=15` 配对到 `odom 2500`，位姿 `(1.6, 0.5, 90°)`；
- 二者位置相同、位移为 `0`，不保留，参照不更新，符合“只按位移选帧”的规则。

### 3.5 一段手算对照

以 `scan_id=7` 为例：

```text
参照帧 scan_id=2 位置：(0.5, 0.5)
当前帧 scan_id=7 位置：(1.0, 0.5)
dx = 1.0 - 0.5 = 0.5
dy = 0.5 - 0.5 = 0.0
distance = hypot(0.5, 0.0) = 0.5 m
0.5 m >= 0.50 m，保留
```

### 3.6 位移边界比较精度

- 平面距离使用 `math.hypot(dx, dy)` 双精度浮点计算；
- 判断条件使用 `distance >= threshold - 1e-9`；
- 日志中距离保留 9 位小数；
- 容差 `1e-9 m` 用于抵消二进制浮点表示误差，避免“数学上恰好等于阈值”的距离被误判为小于阈值。

---

## 四、任务 3：比较阈值并提交建图输入

### 4.1 0.30 m 档运行

从同一份 `results/paired_scans.csv` 首行重新开始：

```bash
python3 scripts/select_keyframes.py \
  --threshold 0.30 \
  --keyframes results/keyframes.csv \
  --log results/keyframe_log_030.csv
```

输出：

```text
threshold=0.30 kept=5 log=19
```

### 4.2 两档对照表

| 阈值 | 保留关键帧编号 | 数量 | 位置分布 | 说明 |
|---|---|---|---|---|
| `0.50 m` | `2, 7, 12, 20` | 4 | 沿 `+x`：`0.5、1.0、1.5`；转向后 `(1.6, 1.0)` | 7、12、20 均恰达阈值 |
| `0.30 m` | `2, 5, 8, 11, 18` | 5 | 沿 `+x`：`0.5、0.8、1.1、1.4`；转向后 `(1.6, 0.8)` | 5、8、11 恰达阈值；18 与参照 11 距离约 0.3606 m |

取舍差异：

- `0.30 m` 阈值更小，沿 `+x` 段保留更密，多保留 `5、8、11`，少了 `7、12`；
- 转向后，`0.30 m` 档先保留 `18`，`0.50 m` 档保留 `20`；
- 两档都从同一条 `scan_id=2` 开始，独立重新累积参照，互不影响。

### 4.3 `keyframes.csv`（0.30 m 档，下周建图输入）

表头、单位和排序与 `paired_scans.csv` 一致，共 5 行有效关键帧：

```csv
scan_id,scan_t_ms,odom_t_ms,dt_ms,x_m,y_m,yaw_deg,r_left_m,r_front_m,r_right_m
2,1100,1000,100,0.5,0.5,0,3.5,5.5,0.5
5,1500,1500,0,0.8,0.5,0,3.5,5.2,0.5
8,1800,1800,0,1.1,0.5,0,3.5,4.9,0.5
11,2100,2100,0,1.4,0.5,0,3.5,4.6,0.5
18,2800,2800,0,1.6,0.8,90,1.6,3.2,4.4
```

下周按实际行数 5 行进行投影。

### 4.4 按编号回查原表与参照帧

**1. 保留记录：`scan_id = 8`**

- `scans.csv` 对应行：`8,1800,3.5,4.9,0.5`
- `odom.csv` 对应行：`1800,1.1,0.5,0`
- `paired_scans.csv` 行：`scan_id=8, scan_t=1800, odom_t=1800, dt=0`
- `keyframes.csv` 中保留该行；
- 参照帧：`scan_id=5`，位置 `(0.8, 0.5)`；
- 距离：`hypot(1.1-0.8, 0.5-0.5) = 0.30 m`，达到 `0.30 m`，保留。

**2. 已配对但跳过：`scan_id = 7`**

- `scans.csv` 对应行：`7,1700,3.5,5.0,0.5`
- `odom.csv` 对应行：`1700,1.0,0.5,0`
- `paired_scans.csv` 行：`scan_id=7, scan_t=1700, odom_t=1700, dt=0`
- 未进入 `keyframes.csv`；
- 参照帧：`scan_id=5`，位置 `(0.8, 0.5)`；
- 距离：`hypot(1.0-0.8, 0.5-0.5) = 0.20 m < 0.30 m`，跳过。

### 4.5 等阈值边界与浮点误差核查

在 `0.30 m` 档中，`scan_id=11` 与参照 `scan_id=8`：

```text
x: 1.4 - 1.1 = 0.2999999999999998
y: 0.5 - 0.5 = 0.0
```

直接写 `distance >= 0.30` 时，该距离会被浮点误差判为小于 `0.30`，导致 `scan_id=11` 被错误跳过。代码中使用：

```python
keep = distance >= args.threshold - 1e-9
```

将判断改为带 `1e-9 m` 容差的“达到阈值”，从而正确保留 `scan_id=11`，避免浮点误差影响边界判断。

---

## 五、一处调整记录与复测前后结果

**调整前**：`0.30 m` 档最初使用严格比较：

```python
keep = distance >= args.threshold
```

**问题现象**：`scan_id=11` 与参照 `scan_id=8` 的横坐标差为 `1.4 - 1.1 = 0.2999999999999998`，被判定为 `< 0.30`，导致 `scan_id=11` 被跳过，`keyframes.csv` 只有 4 行：`2、5、8、18`。这与手算 `1.4 - 1.1 = 0.3` 应保留的结论不一致。

**调整理由**：平面距离由 `math.hypot` 计算，二进制浮点无法精确表示 `0.3`，恰好等于阈值的边界必须引入极小容差，否则“达到阈值”会被误判为“未达到”。

**调整方法**：改为：

```python
EPS = 1e-9
keep = distance >= args.threshold - EPS
```

**复测结果**：重新运行 `0.30 m` 档，输出 `kept=5`，`keyframes.csv` 恢复为 `2、5、8、11、18` 共 5 行，`scan_id=11` 被正确保留；`0.50 m` 档结果仍为 `2、7、12、20` 共 4 行，未受影响。

---

## 六、提交文件清单

```text
Week4/
├── data/
│   ├── odom.csv
│   └── scans.csv
├── scripts/
│   ├── pair_scans.py
│   └── select_keyframes.py
├── results/
│   ├── paired_scans.csv
│   ├── skipped_scans.csv
│   ├── keyframe_log_050.csv
│   ├── keyframes_050.csv
│   ├── keyframe_log_030.csv
│   └── keyframes.csv
├── images/
│   ├── task1_room_route.png
│   ├── room_route.svg
│   └── 0.3and0.5.png
└── docs/
    └── team_姓名_week4_final.md
```

---

## 七、总结

本周完成了扫描与里程计的时间最近邻配对、基于最后保留帧的位移关键帧选取，以及 `0.50 m` 与 `0.30 m` 两档阈值对照。核心结论：

1. 配对必须先比绝对时差，平局取较早 odom，且 `|dt| <= 100 ms` 才接受；
2. 关键帧参照只在保留当前帧时更新，原地转向位移为 0 不触发更新；
3. 位移边界比较需要 `1e-9 m` 容差，避免浮点误差破坏“恰好达到阈值”的判断；
4. 下周建图输入使用 `0.30 m` 档 `keyframes.csv`，共 5 行。
```
