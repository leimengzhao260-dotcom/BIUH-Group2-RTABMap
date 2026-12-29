# 任选一帧从原始距离复算一束车体坐标

公式（雷达/车体系外参 tx, ty, tyaw，束角 beam_angle_rad，原始距离 r）：

vx = tx + r * cos(tyaw + beam_angle_rad)
vy = ty + r * sin(tyaw + beam_angle_rad)

其中 beam_angle_rad = angle_min + raw_beam_index * angle_increment。

若已有实车数据，取 `results/recompute_example.json` 中的帧号、原始束号、束角、距离和外参，
代入上式，与表中的 vehicle_x_m / vehicle_y_m 对比，误差应为数值舍入量级（<=1e-6）。
若目前为 MISSING_INPUT，待补齐实车录包并重跑 `process_real_scan.py` 后，
此文件会自动生成对应复算值，再补填实际数值。
