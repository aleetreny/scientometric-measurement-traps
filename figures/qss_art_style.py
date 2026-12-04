"""
qss_art_style.py: shared art-desk style and QA for Paper 2 (Quantitative Science Studies, MIT Press).

QSS figure rules (verified at direct.mit.edu/qss/pages/submission-guidelines, 4 Dec 2026):
  * EPS / JPG / TIFF, 300 dpi desirable, <= 10 MB per file.
  * Lettering legible at publication size, printed no larger than 7 x 10 in.
  * Separate panels labelled clearly and fully referred to in the legend.
  * Tables are real tables with NO colour (see TABLE_RULES below; tables never use this palette).

House rules adopted for Paper 2 (recommendations, not QSS rules):
  * Width 6.5 in (full) or 3.25 in (half); height <= 9 in, leaving room for the legend.
  * Helvetica at 7.5-9 pt at final size; panel letters 9 pt bold, lowercase, no brackets.
  * One semantic colour code across all five figures (Okabe-Ito, colour-blind safe):
        ARTEFACT  vermillion  = estimate / signal produced by a trap (open index, naive workflow)
        STABLE    blue        = estimate under the stress-tested design (fixed panel, KM, gold standard)
        NEUTRAL   greys       = context, intermediate universes, reference lines
    plus OI_* accents for multi-series panels.
  * Direct labels instead of legends wherever possible; light grid on the value axis only;
    no top/right spines; no 3-D, shadows, gradients or decorative fills.
  * Every figure is saved as 300 dpi PNG (review) + vector PDF (production); EPS/TIFF on request.
  * Every saved PDF passes audit_pdf(): exact width, min glyph size, no text overlap, nothing off page.
"""
from __future__ import annotations

import os
import textwrap

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
from matplotlib import font_manager as fm  # noqa: E402
from matplotlib.patches import FancyArrowPatch, FancyBboxPatch  # noqa: E402

# --------------------------------------------------------------------------------------------
# Geometry (inches)
# --------------------------------------------------------------------------------------------
FULL_W = 6.5
HALF_W = 3.25
MAX_W, MAX_H = 7.0, 10.0
DPI_PNG = 300

MINUS = "−"
ARROW = "→"
TIMES = "×"
THIN = " "
EN = "–"

# --------------------------------------------------------------------------------------------
# Typography (pt at final size)
# --------------------------------------------------------------------------------------------
FS_TICK = 7.5
FS_LABEL = 8.5
FS_ANNOT = 7.5
FS_TITLE = 8.5
FS_LETTER = 9.0
FS_MIN = 7.5  # audit floor

# --------------------------------------------------------------------------------------------
# Palette: Okabe & Ito (2008), with darker text-safe companions for labels on white
# --------------------------------------------------------------------------------------------
OI_ORANGE = "#E69F00"
OI_SKY = "#56B4E9"
OI_GREEN = "#009E73"
OI_YELLOW = "#F0E442"
OI_BLUE = "#0072B2"
OI_VERMILLION = "#D55E00"
OI_PURPLE = "#CC79A7"
OI_BLACK = "#000000"

INK = "#1A1A1A"
INK2 = "#4D4D4D"
GREY = "#8C8C8C"
GREY_LT = "#BDBDBD"
GRID = "#E6E6E6"
RULE = "#D9D9D9"

ARTEFACT = OI_VERMILLION
ARTEFACT_TXT = "#B34700"  # vermillion darkened for >= 4.5:1 text contrast
ARTEFACT_TINT = "#FBE9DD"
STABLE = OI_BLUE
STABLE_TXT = "#005A8C"
STABLE_TINT = "#E3EFF7"
NEUTRAL = GREY
NEUTRAL_TINT = "#F2F2F2"

# Source types (OpenAlex) used in Figs 2 and 3
SOURCE_COL = {
    "journal": STABLE,
    "repository": ARTEFACT,
    "conference": OI_ORANGE,
    "book series": OI_PURPLE,
}

TABLE_RULES = (
    "Tables: real tables (Word/LaTeX), black text only, no shading or colour, three horizontal "
    "rules (top, below header, bottom), numbers right-aligned on the decimal, units in headers, "
    "true minus signs, CIs in square brackets, notes as a), b) below the table."
)


def pick_font() -> str:
    avail = {f.name for f in fm.fontManager.ttflist}
    for cand in ("Helvetica", "Helvetica Neue", "Arial", "DejaVu Sans"):
        if cand in avail:
            return cand
    return "DejaVu Sans"


