"""Fit and invert an SO-101 Cartesian positioning error model from logged moves.

Reads .arm-local/pick/moves.jsonl (read-only; never touches the robot), fits
ridge-regularized regression models of error = achieved - commanded as a smooth
function of commanded pose (x, y, z, r, z^2) and optional move direction
(ux, uy, uz), validates with cross-validation, and saves the model to
.arm-local/pick/accuracy_model.json.

Python usage:
    from tools.accuracy import fit, compensate
    fit()
    cx, cy, cz = compensate(250, 0, 20, prev=(250, 0, 50))

CLI usage:
    python3 tools/accuracy.py fit
    python3 tools/accuracy.py comp X Y Z [--prev PX PY PZ]
"""

from __future__ import annotations

import json
import math
import os
import sys
import time
from typing import Any, Sequence

import numpy as np

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA_PATH = os.path.join(ROOT, ".arm-local", "pick", "moves.jsonl")
MODEL_PATH = os.path.join(ROOT, ".arm-local", "pick", "accuracy_model.json")

DEFAULT_SCALE = {
    "x0": 240.0,
    "xs": 100.0,
    "y0": 0.0,
    "ys": 100.0,
    "z0": 20.0,
    "zs": 50.0,
    "r0": 250.0,
    "rs": 100.0,
    "dir_eps": 2.0,
}

POSE_FEATURES = ["bias", "x", "y", "z", "r", "z^2"]
MOVE_FEATURES = ["bias", "x", "y", "z", "r", "z^2", "ux", "uy", "uz"]

MAX_PREV_GAP_SEC = 60.0
MIN_FREE_Z_MM = -13.0
CONTACT_DESCENT_DZ_MM = -5.0
CONTACT_SHORTFALL_EZ_MM = 3.0
DEFAULT_RIDGE = 1.0
DEFAULT_MAX_CORR_MM = 15.0

_MODEL_CACHE: dict[str, tuple[float, dict[str, Any]]] = {}


def _has_limit_error(result: Any) -> bool:
    if not isinstance(result, dict):
        return False
    text = json.dumps(result)
    return ("pose_limited" in text) or ("at_joint_limit" in text)


def _step_pose_mm(step: Any) -> list[float] | None:
    if not isinstance(step, dict):
        return None
    pos = step.get("arms", {}).get("arm", {}).get("goal", {}).get("position_mm")
    if isinstance(pos, list) and len(pos) == 3:
        return [float(v) for v in pos]
    return None


def _penultimate_step_positions(
    steps: list[Any], result: Any
) -> tuple[list[float] | None, list[float] | None]:
    prev_cmd = None
    for st in reversed(steps[:-1]):
        pos = _step_pose_mm(st)
        if pos is not None:
            prev_cmd = pos
            break

    prev_tool = None
    if isinstance(result, dict) and isinstance(result.get("steps"), list) and len(result["steps"]) >= 2:
        for st_list in reversed(result["steps"][:-1]):
            items = st_list if isinstance(st_list, list) else [st_list]
            for st in items:
                if isinstance(st, dict):
                    pos = st.get("record", {}).get("achieved", {}).get("position_mm")
                    if isinstance(pos, list) and len(pos) == 3:
                        prev_tool = [float(v) for v in pos]
                        break
            if prev_tool is not None:
                break
    return prev_cmd, prev_tool


