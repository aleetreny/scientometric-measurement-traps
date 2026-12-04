"""
Figure 4 (T3, query-syntax recall drift and indexing lag). Two panels, QSS full width 6.5 in;
300 dpi PNG + vector PDF + EPS in figures/final/.

Inputs (PubMed E-utilities counts frozen on 4 Dec 2026):
  a  analysis/agent6_five_trap_audit/out/stress_rct_tiab_vs_pt.csv            (D3a recall, D3b recall drift)
  b  analysis/agent6_five_trap_audit/out/stress_monthly_pt_indexing_lag.csv   (D3c [pt] completeness)

Run:  python figures/scripts/build_fig4_final.py
"""
import os
import sys

import numpy as np
import pandas as pd

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.abspath(os.path.join(HERE, "..", ".."))
sys.path.insert(0, os.path.join(REPO, "figures"))
import qss_art_style as S  # noqa: E402
import matplotlib.pyplot as plt  # noqa: E402

OUT = os.path.join(REPO, "analysis", "agent6_five_trap_audit", "out")
STEM = os.path.join(REPO, "figures", "final", "Fig4_query_recall_drift")
m = S.MINUS
S.apply_qss_style()
ORANGE_TXT = "#8A5F00"

# ---------------------------------------------------------------- data
y = pd.read_csv(f"{OUT}/stress_rct_tiab_vs_pt.csv").set_index("year")
idx = y[["rct_pt", "rct_tiab_phrase", "broad_tiab"]] / y.loc[2016, ["rct_pt", "rct_tiab_phrase", "broad_tiab"]]
g_pt, g_ph = idx.loc[2022, "rct_pt"] - 1, idx.loc[2022, "rct_tiab_phrase"] - 1
assert abs(g_ph - 0.672) < 0.001 and abs(g_pt + 0.003) < 0.001
rec16, rec25 = y.loc[2016, "phrase_recall_of_pt"], y.loc[2025, "phrase_recall_of_pt"]

mo = pd.read_csv(f"{OUT}/stress_monthly_pt_indexing_lag.csv")
mo["t"] = np.arange(len(mo))  # months since Jan 2024
mature = mo.loc[mo.ym.str.startswith("2024"), "pt_completeness_broad"].mean()
last6 = mo.pt_completeness_broad.iloc[-6:].mean()
ratio = last6 / mature
assert abs(ratio - 0.58) < 0.006, ratio

# ---------------------------------------------------------------- layout
W, H = S.FULL_W, 2.85
fig = plt.figure(figsize=(W, H))


def axes_in(x, yb, w, h):
    return fig.add_axes([x / W, yb / H, w / W, h / H])


axA = axes_in(0.50, 0.50, 1.95, 1.95)
axB = axes_in(3.70, 0.50, 1.95, 1.95)

# ================================================================= a  counts index, 2016 = 1
yrs = idx.index.values
axA.axhline(1.0, color=S.GREY, lw=0.5, ls=(0, (1, 1.5)), zorder=1)
axA.axvline(2022, color=S.GREY_LT, lw=0.6, zorder=1)
spec = [("broad_tiab", S.OI_ORANGE), ("rct_tiab_phrase", S.ARTEFACT), ("rct_pt", S.STABLE)]
for col, c in spec:
    axA.plot(yrs, idx[col].values, color=c, lw=1.3, zorder=3)
    axA.plot(2022, idx.loc[2022, col], "o", ms=3.4, mfc=c, mec="white", mew=0.5, zorder=4)
axA.text(2025.4, idx.loc[2025, "rct_tiab_phrase"] + 0.04,
         f"Phrase [tiab]\n+{g_ph * 100:.0f}% by 2022", va="center", ha="left", fontsize=S.FS_ANNOT,
         color=S.ARTEFACT_TXT, fontweight="bold", linespacing=1.1)
axA.text(2025.4, idx.loc[2025, "broad_tiab"] - 0.20, "Broad [tiab]\n+58% by 2022", va="center", ha="left",
         fontsize=S.FS_ANNOT, color=ORANGE_TXT, linespacing=1.1)
axA.text(2025.4, idx.loc[2025, "rct_pt"] - 0.02, f"RCT [pt]\n{m}{abs(g_pt) * 100:.1f}% by 2022", va="center",
         ha="left", fontsize=S.FS_ANNOT, color=S.STABLE_TXT, fontweight="bold", linespacing=1.1)
