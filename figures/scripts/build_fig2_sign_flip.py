"""
Figure 2 (Trap 1): anatomy of the OpenAlex sign flip. QSS full width (6.5 in), 300 dpi PNG + vector PDF.

Inputs (all local to this repository):
  a  analysis/agent6_five_trap_audit/out/gradient_accounting_exact_2022_25.csv   (fe == domain)
  b  analysis/agent6_five_trap_audit/out/estimand_ladder.csv                     (principal spec, fe == domain)
  c  analysis/agent6_five_trap_audit/out/spec_curve_balanced_journals.csv        (72 specifications)
  d  analysis/agent6_five_trap_audit/cache/mcp/year_sourcetype.json              (OpenAlex core corpus, 4 Dec 2026)

Run:  .venv/bin/python figures/scripts/build_fig2_sign_flip.py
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

A6 = os.path.join(REPO, "analysis", "agent6_five_trap_audit")
OUT = os.path.join(A6, "out")
CACHE = os.path.join(A6, "cache")
STEM = os.path.join(REPO, "figures", "drafts", "Fig2_sign_flip_anatomy")
m = S.MINUS

S.apply_qss_style()

# ---------------------------------------------------------------- data
ga = pd.read_csv(f"{OUT}/gradient_accounting_exact_2022_25.csv").query("fe == 'domain'").set_index("component")
lad = pd.read_csv(f"{OUT}/estimand_ladder.csv")
lad = lad[lad.spec.str.startswith("principal") & (lad.fe == "domain")].reset_index(drop=True)
sc = pd.read_csv(f"{OUT}/spec_curve_balanced_journals.csv").sort_values("b").reset_index(drop=True)
st = pd.DataFrame(json.load(open(f"{CACHE}/mcp/year_sourcetype.json"))["rows"],
                  columns=["year", "type", "n", "doi", "abs"])
st["year"] = st.year.astype(int)

# exactness check of the additive decomposition
parts = ["R_repositories", "O_conf_bookseries_unsourced", "J_nonbalanced_exact_minus_alloc", "J_balanced_alloc"]
err = abs(ga.loc[parts, "slope"].sum() - ga.loc["TOTAL", "slope"])
assert err < 1e-9, err
OPEN_INDEX_POSTPRE = -2.30  # all-venue post-pre, estimand_ladder.csv (universe 1, post-pre, domain FE)
assert abs(pd.read_csv(f"{OUT}/estimand_ladder.csv").query(
    "universe.str.startswith('1') and spec == 'post-pre' and fe == 'domain'", engine="python").b.iloc[0]
    - OPEN_INDEX_POSTPRE) < 0.005

# ---------------------------------------------------------------- layout (inches)
W, H = S.FULL_W, 5.62
fig = plt.figure(figsize=(W, H))


def axes_in(x, y, w, h):
    return fig.add_axes([x / W, y / H, w / W, h / H])


# left column y-labels need ~1.25 in; right column ~1.35 in
axA = axes_in(1.02, 3.22, 1.98, 2.02)
axB = axes_in(4.62, 3.22, 1.45, 2.02)
axC = axes_in(0.52, 0.50, 2.55, 1.98)
axD = axes_in(3.80, 0.50, 1.80, 1.98)

# ================================================================= a  exact gradient accounting (waterfall)
rows = [
    ("Repositories", "R_repositories", S.ARTEFACT),
    ("Conference, book\nseries, unsourced", "O_conf_bookseries_unsourced", S.ARTEFACT),
    ("Journals outside\nbalanced panel", "J_nonbalanced_exact_minus_alloc", S.ARTEFACT),
    ("7,802 balanced\njournals", "J_balanced_alloc", S.STABLE),
]
total = ga.loc["TOTAL"]
cum = 0.0
ys = np.arange(len(rows) + 1)[::-1]  # top row first
bh = 0.56
for (lab, key, col), y in zip(rows, ys[:-1]):
    r = ga.loc[key]
    start, end = cum, cum + r.slope
    axA.barh(y, r.slope, left=start, height=bh, color=col, lw=0, zorder=3)
    # 95% CI of this component, anchored at its starting point (equivalently: where the bar may end)
    lo, hi = start + r.lo, start + r.hi
    axA.plot([lo, hi], [y, y], color=S.INK, lw=0.7, zorder=4, solid_capstyle="butt")
    txtcol = S.STABLE_TXT if r.slope > 0 else S.ARTEFACT_TXT
    axA.text(1.45, y, S.fmt(r.slope), va="center", ha="right", fontsize=S.FS_ANNOT,
             color=txtcol, fontweight="bold")
    # connector to next bar
    axA.plot([end, end], [y - bh / 2, y - 1 + bh / 2], color=S.GREY, lw=0.5, ls=(0, (1.5, 1.5)), zorder=2)
    cum = end
yT = ys[-1]
axA.barh(yT, total.slope, left=0, height=bh, color=S.INK, lw=0, zorder=3)
axA.plot([total.lo, total.hi], [yT, yT], color=S.INK, lw=0.7, zorder=4, solid_capstyle="butt")
axA.plot([max(total.lo, total.slope), min(total.hi, 0)], [yT, yT], color="white", lw=0.7, zorder=4,
         solid_capstyle="butt")  # white where the whisker runs inside the black bar
# exactness (sum of components == total) is stated in the legend
axA.text(1.45, yT, S.fmt(total.slope), va="center", ha="right", fontsize=S.FS_ANNOT,
         color=S.INK, fontweight="bold")
axA.text(1.45, len(rows) + 0.5, "Slope", va="center", ha="right", fontsize=S.FS_ANNOT, color=S.INK2)
axA.axvline(0, color=S.INK, lw=0.6, zorder=5)
axA.set_yticks(ys)
axA.set_yticklabels([r[0] for r in rows] + ["All-venue slope"])
axA.get_yticklabels()[-1].set_fontweight("bold")
axA.set_ylim(-0.6, len(rows) + 0.75)
axA.set_xlim(-5.7, 1.5)
axA.set_xticks([-4, -2, 0])
axA.set_xticklabels([f"{m}4", f"{m}2", "0"])
axA.set_xlabel(f"Contribution to 2022{S.EN}25 slope\n(pp/yr per s.d. of physical deployment)")
S.clean_ax(axA, grid="x", left=False)
axA.spines["left"].set_visible(False)

# ================================================================= b  estimand ladder
lab_b = [
    ("All venues", "8.25 M works"),
    ("All venues excl. repositories", "7.22 M"),
    ("Large journals (>1,000 works)", "5.09 M"),
    ("CWTS core articles", "3.36 M"),
    ("Balanced, exits allowed", f"2015{S.EN}22 panel, 2.56 M"),
    ("7,802 balanced journals", "2.52 M"),
]
cols_b = [S.ARTEFACT, S.ARTEFACT, S.GREY, S.GREY, S.STABLE, S.STABLE]
yb = np.arange(len(lad))[::-1]
for i, r in lad.iterrows():
    y = yb[i]
    axB.plot([r.lo, r.hi], [y, y], color=cols_b[i], lw=1.4, solid_capstyle="butt", zorder=3)
    axB.plot(r.b, y, "o", ms=4.2, mfc=cols_b[i], mec="white", mew=0.6, zorder=4)
    tc = {S.ARTEFACT: S.ARTEFACT_TXT, S.STABLE: S.STABLE_TXT}.get(cols_b[i], S.INK2)
    bold = i in (0, 5)
    axB.text(1.24, y, S.fmt(r.b), va="center", ha="right", fontsize=S.FS_ANNOT, color=tc,
             fontweight="bold" if bold else "normal", transform=axB.get_yaxis_transform())
axB.axvline(0, color=S.INK, lw=0.6, zorder=2)
axB.set_yticks(yb)
axB.set_yticklabels([f"{a}\n{b}" for a, b in lab_b], linespacing=1.05)
for i, t in enumerate(axB.get_yticklabels()):
    if i in (0, 5):
        t.set_fontweight("bold")
axB.text(1.24, len(lad) - 0.25, "Slope", va="center", ha="right", fontsize=S.FS_ANNOT, color=S.INK2,
         transform=axB.get_yaxis_transform())
axB.set_ylim(-0.6, len(lad) - 0.05)
axB.set_xlim(-3.4, 1.7)
axB.set_xticks([-3, -2, -1, 0, 1])
axB.set_xticklabels([f"{m}3", f"{m}2", f"{m}1", "0", "1"])
axB.set_xlabel("Slope on physical deployment,\n" + f"2022{S.EN}25 (95% CI)")
S.clean_ax(axB, grid="x", left=False)

# ================================================================= c  72-specification curve
n = len(sc)
yy = np.arange(1, n + 1)
sigpos = sc.lo > 0
for flag, col, z in ((False, S.GREY_LT, 2), (True, S.STABLE, 3)):
    sel = sigpos == flag
    axC.hlines(yy[sel], sc.lo[sel], sc.hi[sel], color=col, lw=0.55, zorder=z)
axC.plot(sc.b, yy, "o", ms=1.9, mfc=S.INK, mec="none", zorder=4)
med = sc.b.median()
axC.axvline(0, color=S.INK, lw=0.6, zorder=1)
axC.axvline(OPEN_INDEX_POSTPRE, color=S.ARTEFACT, lw=0.9, ls=(0, (3, 2)), zorder=1)
axC.axvline(med, color=S.STABLE, lw=0.8, ls=(0, (1, 1.5)), zorder=1)
axC.text(OPEN_INDEX_POSTPRE + 0.08, n + 15, f"Open index\n{S.fmt(OPEN_INDEX_POSTPRE)}", ha="left", va="top",
         fontsize=S.FS_ANNOT, color=S.ARTEFACT_TXT, fontweight="bold")
axC.text(med + 0.08, n + 15, f"Median\n{S.fmt(med)}", ha="left", va="top", fontsize=S.FS_ANNOT,
         color=S.STABLE_TXT, fontweight="bold")
summary = (f"{(sc.b > 0).mean():.0%} positive\n"
           f"{sigpos.mean():.0%} sig. positive\n"
           f"{(sc.hi < 0).mean():.0%} sig. negative\n"
           f"Min. lower CI {S.fmt(sc.lo.min())}")
axC.text(4.55, 1.5, summary, ha="right", va="bottom", fontsize=S.FS_ANNOT, color=S.INK, linespacing=1.25)
axC.set_xlim(-3.0, 4.6)
axC.set_xticks([-2, -1, 0, 1, 2, 3])
axC.set_xticklabels([f"{m}2", f"{m}1", "0", "1", "2", "3"])
axC.set_ylim(0, n + 16)
axC.set_yticks([1, 36, 72])
axC.set_ylabel("Specification rank")
axC.set_xlabel(f"Journal-level slope, post{S.EN}pre growth (95% CI)")
S.clean_ax(axC, grid=None)

# ================================================================= d  source-type volume index
series = [("journal", "Journals", S.STABLE, S.STABLE_TXT),
          ("conference", "Conferences", S.OI_ORANGE, "#8A5F00"),
          ("repository", "Repositories", S.ARTEFACT, S.ARTEFACT_TXT)]
axD.axvspan(2025.5, 2026.5, color=S.NEUTRAL_TINT, lw=0, zorder=0)
axD.axhline(1.0, color=S.GREY, lw=0.5, ls=(0, (1, 1.5)), zorder=1)
idx = {}
for key, lab, col, tcol in series:
    s = st[st.type == key].set_index("year").n.sort_index()
    v = s / s.loc[2019]
    idx[key] = v
    full = v.loc[2015:2025]
    axD.plot(full.index, full.values, color=col, lw=1.3, zorder=3, solid_capstyle="round")
    axD.plot([2025, 2026], [v.loc[2025], v.loc[2026]], color=col, lw=1.3, ls=(0, (2, 1.5)), zorder=3)
    axD.plot(2025, v.loc[2025], "o", ms=3.2, mfc=col, mec="white", mew=0.5, zorder=4)
    axD.plot(2026, v.loc[2026], "o", ms=3.2, mfc="white", mec=col, mew=0.9, zorder=4)
# direct labels
j25, c25 = idx["journal"].loc[2025], idx["conference"].loc[2025]
r25, r26 = idx["repository"].loc[2025], idx["repository"].loc[2026]
rep_yoy = r26 / r25 - 1
axD.text(2026.75, r26, f"Repositories\n{r26:.2f}, {rep_yoy:+.0%} y/y", va="center", ha="left",
         fontsize=S.FS_ANNOT, color=S.ARTEFACT_TXT, fontweight="bold", linespacing=1.1)
axD.text(2026.75, idx["journal"].loc[2026] + 0.10, f"Journals\n{j25:.2f} (2025)", va="center", ha="left",
         fontsize=S.FS_ANNOT, color=S.STABLE_TXT, linespacing=1.1)
axD.text(2026.75, idx["conference"].loc[2026] - 0.12, f"Conferences\n{c25:.2f} (2025)", va="center",
         ha="left", fontsize=S.FS_ANNOT, color="#8A5F00", linespacing=1.1)
axD.set_xlim(2014.6, 2026.5)
axD.set_xticks([2015, 2019, 2023, 2026])
axD.set_ylim(0.55, 3.15)
axD.set_yticks([1, 1.5, 2, 2.5, 3])
axD.set_yticklabels(["1.0", "1.5", "2.0", "2.5", "3.0"])
axD.set_ylabel("Indexed works (2019 = 1)")
axD.set_xlabel("Publication year")
S.clean_ax(axD, grid="y")
axD.text(2015, 2.43, "Core corpus, 4 Dec 2026\nOpen markers: 2026 to date", va="top", ha="left",
         fontsize=S.FS_ANNOT, color=S.INK2, linespacing=1.15)

# ---------------------------------------------------------------- panel letters + titles
fig.canvas.draw()
S.panel_letter(fig, axA, "a", "Exact gradient accounting, 2022" + S.EN + "25")
S.panel_letter(fig, axB, "b", "Same specification, six universes")
S.panel_letter(fig, axC, "c", "72-specification curve, balanced panel")
S.panel_letter(fig, axD, "d", "Source-type volume, OpenAlex")

paths = S.save(fig, STEM)
print("\n".join(paths))
S.audit_pdf(STEM + ".pdf", S.FULL_W)
print(f"decomposition error = {err:.1e}; repo 2026 index {r26:.2f}, y/y {rep_yoy:+.1%}; "
      f"journal 2025 {j25:.2f}; conference 2025 {c25:.2f}; repo 2025 {r25:.2f}")
