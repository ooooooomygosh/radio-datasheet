#!/usr/bin/env python3
"""Fig. 3: what a wrong record costs, on one testbed and on 12 receivers (four evenly spaced probes).

(a) Testbed 1: mean loss added by one change at a time. Bars: the seven main scenes with their
    95 percent intervals. Hollow diamonds: the same cost over all eleven scenes, drawn where the table
    holds a valid row. Open circles: the cost read again on the held-out passes. Blocks: radio record
    (sorted by cost), street, learner. Grey band: +-0.15 dB.
(b) Six bookkeeping errors on 12 receivers of five public collections. One row per error, one marker
    per receiver: the mean loss the error adds, with its paired 95% interval as a thin whisker. A marker
    is filled when the lower end of its interval is above 0.15 dB and hollow otherwise; the gray band
    runs from the left edge to 0.15 dB, as in (a). Black bar: median of the 12 receivers. Right edge:
    how many of the 12 markers are filled. Markers of one row move up or down only as far as needed to
    stay apart. Collections differ in marker shape and hue.

Tables read (K=4; (a): layout anchor, metric cost_db, mean endpoint, unless noted):
  results/A1.csv                      (a) radio-record and learner rows, seven main scenes and all eleven
  results/X04.csv                     (a) swapped probe readings, shifted probe set, readings one frame old
  results/T4.csv                      (a) street rows
  results/earlier/E9.csv              (a) held-out passes (metric mean_loss_db, scene group DS7_sealed)
  results/G1_per_receiver_wide.csv    (b) one row per receiver; the first 12 rows are drawn (the 13th,
                                      Testbed 1 on all eleven scenes, is a comparison row)
  results/G1.csv                      (b) long form of the same table: every drawn value, each row median,
                                      minimum and maximum and each count is checked against it

Run from the repository root:  python3 figures/fig3.py   ->  figures/out/fig3.pdf, fig3.png
"""

from __future__ import annotations

import json
import sys
from pathlib import Path

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parent))
import figstyle as S  # noqa: E402
from figstyle import plt  # noqa: E402
import numpy as np  # noqa: E402
from matplotlib.colors import to_rgb  # noqa: E402
from matplotlib.lines import Line2D  # noqa: E402
from matplotlib.patches import Patch  # noqa: E402
from matplotlib.path import Path as MplPath  # noqa: E402
from matplotlib.ticker import NullLocator  # noqa: E402
from matplotlib.transforms import blended_transform_factory, offset_copy  # noqa: E402

A1 = "results/A1.csv"
X04 = "results/X04.csv"
T4 = "results/T4.csv"
E9 = "results/earlier/E9.csv"

# (a) rows: label, table, arm, ref_arm, pinned local_sweeps (None: not pinned), then the expected values
#     on the seven main scenes, on all eleven scenes (None: no diamond expected) and on the held-out
#     passes (None: no circle)
RADIO = (
    ("Two 16-beam blocks swapped", A1, "PUB_SWAP16", "PUB", 0, 1.90, 1.33, None),
    ("Two probe readings swapped", X04, "PUB_PROBE_SWAP", "PUB", 0, 1.82, 1.48, None),
    ("Idealized array", A1, "NOM45", "PUB", 0, 1.68, 1.20, None),
    ("Beam order reversed", A1, "PUB_REV", "PUB", 0, 0.90, 0.59, 0.91),
    ("Idealized array, floors fitted", A1, "NOM45_FIT", "PUB_FIT", 100, 0.88, None, 0.87),
    ("2 dB report without identity", A1, "PUB_Q2_NOID", "PUB", 0, 0.78, 0.59, None),
    (f"Index off by one ({S.MINUS}1)", A1, "PUB_MINUS1", "PUB", 0, 0.53, 0.38, None),
    ("Probe set two beams off", X04, "PUB_SETB_SHIFT@shift=2", "PUB_SETB_DOC@shift=2", 0, 0.52, 0.51,
     None),
    ("Probe readings one frame old", X04, "PUB@delay_frames=1", "PUB@delay_frames=0", 0, 0.44, None, None),
    ("2 dB report with identity", A1, "PUB_Q2_ID", "PUB", 0, 0.36, 0.20, None),
    ("Index off by one (+1)", A1, "PUB_PLUS1", "PUB", 0, 0.33, 0.23, None),
    ("File values squared", A1, "PUB_SQUARE", "PUB", 0, 0.28, 0.29, None),
)
STREET = (
    ("Arrival prior turned 10°", T4, "PUB@prior_rot_deg=-10", "PUB", None, 0.21, 0.15, None),
    ("Ray-traced paths as the street", T4, "PUB_NLOS", "PUB", None, 0.11, 0.16, None),
    ("Clutter 6 dB off", T4, "PUB@clutter_db=-6", "PUB", None, 0.05, 0.04, None),
    ("Blockage in 30% of frames", T4, "PUB@blocked_share=0.30", "PUB", None, 0.01, 0.00, None),
)
LEARNER = (
    ("Network for lookup", A1, "NET-50000", "PUB-50000", 0, 0.03, None, None),
)
HELD_OUT = {"PUB_REV": "PUB", "NOM45_FIT": "PUB_FIT"}          # arm -> ref_arm in E9.csv