def load_moves(data_path: str = DATA_PATH) -> tuple[list[dict[str, Any]], dict[str, int]]:
    """Load and filter moves.jsonl into clean (cmd, tool, err, prev_cmd) records."""
    counts = {
        "total_lines": 0,
        "excluded_non_pose": 0,
        "excluded_failed_or_limit": 0,
        "excluded_missing_tool": 0,
        "excluded_contact_low_z": 0,
        "excluded_contact_descent": 0,
        "used": 0,
        "used_with_prev": 0,
    }
    records: list[dict[str, Any]] = []
    prev_cmd: list[float] | None = None
    prev_tool: list[float] | None = None
    prev_t: float | None = None

    with open(data_path, "r", encoding="utf-8") as f:
        for line_idx, raw in enumerate(f):
            raw = raw.strip()
            if not raw:
                continue
            counts["total_lines"] += 1
            row = json.loads(raw)

            steps = row.get("steps") or []
            cmd = _step_pose_mm(steps[-1]) if steps else None
            tool_raw = row.get("tool_mm")
            tool = (
                [float(v) for v in tool_raw]
                if isinstance(tool_raw, list) and len(tool_raw) == 3
                else None
            )
            ok = bool(row.get("ok")) and not _has_limit_error(row.get("result"))
            t_val = row.get("t")

            # Determine previous pose prior to the final step of this job.
            step_prev_cmd = prev_cmd
            step_prev_tool = prev_tool
            dt_gap = (
                (float(t_val) - prev_t)
                if (t_val is not None and prev_t is not None)
                else None
            )
            if len(steps) > 1:
                p_cmd, p_tool = _penultimate_step_positions(steps, row.get("result"))
                if p_cmd is not None:
                    step_prev_cmd = p_cmd
                    dt_gap = 0.0
                if p_tool is not None:
                    step_prev_tool = p_tool

            if dt_gap is None or dt_gap > MAX_PREV_GAP_SEC:
                step_prev_cmd = None

            if cmd is None:
                counts["excluded_non_pose"] += 1
            elif not ok:
                counts["excluded_failed_or_limit"] += 1
            elif tool is None:
                counts["excluded_missing_tool"] += 1
            else:
                cmd_arr = np.array(cmd, dtype=float)
                tool_arr = np.array(tool, dtype=float)
                err_arr = tool_arr - cmd_arr
                dz_check = (
                    (cmd[2] - step_prev_tool[2]) if step_prev_tool is not None else 0.0
                )
                if cmd[2] < MIN_FREE_Z_MM:
                    counts["excluded_contact_low_z"] += 1
                elif dz_check < CONTACT_DESCENT_DZ_MM and err_arr[2] > CONTACT_SHORTFALL_EZ_MM:
                    counts["excluded_contact_descent"] += 1
                else:
                    records.append(
                        {
                            "row_idx": line_idx,
                            "t": t_val,
                            "purpose": row.get("purpose", ""),
                            "cmd": cmd_arr,
                            "tool": tool_arr,
                            "err": err_arr,
                            "prev_cmd": (
                                np.array(step_prev_cmd, dtype=float)
                                if step_prev_cmd is not None
                                else None
                            ),
                        }
                    )
                    counts["used"] += 1
                    if step_prev_cmd is not None:
                        counts["used_with_prev"] += 1

            # Update rolling arm state after this job.
            if tool is not None:
                prev_tool = tool
                if t_val is not None:
                    prev_t = float(t_val)
            if ok and cmd is not None:
                prev_cmd = cmd
            elif (not ok) and tool is not None:
                prev_cmd = tool

    return records, counts


def _direction_unit(
    target: Sequence[float], prev: Sequence[float] | None, eps: float
) -> tuple[float, float, float]:
    if prev is None:
        return (0.0, 0.0, 0.0)
    dx = float(target[0]) - float(prev[0])
    dy = float(target[1]) - float(prev[1])
    dz = float(target[2]) - float(prev[2])
    denom = math.sqrt(dx * dx + dy * dy + dz * dz + eps * eps)
    return (dx / denom, dy / denom, dz / denom)


def _pose_features(cmd: Sequence[float], scale: dict[str, float]) -> np.ndarray:
    x, y, z = float(cmd[0]), float(cmd[1]), float(cmd[2])
    r = math.hypot(x, y)
    xn = (x - scale["x0"]) / scale["xs"]
    yn = (y - scale["y0"]) / scale["ys"]
    zn = (z - scale["z0"]) / scale["zs"]
    rn = (r - scale["r0"]) / scale["rs"]
    return np.array([1.0, xn, yn, zn, rn, zn * zn], dtype=float)


def _move_features(
    cmd: Sequence[float],
    dir_unit: tuple[float, float, float],
    scale: dict[str, float],
) -> np.ndarray:
    pf = _pose_features(cmd, scale)
    return np.concatenate([pf, np.array(dir_unit, dtype=float)])


def _fit_ridge(X: np.ndarray, Y: np.ndarray, ridge: float) -> np.ndarray:
    p = X.shape[1]
    reg = ridge * np.eye(p, dtype=float)
    reg[0, 0] = 0.0  # Do not regularize bias term.
    return np.linalg.solve(X.T @ X + reg, X.T @ Y)


def _error_metrics(residuals: np.ndarray) -> dict[str, Any]:
    abs_e = np.abs(residuals)
    norms = np.linalg.norm(residuals, axis=1)
    return {
        "norm_median_mm": round(float(np.median(norms)), 3),
        "norm_p90_mm": round(float(np.percentile(norms, 90)), 3),
        "rmse_3d_mm": round(float(np.sqrt(np.mean(np.sum(residuals ** 2, axis=1)))), 3),
        "median_abs_mm": {
            ax: round(float(np.median(abs_e[:, i])), 3) for i, ax in enumerate("xyz")
        },
        "p90_abs_mm": {
            ax: round(float(np.percentile(abs_e[:, i], 90)), 3) for i, ax in enumerate("xyz")
        },
        "rmse_mm": {
            ax: round(float(np.sqrt(np.mean(residuals[:, i] ** 2))), 3)
            for i, ax in enumerate("xyz")
        },
    }


