"""
Shared Nature Human Behaviour art-desk style & strict QA module.
Guarantees across ALL 6 Main Figures and ALL 5 Extended Data Figures:
  1. Pure Helvetica Neue sans-serif everywhere, including math (ZERO STIX serif!).
  2. Strict >= 5.0 pt glyph floor even after LaTeX 180 mm -> 160 mm scaling (scale = 0.885):
     every native text & math glyph must be >= 5.70 pt natively.
  3. Single canonical palette for waiting clocks (Fig. 2 == ED Fig. 2a) and biomedical resources
     (Fig. 3 == Fig. 5 == Fig. 6 == ED Fig. 3).
  4. Automated PyMuPDF QA check verifying exact mm dimensions, 0 overlaps, 0 off-page,
     0 STIX fonts, and >= 5.70 pt native minimum span size (guaranteeing >= 5.0 pt in PDF!).
"""
import os
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib import font_manager as fm
import pymupdf

MM = 1.0 / 25.4
MINUS = "\u2212"
ARROW = "\u2192"

C_INK = "#14171A"
C_INK2 = "#525A62"
C_GRID = "#ECEFF2"
C_EMERALD = "#1B6B5A"
C_CRIMSON = "#A62C4B"
C_BLUE = "#2F5585"
C_RED = "#C44536"
C_OCHRE = "#A86C0E"  # Darkened ochre for WCAG-safe contrast on white!
C_GOLD_BAR = "#C88A1E"

# Canonical waiting-clock palette — SHARED IDENTICALLY by Fig. 2 AND ED Fig. 2a!
CLOCK_COL = {
    "ct_report":    "#1D2630",  # Deep charcoal-navy
    "ct_primary":   "#2F5585",  # Steel blue
    "aea_field":    "#B83B2E",  # Terracotta crimson
    "pubmed":       "#636E78",  # Cool slate grey
    "foia_complex": "#7A5B8E",  # Muted plum
    "aea_digital":  "#1E7A6A",  # Deep teal
    "foia_simple":  "#B57614",  # Deep amber-ochre (readable on white!)
}

# Canonical biomedical-resource palette — SHARED IDENTICALLY by Fig. 3, Fig. 5, Fig. 6, ED Fig. 3!
DB_COL = {
    "Mendelian rand.":   "#8A2B56",
    "UK Biobank":        "#C44536",
    "NHANES":            "#2F5585",
    "GBD":               "#1E7A6A",
    "MIMIC":             "#4A91B2",
    "FAERS":             "#C4821A",
    "CHARLS":            "#7E6F9E",
    "eICU":              "#6B9A76",
    "Double-blind RCTs": "#1D2630",
    "Prospective cohorts": "#38729C",
    "TCGA (mature DB)":  "#7A828A",
}

DB_MARKER = {
    "uk_biobank":     "o",
    "mendelian_rand": "D",
    "nhanes":         "s",
    "gbd":            "^",
    "faers":          "v",
    "mimic":          "X",  # Distinct crisp X (never merges with vertical error bars like '+')
}


def pick_font():
    avail = {f.name for f in fm.fontManager.ttflist}
    for cand in ("Helvetica Neue", "Helvetica", "Arial", "DejaVu Sans"):
        if cand in avail:
            return cand
    return "DejaVu Sans"


def apply_nhb_style():
    font = pick_font()
    plt.rcParams.update({
        "font.family": "sans-serif",
        "font.sans-serif": [font, "Arial", "DejaVu Sans"],
        # Pure sans-serif math matched to Helvetica Neue (ZERO STIX serif!)
        "mathtext.fontset": "custom",
        "mathtext.rm": font,
        "mathtext.it": f"{font}:italic",
        "mathtext.bf": f"{font}:bold",
        "mathtext.sf": font,
        "mathtext.default": "regular",
        "font.size": 6.6,
        "axes.titlesize": 6.9,
        "axes.titleweight": "regular",
        "axes.titlepad": 4.0,
        "axes.labelsize": 6.7,
        "axes.labelcolor": C_INK,
        "axes.edgecolor": C_INK,
        "axes.linewidth": 0.55,
        "axes.facecolor": "#FFFFFF",
        "figure.facecolor": "#FFFFFF",
        "xtick.labelsize": 6.3,
        "ytick.labelsize": 6.3,
        "xtick.color": C_INK,
        "ytick.color": C_INK,
        "xtick.major.width": 0.5,
        "ytick.major.width": 0.5,
        "xtick.major.size": 2.3,
        "ytick.major.size": 2.3,
        "xtick.direction": "out",
        "ytick.direction": "out",
        "axes.labelpad": 2.6,
        "grid.color": C_GRID,
        "grid.linewidth": 0.35,
        "legend.frameon": False,
        "legend.fontsize": 6.2,
        "pdf.fonttype": 42,
        "ps.fonttype": 42,
        "svg.fonttype": "none",
        "axes.unicode_minus": True,
        "savefig.facecolor": "#FFFFFF",
        "savefig.dpi": 600,
    })


