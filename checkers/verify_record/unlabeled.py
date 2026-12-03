"""Numerical primitives for relative record checks."""
import numpy as np

ANCHOR = (8, 24, 40, 56)


def grid_evidence(power):
    """Per row: -1 off the 2 dB grid, 0 flat, 1 distinct values on the grid."""
    p = np.asarray(power, dtype=np.float64)[:, ANCHOR]
    if not (np.isfinite(p) & (p > 0)).all():
        raise ValueError("invalid anchor powers")
    drops = 10*np.log10(p.max(axis=1, keepdims=True)/p)
    off = np.any(np.abs(drops - 2*np.rint(drops/2)) > 1e-4, axis=1)
    return np.where(off, -1, np.any(drops > 1e-4, axis=1).astype(int))


def format_grid(evidence, claimed_quantized):
    evidence = np.asarray(evidence)
    if (evidence < 0).any():
        return "inconsistent" if claimed_quantized else "consistent"
    if (evidence > 0).any():
        return "consistent" if claimed_quantized else "inconsistent"
    return "cannot_tell"


def distances(x, y):
    d = x @ y.T
    d *= -2
    d += np.einsum("ij,ij->i", x, x)[:, None]
    d += np.einsum("ij,ij->i", y, y)
    return np.sqrt(np.maximum(d, 0, out=d), out=d)


def score_rows(x, y, block=96):
    """Exact 16-NN distance mean and mean distance to the entire table."""
    if len(y) < 16:
        raise ValueError("at least 16 synthetic rows needed")
    knn, cross = np.empty(len(x)), np.empty(len(x))
    for i in range(0,len(x),block):
        d = distances(x[i:i+block], y)
        cross[i:i+len(d)] = d.mean(axis=1, dtype=float)
        d.partition(15,axis=1)
        knn[i:i+len(d)] = d[:,:16].mean(axis=1, dtype=float)
    return knn, cross