def _cross_validate(
    X: np.ndarray, Y: np.ndarray, folds: np.ndarray, ridge: float
) -> tuple[np.ndarray, dict[str, Any]]:
    preds = np.zeros_like(Y)
    for k in range(int(folds.max()) + 1):
        tr = folds != k
        te = folds == k
        W = _fit_ridge(X[tr], Y[tr], ridge)
        preds[te] = X[te] @ W
    res = Y - preds
    return res, _error_metrics(res)


def _top_error_terms(
    X: np.ndarray,
    Y: np.ndarray,
    W: np.ndarray,
    folds: np.ndarray,
    ridge: float,
) -> list[dict[str, Any]]:
    """Rank physical error terms by cross-validated RMSE impact and effect size."""
    _, base_m = _cross_validate(X, Y, folds, ridge)
    base_rmse = base_m["rmse_3d_mm"]
    stds = X.std(axis=0)

    # Constant bias + grouped/individual varying terms (x & r grouped due to collinearity).
    bias_l2 = float(np.linalg.norm(W[0]))
    groups = [
        ("reach (r, x)", [1, 4]),
        ("y position", [2]),
        ("vertical move dir (uz)", [8]),
        ("lateral move dir (uy)", [7]),
        ("forward move dir (ux)", [6]),
        ("height (z, z^2)", [3, 5]),
    ]

    entries: list[dict[str, Any]] = []
    all_cols = list(range(X.shape[1]))
    for name, drop_idx in groups:
        keep = [c for c in all_cols if c not in drop_idx]
        _, sub_m = _cross_validate(X[:, keep], Y, folds, ridge)
        # Combined 1-SD effect vector of this group on the training set.
        contrib = X[:, drop_idx] @ W[drop_idx]
        eff_std = contrib.std(axis=0)
        entries.append(
            {
                "term": name,
                "cv_rmse_delta_mm": round(sub_m["rmse_3d_mm"] - base_rmse, 3),
                "effect_1sd_mm": {
                    ax: round(float(eff_std[i]), 2) for i, ax in enumerate("xyz")
                },
                "effect_1sd_l2_mm": round(float(np.linalg.norm(eff_std)), 2),
            }
        )
    entries.sort(key=lambda d: -d["cv_rmse_delta_mm"])
    # Include bias explicitly as metadata entry at the top or separately.
    return [
        {
            "term": "constant bias (at center 240,0,20)",
            "cv_rmse_delta_mm": None,
            "bias_mm": {ax: round(float(W[0, i]), 2) for i, ax in enumerate("xyz")},
            "effect_1sd_l2_mm": round(bias_l2, 2),
        },
        *entries,
    ]