# ---- (b): the same errors on 12 receivers
G1 = "results/G1.csv"
G1_WIDE = "results/G1_per_receiver_wide.csv"
BAND_DB = 0.15                      # differences inside the gray band count as none (as in (a))
# Rows of (b), top to bottom: arm, row label, receivers (of 12) whose interval lies above the band.
ERRORS = (
    ("REV", "Beam order reversed", 11),
    ("SWAPQ", "Two blocks swapped", 9),
    ("PROBE_SWAP", "Probe readings swapped", 11),
    ("PROBE_SHIFT2", "Probe set two beams off", 8),
    ("SQUARE", "Power read as amplitude", 7),          # the arm squares the stored values
    ("Q2_NOID", "2 dB report\nwithout identity", 6),
)
REF_ARM = {"PROBE_SHIFT2": "LOCAL_SHIFT2_TRUE"}     # the correct arm; LOCAL_TRUE for every other error
# Collections of (b): key in the result tables, legend name, marker, marker size, hue, receivers.
# The marker shape tells the collections apart in grey-scale print; the hue is a second cue: black for
# Testbed 1 and Paul Tol's colour-blind-safe "muted" scheme for the others (no vermilion or blue, which
# stand for record and street).
COLLECTIONS = (
    ("TB1", "Roadside unit", "o", 3.9, S.BLACK, 1),
    ("TB4", "Drone link", "^", 4.3, "#999933", 1),
    ("S41", "Three-panel unit", "s", 3.6, "#44AA99", 3),
    ("V2V", "Four-panel vehicle unit", "D", 3.3, "#AA4499", 4),
    ("MERL", "Indoor access points", "v", 4.3, "#332288", 3),
)
MEW = 0.8                           # marker edge, filled and hollow alike (same outline size)
HOLLOW_NOTE = "Hollow: interval reaches the gray band"
# Axis of (b): asinh((loss - BAND_DB) / LIN_DB), widest around the band edge, where a marker turns from
# hollow to filled, and logarithmic far from it, so the 6 dB tail and the negative interval ends still fit.
# (To keep the markers of a row apart, a square-root axis would move them up to 8.75 pt off the centre
# line of the row, more than the rows allow; this axis moves them 6.25 pt at most.)
X_CENTRE, LIN_DB = BAND_DB, 0.3
X_LO, X_HI = -0.68, 7.8             # every interval inside (lowest lower end -0.61, highest upper end 7.44)
X_TICKS = (0, BAND_DB, 0.5, 1, 2, 4, 6)
LANE_GAP_PT = 0.3                   # smallest gap between the outlines of two markers of one row, points
LANE_REACH_PT = 6.5                 # largest move of a marker off the centre line of its row, points
WHISKER_WHITE = 0.42                # whiskers: the collection hue mixed with this share of white
MEDIAN_PT = 9.0                     # half length of the median bar, points
FIG_H = 2.86                        # figure height, inches
A_BOX = (1.60, 0.50, 1.86, 2.31)    # axes box of (a), inches
B_BOX = (4.76, 0.50, 1.97, 1.87)    # axes box of (b), inches (its legend sits above the frame)
COUNT_PT = 29.5                     # right edge of the counts, points right of the frame
B_LEGEND_X = 5.19                   # centre of the legend of (b), inches (centre of row labels and frame)
COUNT_HEAD = "Filled"               # heading of the counts


def cost(rel, arm, ref, group, sweeps=None, optional=False, where=None):
    keys = dict(K=4, layout="anchor", arm=arm, ref_arm=ref, scene_group=group, metric="cost_db")
    if sweeps is not None:
        keys["local_sweeps"] = sweeps
    return S.val_ok(rel, optional=optional, where=where, **keys)


