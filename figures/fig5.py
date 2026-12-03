#!/usr/bin/env python3
"""Fig. 5: local sweeps and probe budgets on Testbed 1 (seven main scenes unless noted).

(a) Worth of the record in measured sweeps at four probes: two learners trained on local sweeps
    only against the number of full sweeps per scene, with four levels as horizontal lines (probe
    rule; record with no local sweeps; record with 20 local sweeps; a lookup trained on the unit's
    six other scenes). Open circles mark where the two local-only curves reach the two record
    levels; the sweep counts are printed on the lines.
(b) Probe budget (no local sweeps): mean loss of the probe rule and of the record from 2 to 16
    probes on the seven main scenes (bold curves, filled markers) and on all eleven scenes at 2, 4,
    8 and 16 probes (thin dotted curves, hollow markers). Top axis: spacing between neighbouring
    probes in half-power beamwidths. Small light markers at four probes: the 14 evenly spaced
    placements of the four probes (probe rule as discs, record as squares), spread sideways only
    as far as needed to keep them apart; beams 8, 24, 40, 56 is the placement of the curves.

Tables read:
  results/A1.csv            (a) STRONG and PUB at four probes; (b) all eleven scenes at 2, 4, 8 and 16 probes
  results/B1.csv            (a) PUB_FIT at 20 local sweeps; M1_KNN and LOCAL_TF at 20 to 800 local sweeps;
                            equiv_local_sweeps of PUB_FIT against LOCAL_TF and M1_KNN
  results/B2.csv            (a) LOSO_KNN on the seven main scenes at local_sweeps 0
  bench/results/X6.csv      (b) seven main scenes, 2 to 16 probes: STRONG and PUB, mean_loss_db
  results/X01.csv           (b) the 14 placements of four probes (layouts offset_01 to offset_14)
  results/earlier/E3.csv    (b) probe spacing in beamwidths (metric spacing_beamwidths)

Run from the repository root:  python3 figures/fig5.py   ->  figures/out/fig5.pdf, fig5.png
"""

from __future__ import annotations

import sys
from pathlib import Path

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parent))
import figstyle as S  # noqa: E402
from figstyle import plt  # noqa: E402
import numpy as np  # noqa: E402
from matplotlib.legend_handler import HandlerTuple  # noqa: E402
from matplotlib.lines import Line2D  # noqa: E402
from matplotlib.ticker import NullFormatter, NullLocator  # noqa: E402

A1 = "results/A1.csv"
B1 = "results/B1.csv"
B2 = "results/B2.csv"
X6 = "bench/results/X6.csv"
E3 = "results/earlier/E3.csv"
X01 = "results/X01.csv"
BUDGETS = (20, 50, 100, 200, 300, 800)
TICKS_B = (20, 50, 100, 200, 800)          # 300 is drawn but not labelled (keeps the axis clear)
FIT_SWEEPS = 20
KS = (2, 3, 4, 5, 6, 7, 8, 10, 12, 16)
K11 = (2, 4, 8, 16)
PLACEMENTS = tuple(f"offset_{i:02d}" for i in range(1, 15))
ANCHOR_PLACEMENT = "offset_08"      # beams 8, 24, 40, 56: the K=4 anchor layout
PROBE_LS = (0, (4.0, 1.8))     # probe rule dashed, record solid: the two lines differ in grey-scale print
ALL11_LS = (0, (1.0, 1.3))     # all eleven scenes: thin dotted lines, hollow markers
# light markers of the 14 placements
LIGHT_PROBE = dict(marker="o", ms=2.3, mfc=S.REF_LL, mec=S.REF_L, mew=0.5)
LIGHT_RECORD = dict(marker="s", ms=2.1, mfc=S.RADIO_L, mec="#EDB48C", mew=0.5)
FIG_H = 2.60                        # figure height, inches
A_BOX = (0.40, 0.50, 3.02, 2.05)    # axes box of (a), inches
B_BOX = (4.03, 0.50, 3.08, 1.78)    # axes box of (b), inches (its checks need at least 3.02 in of width)


