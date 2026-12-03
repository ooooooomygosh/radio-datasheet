#!/usr/bin/env python3
"""Fig. 5: where the record pays, and the same errors on other receivers.

(a) Probe budget on Testbed 1 (no local sweeps): mean loss of the probe rule and of the record
    from 2 to 16 probes on the seven main scenes (bold curves, filled markers) and on all eleven
    scenes at 2, 4, 8 and 16 probes (thin dotted curves, hollow markers). Top axis: spacing between
    neighbouring probes in half-power beamwidths. Small light markers at four probes: the 14 evenly
    spaced placements of the four probes (probe rule as discs, record as squares), spread sideways
    only as far as needed to keep them apart; beams 8, 24, 40, 56 is the placement of the curves.
(b) Six bookkeeping errors on 12 receivers of five public collections, four probes. One row per
    error, one marker per receiver: the mean loss the error adds, with its paired 95% interval as a
    thin whisker. A marker is filled when the lower end of its interval is above 0.15 dB and hollow
    otherwise; the gray band runs from the left edge to 0.15 dB, as in Fig. 3(a). Black bar: median
    of the 12 receivers. Right edge: how many of the 12 markers are filled. Markers of one row move
    up or down only as far as needed to stay apart. Collections differ in marker shape and hue.

Tables read:
  bench/results/X6.csv                (a) seven main scenes, 2 to 16 probes: STRONG and PUB, mean_loss_db
  results/A1.csv                      (a) all eleven scenes at 2, 4, 8 and 16 probes
  results/X01.csv                     (a) the 14 placements of four probes (layouts offset_01 to offset_14)
  results/earlier/E3.csv              (a) probe spacing in beamwidths (metric spacing_beamwidths)
  results/G1_per_receiver_wide.csv    (b) one row per receiver; the first 12 rows are drawn (the 13th,
                                      Testbed 1 on all eleven scenes, is a comparison row)
  results/G1.csv                      (b) long form of the same table: every drawn value, each row median,
                                      minimum and maximum and each count is checked against it

Run from the repository root:  python3 figures/fig5.py   ->  figures/out/fig5.pdf, fig5.png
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
from matplotlib.legend_handler import HandlerTuple  # noqa: E402
from matplotlib.colors import to_rgb  # noqa: E402
from matplotlib.lines import Line2D  # noqa: E402
from matplotlib.path import Path as MplPath  # noqa: E402
from matplotlib.ticker import NullFormatter, NullLocator  # noqa: E402
from matplotlib.transforms import blended_transform_factory, offset_copy  # noqa: E402

X6 = "bench/results/X6.csv"
E3 = "results/earlier/E3.csv"
A1 = "results/A1.csv"
X01 = "results/X01.csv"
KS = (2, 3, 4, 5, 6, 7, 8, 10, 12, 16)
K11 = (2, 4, 8, 16)
PLACEMENTS = tuple(f"offset_{i:02d}" for i in range(1, 15))
ANCHOR_PLACEMENT = "offset_08"      # beams 8, 24, 40, 56: the K=4 anchor layout
PROBE_LS = (0, (4.0, 1.8))     # probe rule dashed, record solid: the two lines differ in grey-scale print
ALL11_LS = (0, (1.0, 1.3))     # all eleven scenes: thin dotted lines, hollow markers
# light markers of the 14 placements
LIGHT_PROBE = dict(marker="o", ms=2.3, mfc=S.REF_LL, mec=S.REF_L, mew=0.5)
LIGHT_RECORD = dict(marker="s", ms=2.1, mfc=S.RADIO_L, mec="#EDB48C", mew=0.5)

# ---- (b): the same errors on 12 receivers
G1 = "results/G1.csv"
G1_WIDE = "results/G1_per_receiver_wide.csv"
BAND_DB = 0.15                      # differences inside the gray band count as none (as in Fig. 3)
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
FIG_H = 2.70                        # figure height, inches
A_BOX = (0.42, 0.47, 3.08, 1.72)    # axes box of (a), inches (the checks of (a) need at least 3.02 in of width)
B_LEFT, B_WIDTH = 4.76, 1.97        # axes box of (b), inches (bottom and height shared with (a))
COUNT_PT = 29.5                     # right edge of the counts, points right of the frame
B_LEGEND_X = 5.19                   # centre of the legend of (b), inches (centre of row labels and frame)
COUNT_HEAD = "Filled"               # heading of the counts


def lay(K: int) -> str:
    return "anchor" if K == 4 else "center"


def x6(arm: str, K: int, metric: str = "mean_loss_db", ref: str = ""):
    return S.val(X6, receiver="TB1", K=K, layout=lay(K), arm=arm, ref_arm=ref, scene_group="DS7",
                 metric=metric)


def a1(arm: str, K: int, group: str):
    return S.val_ok(A1, receiver="TB1", K=K, layout=lay(K), arm=arm, ref_arm="", scene_group=group,
                    metric="mean_loss_db", local_sweeps=0)


def budget_data():
    strong = np.array([x6("STRONG", K)[0] for K in KS])
    pub = np.array([x6("PUB", K)[0] for K in KS])
    q_strong = (3.67, 3.11, 2.77, 2.14, 1.69, 1.33, 1.05, 0.66, 0.59, 0.31)
    q_pub = (3.05, 2.34, 1.69, 1.49, 1.20, 0.82, 0.56, 0.39, 0.28, 0.24)
    for K, s, p, qs, qp in zip(KS, strong, pub, q_strong, q_pub):
        S.check(f"probe rule K={K}", s, qs)
        S.check(f"record K={K}", p, qp)
    # all eleven scenes (A1); the seven-scene rows of A1 must agree with the X6 curve. Three of the
    # all-eleven values sit next to a rounding boundary (0.2745, 3.1245, 1.8849): the table values are drawn.
    q11 = {"STRONG": (3.42, 2.42, 0.90, 0.27), "PUB": (3.12, 1.88, 0.75, 0.26)}
    all11 = {}
    for arm, curve in (("STRONG", strong), ("PUB", pub)):
        all11[arm] = []
        for K, q in zip(K11, q11[arm]):
            v = a1(arm, K, "ALL11")[0]
            S.check(f"{arm} K={K}, all eleven scenes", v, q)
            all11[arm].append(v)
            S.check(f"{arm} K={K}, seven main scenes, A1 against X6", a1(arm, K, "DS7")[0],
                    float(f"{curve[KS.index(K)]:.2f}"))
    # the 14 evenly spaced placements of four probes
    place = {}
    for arm in ("STRONG", "PUB"):
        place[arm] = [S.val_ok(X01, receiver="TB1", K=4, layout=L, arm=arm, ref_arm="", scene_group="DS7",
                               metric="mean_loss_db")[0] for L in PLACEMENTS]
        assert len(place[arm]) == 14
        anchor = place[arm][PLACEMENTS.index(ANCHOR_PLACEMENT)]
        assert abs(anchor - a1(arm, 4, "DS7")[0]) < 1e-9, (arm, anchor)
    assert max(place["PUB"]) < min(place["STRONG"])          # the two clouds do not touch
    spacing = {}
    for K in (2, 4, 8, 16):
        spacing[K] = S.val(E3, receiver="TB1", K=K, layout=lay(K), arm="STRONG", ref_arm="", scene_group="DS7",
                           metric="spacing_beamwidths")[0]
    for K, q in ((2, 3.8), (4, 2.3), (8, 1.1), (16, 0.5)):
        S.check(f"spacing K={K}", spacing[K], q, nd=1)
    return strong, pub, all11, place, spacing


def strong_curve(Kq, strong):
    """Probe-rule loss between tested budgets, linear in K."""
    return np.interp(Kq, KS, strong)


def swarm(fig, ax, x0, ys, obstacles, d_pt=2.4, clear_pt=0.2):
    """Sideways positions for points of heights ys around x0 (a narrow strip).

    Each point, taken from the lowest up, moves sideways by the smallest step that keeps it d_pt
    (centre to centre) from the points already placed and clear_pt outside every obstacle disc
    (x, y, radius in points). Heights are never changed.
    """
    fig.canvas.draw()
    k = fig.dpi / 72.0
    obs = [(*ax.transData.transform((x, y)), r * k) for x, y, r in obstacles]
    placed, out = [], {}
    r_own = d_pt / 2.0 * k
    for i in sorted(range(len(ys)), key=lambda j: ys[j]):
        px, py = ax.transData.transform((x0, ys[i]))
        for n in range(0, 80):
            for sign in ((1,) if n == 0 else (1, -1)):
                cx = px + sign * n * 0.5 * d_pt * k
                if all(np.hypot(cx - qx, py - qy) >= d_pt * k for qx, qy in placed) and \
                        all(np.hypot(cx - ox, py - oy) >= orad + r_own + clear_pt * k for ox, oy, orad in obs):
                    break
            else:
                continue
            break
        else:
            raise AssertionError("swarm: no free position")
        placed.append((cx, py))
        out[i] = ax.transData.inverted().transform((cx, py))[0]
    return [out[i] for i in range(len(ys))]


def draw_budget(fig, ax, strong, pub, all11, place, spacing):
    ax.set_xscale("log", base=2)
    ax.set_xlim(1.8, 17.8)
    ax.set_ylim(0, 4.0)
    kf = np.linspace(2, 16, 600)
    ax.plot(kf, strong_curve(kf, strong), color=S.REF, lw=1.1, ls=PROBE_LS, zorder=3)
    ax.plot(KS, strong, ls="none", marker="o", ms=3.8, mfc=S.REF, mec=S.REF_D, mew=0.6, zorder=4)
    ax.plot(KS, pub, color=S.RADIO, lw=1.3, marker="s", ms=3.8, mfc=S.RADIO, mec=S.RADIO_D, mew=0.6, zorder=5)
    # all eleven scenes: thin dotted, hollow markers
    st11 = dict(lw=0.8, ls=ALL11_LS, ms=3.6, mfc="white", mew=0.8, zorder=3.5)
    ax.plot(K11, all11["STRONG"], color=S.REF, marker="o", mec=S.REF_D, **st11)
    ax.plot(K11, all11["PUB"], color=S.RADIO, marker="s", mec=S.RADIO_D, **st11)
    # the 14 placements at four probes: a narrow strip of light markers that stays clear of the four
    # markers of the curves at K=4
    i4 = KS.index(4)
    obstacles = [(4, strong[i4], 2.2), (4, pub[i4], 2.2), (4, all11["STRONG"][1], 2.2), (4, all11["PUB"][1], 2.2)]
    light = []
    for arm, mk in (("STRONG", LIGHT_PROBE), ("PUB", LIGHT_RECORD)):
        xs = swarm(fig, ax, 4, place[arm], obstacles)
        light += ax.plot(xs, place[arm], ls="none", zorder=2.5, **mk)
        assert max(abs(np.log2(np.array(xs) / 4.0))) < 0.135, "the strip of placements is not narrow"
    ax.set_xticks(KS)
    ax.set_xticklabels([str(k) for k in KS])
    ax.minorticks_off()
    ax.set_yticks([0, 1, 2, 3, 4])
    ax.grid(True, zorder=0)
    ax.set_xlabel("Probes per decision")
    ax.set_ylabel("Mean loss (dB)")
    top = ax.secondary_xaxis("top")
    top.set_xticks(list(spacing))
    top.set_xticklabels([f"{v:.1f}" for v in spacing.values()])
    top.xaxis.set_minor_locator(NullLocator())
    top.xaxis.set_minor_formatter(NullFormatter())
    top.tick_params(axis="x", direction="in", length=2.5, pad=1.5)
    top.set_xlabel("Probe spacing (beamwidths)", labelpad=3)
    hl = [Line2D([], [], color=S.REF, lw=1.1, ls=PROBE_LS, marker="o", ms=3.8, mfc=S.REF, mec=S.REF_D, mew=0.6,
                 label="Probe rule"),
          Line2D([], [], color=S.RADIO, lw=1.3, marker="s", ms=3.8, mfc=S.RADIO, mec=S.RADIO_D, mew=0.6,
                 label="Record")]
    h11 = (Line2D([], [], color=S.REF, marker="o", mec=S.REF_D, **st11),
           Line2D([], [], color=S.RADIO, marker="s", mec=S.RADIO_D, **st11))
    hpl = (Line2D([], [], ls="none", **LIGHT_PROBE), Line2D([], [], ls="none", **LIGHT_RECORD))
    names = [h.get_label() for h in hl] + ["All eleven scenes", "14 evenly spaced placements"]
    leg = ax.legend(handles=hl + [h11, hpl], labels=names, loc="upper right", handlelength=3.6,
                    handler_map={tuple: HandlerTuple(ndivide=None, pad=0.5)}, borderaxespad=0.4)
    return light, leg


def strip_clear_of_legend(fig, light, leg, clearance_pt=3.0):
    """Stop when a light placement marker comes within clearance_pt of the legend of (a)."""
    fig.canvas.draw()
    r = fig.canvas.get_renderer()
    lb = leg.get_window_extent(r)
    c = clearance_pt * fig.dpi / 72.0
    for m in light:
        mb = m.get_window_extent(r)
        if mb.x1 > lb.x0 - c and mb.y1 > lb.y0 - c:
            raise AssertionError("fig5(a): a placement marker touches the legend")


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
        raise AssertionError(f"fig5(b): the markers of a row do not fit within {reach_pt} pt of its centre line")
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
        raise AssertionError("fig5(b): the row labels come too close to (a)")
    lb, ab = leg.get_window_extent(r), axb.get_window_extent(r)
    if lb.y0 < ab.y1 + clearance_pt * k / 72.0:
        raise AssertionError("fig5(b): the legend touches the frame")
    if lb.x0 < axa.get_window_extent(r).x1 + gap_in * k or lb.x1 > fig.bbox.width or lb.y1 > fig.bbox.height:
        raise AssertionError("fig5(b): the legend leaves its place")
    right = {round(t.get_window_extent(r).x1, 3) for t in counts}
    if len(right) != 1 or max(right) > fig.bbox.width - 0.01 * k:
        raise AssertionError("fig5(b): the counts are not on one right edge inside the figure")


def fig5():
    strong, pub, all11, place, spacing = budget_data()
    receivers = receivers_data()
    W, H = S.W2, FIG_H
    fig = plt.figure(figsize=(W, H))
    axa = fig.add_axes([A_BOX[0] / W, A_BOX[1] / H, A_BOX[2] / W, A_BOX[3] / H])
    axb = fig.add_axes([B_LEFT / W, A_BOX[1] / H, B_WIDTH / W, A_BOX[3] / H])
    light, leg_a = draw_budget(fig, axa, strong, pub, all11, place, spacing)
    handles, counts = draw_receivers(fig, axb, receivers)
    leg_b = fig.legend(handles=handles, loc="upper center", bbox_to_anchor=(B_LEGEND_X / W, 1.0 - 0.02 / H), ncol=2,
                       handlelength=1.0, columnspacing=1.4, borderaxespad=0.0)
    strip_clear_of_legend(fig, light, leg_a)
    receivers_clear(fig, axa, axb, leg_b, counts)
    S.panel_labels(fig, [(axa, "(a) Probe budget, Testbed 1"), (axb, "(b) The same errors on 12 receivers")])
    S.save(fig, "fig5")
    return H, receivers


if __name__ == "__main__":
    H, receivers = fig5()
    print(f"fig5: {S.W2:.2f} x {H:.2f} in")
    for arm, _, _ in ERRORS:
        d = receivers[arm]
        print(f"  (b) {arm:13s} median {d['median']:.3f}  min {d['lo']:.3f}  max {d['hi']:.3f}  "
              f"filled {d['clear']} of 12")
    S.report()