axA.text(2016, 2.22, f"Phrase recall\nof [pt]: {rec16:.2f} (2016)\n{S.ARROW} {rec25:.2f} (2025)", va="top",
         ha="left", fontsize=S.FS_ANNOT, color=S.INK2, linespacing=1.15,
         bbox=dict(fc="white", ec="none", pad=1.0))
axA.set_xlim(2015.6, 2025.4)
axA.set_xticks([2016, 2019, 2022, 2025])
axA.set_ylim(0.8, 2.3)
axA.set_yticks([1.0, 1.25, 1.5, 1.75, 2.0])
axA.set_yticklabels(["1.00", "1.25", "1.50", "1.75", "2.00"])
axA.set_ylabel("Records (2016 = 1)")
axA.set_xlabel("Publication year [dp]")
S.clean_ax(axA, grid="y")

# ================================================================= b  monthly [pt] completeness
t = mo.t.values
axB.axvspan(t[-6] - 0.5, t[-1] + 0.5, color=S.NEUTRAL_TINT, lw=0, zorder=0)
axB.plot([t[0], t[-1]], [mature, mature], color=S.INK, lw=0.7, ls=(0, (1, 1.5)), zorder=6)
axB.plot(t, mo.medline_share, color=S.GREY, lw=1.1, zorder=3)
axB.plot(t, mo.pt_completeness_phrase, color=S.OI_ORANGE, lw=1.2, zorder=3)
axB.plot(t, mo.pt_completeness_broad, color=S.ARTEFACT, lw=1.3, zorder=4)
for col, c in (("medline_share", S.GREY), ("pt_completeness_phrase", S.OI_ORANGE),
               ("pt_completeness_broad", S.ARTEFACT)):
    axB.plot(t[-1], mo[col].iloc[-1], "o", ms=3.2, mfc=c, mec="white", mew=0.5, zorder=5)
lab_x = t[-1] + 1.3
axB.text(lab_x, mo.medline_share.iloc[-1] + 0.03, f"MEDLINE\nshare {mo.medline_share.iloc[-1]:.2f}",
         va="center", ha="left", fontsize=S.FS_ANNOT, color=S.INK2, linespacing=1.1)
axB.text(lab_x, mo.pt_completeness_phrase.iloc[-1] - 0.025, f"[pt] among\nphrase hits {mo.pt_completeness_phrase.iloc[-1]:.2f}",
         va="center", ha="left", fontsize=S.FS_ANNOT, color=ORANGE_TXT, linespacing=1.1)
axB.text(lab_x, mo.pt_completeness_broad.iloc[-1] - 0.075, f"[pt] among\nbroad hits {mo.pt_completeness_broad.iloc[-1]:.2f}",
         va="center", ha="left", fontsize=S.FS_ANNOT, color=S.ARTEFACT_TXT, fontweight="bold", linespacing=1.1)
axB.text(0, mature - 0.035, f"2024 level {mature:.2f}", va="top", ha="left", fontsize=S.FS_ANNOT, color=S.INK2)
axB.text(t[-6] - 0.2, 0.72, f"Last 6 months\n{ratio:.2f} of 2024", va="top", ha="right", fontsize=S.FS_ANNOT,
         color=S.INK, linespacing=1.1)
axB.set_xlim(-0.8, t[-1] + 0.8)
ticks = [0, 12, 24, 34]
axB.set_xticks(ticks)
axB.set_xticklabels(["Jan 2024", "Jan 2025", "Jan 2026", "Nov 2026"])
axB.set_ylim(0.0, 0.76)
axB.set_yticks([0, 0.2, 0.4, 0.6])
axB.set_yticklabels(["0", "0.2", "0.4", "0.6"])
axB.set_ylabel("Share of records")
axB.set_xlabel("Entrez month [edat]")
S.clean_ax(axB, grid="y")

fig.canvas.draw()
S.panel_letter(fig, axA, "a", "Recall drift manufactures a trend (D3a, D3b)")
S.panel_letter(fig, axB, "b", "Indexing lag at the right edge (D3c)")

paths = S.save(fig, STEM, formats=("png", "pdf", "eps"))
print("\n".join(paths))
S.audit_pdf(STEM + ".pdf", S.FULL_W)
print(f"phrase +{g_ph:.3f}, pt {g_pt:+.4f}; recall {rec16:.3f}->{rec25:.3f}; mature {mature:.3f}, last6 {last6:.3f}, ratio {ratio:.3f}")
