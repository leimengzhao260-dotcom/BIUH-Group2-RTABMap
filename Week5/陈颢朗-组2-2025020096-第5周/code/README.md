# Week5 复现

Python 3.12，macOS ARM64 已验证。工作目录为本 README 所在的 code 文件夹。将组内共享的 week5_laser.bag 放到上一级 data/ 下，或改用实际路径。读取全包约 58.17 秒，无需安装 ROS。原包 SHA-256 为 `961d101ee025b1b41d6717b5cdd83a2308a0ecc31eb4096bd0c472318b8fcea8`。

```bash
python3.12 -m venv .venv
.venv/bin/python -m pip install -r requirements.txt
.venv/bin/python main.py ../data/week5_laser.bag --gate 0.08
.venv/bin/python check.py
```

main.py 调用 prepare.py，按文件所在位置输出到上一级 results 和 imgs。重复运行会更新同名结果。固定基线 0.20 m，--gate 仅改复测门限。check.py 针对本周原始输入，使用全距离矩阵复核最终最近邻。读包时用消息定义注册 TFMessage，不要求启动 roscore。原始记录和本地环境均不入库。

扫描按原戳升序编号，从 L0001 起。frames.csv 保留原消息序号 seq 和录包写入时间 bag_ns。scans.npz 的每帧 _idx 是有效原束号（从 0 起），只有关键帧另存等长的 _ranges 和 _xyz，按同一下标取值。完整原始扫描由组内包按 seq 与 scan_ns 回查。外参表四元数顺序为 x、y、z、w。动态外参只支持本次确认数值恒定的安装记录，换包若变化则停止，须另行实现插值。

```python
import numpy as np
with np.load('../results/scans.npz', allow_pickle=False) as data:
    k = np.flatnonzero(data['L0003_idx'] == 500)[0]
    print(data['L0003_ranges'][k], data['L0003_xyz'][k])
```

每个实验目录的 edges.csv 为全部候选，week6.csv 只含通过行。推荐使用 baseline/week6.csv，复测单独保存，不能拼接两版。平移单位米，偏航弧度，时间戳以整数纳秒读入。
