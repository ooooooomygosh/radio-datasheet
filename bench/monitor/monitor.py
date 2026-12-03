"""K+1 online record monitor. Requires numpy >= 1.17 only (Generator API); no project paths or libraries.

A deployed probe-based selector reads K probe beams each frame and then serves on the beam it selects.
Those K+1 readings are enough to measure what the record bought on that frame:

    lift = P(selected) - P(strongest probe)            [dB]
         = loss(keep strongest probe) - loss(selector)   (the unknown full-sweep maximum cancels)

The record also predicts this lift from the same synthetic neighbours it used to choose:

    predicted = E[loss(strongest probe)] - E[loss(selected)]   over the selector's neighbour set  [dB]

Two window tests over the last N frames, with thresholds fixed once by the publisher on frames recorded
with the correct record:
    RESID  mean(lift - predicted) < tau_R(N)   the record under-delivers on its own promise
    GUARD  mean(lift) < c(N)                    the selector does worse than keeping the strongest probe
    KP1    RESID or GUARD                       the monitor's alarm
    LIFT   mean(lift) < tau_L(N)                diagnostic: lift below what the correct record delivers
No full sweep and no position are used.

Usage
-----
    thr = calibrate(scenes, grid=(5, 10, 20, 50, 100, 200))            # publisher, correct record
    mon = KPlus1Monitor(thr, n=50, mode="contiguous")                     # deployment
    for each frame: verdict = mon.update(observed_lift_db(p_sel, p_strong), predicted_lift_db(el, b_s, b_hat))
    verdict["action"] in {"warming_up", "keep_record", "fall_back_to_strongest_probe"}

Run ``python3 monitor.py`` for a self-test on synthetic numbers.
"""
import json

import numpy as np

MODES = ("scattered", "contiguous", "contiguous_pass")
GRID = (5, 10, 20, 50, 100, 200)


# ------------------------------------------------------------------ per-frame quantities
def observed_lift_db(p_selected, p_strongest_probe, *, db=False):
    """Lift of the selected beam over the strongest probe from the K+1 reads (linear power unless db=True)."""
    a, b = np.asarray(p_selected, float), np.asarray(p_strongest_probe, float)
    if db:
        return a - b
    if np.any(a <= 0) or np.any(b <= 0):
        raise ValueError("linear powers must be positive")
    return 10 * np.log10(a / b)


def predicted_lift_db(expected_loss_db, strongest, selected):
    """Record-predicted lift: expected dB loss of the strongest probe minus that of the selected beam.

    expected_loss_db: (frames, beams) neighbour-mean synthetic loss per beam, i.e. the vector the selector
    minimised; strongest, selected: beam indices per frame.
    """
    el = np.atleast_2d(np.asarray(expected_loss_db, float))
    i = np.arange(len(el))
    return el[i, np.asarray(strongest)] - el[i, np.asarray(selected)]


def pass_lists(labels):
    """Index arrays of each pass (capture segment) in time order of first appearance."""
    labels = np.asarray(labels)
    uniq, first = np.unique(labels, return_index=True)
    return [np.flatnonzero(labels == u) for u in uniq[np.argsort(first)]]


# ------------------------------------------------------------------ windows
def draw_windows(rng, passes, n, mode, draws):
    """(draws, n) frame indices, or None when no window of n frames exists.

    scattered: n distinct frames uniformly; contiguous: n consecutive frames in time order across passes;
    contiguous_pass: one pass with at least n frames, then n consecutive frames inside it.
    """
    seq = np.concatenate(passes)
    m = len(seq)
    if mode == "scattered":
        if n > m:
            return None
        if m <= 20000:
            pos = np.argpartition(rng.random((draws, m)), n - 1, axis=1)[:, :n]
        else:
            pos = np.stack([rng.choice(m, n, replace=False) for _ in range(draws)])
        return seq[pos]
    if mode == "contiguous":
        if n > m:
            return None
        start = rng.integers(0, m - n + 1, draws)
        return seq[start[:, None] + np.arange(n)]
    if mode != "contiguous_pass":
        raise ValueError(f"unknown mode {mode}")
    ok = [p for p in passes if len(p) >= n]
    if not ok:
        return None
    which = rng.integers(0, len(ok), draws)
    out = np.empty((draws, n), np.int64)
    for j, w in enumerate(which):
        st = rng.integers(0, len(ok[w]) - n + 1)
        out[j] = ok[w][st:st + n]
    return out


def flags(mean_lift, mean_residual, thr):
    """Boolean alarms for window means and one threshold set {"R", "G", "L"}."""
    resid = np.asarray(mean_residual) < thr["R"]
    guard = np.asarray(mean_lift) < thr["G"]
    return {"KP1": resid | guard, "RESID": resid, "GUARD": guard, "LIFT": np.asarray(mean_lift) < thr["L"]}


# ------------------------------------------------------------------ calibration (publisher, correct record)
def _lower_quantile(x, q):
    """numpy quantile with method 'lower': element at floor(q*(n-1)) of the sorted sample."""
    x = np.sort(np.asarray(x, float))
    return float(x[int(np.floor(q * (len(x) - 1)))])


