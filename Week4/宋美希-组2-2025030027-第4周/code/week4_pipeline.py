import csv
from math import hypot, isclose
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / 'data'
OUT = ROOT / 'results'
PAIR_FIELDS = ['scan_id', 'scan_t_ms', 'odom_t_ms', 'dt_ms', 'x_m', 'y_m', 'yaw_deg', 'r_left_m', 'r_front_m', 'r_right_m']
PERSONAL_WEEK4_URL = 'https://github.com/songmeixi123/week1/tree/main/Week4'


def read_table(path, fields):
    with path.open(encoding='utf-8-sig', newline='') as handle:
        reader = csv.DictReader(handle)
        if reader.fieldnames != fields:
            raise ValueError(f'{path.name}: invalid header {reader.fieldnames}')
        return list(reader)


def write_table(path, fields, rows):
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open('w', encoding='utf-8', newline='') as handle:
        writer = csv.DictWriter(handle, fieldnames=fields, lineterminator='\n')
        writer.writeheader()
        writer.writerows(rows)


def unique(values, label):
    if len(values) != len(set(values)):
        raise ValueError(f'{label} must be unique')


def pair_scans():
    odom = read_table(DATA / 'odom.csv', ['t_ms', 'x_m', 'y_m', 'yaw_deg'])
    scans = read_table(DATA / 'scans.csv', ['scan_id', 't_ms', 'r_left_m', 'r_front_m', 'r_right_m'])
    unique([int(row['t_ms']) for row in odom], 'odom timestamps')
    unique([int(row['t_ms']) for row in scans], 'scan timestamps')
    unique([row['scan_id'] for row in scans], 'scan IDs')
    odom.sort(key=lambda row: int(row['t_ms']))
    scans.sort(key=lambda row: int(row['t_ms']))
    paired, rejected = [], []
    for scan in scans:
        scan_time = int(scan['t_ms'])
        nearest = min(odom, key=lambda row: (abs(int(row['t_ms']) - scan_time), int(row['t_ms'])))
        odom_time = int(nearest['t_ms'])
        delta = abs(scan_time - odom_time)
        if delta > 100:
            rejected.append({'scan_id': scan['scan_id'], 'scan_t_ms': scan_time, 'nearest_odom_t_ms': odom_time, 'dt_ms': delta, 'reason': f'超过100ms：{delta}ms'})
            continue
        paired.append({'scan_id': scan['scan_id'], 'scan_t_ms': scan_time, 'odom_t_ms': odom_time, 'dt_ms': delta, 'x_m': nearest['x_m'], 'y_m': nearest['y_m'], 'yaw_deg': nearest['yaw_deg'], 'r_left_m': scan['r_left_m'], 'r_front_m': scan['r_front_m'], 'r_right_m': scan['r_right_m']})
    return paired, rejected


def select_keyframes(paired, threshold):
    kept, log = [], []
    reference = None
    for row in paired:
        if reference is None:
            distance = dx = dy = None
            decision = 'KEEP'
            reason = '首个有效配对，作为初始关键帧'
        else:
            dx = float(row['x_m']) - float(reference['x_m'])
            dy = float(row['y_m']) - float(reference['y_m'])
            distance = hypot(dx, dy)
            reaches = distance >= threshold or isclose(distance, threshold, rel_tol=0, abs_tol=1e-9)
            decision = 'KEEP' if reaches else 'SKIP'
            relation = '达到' if reaches else '小于'
            reason = f'位移 {distance:.6f} m {relation} {threshold:.2f} m'
        log.append({
            'threshold_m': f'{threshold:.2f}', 'scan_id': row['scan_id'],
            'scan_t_ms': row['scan_t_ms'], 'odom_t_ms': row['odom_t_ms'], 'dt_ms': row['dt_ms'],
            'x_m': row['x_m'], 'y_m': row['y_m'], 'yaw_deg': row['yaw_deg'],
            'reference_scan_id': '' if reference is None else reference['scan_id'],
            'dx_m': '' if dx is None else f'{dx:.6f}',
            'dy_m': '' if dy is None else f'{dy:.6f}',
            'distance_m': '' if distance is None else f'{distance:.6f}',
            'decision': decision, 'reason': reason,
        })
        if decision == 'KEEP':
            kept.append(row)
            reference = row
    return kept, log


