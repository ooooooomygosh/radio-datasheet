#!/usr/bin/env python3
"""Fig. 3: what errors in the record cost (Testbed 1, four evenly spaced probes).

(a) Mean loss added by one change at a time. Bars: the seven main scenes with their 95 percent
    intervals. Hollow diamonds: the same cost over all eleven scenes, drawn where the table holds a
    valid row. Open circles: the cost read again on the held-out passes. Blocks: radio record (sorted
    by cost), street, learner. Grey band: +-0.15 dB.
(b) Loss added against the size of an error on the seven main scenes: a gain error per beam, a
    pointing error per beam (both radio record) and a turned arrival prior (street). Three thin
    lines carry bookkeeping errors over from (a).

Tables read (K=4, layout anchor; metric cost_db, mean endpoint, unless noted):
  results/A1.csv            (a) radio-record and learner rows, seven main scenes and all eleven
  results/X04.csv           (a) swapped probe readings, shifted probe set, readings one frame old
  results/T4.csv            (a) street rows; (b) arrival prior turned by 5 to 40 degrees
  results/T3.csv            (b) gain error and pointing error per beam, 0.5 to 5
  results/V42.csv           (b) gain error per beam, 0.05 to 0.25 dB (rows of table seed 11)
  results/earlier/E9.csv    (a) held-out passes (metric mean_loss_db, scene group DS7_sealed)

Run from the repository root:  python3 figures/fig3.py   ->  figures/out/fig3.pdf, fig3.png
"""

from __future__ import annotations

import sys
from pathlib import Path

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parent))
import figstyle as S  # noqa: E402
from figstyle import plt  # noqa: E402
from matplotlib.lines import Line2D  # noqa: E402
from matplotlib.patches import Patch  # noqa: E402