# ---------------------------------------------------------------- (a) price list, Testbed 1
def price_list():
    """Rows (group, label, arm, (point, lo, hi) on DS7, ALL11 point or None, held-out point or None)."""
    out = []
    for g, block in (("radio", RADIO), ("street", STREET), ("learner", LEARNER)):
        prev = None
        for lab, rel, arm, ref, sweeps, q7, q11, qh in block:
            v = cost(rel, arm, ref, "DS7", sweeps)
            S.check(f"{lab} (seven main scenes)", v[0], q7)
            a = None
            if g != "learner":                              # learner and data: seven main scenes only
                r = cost(rel, arm, ref, "ALL11", sweeps, optional=True)
                if q11 is None:
                    assert r is None, f"{lab}: an all-eleven row exists ({r[0]:.4f}), none expected"
                else:
                    assert r is not None, f"{lab}: no valid all-eleven row, expected value {q11}"
                    S.check(f"{lab} (all eleven scenes)", r[0], q11)
                    a = r[0]
            u = None
            if qh is not None:
                u = S.val(E9, K=4, layout="anchor", arm=arm, ref_arm=HELD_OUT[arm], scene_group="DS7_sealed",
                          metric="mean_loss_db")[0]
                S.check(f"{lab} (held-out passes)", u, qh)
            if g != "learner" and prev is not None:         # blocks sorted by descending cost on DS7
                assert v[0] <= prev, f"{lab}: block not sorted by descending cost"
            prev = v[0]
            out.append((g, lab, arm, v, a, u))
    # the all-eleven row of the readings one frame old is blocked, hence no diamond on that bar
    st = S.status(X04, K=4, layout="anchor", arm="PUB@delay_frames=1", ref_arm="", scene_group="ALL11",
                   metric="mean_loss_db")
    assert st == "blocked", st
    return out


def draw_prices(ax, items):
    gap = 0.55
    ys, y, prev = [], 0.0, None
    for g, *_ in items:
        if prev is not None and g != prev:
            y += gap
        ys.append(y)
        y += 1.0
        prev = g
    h = 0.66
    ax.axvspan(-0.15, 0.15, color=S.BAND, lw=0, zorder=0)
    for (g, lab, arm, (v, lo, hi), a, u), yy in zip(items, ys):
        if g == "radio":
            ax.barh(yy, v, height=h, color=S.RADIO, edgecolor=S.BLACK, lw=0.5, zorder=3)
        elif g == "street":
            S.hatched(ax, 0, yy, v, h, S.STREET, horizontal=True, hatch="\\\\\\\\\\\\")
        else:
            ax.barh(yy, v, height=h, color=S.REF_L, edgecolor=S.BLACK, lw=0.5, zorder=3)
        ax.errorbar(v, yy, xerr=[[v - lo], [hi - v]], fmt="none", ecolor=S.BLACK, elinewidth=0.6, capsize=1.5,
                    capthick=0.6, zorder=5)
        end = max(hi, 0.0)
        if a is not None:
            ax.plot(a, yy, marker="D", ms=3.0, mfc="white", mec=S.BLACK, mew=0.7, zorder=6, ls="none")
            end = max(end, a + 0.045)
        if u is not None:
            ax.plot(u, yy, marker="o", ms=3.5, mfc="white", mec=S.BLACK, mew=0.8, zorder=7, ls="none")
            end = max(end, u + 0.04)
        ax.text(end + 0.035, yy, S.num(v), ha="left", va="center", fontsize=S.FS, zorder=6)
    ax.axvline(0, color=S.BLACK, lw=0.6, zorder=4)
    ax.set_yticks(ys)
    ax.set_yticklabels([it[1] for it in items])
    ax.tick_params(axis="y", length=0, pad=3)
    ax.set_ylim(ys[-1] + 0.75, -0.75)
    ax.set_xlim(-0.22, 2.42)
    ax.set_xticks([0, 0.5, 1.0, 1.5, 2.0])
    ax.set_xticklabels(S.ticklabels([0, 0.5, 1.0, 1.5, 2.0], nd=1))
    ax.xaxis.grid(True, zorder=0)
    ax.set_xlabel("Mean loss added (dB)")
    hl = [Patch(facecolor=S.RADIO, edgecolor=S.BLACK, lw=0.5, label="Radio record"),
          Patch(facecolor="white", edgecolor=S.BLACK, lw=0.5, label="Street"),
          Patch(facecolor=S.REF_L, edgecolor=S.BLACK, lw=0.5, label="Learner"),
          Line2D([], [], marker="D", ms=3.0, mfc="white", mec=S.BLACK, mew=0.7, ls="none",
                 label="All eleven scenes"),
          Line2D([], [], marker="o", ms=3.5, mfc="white", mec=S.BLACK, mew=0.8, ls="none",
                 label="Held-out passes"),
          Patch(facecolor=S.BAND, edgecolor="none", label="±0.15 dB band")]
    leg = ax.legend(handles=hl, loc="lower right", handler_map={hl[1]: S.HatchHandler(S.STREET, "\\\\\\\\\\\\")},
                    borderaxespad=0.4)
    leg.set_zorder(10)


