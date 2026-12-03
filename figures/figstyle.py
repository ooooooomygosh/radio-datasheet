"""House style and table reader shared by fig3.py, fig4.py and fig5.py (imported, never run on its own).

Style: boxed axes, light dotted grid, square boxed legends, black-edged bars with hatching and value
labels, lines with markers, one sans-serif family (Arial, embedded as TrueType), 7 pt text at print
size (nothing below 6.5 pt), panel labels "(a) ..." centred under the panels. Colours: vermilion for
radio-record quantities, blue for street quantities and local-only learners, greys for references.
Every distinction that matters also survives grey-scale print (shape, fill, hatch or line style).

Tables: every value a figure plots is one row of a result table of this repository, named by its path
from the repository root (for example results/A1.csv). A missing or ambiguous row is an error.
A table can hold a mean-cost row and a 95th-percentile-cost row under the same key (note.endpoint):
val_ok() takes the mean endpoint and refuses a row whose note.status is not ok.
"""

from __future__ import annotations

import csv
import json
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
from matplotlib.patches import Rectangle  # noqa: E402

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent                   # repository root: tables are named by their path from here
OUT = HERE / "out"                   # the figures are written here

# ---------------------------------------------------------------- colours
BLACK = "#000000"
INK = "#1A1A1A"
GRID = "#B3B3B3"
BAND = "#E4E4E4"          # equivalence band
REF = "#6E6E6E"           # probe rule and other references
REF_D = "#404040"         # dark reference lines
REF_L = "#BDBDBD"         # light references
REF_LL = "#D9D9D9"        # very light context lines
RADIO = "#D55E00"         # radio record, measured responses (vermilion)
RADIO_D = "#8F3F00"       # dark vermilion for text on white
RADIO_L = "#F6D2B8"       # light vermilion fill
RADIO_LL = "#FBEADF"      # very light vermilion fill
STREET = "#0072B2"        # street quantities, local-only learners (blue)
STREET_D = "#004C7A"      # dark blue for text
STREET_L = "#A9CBE8"      # light blue fill
STREET_LL = "#D6E6F4"     # very light blue band

MINUS = "−"
TIMES = "×"
W1 = 3.5                  # single column, inches
W2 = 7.16                 # full width, inches

FS = 7.0                  # body text at print size
FS_SMALL = 6.5            # smallest permitted
FS_LABEL = 7.5            # axis labels and panel labels

plt.rcParams.update({
    "font.family": "sans-serif",
    "font.sans-serif": ["Arial", "Helvetica", "DejaVu Sans"],
    "font.weight": "normal",
    "font.size": FS,
    "axes.labelsize": FS_LABEL,
    "axes.labelpad": 2.5,
    "axes.titlesize": FS_LABEL,
    "xtick.labelsize": FS,
    "ytick.labelsize": FS,
    "legend.fontsize": FS,
    "axes.edgecolor": BLACK,
    "axes.linewidth": 0.6,
    "axes.axisbelow": True,
    "xtick.direction": "in",
    "ytick.direction": "in",
    "xtick.major.size": 2.5,
    "ytick.major.size": 2.5,
    "xtick.major.width": 0.6,
    "ytick.major.width": 0.6,
    "xtick.minor.size": 1.4,
    "xtick.minor.width": 0.45,
    "ytick.minor.size": 1.4,
    "ytick.minor.width": 0.45,
    "xtick.major.pad": 2.5,
    "ytick.major.pad": 2.5,
    "xtick.top": False,
    "ytick.right": False,
    "grid.color": GRID,
    "grid.linewidth": 0.4,
    "grid.linestyle": (0, (1, 2)),
    "lines.linewidth": 1.1,
    "lines.markersize": 4.2,
    "errorbar.capsize": 1.6,
    "legend.frameon": True,
    "legend.fancybox": False,
    "legend.edgecolor": BLACK,
    "legend.framealpha": 1.0,
    "legend.borderpad": 0.45,
    "legend.borderaxespad": 0.6,
    "legend.handlelength": 1.8,
    "legend.handleheight": 0.8,
    "legend.handletextpad": 0.5,
    "legend.labelspacing": 0.32,
    "legend.columnspacing": 1.0,
    "patch.linewidth": 0.5,
    "hatch.linewidth": 0.55,
    "axes.unicode_minus": True,
    "pdf.fonttype": 42,
    "ps.fonttype": 42,
    "svg.fonttype": "none",
    "savefig.dpi": 600,
})


# ---------------------------------------------------------------- result tables
_cache: dict[Path, list[dict]] = {}
NUMERIC_KEYS = {"K", "local_sweeps", "band_ghz", "n_beams"}


def _num(s: str) -> float | None:
    s = (s or "").strip()
    if s == "" or s.lower() in {"na", "nan", "none"}:
        return None
    return float(s)


def table(rel: str) -> list[dict]:
    """All rows of one result table, named by its path from the repository root, e.g. 'results/A1.csv'."""
    p = ROOT / rel
    if p not in _cache:
        if not p.is_file():
            raise FileNotFoundError(f"result table missing: {rel}")
        with p.open(encoding="utf-8-sig", newline="") as f:
            _cache[p] = list(csv.DictReader(f))
    return _cache[p]