def apply_qss_style() -> str:
    font = pick_font()
    plt.rcParams.update({
        # explicit family list = per-glyph fallback (Helvetica lacks U+2192; Arial supplies it, same metrics)
        "font.family": [font, "Arial", "DejaVu Sans"],
        "font.sans-serif": [font, "Arial", "DejaVu Sans"],
        "mathtext.fontset": "custom",
        "mathtext.rm": font,
        "mathtext.it": f"{font}:italic",
        "mathtext.bf": f"{font}:bold",
        "mathtext.sf": font,
        "mathtext.default": "regular",
        "font.size": FS_LABEL,
        "axes.titlesize": FS_TITLE,
        "axes.titleweight": "bold",
        "axes.titlelocation": "left",
        "axes.titlepad": 5.0,
        "axes.labelsize": FS_LABEL,
        "axes.labelcolor": INK,
        "axes.edgecolor": INK,
        "axes.linewidth": 0.6,
        "axes.facecolor": "white",
        "axes.spines.top": False,
        "axes.spines.right": False,
        "axes.labelpad": 3.0,
        "axes.unicode_minus": True,
        "xtick.labelsize": FS_TICK,
        "ytick.labelsize": FS_TICK,
        "xtick.color": INK,
        "ytick.color": INK,
        "xtick.major.width": 0.6,
        "ytick.major.width": 0.6,
        "xtick.major.size": 2.5,
        "ytick.major.size": 2.5,
        "xtick.major.pad": 2.0,
        "ytick.major.pad": 2.0,
        "grid.color": GRID,
        "grid.linewidth": 0.5,
        "lines.linewidth": 1.2,
        "lines.markersize": 4.0,
        "legend.frameon": False,
        "legend.fontsize": FS_ANNOT,
        "legend.handlelength": 1.6,
        "figure.facecolor": "white",
        "savefig.facecolor": "white",
        "pdf.fonttype": 42,
        "ps.fonttype": 42,
        "svg.fonttype": "none",
    })
    return font


# --------------------------------------------------------------------------------------------
# Number formatting: true minus, explicit plus where a sign matters
# --------------------------------------------------------------------------------------------
def fmt(x: float, nd: int = 2, sign: bool = True) -> str:
    s = f"{abs(x):.{nd}f}"
    if x < 0 and float(s) != 0:
        return MINUS + s
    return ("+" + s) if (sign and x > 0) else s


def fmt_ci(lo: float, hi: float, nd: int = 2) -> str:
    return f"[{fmt(lo, nd)}, {fmt(hi, nd)}]"


# --------------------------------------------------------------------------------------------
# Axes helpers
# --------------------------------------------------------------------------------------------
def clean_ax(ax, grid: str | None = None, left: bool = True, bottom: bool = True):
    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)
    ax.spines["left"].set_visible(left)
    ax.spines["bottom"].set_visible(bottom)
    if not left:
        ax.tick_params(axis="y", length=0)
    if not bottom:
        ax.tick_params(axis="x", length=0)
    if grid in ("x", "y", "both"):
        ax.grid(True, axis=grid, color=GRID, lw=0.5, zorder=0)
        ax.set_axisbelow(True)


def panel_letter(fig, ax, letter: str, title: str | None = None, dx_in: float = 0.0, dy_in: float = 0.06):
    """Bold lowercase letter (+ optional short title) aligned to the figure-left of the axes' label area."""
    bb = ax.get_tightbbox(fig.canvas.get_renderer()).transformed(fig.dpi_scale_trans.inverted())
    W, H = fig.get_size_inches()
    x = (bb.x0 + dx_in) / W
    y = (ax.get_position().y1 * H + dy_in) / H
    fig.text(x, y, letter, fontsize=FS_LETTER, fontweight="bold", color=INK, ha="left", va="bottom")
    if title:
        fig.text(x + 0.16 / W, y, title, fontsize=FS_TITLE, fontweight="bold", color=INK,
                 ha="left", va="bottom")


# --------------------------------------------------------------------------------------------
# Schematic helpers (figure coordinates in inches, origin bottom-left)
# --------------------------------------------------------------------------------------------
class Canvas:
    """A blank figure addressed in inches, for schematics (Fig. 1)."""

    def __init__(self, w: float = FULL_W, h: float = 3.5):
        self.W, self.H = w, h
        self.fig = plt.figure(figsize=(w, h))
        self.ax = self.fig.add_axes([0, 0, 1, 1])
        self.ax.set_xlim(0, w)
        self.ax.set_ylim(0, h)
        self.ax.axis("off")
        self.containers: list[tuple] = []  # (text_artist, (x0, y0, x1, y1), pad_in)

    def box(self, x, y, w, h, fc="white", ec=INK, lw=0.6, r=0.05, ls="-", z=1):
        p = FancyBboxPatch((x, y), w, h, boxstyle=f"round,pad=0,rounding_size={r}",
                           fc=fc, ec=ec, lw=lw, ls=ls, zorder=z)
        self.ax.add_patch(p)
        return p

    def text(self, x, y, s, size=FS_ANNOT, color=INK, ha="left", va="top", weight="normal",
             within=None, pad=0.04, style="normal", z=5, ls=1.15):
        t = self.ax.text(x, y, s, fontsize=size, color=color, ha=ha, va=va, fontweight=weight,
                         fontstyle=style, zorder=z, linespacing=ls)
        if within is not None:
            self.containers.append((t, within, pad))
        return t

    def arrow(self, x0, y0, x1, y1, color=INK2, lw=0.8, ms=7, style="-|>", ls="-", z=3, shrink=0.0):
        a = FancyArrowPatch((x0, y0), (x1, y1), arrowstyle=style, mutation_scale=ms, color=color,
                            lw=lw, ls=ls, zorder=z, shrinkA=shrink, shrinkB=shrink)
        self.ax.add_patch(a)
        return a

    def line(self, xs, ys, color=INK2, lw=0.6, ls="-", z=2):
        self.ax.plot(xs, ys, color=color, lw=lw, ls=ls, zorder=z, solid_capstyle="butt")

    def check_containment(self) -> list[str]:
        """Return a list of texts whose rendered extent leaves their declared container."""
        r = self.fig.canvas.get_renderer()
        inv = self.fig.dpi_scale_trans.inverted()
        bad = []
        for t, (x0, y0, x1, y1), pad in self.containers:
            bb = t.get_window_extent(r).transformed(inv)
            if bb.x0 < x0 + pad - 1e-3 or bb.x1 > x1 - pad + 1e-3 or bb.y0 < y0 + pad - 1e-3 or bb.y1 > y1 - pad + 1e-3:
                bad.append(f"{t.get_text()[:40]!r} bbox=({bb.x0:.2f},{bb.y0:.2f},{bb.x1:.2f},{bb.y1:.2f}) "
                           f"box=({x0:.2f},{y0:.2f},{x1:.2f},{y1:.2f})")
        return bad