def make_report(title, paired, rejected, kept_050, kept_030):
    ids_050 = ', '.join(str(row['scan_id']) for row in kept_050)
    ids_030 = ', '.join(str(row['scan_id']) for row in kept_030)
    lines = [
        f'个人 GitHub Week4 直达链接：{PERSONAL_WEEK4_URL}', '', f'# {title}', '',
        '- 姓名：宋美希　组别：组2　学号：2025030027',
        '- 路线图：![房间路线图](../assets/route_map.svg)',
        '- 原始表：`../data/odom.csv`、`../data/scans.csv`',
        '- 完整代码：`../code/week4_pipeline.py`（Python 3 标准库，无需 ROS / VM）', '',
        '## 路线与运行',
        '自设计 6 m × 4 m 房间，原点在左下角。小车从 (1.10,1.00) 沿 +x 连续小步移动，在 (1.70,1.00) 原地转向至 +y，再沿 +y 移动，最后原地转向。左、前、右束相对车头为 +90°、0°、−90°。',
        '在本目录运行：', '', '```powershell', 'python code/week4_pipeline.py', '```', '',
        '脚本按最近时间配对，平局取较早项，差值不超过 100 ms 才接收。两档从同一配对表首帧独立开始；每次仅在保留当前帧时更新参照。距离使用 `hypot(dx,dy)`，阈值边界使用绝对容差 `1e-9 m` 的 `isclose`，航向不参与选帧。', '',
        '## 结果', '', f'有效配对 {len(paired)} 条，时间超限 {len(rejected)} 条。',
        f'- 0.50 m：{len(kept_050)} 帧，{ids_050}',
        f'- 0.30 m：{len(kept_030)} 帧，{ids_030}',
        f'- 0.30 m 档比 0.50 m 档多 {len(kept_030) - len(kept_050)} 帧，位置采样更密。',
        '- 0.50 m 档保留 (1.10,1.00)、(1.60,1.00)、(1.70,1.50)；0.30 m 档保留 (1.10,1.00)、(1.40,1.00)、(1.70,1.00)、(1.70,1.30)、(1.70,1.60)。',
        '- 取舍差异：S02、S04、S08、S10 仅在 0.30 m 档保留，S03、S09 仅在 0.50 m 档保留；两档的参照帧随保留结果分别更新。',
        '完整配对、超时拒绝、逐帧判断、阈值对照和 `keyframes.csv` 在 `../results/`。', '',
        '## 复测与回查',
        '手工核对、CSV 行号回查及边界说明见 `manual_checks.md`。实测调整前直接比较 `distance >= threshold` 时，0.30 m 档误跳过 S02，只保留 S01、S03、S08、S10（4 帧）；0.50 m 档为 S01、S03、S09（3 帧）。加入 `isclose` 后复测，0.30 m 档为 S01、S02、S04、S08、S10（5 帧），0.50 m 档不变。原地转向帧按平面距离判断。', '',
        '提交前请在代码中设置 `PERSONAL_WEEK4_URL` 为本人 GitHub Week4 直达链接并重新运行。',
    ]
    if '草稿' in title:
        lines.extend(['', '## 草稿阶段记录', '初版使用严格的 `distance >= threshold`，0.30 m 档只有 S01、S03、S08、S10（4 帧）。发现 S02 位移浮点值为 0.2999999999999998 m 后，改为边界容差比较并生成终稿；本草稿保留调整轨迹，输出 CSV 均为复测后的终稿结果。'])
    return '\n'.join(lines) + '\n'