def receivers_data():
    """Per error: (receiver, collection, point, lo, hi) for the 12 receivers, the median of the 12 points and
    the number of receivers whose interval lies above the band. Every value is checked against G1.csv."""
    wide = S.table(G1_WIDE)
    assert len(wide) == 13, len(wide)
    recs, extra = wide[:12], wide[12]
    assert (extra["receiver"], extra["scene_group"]) == ("TB1", "ALL11")      # comparison row, never drawn
    assert all(r["scene_group"] != "ALL11" for r in recs) and len({r["receiver"] for r in recs}) == 12
    for key, *_, n in COLLECTIONS:
        assert sum(r["collection"] == key for r in recs) == n, key
    assert sum(n for *_, n in COLLECTIONS) == 12

    def long_row(**keys):
        m = S.rows(G1, K=4, **keys)
        if len(m) != 1:
            raise LookupError(f"{G1}: {len(m)} rows for {keys} (need exactly one)")
        if json.loads(m[0]["note"]).get("status") != "ok":
            raise LookupError(f"{G1}: status not ok for {keys}")
        return m[0]

    out = {}
    for arm, _, expected in ERRORS:
        ref = REF_ARM.get(arm, "LOCAL_TRUE")
        vals = []
        for r in recs:
            v = [float(r[f"{arm}_{f}"]) for f in ("point", "lo", "hi")]
            src = long_row(receiver=r["receiver"], scene_group=r["scene_group"], arm=arm, ref_arm=ref,
                           metric="cost_db")
            for f, x in zip(("point", "lo", "hi"), v):
                assert abs(x - float(src[f])) < 1e-9, (arm, r["receiver"], f, x, src[f])
            assert v[1] <= v[0] <= v[2] and X_LO < v[1] and v[2] < X_HI, (arm, r["receiver"], v)
            vals.append((r["receiver"], r["collection"], *v))
        pts = np.array([v[2] for v in vals])
        clear = sum(v[3] > BAND_DB for v in vals)

        def stat(name, metric="cost_db", ref_arm=ref):
            m = long_row(receiver="all_receivers", scene_group="ALLRX", arm=f"{arm}@stat={name}", ref_arm=ref_arm,
                         metric=metric)
            assert json.loads(m["note"])["n_receivers_scored"] == 12, (arm, name)
            return float(m["point"])

        assert abs(float(np.median(pts)) - stat("median")) < 1e-9, arm
        assert abs(pts.min() - stat("min")) < 1e-9 and abs(pts.max() - stat("max")) < 1e-9, arm
        assert clear == expected == int(stat("clear", "n_receivers_clear", "")), (arm, clear, expected)
        out[arm] = dict(vals=vals, median=float(np.median(pts)), lo=float(pts.min()), hi=float(pts.max()),
                        clear=clear)
    return out


def _fwd(x):
    return np.arcsinh((np.asarray(x, dtype=float) - X_CENTRE) / LIN_DB)


def _inv(u):
    return X_CENTRE + LIN_DB * np.sinh(np.asarray(u, dtype=float))


def _tint(hue, white):
    """The hue mixed with white (white = 0 keeps the hue)."""
    return tuple(c + (1.0 - c) * white for c in to_rgb(hue))


def _outline(marker, ms, grow):
    """Outline of a marker around its centre in points (a convex polygon, counter-clockwise), with every
    side moved out by grow: half the edge width plus half the gap two markers keep."""
    if marker == "o":
        t = np.linspace(0.0, 2.0 * np.pi, 32, endpoint=False)
        return np.column_stack([np.cos(t), np.sin(t)]) * (ms / 2.0 + grow)
    r2 = np.sqrt(2.0)
    unit = {"s": [(-1, -1), (1, -1), (1, 1), (-1, 1)], "D": [(0, -r2), (r2, 0), (0, r2), (-r2, 0)],
            "^": [(-1, -1), (1, -1), (0, 1)], "v": [(1, 1), (-1, 1), (0, -1)]}[marker]
    v = np.array(unit, dtype=float) * ms / 2.0
    out = []
    for i in range(len(v)):                                      # corner i: where its two moved sides meet
        d1, d2 = v[i] - v[i - 1], v[(i + 1) % len(v)] - v[i]
        d1, d2 = d1 / np.hypot(*d1), d2 / np.hypot(*d2)
        n1, n2 = np.array([d1[1], -d1[0]]), np.array([d2[1], -d2[0]])
        t = np.linalg.solve(np.column_stack([d1, -d2]), grow * (n2 - n1))[0]
        out.append(v[i] + grow * n1 + t * d1)
    return np.array(out)


