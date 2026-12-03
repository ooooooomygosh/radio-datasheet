"""Exact expected strongest-probe loss and miss rate under sampling without replacement."""
import argparse
import json
from math import comb
import numpy as np


def reference(power, legal, probes):
    p = np.asarray(power, dtype=float)
    legal, probes = np.asarray(legal), np.asarray(probes)
    if (p.ndim != 2 or not p.size or not np.all(np.isfinite(p) & (p > 0))
            or legal.ndim != 1 or probes.ndim != 1 or not len(probes)
            or legal.dtype.kind not in "iu" or probes.dtype.kind not in "iu"
            or len(set(legal)) != len(legal) or len(set(probes)) != len(probes)
            or np.any(legal < 0) or np.any(legal >= p.shape[1]) or not np.isin(probes, legal).all()):
        raise ValueError("Expected positive linear sweeps, distinct legal IDs, and a legal probe subset")
    loss = 10 * np.log10(p.max(1, keepdims=True) / p)
    m, k = len(legal), len(probes)
    denom = comb(m, k)
    weights = np.array([comb(m-i-1,k-1)/denom for i in range(m)])
    ordered = np.sort(loss[:, legal], axis=1)
    fixed = loss[:, probes].min(1)
    result = dict(random_loss_db=ordered @ weights, fixed_loss_db=fixed, best_legal_loss_db=ordered[:,0])
    for t in (1, 3):
        good = (ordered <= t).sum(1)
        miss = np.array([comb(m-i,k)/denom for i in range(m+1)])[good]
        result[f"random_miss_{t}db"] = miss
        result[f"fixed_miss_{t}db"] = (fixed>t).astype(float)
        result[f"best_legal_miss_{t}db"] = (ordered[:,0]>t).astype(float)
        result[f"good_legal_count_{t}db"] = good
        result[f"fixed_minus_random_{t}db_pp"] = 100*((fixed>t)-miss)
    return result


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("power", help="frame by native-beam linear-power .npy")
    p.add_argument("--legal", required=True, help="comma-separated zero-based native IDs")
    p.add_argument("--probes", required=True, help="comma-separated zero-based native IDs")
    a = p.parse_args()
    data = reference(np.load(a.power), [int(x) for x in a.legal.split(",")],
                     [int(x) for x in a.probes.split(",")])
    print(json.dumps({k:float(v.mean()) for k,v in data.items()},indent=2))
