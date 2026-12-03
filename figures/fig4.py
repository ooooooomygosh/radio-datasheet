#!/usr/bin/env python3
"""Fig. 4: what a correct record buys (Testbed 1, four evenly spaced probes).

(a) Mean loss of four selectors on the seven main scenes, the four other scenes and all eleven
    scenes, with 95 percent intervals: the probe rule, the idealized array, the record selector
    with no local sweeps, and the record selector with its noise floor fitted on 20 local sweeps
    per scene.
(b) Worth of the record in measured sweeps on the seven main scenes: two learners trained on local
    sweeps only against the number of full sweeps per scene, with four levels as horizontal lines
    (probe rule; record with no local sweeps; record with 20 local sweeps; a lookup trained on the
    unit's six other scenes). Open circles mark where the two local-only curves reach the two
    record levels; the sweep counts are printed on the lines.

Tables read (K=4, layout anchor, ref_arm blank unless noted):
  results/A1.csv    (a) mean_loss_db at local_sweeps 0: STRONG, NOM45, PUB on DS7 / NEW4 / ALL11
  results/B1.csv    (a) PUB_FIT at 20 local sweeps; (b) M1_KNN and LOCAL_TF at 20 to 800 local sweeps,
                    and equiv_local_sweeps of PUB_FIT against LOCAL_TF and M1_KNN
  results/B2.csv    (b) LOSO_KNN on DS7 at local_sweeps 0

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
B2 = "results/B2.csv"
GROUPS = (("DS7", "Seven main scenes"), ("NEW4", "Four other scenes"), ("ALL11", "All eleven scenes"))
BUDGETS = (20, 50, 100, 200, 300, 800)
TICKS_B = (20, 50, 100, 200, 800)          # 300 is drawn but not labelled (keeps the axis clear)
FIT_SWEEPS = 20
HATCH = "//////"

# (a) selectors: key, legend label, expected values on DS7 / NEW4 / ALL11
SELECTORS = (
    ("STRONG", "Probe rule", (2.77, 1.82, 2.42)),
    ("NOM45", "Idealized array", (3.37, 2.58, 3.08)),
    ("PUB", "Record selector, no local sweeps", (1.69, 2.22, 1.88)),
    ("PUB_FIT", "Record selector, noise floor fitted\non 20 local sweeps per scene", (1.58, 1.90, 1.69)),
)


def loss(rel, arm, group, sweeps):
    return S.val_ok(rel, K=4, layout="anchor", arm=arm, ref_arm="", scene_group=group, metric="mean_loss_db",
                  local_sweeps=sweeps)


def selector(arm, group):
    if arm == "PUB_FIT":
        return loss(B1, "PUB_FIT", group, FIT_SWEEPS)
    return loss(A1, arm, group, 0)


def equivalent(ref, sweeps):
    return S.val_ok(B1, K=4, layout="anchor", arm="PUB_FIT", ref_arm=ref, scene_group="DS7",
                    metric="equiv_local_sweeps", local_sweeps=sweeps)[0]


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


def draw_sweeps(ax, knn, net, probe, rec, rec_fit, loso, eq):
    ax.set_xscale("log")
    notes = []
    clear = dict(facecolor="white", edgecolor="none", pad=0.6)     # keeps lines and grid out of the labels
    x_left, x_right = 17.7, 885
    dashed = (0, (4.0, 1.8))
    ax.axhline(probe, color=S.REF, lw=1.0, ls=(0, (6, 2, 1.5, 2)), zorder=2)
    ax.axhline(rec, color=S.RADIO, lw=1.3, zorder=2)
    ax.axhline(loso, color=S.STREET, lw=1.2, ls=(0, (1.0, 1.4)), zorder=2)
    t = dict(fontsize=S.FS, linespacing=1.0, zorder=4)
    notes.append(ax.text(x_right, probe + 0.035, f"Probe rule, {S.num(probe)}", ha="right", va="bottom",
                         color=S.REF_D, **t))
    notes.append(ax.text(x_left, rec + 0.03, f"Record, no local\nsweeps, {S.num(rec)}", ha="left", va="bottom",
                         color=S.RADIO_D, **t))
    inline = ax.text(x_left, rec_fit, f"Record with {FIT_SWEEPS} local sweeps, {S.num(rec_fit)}", ha="left",
                     va="center", color=S.RADIO_D, **t)
    notes.append(inline)
    notes.append(ax.text(x_left, loso - 0.035, f"Lookup trained on the unit’s\nsix other scenes, {S.num(loso)}",
                         ha="left", va="top", color=S.STREET_D, **t))
    st = dict(lw=1.1, ms=4.0, mew=0.7, capsize=1.5, elinewidth=0.6, zorder=5)
    for vs, lab, mk, ls, mfc in ((knn, "Nearest-neighbor lookup", "o", "-", S.STREET),
                                 (net, "Network", "s", dashed, "white")):
        y = [v[0] for v in vs]
        err = [[v[0] - v[1] for v in vs], [v[2] - v[0] for v in vs]]
        ax.errorbar(BUDGETS, y, yerr=err, color=S.STREET, marker=mk, ls=ls, mfc=mfc, mec=S.STREET, label=lab, **st)
    # where the local-only curves reach the two record levels
    xc = 530
    for level, sweeps in ((rec, 0), (rec_fit, FIT_SWEEPS)):
        a, b = eq[(sweeps, "LOCAL_TF")], eq[(sweeps, "M1_KNN")]
        for x in (a, b):
            ax.plot(x, level, marker="o", ms=3.2, mfc="white", mec=S.BLACK, mew=0.7, zorder=7, ls="none")
        notes.append(ax.text(xc, level, f"{a:.0f} / {b:.0f}", ha="center", va="center", fontsize=S.FS,
                             bbox=clear, zorder=4))
    notes.append(ax.text(xc, rec + 0.055, "(network / lookup)", ha="center", va="bottom", fontsize=S.FS_SMALL,
                         zorder=4))
    ax.set_xlim(17, 950)
    ax.set_xticks(TICKS_B)
    ax.set_xticklabels([str(b) for b in TICKS_B])
    ax.minorticks_off()
    ax.set_ylim(0.95, 3.05)
    ax.set_yticks([1.0, 1.5, 2.0, 2.5, 3.0])
    ax.set_yticklabels(S.ticklabels([1.0, 1.5, 2.0, 2.5, 3.0], nd=1))
    ax.grid(True, zorder=0)
    ax.set_xlabel("Local full sweeps per scene")
    ax.set_ylabel("Mean loss (dB)")
    ax.legend(loc="upper right", bbox_to_anchor=(1.0, 0.86), title="Trained on local sweeps only",
              title_fontsize=S.FS, borderaxespad=0.4)
    # the dashed level starts where its own label ends (the label sits on the line)
    fig = ax.figure
    fig.canvas.draw()
    bb = inline.get_window_extent(fig.canvas.get_renderer())
    x0 = ax.transData.inverted().transform((bb.x1 + 2.0 * fig.dpi / 72.0, bb.y0))[0]
    ax.plot([x0, 950], [rec_fit, rec_fit], color=S.RADIO, lw=1.3, ls=dashed, zorder=2, solid_capstyle="butt",
            dash_capstyle="butt")
    return notes


def fig4():
    # ------------------------------------------------------------ (a) values
    bars = {}
    for arm, lab, expected in SELECTORS:
        bars[arm] = [selector(arm, g) for g, _ in GROUPS]
        for (g, name), v, q in zip(GROUPS, bars[arm], expected):
            S.check(f"{arm} mean loss, {name.lower()}", v[0], q)
    # ------------------------------------------------------------ (b) values
    knn = [loss(B1, "M1_KNN", "DS7", B) for B in BUDGETS]
    net = [loss(B1, "LOCAL_TF", "DS7", B) for B in BUDGETS]
    for lab, vs, q in (("lookup", knn, (2.62, 2.14, 1.84, 1.61, 1.48, 1.15)),
                       ("network", net, (2.84, 2.19, 1.79, 1.52, 1.37, 1.11))):
        for B, v, qq in zip(BUDGETS, vs, q):
            S.check(f"local-only {lab}, {B} sweeps", v[0], qq)
    probe, rec, rec_fit = bars["STRONG"][0][0], bars["PUB"][0][0], bars["PUB_FIT"][0][0]
    assert abs(loss(B1, "PUB_FIT", "DS7", 0)[0] - rec) < 1e-9          # B1's zero-sweep record is A1's PUB
    loso = loss(B2, "LOSO_KNN", "DS7", 0)[0]
    S.check("lookup trained on the six other scenes", loso, 1.45)
    S.check("lookup trained on the six other scenes", loso, 1.448, nd=3)
    eq = {}
    for sweeps, ref, q in ((0, "LOCAL_TF", 127), (0, "M1_KNN", 155), (FIT_SWEEPS, "LOCAL_TF", 171),
                           (FIT_SWEEPS, "M1_KNN", 220)):
        eq[(sweeps, ref)] = equivalent(ref, sweeps)
        S.check(f"equivalent local sweeps, record with {sweeps} local sweeps vs {ref}", eq[(sweeps, ref)], q, nd=0)

    W, H = S.W2, 2.60
    fig = plt.figure(figsize=(W, H))
    axa = fig.add_axes([0.36 / W, 0.50 / H, 3.20 / W, 2.05 / H])
    axb = fig.add_axes([4.06 / W, 0.50 / H, 3.02 / W, 2.05 / H])
    draw_selectors(axa, bars)
    notes = draw_sweeps(axb, knn, net, probe, rec, rec_fit, loso, eq)
    S.texts_inside(fig, axb, notes, pad_pt=1.5)
    S.panel_labels(fig, [(axa, "(a) Selectors on the two scene groups"),
                         (axb, "(b) Worth in local full sweeps")])
    S.save(fig, "fig4")
    return H


if __name__ == "__main__":
    print(f"fig4: {S.W2:.2f} x {fig4():.2f} in")
    S.report()
