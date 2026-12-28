#!/usr/bin/env python3
"""Shared geometry, table and registration helpers for Week 5."""

from __future__ import annotations

import bisect
import csv
import json
import math
import os
from collections import defaultdict, deque
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any, Iterable

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
CODE = ROOT / "code"
DATA = ROOT / "data"
RESULT = ROOT / "result"
IMAGES = ROOT / "images"

INPUT_KEYFRAMES = DATA / "week4_keyframes_030.csv"
ROOM_JSON = DATA / "room.json"


# ---------------------------------------------------------------------------
# CSV / formatting / time helpers
# ---------------------------------------------------------------------------
def write_csv(path: str | Path, fieldnames: Iterable[str], rows: Iterable[dict[str, Any]]) -> None:
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    names = list(fieldnames)
    with path.open("w", encoding="utf-8", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=names, lineterminator="\n")
        writer.writeheader()
        for row in rows:
            writer.writerow({name: row.get(name, "") for name in names})


def read_csv(path: str | Path) -> list[dict[str, str]]:
    with Path(path).open("r", encoding="utf-8-sig", newline="") as f:
        return list(csv.DictReader(f))


def fmt(value: float | int | None, digits: int = 6) -> str:
    if value is None:
        return ""
    if isinstance(value, int):
        return str(value)
    if not math.isfinite(value):
        return ""
    return f"{value:.{digits}f}"


def split_ns(ns: int) -> tuple[int, int]:
    return divmod(int(ns), 1_000_000_000)


def wrap_angle(angle: float) -> float:
    return (angle + math.pi) % (2.0 * math.pi) - math.pi


def normalize_frame(frame_id: str) -> str:
    """tf2-style canonical frame name: drop a leading slash only."""
    return frame_id[1:] if frame_id.startswith("/") else frame_id


def find_bag(cli_value: str | None = None) -> Path:
    """Locate week5_laser.bag without copying it into the repository."""
    candidates: list[Path] = []
    if cli_value:
        candidates.append(Path(cli_value))
    env = os.environ.get("WEEK5_BAG")
    if env:
        candidates.append(Path(env))
    candidates += [
        ROOT.parent.parent / "项目2_Week5" / "week5_laser.bag",
        ROOT.parent / "项目2_Week5" / "week5_laser.bag",
        ROOT / "week5_laser.bag",
        Path.cwd() / "week5_laser.bag",
        Path.cwd() / "项目2_Week5" / "week5_laser.bag",
    ]
    for candidate in candidates:
        if candidate.is_file():
            return candidate.resolve()
    raise FileNotFoundError(
        "week5_laser.bag not found; pass --bag <path> or set WEEK5_BAG"
    )


def load_room() -> dict[str, Any]:
    return json.loads(ROOM_JSON.read_text(encoding="utf-8"))


# ---------------------------------------------------------------------------
# Quaternion / planar rigid transforms
# ---------------------------------------------------------------------------
def yaw_from_quaternion(q: tuple[float, float, float, float]) -> float:
    x, y, z, w = q
    return math.atan2(2.0 * (w * z + x * y), 1.0 - 2.0 * (y * y + z * z))


def se2(x: float, y: float, yaw: float) -> tuple[np.ndarray, np.ndarray]:
    c, s = math.cos(yaw), math.sin(yaw)
    return np.array([[c, -s], [s, c]], dtype=float), np.array([x, y], dtype=float)


def se2_from_yaw_q(tx: float, ty: float, q: tuple[float, float, float, float]):
    return se2(tx, ty, yaw_from_quaternion(q))


def se2_yaw(T: tuple[np.ndarray, np.ndarray]) -> float:
    R, _ = T
    return math.atan2(R[1, 0], R[0, 0])


def se2_compose(T1, T2):
    """Return T1 o T2 (column vectors: p' = R p + t)."""
    R1, t1 = T1
    R2, t2 = T2
    return R1 @ R2, R1 @ t2 + t1


def se2_inverse(T):
    R, t = T
    return R.T, -R.T @ t


def relative_odom_initial(prev_pose: dict[str, Any], cur_pose: dict[str, Any]):
    """T_i_j from two odom poses: maps points in base_j to base_i."""
    Ti = se2(prev_pose["x"], prev_pose["y"], prev_pose["yaw"])
    Tj = se2(cur_pose["x"], cur_pose["y"], cur_pose["yaw"])
    return se2_compose(se2_inverse(Ti), Tj)