def fit(
    data_path: str = DATA_PATH,
    model_path: str = MODEL_PATH,
    k_folds: int = 10,
    ridge: float = DEFAULT_RIDGE,
    max_corr_mm: float = DEFAULT_MAX_CORR_MM,
    seed: int = 42,
) -> dict[str, Any]:
    """Fit pose-only and pose+direction error models with CV and save JSON."""
    records, counts = load_moves(data_path)
    n = len(records)
    if n < 20:
        raise ValueError(f"Not enough clean pose moves to fit model (found {n})")

    scale = dict(DEFAULT_SCALE)
    Y = np.array([r["err"] for r in records], dtype=float)
    X_pose = np.array([_pose_features(r["cmd"], scale) for r in records], dtype=float)
    X_move = np.array(
        [
            _move_features(
                r["cmd"],
                _direction_unit(r["cmd"], r["prev_cmd"], scale["dir_eps"]),
                scale,
            )
            for r in records
        ],
        dtype=float,
    )

    # Shuffled K-fold CV and contiguous 5-fold temporal-block CV.
    rng = np.random.default_rng(seed)
    perm = rng.permutation(n)
    k_use = min(k_folds, n)
    shuf_folds = np.zeros(n, dtype=int)
    for rank, idx in enumerate(perm):
        shuf_folds[idx] = rank % k_use
    block_folds = np.array([int(i * 5 / n) for i in range(n)], dtype=int)

    baseline_metrics = _error_metrics(Y)
    _, cv_pose_shuf = _cross_validate(X_pose, Y, shuf_folds, ridge)
    _, cv_pose_blk = _cross_validate(X_pose, Y, block_folds, ridge)
    _, cv_move_shuf = _cross_validate(X_move, Y, shuf_folds, ridge)
    _, cv_move_blk = _cross_validate(X_move, Y, block_folds, ridge)

    W_pose = _fit_ridge(X_pose, Y, ridge)
    W_move = _fit_ridge(X_move, Y, ridge)

    # Variance explained (R^2 around sample mean) on full data.
    pred_move = X_move @ W_move
    ss_tot = np.sum((Y - Y.mean(axis=0)) ** 2, axis=0)
    ss_res = np.sum((Y - pred_move) ** 2, axis=0)
    r2_move = {
        ax: round(float(1.0 - ss_res[i] / max(ss_tot[i], 1e-9)), 3)
        for i, ax in enumerate("xyz")
    }

    top_terms = _top_error_terms(X_move, Y, W_move, shuf_folds, ridge)

    model = {
        "version": 1,
        "fitted_at": round(time.time(), 2),
        "data_path": os.path.abspath(data_path),
        "counts": counts,
        "scale": scale,
        "ridge": ridge,
        "max_corr_mm": max_corr_mm,
        "pose_features": POSE_FEATURES,
        "pose_weights": np.round(W_pose, 6).tolist(),
        "move_features": MOVE_FEATURES,
        "move_weights": np.round(W_move, 6).tolist(),
        "train_r2": r2_move,
        "metrics": {
            "no_correction": baseline_metrics,
            "cv_pose_only_10fold": cv_pose_shuf,
            "cv_pose_only_5fold_block": cv_pose_blk,
            "cv_with_direction_10fold": cv_move_shuf,
            "cv_with_direction_5fold_block": cv_move_blk,
        },
        "top_terms": top_terms,
    }

    os.makedirs(os.path.dirname(os.path.abspath(model_path)), exist_ok=True)
    with open(model_path, "w", encoding="utf-8") as f:
        json.dump(model, f, indent=2)
    _MODEL_CACHE.pop(os.path.abspath(model_path), None)
    return model


def load_model(model_path: str = MODEL_PATH) -> dict[str, Any]:
    """Load saved accuracy model JSON (with mtime caching)."""
    abs_path = os.path.abspath(model_path)
    mtime = os.path.getmtime(abs_path)
    cached = _MODEL_CACHE.get(abs_path)
    if cached is not None and cached[0] == mtime:
        return cached[1]
    with open(abs_path, "r", encoding="utf-8") as f:
        model = json.load(f)
    _MODEL_CACHE[abs_path] = (mtime, model)
    return model


def predict_error(
    x: float,
    y: float,
    z: float,
    prev: Sequence[float] | None = None,
    *,
    model: dict[str, Any] | None = None,
    model_path: str = MODEL_PATH,
) -> tuple[float, float, float]:
    """Predict error = achieved - commanded (mm) for a commanded pose."""
    m = model if model is not None else load_model(model_path)
    scale = m["scale"]
    if prev is None:
        feats = _pose_features((x, y, z), scale)
        W = np.asarray(m["pose_weights"], dtype=float)
    else:
        u = _direction_unit((x, y, z), prev, scale["dir_eps"])
        feats = _move_features((x, y, z), u, scale)
        W = np.asarray(m["move_weights"], dtype=float)
    pred = feats @ W
    return (float(pred[0]), float(pred[1]), float(pred[2]))


def compensate(
    x: float,
    y: float,
    z: float,
    prev: Sequence[float] | None = None,
    *,
    model: dict[str, Any] | None = None,
    model_path: str = MODEL_PATH,
    max_corr_mm: float | None = None,
    max_iters: int = 12,
    tol_mm: float = 1e-6,
) -> tuple[float, float, float]:
    """Return commanded (x', y', z') so predicted achieved position equals (x, y, z).

    Uses fixed-point iteration on c = target - err_hat(c, dir(prev -> target)),
    with per-axis correction clipped to +/- max_corr_mm (default 15 mm).
    """
    m = model if model is not None else load_model(model_path)
    scale = m["scale"]
    limit = float(m.get("max_corr_mm", DEFAULT_MAX_CORR_MM) if max_corr_mm is None else max_corr_mm)
    target = np.array([float(x), float(y), float(z)], dtype=float)

    if prev is None:
        W = np.asarray(m["pose_weights"], dtype=float)
        dir_u = None
    else:
        W = np.asarray(m["move_weights"], dtype=float)
        # Physical move direction is prev -> target (held fixed across iterations).
        dir_u = _direction_unit(target, prev, scale["dir_eps"])

    cmd = target.copy()
    for _ in range(max_iters):
        if dir_u is None:
            feats = _pose_features(cmd, scale)
        else:
            feats = _move_features(cmd, dir_u, scale)
        err_hat = feats @ W
        corr = np.clip(-err_hat, -limit, limit)
        cmd_next = target + corr
        if float(np.max(np.abs(cmd_next - cmd))) < tol_mm:
            cmd = cmd_next
            break
        cmd = cmd_next

    return (float(cmd[0]), float(cmd[1]), float(cmd[2]))


