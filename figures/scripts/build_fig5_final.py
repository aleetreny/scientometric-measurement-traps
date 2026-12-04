"""
Figure 5 (T4, proxy invalidity). Two panels, QSS full width 6.5 in; 300 dpi PNG + vector PDF + EPS.

Panel a plots ONE SciNet variable, log_wait_paper_hw (the log waiting score that enters SciNet-based
analyses), against the ClinicalTrials.gov Kaplan-Meier median for 16 clinical subfields:
Pearson r = 0.57, bootstrap 95% CI [0.01, 0.83] (proxy_headline_r_bootstrap.csv).
The level ratio (20.6x) and the elasticity (0.31) need a clock in days; they are computed on the same
hours-weighted SciNet clock expressed in days (wait_hours_paper_hw / 24) and are reported as such.

Inputs:
  a  analysis/agent2_openalex_balanced/scinet_vs_ctgov_clinical_clock.csv
     analysis/agent6_five_trap_audit/out/proxy_headline_r_bootstrap.csv
     analysis/agent6_five_trap_audit/out/proxy_validity_metrics.csv
  b  analysis/agent6_five_trap_audit/out/proxy_within_domain_sign.csv

Run:  python figures/scripts/build_fig5_final.py
"""
import os
import sys

import numpy as np
import pandas as pd
from scipy import stats

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.abspath(os.path.join(HERE, "..", ".."))
sys.path.insert(0, os.path.join(REPO, "figures"))
import qss_art_style as S  # noqa: E402
import matplotlib.pyplot as plt  # noqa: E402
from matplotlib.ticker import FixedLocator, NullLocator  # noqa: E402

A2 = os.path.join(REPO, "analysis", "agent2_openalex_balanced")
OUT = os.path.join(REPO, "analysis", "agent6_five_trap_audit", "out")
STEM = os.path.join(REPO, "figures", "final", "Fig5_proxy_validity")
m = S.MINUS
S.apply_qss_style()

# ---------------------------------------------------------------- data
D = pd.read_csv(f"{A2}/scinet_vs_ctgov_clinical_clock.csv")
hb = pd.read_csv(f"{OUT}/proxy_headline_r_bootstrap.csv").iloc[0]
pm = pd.read_csv(f"{OUT}/proxy_validity_metrics.csv").iloc[0]
wd = pd.read_csv(f"{OUT}/proxy_within_domain_sign.csv")

x = np.log(D.km_median_days.values)
yv = D.log_wait.values  # = SciNet log_wait_paper_hw
r = stats.pearsonr(x, yv)[0]
assert abs(r - hb.r) < 1e-9 and abs(r - 0.57) < 0.005
level = np.median(D.km_median_days) / np.median(D.wait_days)
assert abs(level - pm.level_ratio_truth_over_proxy_median) < 1e-9 and abs(level - 20.6) < 0.05
el = pm.elasticity_log_proxy_on_log_truth
el_lo, el_hi = [float(v) for v in pm.elasticity_ci.strip("[]").split()]
assert abs(el - 0.31) < 0.005

# ---------------------------------------------------------------- layout
W, H = S.FULL_W, 3.05
fig = plt.figure(figsize=(W, H))


def axes_in(x0, y0, w, h):
    return fig.add_axes([x0 / W, y0 / H, w / W, h / H])


axA = axes_in(0.55, 0.50, 2.55, 2.10)
axB = axes_in(4.50, 0.50, 1.40, 2.10)

# ================================================================= a  rank validity on log_wait_paper_hw
axA.set_xscale("log")
b1, b0 = np.polyfit(x, yv, 1)
xs = np.linspace(x.min() - 0.05, x.max() + 0.05, 50)
axA.plot(np.exp(xs), b0 + b1 * xs, color=S.ARTEFACT, lw=1.0, zorder=2)
axA.plot(D.km_median_days, yv, "o", ms=4.4, mfc=S.ARTEFACT, mec="white", mew=0.6, zorder=3)
lab = {"Oncology": (0, -10, "center"), "Anesthesiology & Pain Medicine": (6, 0, "left"),
       "Gastroenterology & Hepatology": (6, -2, "left"), "Dentistry & Oral Health": (6, -2, "left"),
       "Clinical Nutrition, Dietetics & Obesity": (6, 4, "left")}
