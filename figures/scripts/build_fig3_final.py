"""
Figure 3 (T2 snapshot and corpus drift, with the T1 source-type wave and cross-database tests).
Three panels, QSS full width 6.5 in; 300 dpi PNG + vector PDF + EPS in figures/final/.

Inputs (all local to this repository; OpenAlex responses frozen on 4 Dec 2026):
  a  analysis/02_five_trap_audit/cache/mcp/year_sourcetype.json          (D1c source-type wave)
  b  analysis/02_five_trap_audit/cache/mcp/year_core.json,
     analysis/02_five_trap_audit/cache/mcp/year_allcorpora_pulled.json   (D2a corpus sensitivity)
  c  analysis/02_five_trap_audit/out/stress_dataset_surges_openalex_vs_pubmed.csv (D1d counts, D1e shares)

Run:  python figures/scripts/build_fig3_final.py
"""
import json
import os
import sys

import numpy as np
import pandas as pd

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.abspath(os.path.join(HERE, "..", ".."))
sys.path.insert(0, os.path.join(REPO, "figures"))
import qss_art_style as S  # noqa: E402
import matplotlib.pyplot as plt  # noqa: E402

A6 = os.path.join(REPO, "analysis", "02_five_trap_audit")
OUT, MCP = os.path.join(A6, "out"), os.path.join(A6, "cache", "mcp")
STEM = os.path.join(REPO, "figures", "final", "Fig3_snapshot_and_crossdb")
m = S.MINUS
S.apply_qss_style()
CONF_TXT = "#8A5F00"

# ---------------------------------------------------------------- data
st = pd.DataFrame(json.load(open(f"{MCP}/year_sourcetype.json"))["rows"],
                  columns=["year", "type", "n", "doi", "abs"])
st["year"] = st.year.astype(int)


def groups(f):
    g = json.load(open(f"{MCP}/{f}"))["groups"]
    return pd.Series({int(x["id"]): x["count"] for x in g}).sort_index()


core, allc = groups("year_core.json"), groups("year_allcorpora_pulled.json")
g_core = (core / core.shift(1) - 1).loc[2016:2025] * 100
g_all = (allc / allc.shift(1) - 1).loc[2016:2025] * 100
assert abs(g_core.loc[2025] - 16.7) < 0.05 and abs(g_all.loc[2025] - 11.3) < 0.05

sv = pd.read_csv(f"{OUT}/stress_dataset_surges_openalex_vs_pubmed.csv")
names = {"nhanes": "NHANES", "mr": "Mendelian randomisation", "gbd": "Global Burden of Disease",
         "faers": "FAERS", "ukb": "UK Biobank", "delve": "‘delve’ (2024" + S.EN + "25)"}
rows = []
for key, win in (("nhanes", "2022->2025"), ("mr", "2022->2025"), ("gbd", "2022->2025"),
                 ("faers", "2022->2025"), ("ukb", "2022->2025"), ("delve", "2024->2025")):
    r = sv[(sv.series == key) & (sv.window == win)].iloc[0]
    rows.append(dict(key=key, label=names[key], count=100 * (r.oa_count_fold / r.pubmed_dp_count_fold - 1),
                     share=100 * (r.oa_share_fold / r.pubmed_share_fold - 1)))
cx = pd.DataFrame(rows)
five = cx[cx.key != "delve"]
assert abs(five["count"].abs().max() - 9.5) < 0.05 and abs(five["share"].abs().max() - 29.5) < 0.05

# ---------------------------------------------------------------- layout (inches)
W, H = S.FULL_W, 5.55
fig = plt.figure(figsize=(W, H))


def axes_in(x, y, w, h):
    return fig.add_axes([x / W, y / H, w / W, h / H])


axA = axes_in(0.50, 3.25, 1.80, 1.95)
axB = axes_in(3.70, 3.25, 1.85, 1.95)
axC = axes_in(1.62, 0.45, 3.10, 1.80)

# ================================================================= a  source-type wave (D1c)
series = [("journal", "Journals", S.STABLE, S.STABLE_TXT),
          ("conference", "Conferences", S.OI_ORANGE, CONF_TXT),
          ("repository", "Repositories", S.ARTEFACT, S.ARTEFACT_TXT)]
