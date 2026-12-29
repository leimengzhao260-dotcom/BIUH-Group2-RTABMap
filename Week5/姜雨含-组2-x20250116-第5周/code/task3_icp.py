import csv
import math
from pathlib import Path

import numpy as np
import matplotlib.pyplot as plt
from scipy.spatial import cKDTree

base = Path(__file__).resolve().parent
results = base / "results"
images = base.parent / "imgs"

# 配准参数
MAX_ITER = 50
TOLERANCE = 1e-5
GATE = 0.50          # 最近邻距离门限，单位：米
RETEST_GATE = 0.30   # 复测只改变这个门限

# 暂定接受条件；结果出来后结合图和场地再讨论
MIN_PAIRS = 30
MIN_OVERLAP = 0.30
MAX_RMSE = 0.20


def read_csv(path):
    with path.open(newline="", encoding="utf-8") as f:
        return list(csv.DictReader(f))


def pose_matrix(row):
    x = float(row["x_m"])
    y = float(row["y_m"])
    yaw = float(row["yaw_rad"])
    c, s = math.cos(yaw), math.sin(yaw)

    return np.array([
        [c, -s, x],
        [s,  c, y],
        [0,  0, 1]
    ])


def transform_points(points, matrix):
    return points @ matrix[:2, :2].T + matrix[:2, 2]


def metrics(source, target, matrix, gate):
    moved = transform_points(source, matrix)
    distances, indices = cKDTree(target).query(moved, k=1)
    mask = distances <= gate
    count = int(mask.sum())
    overlap = count / len(source) if len(source) else 0.0
    rmse = float(np.sqrt(np.mean(distances[mask] ** 2))) if count else float("nan")
    return count, overlap, rmse, mask, indices


def icp(source, target, initial, gate):
    matrix = initial.copy()
    converged = False
    iterations = 0

    for iteration in range(1, MAX_ITER + 1):
        moved = transform_points(source, matrix)
        distances, indices = cKDTree(target).query(moved, k=1)
        mask = distances <= gate

        if mask.sum() < 3:
            break

        # 用对应点求刚体变换
        a = moved[mask]
        b = target[indices[mask]]
        a_center = a.mean(axis=0)
        b_center = b.mean(axis=0)

        u, _, vt = np.linalg.svd((a - a_center).T @ (b - b_center))
        rotation = vt.T @ u.T

        # 排除镜像
        if np.linalg.det(rotation) < 0:
            vt[-1, :] *= -1
            rotation = vt.T @ u.T

        translation = b_center - rotation @ a_center
        delta = np.eye(3)
        delta[:2, :2] = rotation
        delta[:2, 2] = translation

        matrix = delta @ matrix
        iterations = iteration

        angle_change = abs(math.atan2(rotation[1, 0], rotation[0, 0]))
        if np.linalg.norm(translation) < TOLERANCE and angle_change < TOLERANCE:
            converged = True
            break

    count, overlap, rmse, _, _ = metrics(source, target, matrix, gate)
    return matrix, iterations, converged, count, overlap, rmse


def xy_yaw(matrix):
    return (
        matrix[0, 2],
        matrix[1, 2],
        math.atan2(matrix[1, 0], matrix[0, 0])
    )


def judge(converged, count, overlap, rmse):
    reasons = []

    if not converged:
        reasons.append("not_converged")
    if count < MIN_PAIRS:
        reasons.append("too_few_pairs")
    if overlap < MIN_OVERLAP:
        reasons.append("low_overlap")
    if not math.isfinite(rmse) or rmse > MAX_RMSE:
        reasons.append("high_rmse")

    return ("reject", ";".join(reasons)) if reasons else ("accept", "passed")