# ---------------------------------------------------------------------------
# Minimal planar TF tree with timestamp lookup
# ---------------------------------------------------------------------------
class MissingTransform(Exception):
    pass


@dataclass
class TfEdge:
    topic: str
    conn_id: int
    parent_raw: str
    child_raw: str
    parent: str
    child: str
    is_static: bool
    publisher: str
    latching: str
    entries: list[dict[str, Any]] = field(default_factory=list)

    @property
    def key(self) -> tuple[str, str]:
        return self.parent, self.child


class TfTree:
    """Small offline tf2-like buffer built from /tf and /tf_static messages.

    Frame names are normalized by dropping one leading slash.  The raw names
    are kept on every TfEdge for auditing.
    """

    def __init__(self, entries: list[dict[str, Any]]):
        self.raw_edges: set[tuple[str, str]] = set()
        self.normalized_raw_edges: set[tuple[str, str]] = set()
        grouped: dict[tuple[str, str], TfEdge] = {}
        for e in entries:
            self.raw_edges.add((e["parent_raw"], e["child_raw"]))
            self.normalized_raw_edges.add((e["parent"], e["child"]))
            key = (e["parent"], e["child"])
            if key not in grouped:
                grouped[key] = TfEdge(
                    topic=e["topic"], conn_id=e["conn_id"],
                    parent_raw=e["parent_raw"], child_raw=e["child_raw"],
                    parent=e["parent"], child=e["child"],
                    is_static=e["is_static"], publisher=e["publisher"],
                    latching=e["latching"],
                )
            grouped[key].entries.append(e)
        self.edges: dict[tuple[str, str], TfEdge] = grouped
        self._stamps: dict[tuple[str, str], list[int]] = {}
        for key, edge in self.edges.items():
            edge.entries.sort(key=lambda x: x["stamp_ns"])
            self._stamps[key] = [x["stamp_ns"] for x in edge.entries]

    def neighbor_keys(self, frame: str) -> list[tuple[str, tuple[str, str], bool]]:
        """(neighbor frame, edge key parent->child, forward?)"""
        out = []
        for key in self.edges:
            parent, child = key
            if parent == frame:
                out.append((child, key, True))
            elif child == frame:
                out.append((parent, key, False))
        return out

    def edge_at(self, key: tuple[str, str], time_ns: int):
        edge = self.edges[key]
        if edge.is_static:
            e = edge.entries[0]
            info = {"kind": "static", "prev_stamp_ns": e["stamp_ns"],
                    "next_stamp_ns": e["stamp_ns"], "alpha": 0.0}
            return se2_from_yaw_q(e["tx"], e["ty"], e["rotation"]), info
        stamps = self._stamps[key]
        if time_ns < stamps[0]:
            raise MissingTransform(
                f"edge {key[0]}->{key[1]} query {time_ns} ns is before first "
                f"transform {stamps[0]} ns by {stamps[0] - time_ns} ns"
            )
        if time_ns > stamps[-1]:
            raise MissingTransform(
                f"edge {key[0]}->{key[1]} query {time_ns} ns is after last "
                f"transform {stamps[-1]} ns by {time_ns - stamps[-1]} ns"
            )
        i = bisect.bisect_left(stamps, time_ns)
        if i < len(stamps) and stamps[i] == time_ns:
            e = edge.entries[i]
            info = {"kind": "dynamic", "prev_stamp_ns": stamps[i],
                    "next_stamp_ns": stamps[i], "alpha": 0.0}
            return se2_from_yaw_q(e["tx"], e["ty"], e["rotation"]), info
        prev_e = edge.entries[i - 1]
        next_e = edge.entries[i]
        alpha = (time_ns - stamps[i - 1]) / (stamps[i] - stamps[i - 1])
        x = prev_e["tx"] + alpha * (next_e["tx"] - prev_e["tx"])
        y = prev_e["ty"] + alpha * (next_e["ty"] - prev_e["ty"])
        yaw0 = yaw_from_quaternion(prev_e["rotation"])
        yaw1 = yaw_from_quaternion(next_e["rotation"])
        yaw = yaw0 + alpha * wrap_angle(yaw1 - yaw0)
        info = {"kind": "dynamic", "prev_stamp_ns": stamps[i - 1],
                "next_stamp_ns": stamps[i], "alpha": alpha}
        return se2(x, y, yaw), info

    def lookup(self, target: str, source: str, time_ns: int):
        """Return (T_target_source, path_info_list) at time_ns."""
        target_n = normalize_frame(target)
        source_n = normalize_frame(source)
        if target_n == source_n:
            return (np.eye(2), np.zeros(2)), []
        direct_key = (target_n, source_n)
        if direct_key in self.edges:
            T_edge, info = self.edge_at(direct_key, time_ns)
            info = {**info, "edge": f"{target_n}->{source_n}", "forward": True}
            return T_edge, [info]
        # BFS from target to source; the graph is tiny (6 edges).
        queue = deque([target_n])
        visited = {target_n: ((np.eye(2), np.zeros(2)), [])}
        while queue:
            frame = queue.popleft()
            current_T, current_info = visited[frame]
            for neighbor, key, forward in self.neighbor_keys(frame):
                if neighbor in visited:
                    continue
                try:
                    T_edge, info = self.edge_at(key, time_ns)
                except MissingTransform:
                    continue
                info = {**info, "edge": f"{key[0]}->{key[1]}", "forward": forward}
                if forward:
                    T_new = se2_compose(current_T, T_edge)
                else:
                    T_new = se2_compose(current_T, se2_inverse(T_edge))
                visited[neighbor] = (T_new, current_info + [info])
                if neighbor == source_n:
                    return T_new, visited[neighbor][1]
                queue.append(neighbor)
        raise MissingTransform(
            f"no TF path from {target} to {source} in the recorded frames"
        )