def _fmt_metrics_line(label: str, m: dict[str, Any]) -> str:
    med = m["median_abs_mm"]
    p90 = m["p90_abs_mm"]
    return (
        f"  {label:26s} | 3D med={m['norm_median_mm']:5.2f} p90={m['norm_p90_mm']:5.2f} | "
        f"med(x,y,z)=({med['x']:4.2f}, {med['y']:4.2f}, {med['z']:4.2f}) | "
        f"p90(x,y,z)=({p90['x']:4.2f}, {p90['y']:4.2f}, {p90['z']:4.2f})"
    )


def _print_fit_report(model: dict[str, Any], model_path: str) -> None:
    c = model["counts"]
    print(
        f"Rows: {c['used']} used / {c['total_lines']} total "
        f"(with prev: {c['used_with_prev']}; excluded: {c['excluded_non_pose']} non-pose, "
        f"{c['excluded_failed_or_limit']} fail/limit, {c['excluded_contact_low_z']} z<{MIN_FREE_Z_MM}, "
        f"{c['excluded_contact_descent']} descent-contact)"
    )
    print("Cross-validated residual error (mm):")
    ms = model["metrics"]
    print(_fmt_metrics_line("No correction", ms["no_correction"]))
    print(_fmt_metrics_line("Pose-only (10-fold CV)", ms["cv_pose_only_10fold"]))
    print(_fmt_metrics_line("Pose-only (5-fold block)", ms["cv_pose_only_5fold_block"]))
    print(_fmt_metrics_line("Pose+dir (10-fold CV)", ms["cv_with_direction_10fold"]))
    print(_fmt_metrics_line("Pose+dir (5-fold block)", ms["cv_with_direction_5fold_block"]))

    r2 = model["train_r2"]
    print(f"Variance explained R^2 (pose+dir): x={r2['x']:.2f}, y={r2['y']:.2f}, z={r2['z']:.2f}")
    print("Strongest error terms:")
    for item in model["top_terms"][:5]:
        if item["cv_rmse_delta_mm"] is None:
            b = item["bias_mm"]
            print(
                f"  - {item['term']}: ({b['x']:+.2f}, {b['y']:+.2f}, {b['z']:+.2f}) mm "
                f"(L2={item['effect_1sd_l2_mm']:.2f} mm)"
            )
        else:
            e = item["effect_1sd_mm"]
            print(
                f"  - {item['term']}: drop dRMSE={item['cv_rmse_delta_mm']:+.3f} mm, "
                f"1-SD=({e['x']:.2f}, {e['y']:.2f}, {e['z']:.2f}) mm"
            )
    print(f"Saved model to {model_path}")


def _cli(argv: list[str]) -> int:
    if len(argv) < 2 or argv[1] in ("-h", "--help"):
        print("Usage:")
        print("  python3 tools/accuracy.py fit")
        print("  python3 tools/accuracy.py comp X Y Z [--prev PX PY PZ]")
        return 0

    cmd = argv[1]
    if cmd == "fit":
        model = fit()
        _print_fit_report(model, MODEL_PATH)
        return 0

    if cmd == "comp":
        args = argv[2:]
        prev = None
        if "--prev" in args:
            p_idx = args.index("--prev")
            if p_idx + 4 > len(args):
                print("Error: --prev requires PX PY PZ", file=sys.stderr)
                return 2
            prev = tuple(float(v) for v in args[p_idx + 1 : p_idx + 4])
            args = args[:p_idx] + args[p_idx + 4 :]
        if len(args) != 3:
            print("Usage: python3 tools/accuracy.py comp X Y Z [--prev PX PY PZ]", file=sys.stderr)
            return 2
        x, y, z = (float(v) for v in args)
        if not os.path.exists(MODEL_PATH):
            fit()
        cx, cy, cz = compensate(x, y, z, prev=prev)
        print(f"{cx:.2f} {cy:.2f} {cz:.2f}  (delta: {cx - x:+.2f}, {cy - y:+.2f}, {cz - z:+.2f} mm)")
        return 0

    print(f"Unknown command: {cmd!r}", file=sys.stderr)
    return 2


if __name__ == "__main__":
    raise SystemExit(_cli(sys.argv))