def _orders(n, extra):
    """Orders in which the markers of a row are placed: left to right, right to left, then `extra` fixed
    shuffles (a small linear congruential generator, so the figure is the same on every machine)."""
    yield list(range(n))
    yield list(range(n - 1, -1, -1))
    state = 12345
    for _ in range(extra):
        order = list(range(n))
        for i in range(n - 1, 0, -1):
            state = (1103515245 * state + 12345) % 2 ** 31
            j = (state >> 8) % (i + 1)
            order[i], order[j] = order[j], order[i]
        yield order


def lanes(fig, ax, xs, shapes, gap_pt, reach_pt, step_pt=0.25, shuffles=300):
    """Vertical offsets in points for the markers of one row at data positions xs.

    shapes: (marker, size) per marker. Each marker sits on the row's centre line unless its outline would
    come within gap_pt of a marker already placed; then it moves up or down by the smallest step that
    keeps them apart, at most reach_pt. The result depends on the order in which the markers are placed,
    so several orders are tried and the arrangement with the smallest largest offset (then the smallest
    total offset) is kept. Horizontal positions are never changed.
    """
    k = fig.dpi / 72.0
    px = [ax.transData.transform((x, 0.0))[0] / k for x in xs]
    by_x = sorted(range(len(xs)), key=lambda j: px[j])
    poly = [_outline(mk, ms, MEW / 2.0 + gap_pt / 2.0) for mk, ms in shapes]
    far = 2.0 * max(np.abs(q).max() for q in poly)
    steps = [0.0] + [sign * n * step_pt for n in range(1, int(round(reach_pt / step_pt)) + 1) for sign in (1, -1)]
    best = None
    for order in _orders(len(xs), shuffles):
        placed, out = [], {}
        for i in (by_x[j] for j in order):
            for off in steps:
                q = poly[i] + (px[i], off)
                me = MplPath(np.vstack([q, q[:1]]), closed=True)
                if not any(abs(px[i] - px[j]) < far and abs(off - o) < far and me.intersects_path(other, filled=True)
                           for j, o, other in placed):
                    break
            else:
                break                                            # no room for this marker in this order
            placed.append((i, off, me))
            out[i] = off
        if len(out) == len(xs):
            score = (max(abs(v) for v in out.values()), sum(abs(v) for v in out.values()))
            if best is None or score < best[0]:
                best = (score, out)
    if best is None:
        raise AssertionError(f"fig3(b): the markers of a row do not fit within {reach_pt} pt of its centre line")
    return [best[1][i] for i in range(len(xs))]