# ---------------------------------------------------------------------------
# Task 2 outputs consumed by Task 3 (no raw bag needed by the ICP stage)
# ---------------------------------------------------------------------------
def load_keyframe_table(result_dir: str | Path = RESULT) -> list[dict[str, Any]]:
    rows = read_csv(Path(result_dir) / "task2_keyframes.csv")
    out = []
    for r in rows:
        out.append({
            **r,
            "x": float(r["x_m"]),
            "y": float(r["y_m"]),
            "yaw": float(r["yaw_rad"]),
            "valid_beams": int(r["valid_beams"]),
        })
    return out


def load_keyframe_points(result_dir: str | Path, keyframe_id: str) -> np.ndarray:
    rows = read_csv(Path(result_dir) / "scans" / f"{keyframe_id}.csv")
    return np.array([[float(r["x_base_m"]), float(r["y_base_m"])] for r in rows], dtype=float)


# ---------------------------------------------------------------------------
# 2D point-to-point ICP (nearest neighbour + Kabsch/SVD)
# ---------------------------------------------------------------------------
def nearest_neighbors(source: np.ndarray, target: np.ndarray):
    d2 = ((source[:, None, :] - target[None, :, :]) ** 2).sum(axis=2)
    idx = d2.argmin(axis=1)
    return idx, np.sqrt(d2[np.arange(len(source)), idx])


def kabsch_2d(source: np.ndarray, target: np.ndarray):
    """Rigid R,t minimising sum ||R source_i + t - target_i||^2."""
    cs = source.mean(axis=0)
    ct = target.mean(axis=0)
    H = (source - cs).T @ (target - ct)
    U, S, Vt = np.linalg.svd(H)
    d = 1.0 if np.linalg.det(Vt.T @ U.T) >= 0 else -1.0
    D = np.diag([1.0, d])
    R = Vt.T @ D @ U.T
    t = ct - R @ cs
    return R, t


@dataclass
class IcpParams:
    gate_m: float = 0.10
    max_iter: int = 50
    tol_translation_m: float = 1e-6
    tol_rotation_rad: float = 1e-7
    min_correspondences: int = 100