axA.axvspan(2025.5, 2026.5, color=S.NEUTRAL_TINT, lw=0, zorder=0)
axA.axhline(1.0, color=S.GREY, lw=0.5, ls=(0, (1, 1.5)), zorder=1)
idx = {}
for key, lab, col, tcol in series:
    s = st[st.type == key].set_index("year").n.sort_index()
    v = s / s.loc[2019]
    idx[key] = v
    full = v.loc[2015:2025]
    axA.plot(full.index, full.values, color=col, lw=1.3, zorder=3, solid_capstyle="round")
    axA.plot([2025, 2026], [v.loc[2025], v.loc[2026]], color=col, lw=1.3, ls=(0, (2, 1.5)), zorder=3)
    axA.plot(2025, v.loc[2025], "o", ms=3.2, mfc=col, mec="white", mew=0.5, zorder=4)
    axA.plot(2026, v.loc[2026], "o", ms=3.2, mfc="white", mec=col, mew=0.9, zorder=4)
j25, c25 = idx["journal"].loc[2025], idx["conference"].loc[2025]
r25, r26 = idx["repository"].loc[2025], idx["repository"].loc[2026]
rep_yoy = r26 / r25 - 1
axA.text(2026.75, r26, f"Repositories\n2026 to date\n{rep_yoy * 100:+.0f}% vs full 2025", va="center",
         ha="left", fontsize=S.FS_ANNOT, color=S.ARTEFACT_TXT, fontweight="bold", linespacing=1.1)
axA.text(2026.75, idx["journal"].loc[2026] + 0.13, f"Journals\n2025: {j25:.2f}", va="center", ha="left",
         fontsize=S.FS_ANNOT, color=S.STABLE_TXT, linespacing=1.1)
axA.text(2026.75, idx["conference"].loc[2026] - 0.17, f"Conferences\n2025: {c25:.2f}", va="center",
         ha="left", fontsize=S.FS_ANNOT, color=CONF_TXT, linespacing=1.1)
axA.text(2015, 2.95, "Open markers:\n2026 to date", va="top", ha="left", fontsize=S.FS_ANNOT,
         color=S.INK2, linespacing=1.1)
axA.set_xlim(2014.6, 2026.5)
axA.set_xticks([2015, 2019, 2023, 2026])
axA.set_ylim(0.55, 3.15)
axA.set_yticks([1, 1.5, 2, 2.5, 3])
axA.set_yticklabels(["1.0", "1.5", "2.0", "2.5", "3.0"])
axA.set_ylabel("Indexed works (2019 = 1)")
axA.set_xlabel("Publication year")
S.clean_ax(axA, grid="y")

# ================================================================= b  corpus definition (D2a)
yrs = g_core.index.values
axB.axhline(0, color=S.INK, lw=0.6, zorder=1)
axB.plot(yrs, g_all.values, color=S.STABLE, lw=1.3, zorder=3, marker="s", ms=3.0, mfc=S.STABLE,
         mec="white", mew=0.5)
axB.plot(yrs, g_core.values, color=S.ARTEFACT, lw=1.3, zorder=4, marker="o", ms=3.0, mfc=S.ARTEFACT,
         mec="white", mew=0.5)
axB.annotate("", xy=(2025, g_all.loc[2025] + 0.5), xytext=(2025, g_core.loc[2025] - 0.5),
             arrowprops=dict(arrowstyle="<->", color=S.INK2, lw=0.7, shrinkA=0, shrinkB=0))
axB.text(2025.45, g_core.loc[2025], f"Core corpus,\npulled excluded\n{g_core.loc[2025]:+.1f}%", va="center", ha="left",
         fontsize=S.FS_ANNOT, color=S.ARTEFACT_TXT, fontweight="bold", linespacing=1.1)
axB.text(2025.45, g_all.loc[2025] - 1.4, f"All corpora,\npulled works\nincluded {g_all.loc[2025]:+.1f}%",
         va="center", ha="left", fontsize=S.FS_ANNOT, color=S.STABLE_TXT, fontweight="bold", linespacing=1.1)