def draw_overlay(target, source, matrix, title, filename):
    moved = transform_points(source, matrix)

    fig, ax = plt.subplots(figsize=(7, 6))
    ax.scatter(target[:, 0], target[:, 1], s=2, label="old frame i")
    ax.scatter(moved[:, 0], moved[:, 1], s=2, label="new frame j")
    ax.set_aspect("equal", adjustable="box")
    ax.set_xlabel("x in frame i (m)")
    ax.set_ylabel("y in frame i (m)")
    ax.set_title(title)
    ax.grid(True, alpha=0.3)
    ax.legend()
    fig.tight_layout()
    fig.savefig(filename, dpi=150)
    plt.close(fig)


# 按关键帧表顺序读取
frames = read_csv(results / "task2_keyframes.csv")
point_rows = read_csv(results / "task2_points.csv")

points_by_frame = {}
for row in point_rows:
    frame_id = row["scan_id"]
    points_by_frame.setdefault(frame_id, []).append(
        [float(row["x_base_m"]), float(row["y_base_m"])]
    )

points_by_frame = {
    frame_id: np.asarray(points, dtype=float)
    for frame_id, points in points_by_frame.items()
}

fields = [
    "frame_i", "frame_j",
    "init_x_m", "init_y_m", "init_yaw_rad",
    "x_m", "y_m", "yaw_rad",
    "iterations", "converged", "correspondences",
    "source_points", "overlap", "rmse_m",
    "decision", "reason"
]

output_path = results / "task3_constraints.csv"
first_pair = None

with output_path.open("w", newline="", encoding="utf-8") as f:
    writer = csv.DictWriter(f, fieldnames=fields)
    writer.writeheader()

    for old, new in zip(frames, frames[1:]):
        old_id = old["scan_id"]
        new_id = new["scan_id"]

        # 方向：将新帧 j 的点变换到旧帧 i
        initial = np.linalg.inv(pose_matrix(old)) @ pose_matrix(new)
        init_x, init_y, init_yaw = xy_yaw(initial)

        row = {
            "frame_i": old_id,
            "frame_j": new_id,
            "init_x_m": init_x,
            "init_y_m": init_y,
            "init_yaw_rad": init_yaw
        }

        target = points_by_frame.get(old_id)
        source = points_by_frame.get(new_id)

        if target is None or source is None or len(target) < 3 or len(source) < 3:
            row.update(decision="reject", reason="missing_points")
            writer.writerow(row)
            continue

        matrix, iterations, converged, count, overlap, rmse = icp(
            source, target, initial, GATE
        )
        x, y, yaw = xy_yaw(matrix)
        decision, reason = judge(converged, count, overlap, rmse)

        row.update({
            "x_m": x,
            "y_m": y,
            "yaw_rad": yaw,
            "iterations": iterations,
            "converged": converged,
            "correspondences": count,
            "source_points": len(source),
            "overlap": overlap,
            "rmse_m": rmse,
            "decision": decision,
            "reason": reason
        })
        writer.writerow(row)

        if first_pair is None:
            first_pair = (old_id, new_id, target, source, initial, matrix)

print("关键帧数：", len(frames))
print("候选约束数：", max(0, len(frames) - 1))
print("约束表：", output_path)

# 第一对帧：画初值、原门限结果和复测结果
if first_pair is not None:
    old_id, new_id, target, source, initial, final = first_pair

    draw_overlay(
        target, source, initial,
        "Initial: frame {} to {}".format(new_id, old_id),
        images / "task3_initial.png"
    )

    draw_overlay(
        target, source, final,
        "ICP gate 0.50 m",
        images / "task3_gate_050.png"
    )

    retest, n, converged, count, overlap, rmse = icp(
        source, target, initial, RETEST_GATE
    )

    draw_overlay(
        target, source, retest,
        "ICP retest gate 0.30 m",
        images / "task3_gate_030.png"
    )

    print("复测帧对：", old_id, "->", new_id)
    print("0.30 m 门限：对应数", count,
          "重叠比例", round(overlap, 3),
          "RMSE", round(rmse, 4), "m")
    print("对比图片保存在：", images)
