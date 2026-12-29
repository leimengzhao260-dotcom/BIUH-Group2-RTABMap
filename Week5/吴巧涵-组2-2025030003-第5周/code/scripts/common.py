#!/usr/bin/env python3
"""Shared constants and planar geometry helpers for the Week5 scripts."""
import math
from pathlib import Path

CODE_ROOT = Path(__file__).resolve().parent.parent
PROJECT_ROOT = CODE_ROOT.parent
INPUT_DIR = CODE_ROOT / "input"
RESULTS_DIR = CODE_ROOT / "results"
IMGS_DIR = PROJECT_ROOT / "imgs"
TASK1_DIR = RESULTS_DIR / "task1"
TASK2_DIR = RESULTS_DIR / "task2"
TASK3_DIR = RESULTS_DIR / "task3"

ROOM_W = 6.0
ROOM_H = 4.0
KEYFRAME_THRESHOLD_M = 0.30
PAIR_MAX_DT_NS = 100_000_000
TF_MAX_AGE_NS = 100_000_000
BEAMS = (("left", 90.0), ("front", 0.0), ("right", -90.0))


def wrap_angle(angle):
    return (angle + math.pi) % (2.0 * math.pi) - math.pi


def yaw_from_quaternion(qx, qy, qz, qw):
    """Planar yaw of a ROS quaternion (x, y, z, w)."""
    return math.atan2(2.0 * (qw * qz + qx * qy), 1.0 - 2.0 * (qy * qy + qz * qz))


def relative_se2(pose_i, pose_j):
    """Local pose of frame j expressed in frame i: (x, y, yaw)."""
    dx = pose_j["x"] - pose_i["x"]
    dy = pose_j["y"] - pose_i["y"]
    c = math.cos(pose_i["yaw"])
    s = math.sin(pose_i["yaw"])
    return c * dx + s * dy, -s * dx + c * dy, wrap_angle(pose_j["yaw"] - pose_i["yaw"])


def transform_points(points, tx, ty, yaw):
    """Apply p' = R(yaw) p + t to an N x 2 numpy-like array."""
    c = math.cos(yaw)
    s = math.sin(yaw)
    out = points.copy()
    out[:, 0] = c * points[:, 0] - s * points[:, 1] + tx
    out[:, 1] = s * points[:, 0] + c * points[:, 1] + ty
    return out