gap = g_core.loc[2025] - g_all.loc[2025]
axB.text(2024.8, 17.7, f"{gap:.1f} pp gap", va="center", ha="right", fontsize=S.FS_ANNOT, color=S.INK)
axB.set_xlim(2015.6, 2025.4)
axB.set_xticks([2016, 2019, 2022, 2025])
axB.set_ylim(-8.5, 19)
axB.set_yticks([-5, 0, 5, 10, 15])
axB.set_yticklabels([f"{m}5", "0", "5", "10", "15"])
axB.set_ylabel("Growth on previous year (%)")
axB.set_xlabel("Publication year")
S.clean_ax(axB, grid="y")

# ================================================================= c  counts vs shares across databases (D1d, D1e)
yc = np.arange(len(cx))[::-1].astype(float)
yc[-1] -= 0.35  # separate the LLM-marker row from the five open datasets
axC.axvspan(-15, 15, color=S.NEUTRAL_TINT, lw=0, zorder=0)
axC.axvline(0, color=S.INK, lw=0.6, zorder=1)
for y, (_, r) in zip(yc, cx.iterrows()):
    axC.plot([r["share"], r["count"]], [y, y], color=S.GREY_LT, lw=1.0, zorder=2, solid_capstyle="butt")
    axC.plot(r["count"], y, "o", ms=4.4, mfc=S.STABLE, mec="white", mew=0.6, zorder=4)
    axC.plot(r["share"], y, "s", ms=4.4, mfc=S.ARTEFACT, mec="white", mew=0.6, zorder=4)
    tx = axC.get_yaxis_transform()
    axC.text(1.13, y, f"{r['count']:+.1f}".replace("-", m), va="center", ha="right", fontsize=S.FS_ANNOT,
             color=S.STABLE_TXT, transform=tx)
    axC.text(1.34, y, f"{r['share']:+.1f}".replace("-", m), va="center", ha="right", fontsize=S.FS_ANNOT,
             color=S.ARTEFACT_TXT, transform=tx)
top = yc[0] + 0.95
axC.text(1.13, top, "Counts (%)", va="center", ha="right", fontsize=S.FS_ANNOT, color=S.STABLE_TXT,
         fontweight="bold", transform=axC.get_yaxis_transform())
axC.text(1.34, top, "Shares (%)", va="center", ha="right", fontsize=S.FS_ANNOT, color=S.ARTEFACT_TXT,
         fontweight="bold", transform=axC.get_yaxis_transform())
axC.text(0, top, f"Replication band ±15%", va="center", ha="center", fontsize=S.FS_ANNOT, color=S.INK2)
axC.set_yticks(yc)
axC.set_yticklabels(cx.label)
axC.set_ylim(yc[-1] - 0.6, yc[0] + 0.55)
axC.set_xlim(-36, 16)
axC.set_xticks([-30, -20, -10, 0, 10])
axC.set_xticklabels([f"{m}30", f"{m}20", f"{m}10", "0", "+10"])
axC.set_xlabel("Relative growth multiplier difference (%)\n100 × (OpenAlex / PubMed − 1)")
S.clean_ax(axC, grid="x", left=False)

# ---------------------------------------------------------------- panel letters + titles
fig.canvas.draw()
S.panel_letter(fig, axA, "a", "Indexed works by source type (D1c)")
S.panel_letter(fig, axB, "b", "Corpus and pulled works (D2a)")
fig.text(0.06 / W, (axC.get_position().y1 * H + 0.30) / H, "c", fontsize=S.FS_LETTER, fontweight="bold",
         color=S.INK, ha="left", va="bottom")
fig.text(0.22 / W, (axC.get_position().y1 * H + 0.30) / H, "Cross-index count and share concordance "
         "(D1d, D1e)", fontsize=S.FS_TITLE, fontweight="bold", color=S.INK, ha="left", va="bottom")

paths = S.save(fig, STEM, formats=("png", "pdf", "eps"))
print("\n".join(paths))
S.audit_pdf(STEM + ".pdf", S.FULL_W)
print(cx.round(1).to_string())
print(f"core 2025 {g_core.loc[2025]:.2f}%, all {g_all.loc[2025]:.2f}%; repo 2026 index {r26:.2f}, y/y {rep_yoy:+.3f}")