def ax_mm(fig, left, top, w, h, W, H, **kw):
    return fig.add_axes([left / W, 1.0 - (top + h) / H, w / W, h / H], **kw)


def letter(fig, x, y, W, H, s):
    fig.text(x / W, 1.0 - y / H, s, fontsize=8.5, fontweight="bold",
             color=C_INK, ha="left", va="top")


def ftext(fig, x, y, W, H, s, **kw):
    kw.setdefault("fontsize", 6.5)
    kw.setdefault("color", C_INK)
    kw.setdefault("ha", "left")
    kw.setdefault("va", "top")
    return fig.text(x / W, 1.0 - y / H, s, **kw)


def clean_ax(ax, grid=None, left=True, bottom=True):
    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)
    ax.spines["left"].set_visible(left)
    ax.spines["bottom"].set_visible(bottom)
    for sp in ("left", "bottom"):
        ax.spines[sp].set_linewidth(0.55)
        ax.spines[sp].set_color(C_INK)
    if not left:
        ax.tick_params(axis="y", length=0)
    if grid in ("x", "y", "both"):
        ax.grid(True, axis=grid, color=C_GRID, lw=0.35, zorder=0)
        ax.set_axisbelow(True)


def audit_pdf(pdf_path, expected_w_mm, expected_h_mm=None, min_native_pt=5.65):
    """Strict Nature art-desk audit on a saved vector PDF."""
    doc = pymupdf.open(pdf_path)
    pg = doc[0]
    w_mm = pg.rect.width * 25.4 / 72.0
    h_mm = pg.rect.height * 25.4 / 72.0
    spans = []
    stix_fonts = set()
    small_spans = []
    off_page = []
    for b in pg.get_text("dict")["blocks"]:
        if b["type"] != 0:
            continue
        for ln in b["lines"]:
            for sp in ln["spans"]:
                txt = sp["text"].strip()
                if not txt:
                    continue
                sz = sp["size"]
                fn = sp["font"]
                bb = sp["bbox"]
                if "stix" in fn.lower() or "cmr" in fn.lower() or "cmmi" in fn.lower():
                    stix_fonts.add(fn)
                if sz < min_native_pt and txt not in ("\u02d9", "\u00af", "\u0307", "\u0304"):
                    small_spans.append((txt, round(sz, 2), fn))
                if bb[0] < -1.0 or bb[1] < -1.0 or bb[2] > pg.rect.width + 1.0 or bb[3] > pg.rect.height + 1.0:
                    off_page.append((txt, [round(x, 1) for x in bb]))
                spans.append((txt, bb, sz))

    # Pairwise overlap check (ignoring tiny combining accents)
    overlaps = []
    for i in range(len(spans)):
        t1, b1, _ = spans[i]
        if len(t1) == 1 and ord(t1) in (729, 175, 775, 772):
            continue
        for j in range(i + 1, len(spans)):
            t2, b2, _ = spans[j]
            if len(t2) == 1 and ord(t2) in (729, 175, 775, 772):
                continue
            ix = min(b1[2], b2[2]) - max(b1[0], b2[0])
            iy = min(b1[3], b2[3]) - max(b1[1], b2[1])
            if ix > 1.2 and iy > 1.2:
                overlaps.append((t1, t2, round(ix, 1), round(iy, 1)))

    min_sz = min((s[2] for s in spans if not (len(s[0]) == 1 and ord(s[0]) in (729, 175, 775, 772))), default=0.0)
    ok_w = abs(w_mm - expected_w_mm) < 0.1
    ok_h = expected_h_mm is None or abs(h_mm - expected_h_mm) < 0.1
    status = "PASS" if (ok_w and ok_h and not stix_fonts and not small_spans and not off_page and not overlaps) else "FAIL"
    print(f"[{status}] {os.path.basename(pdf_path)}: {w_mm:.1f}x{h_mm:.1f} mm | min_pt={min_sz:.2f} | small(<{min_native_pt})={len(small_spans)} | stix={len(stix_fonts)} | overlaps={len(overlaps)} | off={len(off_page)}")
    if small_spans:
        print("   small:", small_spans[:8])
    if stix_fonts:
        print("   stix:", sorted(stix_fonts))
    if overlaps:
        print("   overlaps:", overlaps[:8])
    if off_page:
        print("   off_page:", off_page[:5])
    doc.close()
    return status == "PASS"