short = {"Oncology": "Oncology", "Anesthesiology & Pain Medicine": "Pain medicine",
         "Gastroenterology & Hepatology": "Gastroenterology", "Dentistry & Oral Health": "Dentistry",
         "Clinical Nutrition, Dietetics & Obesity": "Clinical nutrition"}
for sf, (dx, dy, ha) in lab.items():
    rr = D[D.subfield == sf].iloc[0]
    axA.annotate(short[sf], (rr.km_median_days, rr.log_wait), xytext=(dx, dy), textcoords="offset points",
                 ha=ha, va="center", fontsize=S.FS_ANNOT, color=S.INK2)
axA.text(0.03, 0.97, f"r = {r:.2f} [{hb.lo:.2f}, {hb.hi:.2f}], n = 16", transform=axA.transAxes, ha="left",
         va="top", fontsize=S.FS_ANNOT, color=S.ARTEFACT_TXT, fontweight="bold")
axA.text(0.03, 0.87, f"Same clock in days: {level:.1f}{S.TIMES} below registry\n"
         f"medians; elasticity {el:.2f} [{S.fmt(el_lo, sign=False)}, {el_hi:.2f}]",
         transform=axA.transAxes, ha="left", va="top", fontsize=S.FS_ANNOT, color=S.INK2, linespacing=1.15)
axA.set_xlim(430, 1650)
axA.xaxis.set_major_locator(FixedLocator([500, 700, 1000, 1500]))
axA.xaxis.set_minor_locator(NullLocator())
axA.set_xticklabels(["500", "700", "1,000", "1,500"])
axA.set_ylim(4.45, 6.2)
axA.set_yticks([4.5, 5.0, 5.5, 6.0])
axA.set_yticklabels(["4.5", "5.0", "5.5", "6.0"])
axA.set_xlabel("ClinicalTrials.gov Kaplan" + S.EN + "Meier median (days, log scale)")
axA.set_ylabel("SciNet log_wait_paper_hw")
S.clean_ax(axA, grid="y")

# ================================================================= b  within-domain sign of corr(log_wait, physical)
order = wd.sort_values("r").reset_index(drop=True)
yb = np.arange(len(order))
axB.axvline(0, color=S.INK, lw=0.6, zorder=1)
for i, rr in order.iterrows():
    axB.plot([0, rr.r], [i, i], color=S.ARTEFACT, lw=1.4, zorder=2, solid_capstyle="butt")
    axB.plot(rr.r, i, "o", ms=4.4, mfc=S.ARTEFACT, mec="white", mew=0.6, zorder=3)
    axB.text(1.28, i, S.fmt(rr.r), va="center", ha="right", fontsize=S.FS_ANNOT, color=S.ARTEFACT_TXT,
             fontweight="bold" if i in (0, len(order) - 1) else "normal", transform=axB.get_yaxis_transform())
axB.set_yticks(yb)
axB.set_yticklabels([f"{d.replace(' Sciences', '').replace('Arts & Humanities', 'Arts & Hum.')} ({int(n)})"
                     for d, n in zip(order.domain, order.n)])
axB.text(1.28, len(order) - 0.35, "r", va="center", ha="right", fontsize=S.FS_ANNOT, color=S.INK2,
         style="italic", transform=axB.get_yaxis_transform())
axB.set_ylim(-0.6, len(order) - 0.1)
axB.set_xlim(-0.6, 0.9)
axB.set_xticks([-0.5, 0, 0.5])
axB.set_xticklabels([f"{m}0.5", "0", "0.5"])
axB.set_xlabel("Within-domain r, SciNet wait\nvs physical deployment")
S.clean_ax(axB, grid="x", left=False)

fig.canvas.draw()
S.panel_letter(fig, axA, "a", "Weak rank validity (D4a" + S.EN + "c)")
S.panel_letter(fig, axB, "b", "Sign reversal across domains (D4d)")

paths = S.save(fig, STEM, formats=("png", "pdf", "eps"))
print("\n".join(paths))
S.audit_pdf(STEM + ".pdf", S.FULL_W)
print(f"r {r:.3f} [{hb.lo:.2f},{hb.hi:.2f}], level {level:.2f}, elasticity {el:.3f} [{el_lo:.2f},{el_hi:.2f}]; "
      f"slope of log_wait_paper_hw on log KM {b1:.2f}")
