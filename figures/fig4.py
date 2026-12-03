#!/usr/bin/env python3
"""Fig. 4: the response layer on Testbed 1 (four evenly spaced probes): what it buys and how exact it must be.

(a) Mean loss of four selectors on the seven main scenes, the four other scenes and all eleven
    scenes, with 95 percent intervals: the probe rule, the idealized array, the record selector
    with no local sweeps, and the record selector with its noise floor fitted on 20 local sweeps
    per scene.
(b) Loss added against the size of an error on the seven main scenes: a gain error per beam, a
    pointing error per beam (both radio record) and a turned arrival prior (street). Three thin
    lines repeat bookkeeping errors of Fig. 3(a).

Tables read (K=4, layout anchor):
  results/A1.csv    (a) mean_loss_db at local_sweeps 0: STRONG, NOM45, PUB on DS7 / NEW4 / ALL11;
                    (b) cost_db of the three bookkeeping errors drawn as lines
  results/B1.csv    (a) PUB_FIT at 20 local sweeps
  results/T3.csv    (b) gain error and pointing error per beam, 0.5 to 5
  results/V42.csv   (b) gain error per beam, 0.05 to 0.25 dB (rows of table seed 11)
  results/T4.csv    (b) arrival prior turned by 5 to 40 degrees

Run from the repository root:  python3 figures/fig4.py   ->  figures/out/fig4.pdf, fig4.png
"""

from __future__ import annotations

import sys
from pathlib import Path

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parent))
import figstyle as S  # noqa: E402
from figstyle import plt  # noqa: E402
from matplotlib.patches import Patch  # noqa: E402

A1 = "results/A1.csv"
B1 = "results/B1.csv"
T3 = "results/T3.csv"
T4 = "results/T4.csv"
V42 = "results/V42.csv"
GROUPS = (("DS7", "Seven main scenes"), ("NEW4", "Four other scenes"), ("ALL11", "All eleven scenes"))
FIT_SWEEPS = 20
HATCH = "//////"

# (a) selectors: key, legend label, expected values on DS7 / NEW4 / ALL11
SELECTORS = (
    ("STRONG", "Probe rule", (2.77, 1.82, 2.42)),
    ("NOM45", "Idealized array", (3.37, 2.58, 3.08)),
    ("PUB", "Record selector, no local sweeps", (1.69, 2.22, 1.88)),
    ("PUB_FIT", "Record selector, noise floor fitted\non 20 local sweeps per scene", (1.58, 1.90, 1.69)),
)

# (b) curves: expected values on the seven main scenes
GAIN_FINE = ((0.05, 0.00), (0.1, 0.02), (0.15, 0.06), (0.25, 0.16))                            # V42, table seed 11
GAIN = ((0.5, 0.48), (1, 1.07), (2, 1.57), (3, 1.81), (5, 2.41))                               # T3
POINT = ((0.5, 0.09), (1, 0.32), (2, 0.75), (3, 0.99), (5, 1.36))                              # T3
PRIOR = ((5, 0.12), (10, 0.21), (20, 0.51), (40, 0.67))                                        # T4
V42_TABLE_SEED = [11]
# (b) bookkeeping errors drawn as lines: label, arm, expected value on the seven main scenes
LINES = ((("Index off", "by one"), "PUB_PLUS1", 0.33),
         (("Beam order", "reversed"), "PUB_REV", 0.90),
         (("Blocks", "swapped"), "PUB_SWAP16", 1.90))


def loss(rel, arm, group, sweeps):
    return S.val_ok(rel, K=4, layout="anchor", arm=arm, ref_arm="", scene_group=group, metric="mean_loss_db",
                  local_sweeps=sweeps)


def selector(arm, group):
    if arm == "PUB_FIT":
        return loss(B1, "PUB_FIT", group, FIT_SWEEPS)
    return loss(A1, arm, group, 0)


def cost(rel, arm, ref, group, sweeps=None, optional=False, where=None):
    keys = dict(K=4, layout="anchor", arm=arm, ref_arm=ref, scene_group=group, metric="cost_db")
    if sweeps is not None:
        keys["local_sweeps"] = sweeps
    return S.val_ok(rel, optional=optional, where=where, **keys)