def _match(r: dict, keys: dict) -> bool:
    for k, want in keys.items():
        have = (r.get(k) or "").strip()
        if k in NUMERIC_KEYS and str(want).strip() != "":
            h = _num(have)
            if h is None or abs(h - float(want)) > 1e-9:
                return False
        elif have != str(want).strip():
            return False
    return True


def rows(rel: str, **keys) -> list[dict]:
    return [r for r in table(rel) if _match(r, keys)]


def row(rel: str, **keys) -> dict:
    """Exactly one row matching every key (ref_arm='' matches a blank ref_arm)."""
    m = rows(rel, **keys)
    if len(m) != 1:
        raise LookupError(f"{rel}: {len(m)} rows for {keys} (need exactly one)")
    return m[0]


def val(rel: str, **keys) -> tuple[float, float | None, float | None]:
    """(point, lo, hi) of one row; a blank point is an error."""
    r = row(rel, **keys)
    p = _num(r["point"])
    if p is None:
        raise LookupError(f"{rel}: blank point for {keys}")
    return p, _num(r["lo"]), _num(r["hi"])


# ---------------------------------------------------------------- rows with an endpoint and a status
SKIPPED: list[str] = []       # optional markers left out (no row, or a row whose status is not ok)


def _note(r: dict) -> dict:
    return json.loads(r["note"]) if (r.get("note") or "").strip() else {}


def mean_rows(rel: str, where=None, **keys) -> list[dict]:
    """Rows for a key, mean endpoint only: a row whose note.endpoint is q95_loss_db is the
    95th-percentile cost stored under the same key and is never returned. `where` filters on the note."""
    m = [r for r in rows(rel, **keys) if _note(r).get("endpoint", "mean_loss_db") == "mean_loss_db"]
    if where is not None:
        m = [r for r in m if where(_note(r))]
    return m


def val_ok(rel: str, optional: bool = False, where=None, **keys) -> tuple[float, float, float] | None:
    """(point, lo, hi) of exactly one mean-endpoint row with note.status ok.

    optional=True is for a marker that is drawn only where a valid row exists: no row, or a row
    whose status is not ok (unsupported_budget, blocked), returns None and is listed in SKIPPED.
    Two matching rows are always an error.
    """
    m = mean_rows(rel, where, **keys)
    if len(m) > 1 or (len(m) == 0 and not optional):
        raise LookupError(f"{rel}: {len(m)} rows for {keys} (need exactly one)")
    if not m:
        SKIPPED.append(f"{rel} {keys}: no row")
        return None
    status = _note(m[0]).get("status")
    if status != "ok":
        if optional:
            SKIPPED.append(f"{rel} {keys}: status {status}")
            return None
        raise LookupError(f"{rel}: status {status!r} for {keys}")
    p, lo, hi = _num(m[0]["point"]), _num(m[0]["lo"]), _num(m[0]["hi"])
    if p is None or lo is None or hi is None:
        raise LookupError(f"{rel}: blank point or interval for {keys}")
    return p, lo, hi


def status(rel: str, **keys) -> str | None:
    """note.status of exactly one mean-endpoint row (used to state why a marker is absent)."""
    m = mean_rows(rel, **keys)
    if len(m) != 1:
        raise LookupError(f"{rel}: {len(m)} rows for {keys} (need exactly one)")
    return _note(m[0]).get("status")


def _r(v: float, nd: int) -> str:
    return f"{v:.{nd}f}".replace("-0." + "0" * nd, "0." + "0" * nd)


def check(label: str, value: float, expected: float, nd: int = 2) -> None:
    """Stop when a plotted value, rounded to nd decimals, differs from the expected value."""
    if _r(value, nd) != _r(expected, nd):
        raise AssertionError(f"{label}: table value {value:.4f}, expected value {expected}")


def report() -> None:
    """Print the optional markers that were left out (end of every script)."""
    for line in SKIPPED:
        print("  marker left out:", line)


# ---------------------------------------------------------------- output and helpers
def save(fig, stem: str, folder: Path | None = None, check_text: bool = True) -> None:
    """stem.pdf (vector, TrueType fonts) and stem.png (600 dpi); a text overlap stops the run
    after the files are written (so the figure can be inspected), and the run fails."""
    err = None
    if check_text:
        try:
            text_overlaps(fig, stem)
        except AssertionError as e:
            err = e
    d = folder or OUT
    d.mkdir(parents=True, exist_ok=True)
    fig.savefig(d / f"{stem}.pdf")
    fig.savefig(d / f"{stem}.png", dpi=600)
    plt.close(fig)
    if err is not None:
        raise err