def icp_register(P_i: np.ndarray, P_j: np.ndarray, T0, params: IcpParams) -> dict[str, Any]:
    """Register source scan j (base_j points) to target scan i (base_i frame)."""
    T = T0
    R_init, t_init = T0
    yaw_init = math.atan2(R_init[1, 0], R_init[0, 0])
    trace: list[dict[str, Any]] = []
    stopped_reason = "max_iter"
    iterations = 0
    for it in range(1, params.max_iter + 1):
        iterations = it
        R, t = T
        moved = P_j @ R.T + t
        nn_idx, dist = nearest_neighbors(moved, P_i)
        mask = dist <= params.gate_m
        n = int(mask.sum())
        if n < params.min_correspondences:
            stopped_reason = "insufficient_correspondences"
            trace.append({"iteration": it, "correspondences": n,
                          "delta_translation_m": "", "delta_yaw_rad": ""})
            break
        dR, dt = kabsch_2d(moved[mask], P_i[nn_idx[mask]])
        T_new = se2_compose((dR, dt), T)
        step_t = float(np.linalg.norm(dt))
        step_r = abs(math.atan2(dR[1, 0], dR[0, 0]))
        trace.append({
            "iteration": it,
            "correspondences": n,
            "delta_translation_m": step_t,
            "delta_yaw_rad": step_r,
        })
        T = T_new
        if step_t < params.tol_translation_m and step_r < params.tol_rotation_rad:
            stopped_reason = "converged"
            break

    R, t = T
    yaw = math.atan2(R[1, 0], R[0, 0])
    moved = P_j @ R.T + t
    nn_idx, dist = nearest_neighbors(moved, P_i)
    mask = dist <= params.gate_m
    n = int(mask.sum())
    inliers = dist[mask]
    rmse = float(np.sqrt(np.mean(inliers ** 2))) if n else float("nan")
    metrics = {
        "final_x_m": float(t[0]),
        "final_y_m": float(t[1]),
        "final_yaw_rad": float(yaw),
        "correspondences": n,
        "source_points": int(len(P_j)),
        "target_points": int(len(P_i)),
        "overlap_ratio": n / len(P_j) if len(P_j) else float("nan"),
        "rmse_m": rmse,
        "mean_residual_m": float(inliers.mean()) if n else float("nan"),
        "p95_residual_m": float(np.percentile(inliers, 95)) if n else float("nan"),
        "max_inlier_residual_m": float(inliers.max()) if n else float("nan"),
    }
    return {
        "T": T,
        "initial_x_m": float(t_init[0]),
        "initial_y_m": float(t_init[1]),
        "initial_yaw_rad": float(yaw_init),
        "iterations": iterations,
        "converged": stopped_reason == "converged",
        "stopped_reason": stopped_reason,
        "trace": trace,
        **metrics,
    }


def correction_from_initial(result: dict[str, Any]) -> tuple[float, float]:
    dx = result["final_x_m"] - result["initial_x_m"]
    dy = result["final_y_m"] - result["initial_y_m"]
    corr_t = math.hypot(dx, dy)
    corr_yaw = abs(wrap_angle(result["final_yaw_rad"] - result["initial_yaw_rad"]))
    return corr_t, corr_yaw


@dataclass
class AcceptLimits:
    min_correspondences: int = 100
    min_overlap: float = 0.60
    max_rmse_m: float = 0.06
    max_correction_translation_m: float = 0.15
    max_correction_yaw_rad: float = math.radians(5.0)
    gate_m: float = 0.10


def judge_quality(result: dict[str, Any], limits: AcceptLimits) -> tuple[bool, str]:
    reasons: list[str] = []
    if result["stopped_reason"] == "insufficient_correspondences":
        reasons.append(
            f"insufficient_correspondences: {result['correspondences']} < "
            f"{limits.min_correspondences}"
        )
    elif result["stopped_reason"] != "converged":
        reasons.append(f"not_converged: {result['stopped_reason']}")
    if result["correspondences"] < limits.min_correspondences:
        reasons.append(
            f"correspondences {result['correspondences']} < {limits.min_correspondences}"
        )
    if not (result["overlap_ratio"] >= limits.min_overlap):
        reasons.append(
            f"overlap {result['overlap_ratio']:.4f} < {limits.min_overlap:.2f}"
        )
    if not (result["rmse_m"] <= limits.max_rmse_m):
        reasons.append(
            f"rmse_m {result['rmse_m']:.6f} > {limits.max_rmse_m:.4f}"
        )
    corr_t, corr_yaw = correction_from_initial(result)
    if corr_t > limits.max_correction_translation_m:
        reasons.append(
            f"initial_correction_translation_m {corr_t:.6f} > "
            f"{limits.max_correction_translation_m:.2f}"
        )
    if corr_yaw > limits.max_correction_yaw_rad:
        reasons.append(
            f"initial_correction_yaw_rad {corr_yaw:.6f} > "
            f"{limits.max_correction_yaw_rad:.6f}"
        )
    if reasons:
        return False, "; ".join(reasons)
    return True, "all acceptance checks passed"
