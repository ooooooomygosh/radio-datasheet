"""Numerical primitives for relative record checks."""
import numpy as np


def wrap180(x):
    """Wrap angles in degrees to [-180, 180)."""
    return (np.asarray(x, float) + 180.0) % 360.0 - 180.0


def record_pointing(samples, file_angles, column_to_row, angle_sign=-1.0, angle_offset=172.0,
                    theta_step=0.01):
    """Pointing angle theta (deg) of every sweep column under a record registration.

    samples: (R, A) linear response samples; file_angles: (A,) ascending.
    """
    samples = np.asarray(samples, float)
    grid = np.asarray(file_angles, float)
    theta = np.arange(0.0, 180.0 + theta_step / 2, theta_step)
    a = (theta - angle_offset) / angle_sign
    cols = np.asarray(column_to_row)
    out = np.empty(len(cols))
    for j, r in enumerate(cols):
        out[j] = theta[np.argmax(np.interp(a, grid, samples[r], left=0, right=0))]
    return out


def record_gain_db(samples, file_angles, column_to_row, theta, angle_sign=-1.0, angle_offset=172.0,
                   exponent=1.0, floor_db=-60.0):
    """Record response (dB, relative to the largest sample) of every column at angles theta (deg).

    exponent=2 reads the samples as amplitudes (power = sample**2), which doubles every dB value.
    """
    samples = np.asarray(samples, float)
    grid = np.asarray(file_angles, float)
    theta = np.asarray(theta, float)
    a = (theta - angle_offset) / angle_sign
    peak = samples.max()
    out = np.empty(theta.shape + (len(column_to_row),))
    for j, r in enumerate(np.asarray(column_to_row)):
        lin = np.interp(a, grid, samples[r], left=0, right=0) / peak
        out[..., j] = np.maximum(10 * np.log10(np.maximum(lin, 1e-30)), floor_db / exponent)
    return exponent * out


def avg_rank_rows(x):
    """Average ranks (1-based, ties averaged) along the last axis of a 2-D array."""
    x = np.asarray(x, float)
    d, n = x.shape
    order = np.argsort(x, axis=1, kind="mergesort")
    xs = np.take_along_axis(x, order, 1)
    idx = np.broadcast_to(np.arange(n), (d, n))
    first = np.ones((d, n), bool)
    first[:, 1:] = xs[:, 1:] != xs[:, :-1]
    last = np.ones((d, n), bool)
    last[:, :-1] = xs[:, :-1] != xs[:, 1:]
    start = np.maximum.accumulate(np.where(first, idx, 0), axis=1)
    end = np.minimum.accumulate(np.where(last, idx, n - 1)[:, ::-1], axis=1)[:, ::-1]
    ranks = np.empty((d, n))
    np.put_along_axis(ranks, order, (start + end) / 2.0 + 1.0, 1)
    return ranks


def spearman_rows(rank_x, y):
    """Spearman correlation per row between precomputed ranks of x and the values y; 0 if constant."""
    ry = avg_rank_rows(y)
    cx = rank_x - rank_x.mean(1, keepdims=True)
    cy = ry - ry.mean(1, keepdims=True)
    den = np.sqrt((cx ** 2).sum(1) * (cy ** 2).sum(1))
    num = (cx * cy).sum(1)
    with np.errstate(invalid="ignore", divide="ignore"):
        out = np.where(den > 0, num / np.where(den > 0, den, 1.0), 0.0)
    return out


def index_statistics(rho, col, rho_tables, statistic):
    """Per draw and per pointing table: Spearman (statistic='spearman') or median abs angle error ('mae').

    rho: (D, N) rightward bearings; col: (D, N) strongest stored columns; rho_tables: (K, M) rightward
    pointing of every column under K candidate readings. Returns (D, K).
    """
    rho = np.asarray(rho, float)
    col = np.asarray(col)
    tables = np.asarray(rho_tables, float)
    out = np.empty((rho.shape[0], len(tables)))
    if statistic == "spearman":
        rx = avg_rank_rows(rho)
        for k, t in enumerate(tables):
            out[:, k] = spearman_rows(rx, t[col])
    elif statistic == "mae":
        for k, t in enumerate(tables):
            out[:, k] = np.median(np.abs(wrap180(rho - t[col])), axis=1)
    else:
        raise ValueError(statistic)
    return out


def units_residuals(drop_db, pred_db):
    """|measured - predicted| neighbour drops; NaN where a neighbour is missing. Shapes (..., 2)."""
    return np.abs(np.asarray(drop_db, float) - np.asarray(pred_db, float))


def units_test_statistic(res_stated, res_alt):
    """Median residual under the stated reading minus under the alternative reading, per draw.

    res_*: (D, N, 2) residuals (NaN allowed). Positive values favour the alternative reading.
    """
    d = res_stated.shape[0]
    a = np.nanmedian(np.asarray(res_stated).reshape(d, -1), axis=1)
    b = np.nanmedian(np.asarray(res_alt).reshape(d, -1), axis=1)
    return a - b


def null_threshold(t_null, alpha=0.05):
    """Margin fixed on correct-record draws: max(0, (1-alpha) quantile, numpy 'higher')."""
    t = np.asarray(t_null, float)
    t = t[np.isfinite(t)]
    return float(max(0.0, np.quantile(t, 1 - alpha, method="higher")))