def loss(rel, arm, group, sweeps):
    return S.val_ok(rel, K=4, layout="anchor", arm=arm, ref_arm="", scene_group=group, metric="mean_loss_db",
                  local_sweeps=sweeps)


def equivalent(ref, sweeps):
    return S.val_ok(B1, K=4, layout="anchor", arm="PUB_FIT", ref_arm=ref, scene_group="DS7",
                    metric="equiv_local_sweeps", local_sweeps=sweeps)[0]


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
    """Stop when a light placement marker comes within clearance_pt of the legend of (b)."""
    fig.canvas.draw()
    r = fig.canvas.get_renderer()
    lb = leg.get_window_extent(r)
    c = clearance_pt * fig.dpi / 72.0
    for m in light:
        mb = m.get_window_extent(r)
        if mb.x1 > lb.x0 - c and mb.y1 > lb.y0 - c:
            raise AssertionError("fig5(b): a placement marker touches the legend")


def fig5():
    # ------------------------------------------------------------ (a) values
    knn = [loss(B1, "M1_KNN", "DS7", B) for B in BUDGETS]
    net = [loss(B1, "LOCAL_TF", "DS7", B) for B in BUDGETS]
    for lab, vs, q in (("lookup", knn, (2.62, 2.14, 1.84, 1.61, 1.48, 1.15)),
                       ("network", net, (2.84, 2.19, 1.79, 1.52, 1.37, 1.11))):
        for B, v, qq in zip(BUDGETS, vs, q):
            S.check(f"local-only {lab}, {B} sweeps", v[0], qq)
    probe, rec = loss(A1, "STRONG", "DS7", 0)[0], loss(A1, "PUB", "DS7", 0)[0]
    rec_fit = loss(B1, "PUB_FIT", "DS7", FIT_SWEEPS)[0]
    for lab, v, q in (("probe rule", probe, 2.77), ("record, no local sweeps", rec, 1.69),
                      (f"record with {FIT_SWEEPS} local sweeps", rec_fit, 1.58)):
        S.check(lab, v, q)
    assert abs(loss(B1, "PUB_FIT", "DS7", 0)[0] - rec) < 1e-9          # B1's zero-sweep record is A1's PUB
    loso = loss(B2, "LOSO_KNN", "DS7", 0)[0]
    S.check("lookup trained on the six other scenes", loso, 1.45)
    S.check("lookup trained on the six other scenes", loso, 1.448, nd=3)
    eq = {}
    for sweeps, ref, q in ((0, "LOCAL_TF", 127), (0, "M1_KNN", 155), (FIT_SWEEPS, "LOCAL_TF", 171),
                           (FIT_SWEEPS, "M1_KNN", 220)):
        eq[(sweeps, ref)] = equivalent(ref, sweeps)
        S.check(f"equivalent local sweeps, record with {sweeps} local sweeps vs {ref}", eq[(sweeps, ref)], q, nd=0)
    # ------------------------------------------------------------ (b) values
    strong, pub, all11, place, spacing = budget_data()
    assert abs(strong[KS.index(4)] - probe) < 1e-9 and abs(pub[KS.index(4)] - rec) < 1e-9

    W, H = S.W2, FIG_H
    fig = plt.figure(figsize=(W, H))
    axa = fig.add_axes([A_BOX[0] / W, A_BOX[1] / H, A_BOX[2] / W, A_BOX[3] / H])
    axb = fig.add_axes([B_BOX[0] / W, B_BOX[1] / H, B_BOX[2] / W, B_BOX[3] / H])
    notes = draw_sweeps(axa, knn, net, probe, rec, rec_fit, loso, eq)
    S.texts_inside(fig, axa, notes, pad_pt=1.5)
    light, leg = draw_budget(fig, axb, strong, pub, all11, place, spacing)
    strip_clear_of_legend(fig, light, leg)
    S.panel_labels(fig, [(axa, "(a) Worth in local full sweeps"), (axb, "(b) Probe budget")])
    S.save(fig, "fig5")
    return H


if __name__ == "__main__":
    print(f"fig5: {S.W2:.2f} x {fig5():.2f} in")
    S.report()