def draw_selectors(ax, bars):
    w = 0.225
    off = (-1.5 * w, -0.5 * w, 0.5 * w, 1.5 * w)
    for gi in range(len(GROUPS)):
        for si, (arm, lab, _) in enumerate(SELECTORS):
            m, lo, hi = bars[arm][gi]
            x = gi + off[si]
            if arm == "STRONG":
                ax.bar(x, m, width=w, color=S.REF_D, edgecolor=S.BLACK, lw=0.5, zorder=3)
            elif arm == "NOM45":
                ax.bar(x, m, width=w, color=S.REF_L, edgecolor=S.BLACK, lw=0.5, zorder=3)
            elif arm == "PUB":
                ax.bar(x, m, width=w, color=S.RADIO, edgecolor=S.BLACK, lw=0.5, zorder=3)
            else:
                S.hatched(ax, x, 0, w, m, S.RADIO, hatch=HATCH, zorder=3)
            ax.errorbar(x, m, yerr=[[m - lo], [hi - m]], fmt="none", ecolor=S.BLACK, elinewidth=0.6, capsize=1.6,
                        capthick=0.6, zorder=5)
            ax.text(x, hi + 0.06, S.num(m), ha="center", va="bottom", fontsize=S.FS, zorder=6)
    ax.set_xticks(range(len(GROUPS)))
    ax.set_xticklabels([g[1] for g in GROUPS])
    ax.tick_params(axis="x", length=0, pad=3)
    ax.set_xlim(-0.5, len(GROUPS) - 0.5)
    ax.set_ylim(0, 5.3)
    ax.set_yticks([0, 1, 2, 3, 4, 5])
    ax.yaxis.grid(True, zorder=0)
    ax.set_ylabel("Mean loss (dB)")
    hl = [Patch(facecolor=S.REF_D, edgecolor=S.BLACK, lw=0.5, label=SELECTORS[0][1]),
          Patch(facecolor=S.REF_L, edgecolor=S.BLACK, lw=0.5, label=SELECTORS[1][1]),
          Patch(facecolor=S.RADIO, edgecolor=S.BLACK, lw=0.5, label=SELECTORS[2][1]),
          Patch(facecolor="white", edgecolor=S.BLACK, lw=0.5, label=SELECTORS[3][1])]
    ax.legend(handles=hl, loc="upper center", ncol=2, handler_map={hl[3]: S.HatchHandler(S.RADIO, HATCH)},
              borderaxespad=0.4, columnspacing=1.4)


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
    # bookkeeping errors of Fig. 3(a): thin lines, each named above its left end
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


def fig4():
    # ------------------------------------------------------------ (a) values
    bars = {}
    for arm, lab, expected in SELECTORS:
        bars[arm] = [selector(arm, g) for g, _ in GROUPS]
        for (g, name), v, q in zip(GROUPS, bars[arm], expected):
            S.check(f"{arm} mean loss, {name.lower()}", v[0], q)
    # ------------------------------------------------------------ (b) values
    gain, point, prior = curves()
    refs = []
    for lab, arm, q in LINES:
        v = cost(A1, arm, "PUB", "DS7", 0)[0]
        S.check(" ".join(lab), v, q)
        refs.append((lab, v))

    W, H = S.W2, 2.60
    fig = plt.figure(figsize=(W, H))
    axa = fig.add_axes([0.36 / W, 0.50 / H, 3.20 / W, 2.05 / H])
    axb = fig.add_axes([4.41 / W, 0.50 / H, 2.69 / W, 2.05 / H])
    draw_selectors(axa, bars)
    notes = draw_tolerance(axb, gain, point, prior, refs)
    S.texts_inside(fig, axb, notes, pad_pt=2.0)
    S.panel_labels(fig, [(axa, "(a) Selectors on the two scene groups"),
                         (axb, "(b) Loss added against the size of an error")])
    S.save(fig, "fig4")
    return H


if __name__ == "__main__":
    print(f"fig4: {S.W2:.2f} x {fig4():.2f} in")
    S.report()