def text_overlaps(fig, stem: str, pad_pt: float = 0.3) -> None:
    """Stop when two visible text artists overlap, a text leaves the figure, or a text is below 6.5 pt.

    Every text, tick label, axis label and legend entry is collected; overlap is tested
    on the rendered boxes (shrunk by pad_pt so glyph boxes that merely touch pass).
    """
    fig.canvas.draw()
    r = fig.canvas.get_renderer()
    W, H = fig.bbox.width, fig.bbox.height
    texts = []
    for t in fig.findobj(matplotlib.text.Text):
        if not t.get_visible() or not t.get_text().strip():
            continue
        try:
            bb = t.get_window_extent(r)
        except Exception:
            continue
        if bb.width < 0.5 or bb.height < 0.5:
            continue
        texts.append((t, bb))
    s = pad_pt * fig.dpi / 72.0
    problems = []
    for t, bb in texts:
        if bb.x0 < -0.5 or bb.y0 < -0.5 or bb.x1 > W + 0.5 or bb.y1 > H + 0.5:
            problems.append(f"outside the figure: {t.get_text()!r}")
        if t.get_fontsize() < FS_SMALL - 1e-6:
            problems.append(f"below {FS_SMALL} pt: {t.get_text()!r} ({t.get_fontsize():.2f} pt)")
    for i in range(len(texts)):
        ti, bi = texts[i]
        for j in range(i + 1, len(texts)):
            tj, bj = texts[j]
            if (bi.x0 + s < bj.x1 - s and bj.x0 + s < bi.x1 - s and
                    bi.y0 + s < bj.y1 - s and bj.y0 + s < bi.y1 - s):
                problems.append(f"overlap: {ti.get_text()!r} / {tj.get_text()!r}")
    if problems:
        raise AssertionError(f"{stem}: " + "; ".join(problems))


def texts_inside(fig, ax, texts, pad_pt: float = 1.0) -> None:
    """Stop when an annotation placed in data coordinates leaves the frame of its axes."""
    fig.canvas.draw()
    r = fig.canvas.get_renderer()
    ab = ax.get_window_extent(r)
    c = pad_pt * fig.dpi / 72.0
    for t in texts:
        bb = matplotlib.text.Text.get_window_extent(t, r)
        if bb.x0 < ab.x0 + c or bb.x1 > ab.x1 - c or bb.y0 < ab.y0 + c or bb.y1 > ab.y1 - c:
            raise AssertionError(f"annotation leaves its axes: {t.get_text()!r}")


def num(v: float, nd: int = 2, plus: bool = False) -> str:
    """Number with a typographic minus (and an optional plus sign)."""
    s = f"{v:+.{nd}f}" if plus else f"{v:.{nd}f}"
    if s.lstrip("+-").strip("0.") == "":
        s = f"{0:.{nd}f}"
    return s.replace("-", MINUS)


def ticklabels(vals, nd=None) -> list[str]:
    out = []
    for v in vals:
        if abs(v) < 1e-12:
            out.append("0")
        else:
            s = f"{v:.{nd}f}" if nd is not None else f"{v:g}"
            out.append(s.replace("-", MINUS))
    return out


def hatched(ax, x, y, w, h, color, horizontal=False, hatch="//////", face="white", zorder=3):
    """A bar with coloured hatching on a fill and a black outline (matplotlib ties hatch
    colour to edge colour, so the outline is a second, unfilled bar)."""
    if horizontal:
        ax.barh(y, w, height=h, left=x, facecolor=face, edgecolor=color, hatch=hatch, lw=0, zorder=zorder)
        ax.barh(y, w, height=h, left=x, facecolor="none", edgecolor=BLACK, lw=0.5, zorder=zorder + 0.1)
    else:
        ax.bar(x, h, width=w, bottom=y, facecolor=face, edgecolor=color, hatch=hatch, lw=0, zorder=zorder)
        ax.bar(x, h, width=w, bottom=y, facecolor="none", edgecolor=BLACK, lw=0.5, zorder=zorder + 0.1)


class HatchHandler:
    """Legend handle drawn like hatched(): coloured hatch on a fill, black outline."""

    def __init__(self, color, hatch="//////", face="white"):
        self.color, self.hatch, self.face = color, hatch, face

    def legend_artist(self, legend, orig_handle, fontsize, handlebox):
        x0, y0 = handlebox.xdescent, handlebox.ydescent
        w, h = handlebox.width, handlebox.height
        a = Rectangle((x0, y0), w, h, facecolor=self.face, edgecolor=self.color, hatch=self.hatch, lw=0,
                      transform=handlebox.get_transform())
        b = Rectangle((x0, y0), w, h, facecolor="none", edgecolor=BLACK, lw=0.5,
                      transform=handlebox.get_transform())
        handlebox.add_artist(a)
        handlebox.add_artist(b)
        return b


def panel_labels(fig, pairs, dy_in: float = 0.06) -> None:
    """Panel labels '(a) Noun phrase' on one baseline, centred under each axes' tight box."""
    fig.canvas.draw()
    r = fig.canvas.get_renderer()
    W, H = fig.get_size_inches()
    y = min(ax.get_tightbbox(r).transformed(fig.transFigure.inverted()).y0 for ax, _ in pairs) - dy_in / H
    for ax, text in pairs:
        pos = ax.get_position()
        fig.text((pos.x0 + pos.x1) / 2, y, text, ha="center", va="top", fontsize=FS_LABEL)