A1 = "results/A1.csv"
X04 = "results/X04.csv"
T3 = "results/T3.csv"
T4 = "results/T4.csv"
V42 = "results/V42.csv"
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
    ("Probe set two beams off the record", X04, "PUB_SETB_SHIFT@shift=2", "PUB_SETB_DOC@shift=2", 0, 0.52, 0.51,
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

# (b) curves: expected values on the seven main scenes
GAIN_FINE = ((0.05, 0.00), (0.1, 0.02), (0.15, 0.06), (0.25, 0.16))                            # V42, table seed 11
GAIN = ((0.5, 0.48), (1, 1.07), (2, 1.57), (3, 1.81), (5, 2.41))                               # T3
POINT = ((0.5, 0.09), (1, 0.32), (2, 0.75), (3, 0.99), (5, 1.36))                              # T3
PRIOR = ((5, 0.12), (10, 0.21), (20, 0.51), (40, 0.67))                                        # T4
V42_TABLE_SEED = [11]


def cost(rel, arm, ref, group, sweeps=None, optional=False, where=None):
    keys = dict(K=4, layout="anchor", arm=arm, ref_arm=ref, scene_group=group, metric="cost_db")
    if sweeps is not None:
        keys["local_sweeps"] = sweeps
    return S.val_ok(rel, optional=optional, where=where, **keys)


# ---------------------------------------------------------------- (a) price list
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


# ---------------------------------------------------------------- (b) tolerance curves
def curves():
    seed11 = lambda note: note.get("table_seeds") == V42_TABLE_SEED          # noqa: E731
    gain = []
    for x, q in GAIN_FINE:
        v = cost(V42, f"PUB@gain_sigma_db={x:g}", "PUB", "DS7", where=seed11)
        S.check(f"gain error {x:g} dB (V42, table seed 11)", v[0], q)
        gain.append((x, *v))
    for x, q in GAIN:
        v = cost(T3, f"PUB@gain_sigma_db={x:g}", "PUB", "DS7")
        S.check(f"gain error {x:g} dB", v[0], q)
        gain.append((x, *v))
    for x in (0.5, 1):      # the fine grid joins the T3 curve: the same seed set gives the same T3 rows
        a = cost(V42, f"PUB@gain_sigma_db={x:g}", "PUB", "DS7", where=seed11)
        b = cost(T3, f"PUB@gain_sigma_db={x:g}", "PUB", "DS7")
        assert max(abs(p - q) for p, q in zip(a, b)) < 1e-9, (x, a, b)
    point = []
    for x, q in POINT:
        v = cost(T3, f"PUB@point_sigma_deg={x:g}", "PUB", "DS7")
        S.check(f"pointing error {x:g} deg", v[0], q)
        point.append((x, *v))
    prior = []
    for x, q in PRIOR:
        v = cost(T4, f"PUB@prior_rot_deg=-{x:g}", "PUB", "DS7")
        S.check(f"arrival prior turned {x:g} deg", v[0], q)
        prior.append((x, *v))
    return gain, point, prior


def draw_tolerance(ax, gain, point, prior, refs):
    ax.set_xscale("log")
    ax.axhspan(-0.15, 0.15, color=S.BAND, lw=0, zorder=0)
    ax.axhline(0, color=S.BLACK, lw=0.5, zorder=1)
    xl, xr = 0.04, 80.0
    notes = []
    clear = dict(facecolor="white", edgecolor="none", pad=0.6)        # keeps grid lines out of the labels
    # bookkeeping errors of (a): thin lines, each named above its left end
    for lab, v in refs:
        ax.axhline(v, color=S.RADIO, lw=0.6, zorder=2)
        head, tail = lab
        notes.append(ax.text(xl * 1.09, v + 0.045, f"{head}\n{tail}, {S.num(v)}", ha="left", va="bottom",
                             fontsize=S.FS, color=S.RADIO_D, linespacing=1.0, zorder=3, bbox=clear))

    def curve(pts, **kw):
        x = [p[0] for p in pts]
        y = [p[1] for p in pts]
        err = [[p[1] - p[2] for p in pts], [p[3] - p[1] for p in pts]]
        ax.errorbar(x, y, yerr=err, elinewidth=0.6, capsize=1.5, capthick=0.6, zorder=5, **kw)

    curve(gain, color=S.RADIO, lw=1.3, ls="-", marker="o", ms=3.8, mfc=S.RADIO, mec=S.RADIO_D, mew=0.6,
          ecolor=S.RADIO_D)
    curve(point, color=S.RADIO, lw=1.1, ls=(0, (4.0, 1.8)), marker="s", ms=3.6, mfc="white", mec=S.RADIO_D,
          mew=0.8, ecolor=S.RADIO_D)
    curve(prior, color=S.STREET, lw=1.1, ls=(0, (5, 1.5, 1.2, 1.5)), marker="^", ms=4.0, mfc="white",
          mec=S.STREET, mew=0.8, ecolor=S.STREET_D)
    # direct labels
    t = dict(fontsize=S.FS, zorder=8, bbox=clear, linespacing=1.0)
    notes.append(ax.text(1.22, 1.47, "Gain error per beam (dB)", ha="right", va="center", color=S.RADIO_D, **t))
    notes.append(ax.text(xr / 1.085, point[-1][1], "Pointing error\nper beam (degrees)", ha="right", va="center",
                         multialignment="left", color=S.RADIO_D, **t))
    notes.append(ax.text(xr / 1.085, -0.31, "Arrival prior turned (degrees)", ha="right", va="center",
                         color=S.STREET_D, **t))
    ax.set_xlim(xl, xr)
    ax.set_xticks([0.1, 1, 10])
    ax.set_xticklabels(["0.1", "1", "10"])
    ax.set_ylim(-0.46, 2.78)
    ax.set_yticks([0, 0.5, 1.0, 1.5, 2.0, 2.5])
    ax.set_yticklabels(S.ticklabels([0, 0.5, 1.0, 1.5, 2.0, 2.5], nd=1))
    ax.grid(True, zorder=0)
    ax.set_xlabel("Error size (dB for gain, degrees for angles)")
    ax.set_ylabel("Mean loss added (dB)")
    return notes


def fig3():
    items = price_list()
    gain, point, prior = curves()
    by_arm = {it[2]: it[3][0] for it in items}
    refs = ((("Index off", "by one"), by_arm["PUB_PLUS1"]),
            (("Beam order", "reversed"), by_arm["PUB_REV"]),
            (("Blocks", "swapped"), by_arm["PUB_SWAP16"]))
    for (lab, v), q in zip(refs, (0.33, 0.90, 1.90)):
        S.check(" ".join(lab), v, q)
    W, H = S.W2, 2.86
    fig = plt.figure(figsize=(W, H))
    axa = fig.add_axes([1.93 / W, 0.50 / H, 1.86 / W, 2.31 / H])
    axb = fig.add_axes([4.41 / W, 0.50 / H, 2.69 / W, 2.31 / H])
    draw_prices(axa, items)
    notes = draw_tolerance(axb, gain, point, prior, refs)
    S.texts_inside(fig, axb, notes, pad_pt=2.0)
    S.panel_labels(fig, [(axa, "(a) Mean loss added by one change at a time"),
                         (axb, "(b) Loss added against the size of an error")])
    S.save(fig, "fig3")
    return H


if __name__ == "__main__":
    print(f"fig3: {S.W2:.2f} x {fig3():.2f} in")
    S.report()