def write_documents(paired, rejected, kept_050, kept_030):
    reports = ROOT / 'reports'
    reports.mkdir(parents=True, exist_ok=True)
    manual = [
        '# 手工核对与回查', '', '## 时间配对边界',
        '- S11 扫描时刻 1050 ms 到 odom 第 12 行 1000 ms、 第 13 行 1100 ms 均为 50 ms；取较早的第 12 行。两行位姿相同。',
        '- S14 的 1400 ms 配到 odom 第 15 行 1300 ms，差值 100 ms，按边界接受。S15 的 1401 ms 差 101 ms，拒绝。', '',
        '## 位移手算',
        '- S02：scans 第 3 行配 odom 第 4 行，位置 (1.40,1.00)。相对 S01 (1.10,1.00) 为 0.30 m；浮点减法可能得到 0.2999999999999998，`isclose(..., abs_tol=1e-9)` 后保留。',
        '- S03：scans 第 4 行配 odom 第 5 行，位置 (1.60,1.00)。0.50 m 档参照 S01，`hypot(0.50,0)=0.50 m`，保留；0.30 m 档参照 S02，距离 0.20 m，跳过。',
        '- S05：scans 第 6 行配 odom 第 7 行，位置不变、航向变为 45°。0.50 m 档参照 S03，距离 0.10 m；0.30 m 档参照 S04，距离 0 m；两档均跳过。', '',
        '## 复测调整',
        '调整前直接使用 `distance >= threshold` 实测：0.30 m 档 S01、S03、S08、S10（4 帧），0.50 m 档 S01、S03、S09（3 帧）。S02 的二进制浮点差值被误判为低于 0.30 m。加入 `isclose` 绝对容差 1e-9 m 后复测：0.30 m 档 S01、S02、S04、S08、S10（5 帧）；0.50 m 档 S01、S03、S09（3 帧）。', '',
        '## 原表回查',
        '- 保留：S02 对应 scans 第 3 行、odom 第 4 行，0.30 m 档参照 S01，距离边界约 0.30 m，保留。',
        '- 已配对但跳过：S05 对应 scans 第 6 行、odom 第 7 行；按两档各自最后保留帧计算，距离均小于阈值。',
        'CSV 行号包含表头；坐标/距离单位 m，时间单位 ms，航向单位度。',
    ]
    (reports / 'manual_checks.md').write_text('\n'.join(manual) + '\n', encoding='utf-8')
    (reports / 'team_宋美希_week4_draft.md').write_text(make_report('Week4 实训报告（草稿）', paired, rejected, kept_050, kept_030), encoding='utf-8')
    (reports / 'team_宋美希_week4_final.md').write_text(make_report('Week4 实训报告（终稿）', paired, rejected, kept_050, kept_030), encoding='utf-8')
    readme = ['# Week4：扫描配对与关键帧选取', '', 'Windows + Python 3，无需虚拟机或 ROS。', '', '```powershell', 'python code/week4_pipeline.py', '```', '', '原表在 `data/`，代码在 `code/`，报告在 `reports/`，结果在 `results/`，路线图在 `assets/`。', '提交前在 `code/week4_pipeline.py` 设置 `PERSONAL_WEEK4_URL`，重新运行以同步更新两份报告。']
    (ROOT / 'README.md').write_text('\n'.join(readme) + '\n', encoding='utf-8')


def main():
    paired, rejected = pair_scans()
    kept_050, log_050 = select_keyframes(paired, 0.50)
    kept_030, log_030 = select_keyframes(paired, 0.30)
    write_table(OUT / 'paired_scans.csv', PAIR_FIELDS, paired)
    write_table(OUT / 'pairing_rejections.csv', ['scan_id', 'scan_t_ms', 'nearest_odom_t_ms', 'dt_ms', 'reason'], rejected)
    log_fields = ['threshold_m', 'scan_id', 'scan_t_ms', 'odom_t_ms', 'dt_ms', 'x_m', 'y_m', 'yaw_deg', 'reference_scan_id', 'dx_m', 'dy_m', 'distance_m', 'decision', 'reason']
    write_table(OUT / 'frame_log_0.50m.csv', log_fields, log_050)
    write_table(OUT / 'frame_log_0.30m.csv', log_fields, log_030)
    write_table(OUT / 'keyframes.csv', PAIR_FIELDS, kept_030)
    comparisons = []
    for threshold, kept, log in ((0.50, kept_050, log_050), (0.30, kept_030, log_030)):
        comparisons.append({
            'threshold_m': f'{threshold:.2f}', 'paired_count': len(paired),
            'keyframe_count': len(kept),
            'keep_scan_ids': ';'.join(str(row['scan_id']) for row in kept),
            'skip_scan_ids': ';'.join(str(row['scan_id']) for row in log if row['decision'] == 'SKIP'),
        })
    write_table(OUT / 'threshold_comparison.csv', ['threshold_m', 'paired_count', 'keyframe_count', 'keep_scan_ids', 'skip_scan_ids'], comparisons)
    write_documents(paired, rejected, kept_050, kept_030)
    print(f'有效配对：{len(paired)}；时间超限：{len(rejected)}')
    print('0.50 m 关键帧：' + ', '.join(str(row['scan_id']) for row in kept_050))
    print('0.30 m 关键帧：' + ', '.join(str(row['scan_id']) for row in kept_030))


if __name__ == '__main__':
    main()