def draw_receivers(fig, ax, data):
    ax.set_xscale("function", functions=(_fwd, _inv))
    ax.set_xlim(X_LO, X_HI)
    n = len(ERRORS)
    ax.set_ylim(n - 0.5, -0.5)                                   # first error on top
    ax.axvspan(X_LO, BAND_DB, facecolor=S.BAND, edgecolor="none", zorder=0.2)
    ax.set_xticks(X_TICKS)
    ax.set_xticklabels(S.ticklabels(X_TICKS))
    ax.xaxis.set_minor_locator(NullLocator())
    ax.grid(True, axis="x", zorder=0)
    ax.set_yticks(range(n))
    ax.set_yticklabels([label for _, label, _ in ERRORS], linespacing=1.0)
    ax.tick_params(axis="y", length=0, pad=3.5)
    ax.set_xlabel("Mean loss added (dB, compressed scale)")
    fig.canvas.draw()
    pt = 1.0 / (ax.get_window_extent().height / n * 72.0 / fig.dpi)   # one point in row units
    style = {key: (mk, ms, hue) for key, _, mk, ms, hue, _ in COLLECTIONS}
    count_at = offset_copy(blended_transform_factory(ax.transAxes, ax.transData), fig=fig, x=COUNT_PT, units="points")
    counts = []
    for row, (arm, _, _) in enumerate(ERRORS):
        d = data[arm]
        offs = lanes(fig, ax, [v[2] for v in d["vals"]], [style[v[1]][:2] for v in d["vals"]], LANE_GAP_PT,
                     LANE_REACH_PT)
        for (_, coll, p, lo, hi), off in zip(d["vals"], offs):
            mk, ms, hue = style[coll]
            y = row - off * pt                                   # the y axis points down
            ax.plot([lo, hi], [y, y], color=_tint(hue, WHISKER_WHITE), lw=0.6, solid_capstyle="butt", zorder=2)
            ax.plot([p], [y], ls="none", marker=mk, ms=ms, mfc=hue if lo > BAND_DB else "white", mec=hue, mew=MEW,
                    zorder=4)
        ax.plot([d["median"]] * 2, [row - MEDIAN_PT * pt, row + MEDIAN_PT * pt], color=S.BLACK, lw=1.2,
                solid_capstyle="butt", zorder=3)
        counts.append(ax.text(1.0, row, f"{d['clear']} of 12", transform=count_at, ha="right", va="center",
                              fontsize=S.FS))
    head_at = offset_copy(ax.transAxes, fig=fig, x=COUNT_PT, y=3.0, units="points")
    counts.append(ax.text(1.0, 1.0, COUNT_HEAD, transform=head_at, ha="right", va="bottom", fontsize=S.FS))
    handles = [Line2D([], [], ls="none", marker=mk, ms=ms, mfc=hue, mec=hue, mew=MEW, label=name)
               for _, name, mk, ms, hue, _ in COLLECTIONS]
    handles.append(Line2D([], [], ls="none", marker="o", ms=COLLECTIONS[0][3], mfc="white", mec=S.REF_D, mew=MEW,
                          label=HOLLOW_NOTE))
    return handles, counts


def receivers_clear(fig, axa, axb, leg, counts, gap_in=0.10, clearance_pt=3.0):
    """Stop when (b) runs into (a), its legend touches its frame or leaves the figure, or a count is clipped."""
    fig.canvas.draw()
    r = fig.canvas.get_renderer()
    k = fig.dpi
    if axb.get_tightbbox(r).x0 < axa.get_window_extent(r).x1 + gap_in * k:
        raise AssertionError("fig3(b): the row labels come too close to (a)")
    lb, ab = leg.get_window_extent(r), axb.get_window_extent(r)
    if lb.y0 < ab.y1 + clearance_pt * k / 72.0:
        raise AssertionError("fig3(b): the legend touches the frame")
    if lb.x0 < axa.get_window_extent(r).x1 + gap_in * k or lb.x1 > fig.bbox.width or lb.y1 > fig.bbox.height:
        raise AssertionError("fig3(b): the legend leaves its place")
    right = {round(t.get_window_extent(r).x1, 3) for t in counts}
    if len(right) != 1 or max(right) > fig.bbox.width - 0.01 * k:
        raise AssertionError("fig3(b): the counts are not on one right edge inside the figure")


def fig3():
    items = price_list()
    receivers = receivers_data()
    W, H = S.W2, FIG_H
    fig = plt.figure(figsize=(W, H))
    axa = fig.add_axes([A_BOX[0] / W, A_BOX[1] / H, A_BOX[2] / W, A_BOX[3] / H])
    axb = fig.add_axes([B_BOX[0] / W, B_BOX[1] / H, B_BOX[2] / W, B_BOX[3] / H])
    draw_prices(axa, items)
    handles, counts = draw_receivers(fig, axb, receivers)
    leg_b = fig.legend(handles=handles, loc="upper center", bbox_to_anchor=(B_LEGEND_X / W, 1.0 - 0.02 / H), ncol=2,
                       handlelength=1.0, columnspacing=1.4, borderaxespad=0.0)
    receivers_clear(fig, axa, axb, leg_b, counts)
    S.panel_labels(fig, [(axa, "(a) One change at a time, Testbed 1"), (axb, "(b) The same errors on 12 receivers")])
    S.save(fig, "fig3")
    return H, receivers


if __name__ == "__main__":
    H, receivers = fig3()
    print(f"fig3: {S.W2:.2f} x {H:.2f} in")
    for arm, _, _ in ERRORS:
        d = receivers[arm]
        print(f"  (b) {arm:13s} median {d['median']:.3f}  min {d['lo']:.3f}  max {d['hi']:.3f}  "
              f"filled {d['clear']} of 12")
    S.report()
