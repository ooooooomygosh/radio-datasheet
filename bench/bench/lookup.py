"""Exact Euclidean k-nearest neighbours using disjoint bounding boxes."""
import numpy as np
from .config import CONFIG


def features(probe_power):
    p = np.asarray(probe_power, dtype=float)
    if p.ndim != 2 or p.shape[1] != len(CONFIG["probes"]) or not np.all(np.isfinite(p) & (p > 0)):
        raise ValueError("Expected four finite positive probe powers per row")
    return 10 * np.log10(np.maximum(p / p.max(1, keepdims=True), 10 ** (CONFIG["feature_floor_db"] / 10)))


class Lookup:
    def __init__(self, features_, losses):
        self.x = np.asarray(features_, dtype=np.float64)
        self.losses = losses
        self.leaves = []
        low, high = [], []

        def split(rows):
            points = self.x[rows]
            left, right = points.min(0), points.max(0)
            if len(rows) <= 1024:
                low.append(left)
                high.append(right)
                self.leaves.append(rows)
                return
            mid = len(rows) // 2
            perm = np.argpartition(points[:, (right-left).argmax()], mid)
            split(rows[perm[:mid]])
            split(rows[perm[mid:]])

        if len(self.x) < CONFIG["neighbors"]:
            raise ValueError("Synthetic table smaller than neighbour count")
        split(np.arange(len(self.x)))
        self.low, self.high = np.array(low), np.array(high)

    def predict(self, probe_power):
        actions = np.array(CONFIG["actions"])
        k = CONFIG["neighbors"]
        pred = []
        for q in features(probe_power):
            delta = np.maximum(np.maximum(self.low-q, q-self.high), 0)
            lower = (delta**2).sum(axis=1)
            order = np.argsort(lower)
            # Acquire enough points for a valid upper bound on the kth distance.
            count = n = 0
            while count < k:
                count += len(self.leaves[order[n]])
                n += 1
            first = np.concatenate([self.leaves[i] for i in order[:n]])
            bound = np.partition(((self.x[first]-q)**2).sum(1), k-1)[k-1]
            rows = np.concatenate([self.leaves[i] for i in np.flatnonzero(lower <= bound)])
            distances = ((self.x[rows]-q)**2).sum(1)
            limit = np.partition(distances, k-1)[k-1]
            eligible = np.flatnonzero(distances <= limit)
            ranked = np.lexsort((rows[eligible], distances[eligible]))
            near = rows[eligible[ranked[:k]]]
            expected = self.losses[near].cumsum(axis=0)[-1]
            pred.append(actions[expected[actions].argmin()])
        return np.array(pred)
