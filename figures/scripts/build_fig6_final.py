"""
Figure 6 (T5, right-censoring and index-date lag). Two panels, QSS full width 6.5 in;
300 dpi PNG + vector PDF + EPS in figures/final/.

Inputs:
  a  analysis/agent6_five_trap_audit/out/censoring_ctgov_by_start_year.csv   (D5a, D5b; CT.gov snapshot 2 Dec 2026)
     analysis/agent6_five_trap_audit/out/censoring_ctgov_pooled.csv
  b  analysis/agent6_five_trap_audit/out/censoring_pubmed_received_completeness.csv (D5c)

Run:  python figures/scripts/build_fig6_final.py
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
STEM = os.path.join(REPO, "figures", "final", "Fig6_right_censoring")
S.apply_qss_style()

ct = pd.read_csv(f"{OUT}/censoring_ctgov_by_start_year.csv").set_index("start_year")
pooled = pd.read_csv(f"{OUT}/censoring_ctgov_pooled.csv", index_col=0).iloc[:, 0]
cc = pd.read_csv(f"{OUT}/censoring_pubmed_received_completeness.csv")
assert ct.loc[2015, "completed_only_median"] == 626 and ct.loc[2025, "completed_only_median"] == 168
assert pooled["pooled_completed_only_median"] == 432 and pooled["pooled_km_median_2015_25"] == 630
c6 = cc.set_index("months_before_snapshot").share_of_eventual_records_visible
assert abs(c6.loc[6] - 0.58) < 0.005 and abs(c6.loc[12] - 0.94) < 0.005

# ---------------------------------------------------------------- layout
W, H = S.FULL_W, 3.05
fig = plt.figure(figsize=(W, H))


def axes_in(x0, y0, w, h):
    return fig.add_axes([x0 / W, y0 / H, w / W, h / H])


axA = axes_in(0.78, 0.50, 2.30, 2.10)
axB = axes_in(4.10, 0.50, 1.85, 2.10)

# ================================================================= a  completed-only vs KM by start year
yrs = ct.index.values
km = ct.km_median.loc[2015:2023]
axA.plot(km.index, km.values, color=S.STABLE, lw=1.3, marker="o", ms=3.4, mfc=S.STABLE, mec="white",
         mew=0.5, zorder=3)
axA.plot(yrs, ct.completed_only_median.values, color=S.ARTEFACT, lw=1.3, marker="o", ms=3.4,
         mfc=S.ARTEFACT, mec="white", mew=0.5, zorder=4)
axA.text(2023.35, km.loc[2023] + 40, "Kaplan" + S.EN + "Meier,\nall trials", ha="left", va="bottom",
         fontsize=S.FS_ANNOT, color=S.STABLE_TXT, fontweight="bold", linespacing=1.1)
axA.text(2024.0, ct.completed_only_median.loc[2025] + 150, "Completed\ntrials only", ha="left", va="bottom",
         fontsize=S.FS_ANNOT, color=S.ARTEFACT_TXT, fontweight="bold", linespacing=1.1)
# censored-share ledger along the bottom
axA.text(2014.45, 55, "Censored", ha="left", va="center", fontsize=S.FS_ANNOT, color=S.INK2)
for yr in (2017, 2019, 2021, 2023, 2025):
    axA.text(yr, 0, f"{ct.share_censored.loc[yr] * 100:.0f}%", ha="center", va="center",
             fontsize=S.FS_ANNOT, color=S.INK2)
axA.set_xlim(2014.4, 2025.7)
axA.set_xticks([2015, 2017, 2019, 2021, 2023, 2025])
axA.set_ylim(-60, 900)
axA.set_yticks([200, 400, 600, 800])
axA.set_ylabel("Median start to primary\ncompletion (days)")
axA.set_xlabel("Trial start year")
S.clean_ax(axA, grid="y")
axA.spines["left"].set_bounds(100, 900)

# ================================================================= b  received-date completeness CDF
mm = cc.months_before_snapshot.values
vv = cc.share_of_eventual_records_visible.values
axB.axhline(0.95, color=S.INK, lw=0.7, ls=(0, (3, 2)), zorder=1)
axB.text(36, 0.925, "95% threshold", ha="right", va="top", fontsize=S.FS_ANNOT, color=S.INK)
axB.plot(mm, vv, color=S.ARTEFACT, lw=1.3, zorder=3)
for mo, dx, dy in ((6, 1.2, -0.03), (12, 1.2, -0.12)):
    v = c6.loc[mo]
    axB.plot(mo, v, "o", ms=4.0, mfc=S.ARTEFACT, mec="white", mew=0.6, zorder=4)
    axB.text(mo + dx, v + dy, f"{v * 100:.0f}% at {mo} months", ha="left", va="center", fontsize=S.FS_ANNOT,
             color=S.ARTEFACT_TXT, fontweight="bold")
axB.set_xlim(-0.5, 36.5)
axB.set_xticks([0, 6, 12, 18, 24, 36])
axB.set_ylim(0, 1.08)
axB.set_yticks([0, 0.25, 0.5, 0.75, 1.0])
axB.set_yticklabels(["0", "0.25", "0.50", "0.75", "1.00"])
axB.set_xlabel("Months between receipt and snapshot")
axB.set_ylabel("Share of eventual records visible")
S.clean_ax(axB, grid="y")

fig.canvas.draw()
S.panel_letter(fig, axA, "a", "Completed-only medians fake a speed-up (D5a, D5b)")
S.panel_letter(fig, axB, "b", "Received-date lag (D5c)")

paths = S.save(fig, STEM, formats=("png", "pdf", "eps"))
print("\n".join(paths))
S.audit_pdf(STEM + ".pdf", S.FULL_W)
print(ct[["completed_only_median", "km_median", "share_censored"]].to_string())