def wrap(s: str, width: int) -> str:
    """Wrap each explicit line separately, so hand-set line breaks survive."""
    out = []
    for para in s.split("\n"):
        out.extend(textwrap.wrap(para, width=width, break_on_hyphens=False) or [""])
    return "\n".join(out)


# --------------------------------------------------------------------------------------------
# Saving and QA
# --------------------------------------------------------------------------------------------
def save(fig, stem: str, formats=("png", "pdf")) -> list[str]:
    """Save at exact canvas size (no bbox_inches='tight', so widths stay exactly 6.5 / 3.25 in)."""
    W, H = fig.get_size_inches()
    assert W <= MAX_W + 1e-6 and H <= MAX_H + 1e-6, f"{stem}: {W}x{H} in exceeds QSS 7x10 in"
    os.makedirs(os.path.dirname(stem), exist_ok=True)
    paths = []
    for ext in formats:
        p = f"{stem}.{ext}"
        kw = {"dpi": DPI_PNG} if ext in ("png", "tiff", "jpg") else {}
        if ext == "tiff":
            kw["pil_kwargs"] = {"compression": "tiff_lzw"}
        fig.savefig(p, **kw)
        paths.append(p)
    return paths


def audit_pdf(pdf_path: str, expected_w_in: float, min_pt: float = FS_MIN - 0.05,
              overlap_tol_pt: float = 0.8) -> bool:
    """Width, glyph floor, pairwise text overlap and off-page check on a saved vector PDF."""
    import pymupdf

    doc = pymupdf.open(pdf_path)
    pg = doc[0]
    w_in, h_in = pg.rect.width / 72.0, pg.rect.height / 72.0
    spans, small, off = [], [], []
    for b in pg.get_text("dict")["blocks"]:
        if b["type"] != 0:
            continue
        for ln in b["lines"]:
            for sp in ln["spans"]:
                txt = sp["text"].strip()
                if not txt:
                    continue
                bb = sp["bbox"]
                if sp["size"] < min_pt:
                    small.append((txt, round(sp["size"], 2)))
                if bb[0] < -0.5 or bb[1] < -0.5 or bb[2] > pg.rect.width + 0.5 or bb[3] > pg.rect.height + 0.5:
                    off.append((txt, [round(v, 1) for v in bb]))
                spans.append((txt, bb, sp["size"]))
    overlaps = []
    for i in range(len(spans)):
        t1, b1, _ = spans[i]
        for j in range(i + 1, len(spans)):
            t2, b2, _ = spans[j]
            ix = min(b1[2], b2[2]) - max(b1[0], b2[0])
            iy = min(b1[3], b2[3]) - max(b1[1], b2[1])
            # PDF span boxes include line leading, so require a real (not tangential) intersection
            if ix > overlap_tol_pt and iy > 0.35 * min(b1[3] - b1[1], b2[3] - b2[1]):
                overlaps.append((t1[:30], t2[:30], round(ix, 1), round(iy, 1)))
    sizes = sorted({round(s[2], 2) for s in spans})
    ok = abs(w_in - expected_w_in) < 0.01 and h_in <= MAX_H and not small and not off and not overlaps
    print(f"[{'PASS' if ok else 'FAIL'}] {os.path.basename(pdf_path)}: {w_in:.3f} x {h_in:.3f} in | "
          f"font sizes {sizes} | small={len(small)} overlaps={len(overlaps)} off={len(off)}")
    for name, lst in (("small", small), ("overlaps", overlaps), ("off-page", off)):
        if lst:
            print(f"   {name}:", lst[:10])
    doc.close()
    return ok
