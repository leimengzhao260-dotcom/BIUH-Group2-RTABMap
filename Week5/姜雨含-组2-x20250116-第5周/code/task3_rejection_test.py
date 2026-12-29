import ast
import csv
import json
import math
from pathlib import Path

import numpy as np
from scipy.spatial import cKDTree

base = Path(__file__).resolve().parent
results = base / "results"

# 从配准代码中读取函数，不执行原程序
source_file = base / "task3_icp.py"
tree = ast.parse(source_file.read_text(encoding="utf-8"))
functions = [node for node in tree.body if isinstance(node, ast.FunctionDef)]
module = ast.Module(body=functions, type_ignores=[])

MAX_ITER = 50
TOLERANCE = 1e-5
MIN_PAIRS = 30
MIN_OVERLAP = 0.30
MAX_RMSE = 0.20

exec(compile(module, str(source_file), "exec"))

frames = read_csv(results / "task2_keyframes.csv")
rows = read_csv(results / "task2_points.csv")

old = frames[0]
new = frames[1]
old_id = old["scan_id"]
new_id = new["scan_id"]

target = np.array([
    [float(r["x_base_m"]), float(r["y_base_m"])]
    for r in rows if r["scan_id"] == old_id
])

source = np.array([
    [float(r["x_base_m"]), float(r["y_base_m"])]
    for r in rows if r["scan_id"] == new_id
])

initial = np.linalg.inv(pose_matrix(old)) @ pose_matrix(new)

# 人为给初值的 x 方向增加 100 米，只用于测试
disturbed = initial.copy()
disturbed[0, 2] += 100.0

matrix, iterations, converged, count, overlap, rmse = icp(
    source, target, disturbed, 0.50
)
decision, reason = judge(converged, count, overlap, rmse)

report = {
    "note": "Artificial initial-pose disturbance for rejection test",
    "frame_i": old_id,
    "frame_j": new_id,
    "added_x_m": 100.0,
    "gate_m": 0.50,
    "iterations": iterations,
    "correspondences": count,
    "overlap": overlap,
    "rmse_m": rmse if math.isfinite(rmse) else None,
    "decision": decision,
    "reason": reason
}

output = results / "task3_rejection_test.json"
output.write_text(
    json.dumps(report, ensure_ascii=False, indent=2),
    encoding="utf-8"
)

print("人为扰动测试结果：", decision)
print("原因：", reason)
print("有效对应数：", count)
print("记录文件：", output)