def calibrate(scenes, *, grid=GRID, modes=MODES, alpha=0.05, draws=2000):
    """Thresholds per (n, mode) from frames recorded with the correct record.

    scenes: list of dicts with 'lift' and 'predicted' (per-frame dB, time order), 'passes' (index arrays from
    pass_lists) and 'seed' (list of ints for numpy default_rng; the mode index and n are appended).
    Scenes are pooled with equal weight. Quantiles use numpy method 'lower'; alarms use a strict '<'.
    """
    out = {}
    for mi, mode in enumerate(modes):
        for n in grid:
            Ls, Rs, Gs = [], [], []
            for sc in scenes:
                lift, pred = np.asarray(sc["lift"], float), np.asarray(sc["predicted"], float)
                idx = draw_windows(np.random.default_rng(list(sc["seed"]) + [n, mi]), sc["passes"], n, mode, draws)
                if idx is None:
                    continue
                lb, rb = lift[idx].mean(axis=1), (lift - pred)[idx].mean(axis=1)
                Ls.append(lb); Rs.append(rb); Gs.append(lb - lift.mean())
            if not Ls:
                out[(n, mode)] = None
                continue
            q = lambda x: _lower_quantile(np.concatenate(x), alpha)
            out[(n, mode)] = {"R": q(Rs), "L": q(Ls), "G": q(Gs), "scenes": len(Ls)}
    return out


def thresholds_to_json(thr):
    """Serializable form for a datasheet field: {"<n>|<mode>": {"R": .., "G": .., "L": ..}}."""
    return {f"{n}|{mode}": v for (n, mode), v in thr.items() if v is not None}


def thresholds_from_json(obj):
    return {(int(k.split("|")[0]), k.split("|")[1]): v for k, v in obj.items()}


def detection_rate(lift, predicted, passes, n, mode, thr, *, seed, draws=2000, mode_index=None):
    """Share of windows that raise each alarm (offline evaluation helper)."""
    mi = MODES.index(mode) if mode_index is None else mode_index
    lift, pred = np.asarray(lift, float), np.asarray(predicted, float)
    idx = draw_windows(np.random.default_rng(list(seed) + [n, mi]), passes, n, mode, draws)
    if idx is None or thr is None:
        return None
    f = flags(lift[idx].mean(axis=1), (lift - pred)[idx].mean(axis=1), thr)
    return {k: float(v.mean()) for k, v in f.items()}


# ------------------------------------------------------------------ online use
class KPlus1Monitor:
    """Sliding-window monitor for one deployment. Feed one frame at a time."""

    def __init__(self, thresholds, n, *, mode="contiguous", fallback_on="KP1"):
        if (n, mode) not in thresholds or thresholds[(n, mode)] is None:
            raise ValueError("no threshold for this window length and mode")
        if fallback_on not in ("KP1", "GUARD", "RESID"):
            raise ValueError("fallback_on must be KP1, GUARD or RESID")
        self.thr, self.n, self.fallback_on = thresholds[(n, mode)], n, fallback_on
        self.lift, self.pred = [], []

    def update(self, lift_db, predicted_db):
        self.lift.append(float(lift_db))
        self.pred.append(float(predicted_db))
        self.lift, self.pred = self.lift[-self.n:], self.pred[-self.n:]
        if len(self.lift) < self.n:
            return {"action": "warming_up", "frames": len(self.lift)}
        ml = float(np.mean(self.lift))
        mr = ml - float(np.mean(self.pred))
        f = {k: bool(v) for k, v in flags(ml, mr, self.thr).items()}
        action = "fall_back_to_strongest_probe" if f[self.fallback_on] else "keep_record"
        return {"action": action, "alarms": f, "mean_lift_db": ml, "mean_residual_db": mr, "frames": self.n}


# ------------------------------------------------------------------ self-test on synthetic numbers
def _selftest():
    rng = np.random.default_rng(0)
    good = [dict(lift=rng.normal(1.0, 2.0, 600), predicted=np.full(600, 1.5),
                 passes=pass_lists(np.repeat(np.arange(12), 50)), seed=[1, s]) for s in range(3)]
    thr = calibrate(good, grid=(20, 50), modes=("scattered", "contiguous"), draws=500)
    bad = dict(lift=rng.normal(-0.5, 2.0, 600), predicted=np.full(600, 1.5), passes=pass_lists(np.repeat(np.arange(12), 50)))
    far = detection_rate(good[0]["lift"], good[0]["predicted"], good[0]["passes"], 50, "scattered", thr[(50, "scattered")],
                         seed=[9], draws=500)["KP1"]
    power = detection_rate(bad["lift"], bad["predicted"], bad["passes"], 50, "scattered", thr[(50, "scattered")],
                           seed=[9], draws=500)["KP1"]
    mon = KPlus1Monitor(thr, 50, mode="contiguous")
    verdicts = [mon.update(l, p) for l, p in zip(bad["lift"][:60], bad["predicted"][:60])]
    assert far < 0.2 and power > 0.8 and verdicts[-1]["action"] == "fall_back_to_strongest_probe", (far, power)
    print(json.dumps({"threshold_50_scattered": thr[(50, "scattered")], "false_alarm": far, "power": power,
                      "last_verdict": verdicts[-1]["action"]}, indent=1))


if __name__ == "__main__":
    _selftest()
