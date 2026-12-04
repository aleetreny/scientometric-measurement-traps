"""
Figure 2 (T1, coverage and composition drift): anatomy of the OpenAlex sign flip.
Three panels, QSS full width 6.5 in; 300 dpi PNG + vector PDF + EPS in figures/final/.

Inputs (all local to this repository):
  a  analysis/02_five_trap_audit/out/gradient_accounting_exact_2022_25.csv   (fe == domain)
  b  analysis/02_five_trap_audit/out/estimand_ladder.csv                     (principal spec, fe == domain)
  c  analysis/02_five_trap_audit/out/spec_curve_balanced_journals.csv        (72 specifications)

The OpenAlex source-type wave (former draft panel d) now sits in Figure 3 with the snapshot tests.

Run:  python figures/scripts/build_fig2_final.py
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

OUT = os.path.join(REPO, "analysis", "02_five_trap_audit", "out")
STEM = os.path.join(REPO, "figures", "final", "Fig2_coverage_sign_flip")
m = S.MINUS
S.apply_qss_style()

# ---------------------------------------------------------------- data
ga = pd.read_csv(f"{OUT}/gradient_accounting_exact_2022_25.csv").query("fe == 'domain'").set_index("component")
lad_all = pd.read_csv(f"{OUT}/estimand_ladder.csv")
lad = lad_all[lad_all.spec.str.startswith("principal") & (lad_all.fe == "domain")].reset_index(drop=True)
sc = pd.read_csv(f"{OUT}/spec_curve_balanced_journals.csv").sort_values("b").reset_index(drop=True)

parts = ["R_repositories", "O_conf_bookseries_unsourced", "J_nonbalanced_exact_minus_alloc", "J_balanced_alloc"]
err = abs(ga.loc[parts, "slope"].sum() - ga.loc["TOTAL", "slope"])
assert err < 1e-9, err
OPEN_INDEX_POSTPRE = lad_all.query("universe.str.startswith('1') and spec == 'post-pre' and fe == 'domain'",
                                   engine="python").b.iloc[0]
assert abs(OPEN_INDEX_POSTPRE - (-2.30)) < 0.005

# ---------------------------------------------------------------- layout (inches)
W, H = S.FULL_W, 5.45
fig = plt.figure(figsize=(W, H))


def axes_in(x, y, w, h):
    return fig.add_axes([x / W, y / H, w / W, h / H])


axA = axes_in(1.05, 3.05, 1.95, 1.95)
axB = axes_in(4.66, 3.05, 1.40, 1.95)
axC = axes_in(0.72, 0.42, 5.02, 1.80)

# ================================================================= a  exact gradient accounting (waterfall)
rows = [
    ("Repositories", "R_repositories", S.ARTEFACT),
    ("Other venues\n(mapped export)", "O_conf_bookseries_unsourced", S.ARTEFACT),
    ("Outside-balanced\nresidual", "J_nonbalanced_exact_minus_alloc", S.ARTEFACT),
    ("7,802 balanced\njournals", "J_balanced_alloc", S.STABLE),
]
total = ga.loc["TOTAL"]
cum = 0.0
ys = np.arange(len(rows) + 1)[::-1]
bh = 0.56
for (lab, key, col), y in zip(rows, ys[:-1]):
    r = ga.loc[key]
    start, end = cum, cum + r.slope
    axA.barh(y, r.slope, left=start, height=bh, color=col, lw=0, zorder=3)
    axA.plot([start + r.lo, start + r.hi], [y, y], color=S.INK, lw=0.7, zorder=4, solid_capstyle="butt")
    txtcol = S.STABLE_TXT if r.slope > 0 else S.ARTEFACT_TXT
    axA.text(1.45, y, S.fmt(r.slope), va="center", ha="right", fontsize=S.FS_ANNOT, color=txtcol,
             fontweight="bold")
    axA.plot([end, end], [y - bh / 2, y - 1 + bh / 2], color=S.GREY, lw=0.5, ls=(0, (1.5, 1.5)), zorder=2)
    cum = end
yT = ys[-1]
axA.barh(yT, total.slope, left=0, height=bh, color=S.INK, lw=0, zorder=3)
axA.plot([total.lo, total.hi], [yT, yT], color=S.INK, lw=0.7, zorder=4, solid_capstyle="butt")
axA.plot([max(total.lo, total.slope), min(total.hi, 0)], [yT, yT], color="white", lw=0.7, zorder=4,
         solid_capstyle="butt")
axA.text(1.45, yT, S.fmt(total.slope), va="center", ha="right", fontsize=S.FS_ANNOT, color=S.INK,
         fontweight="bold")
axA.text(1.45, len(rows) + 0.55, "Slope", va="center", ha="right", fontsize=S.FS_ANNOT, color=S.INK2)
axA.axvline(0, color=S.INK, lw=0.6, zorder=5)
axA.set_yticks(ys)
axA.set_yticklabels([r[0] for r in rows] + ["All-venue slope"])
axA.get_yticklabels()[-1].set_fontweight("bold")
axA.set_ylim(-0.6, len(rows) + 0.8)
axA.set_xlim(-5.7, 1.5)
axA.set_xticks([-4, -2, 0])
axA.set_xticklabels([f"{m}4", f"{m}2", "0"])
axA.set_xlabel(f"Contribution to 2022{S.EN}25 slope\n(pp/yr per s.d. of physical deployment)")
S.clean_ax(axA, grid="x", left=False)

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
    axB.text(1.24, y, S.fmt(r.b), va="center", ha="right", fontsize=S.FS_ANNOT, color=tc,
             fontweight="bold" if i in (0, 5) else "normal", transform=axB.get_yaxis_transform())
axB.axvline(0, color=S.INK, lw=0.6, zorder=2)
axB.set_yticks(yb)
axB.set_yticklabels([f"{a}\n{b}" for a, b in lab_b], linespacing=1.05)
for i, t in enumerate(axB.get_yticklabels()):
    if i in (0, 5):
        t.set_fontweight("bold")
axB.text(1.24, len(lad) - 0.2, "Slope", va="center", ha="right", fontsize=S.FS_ANNOT, color=S.INK2,
         transform=axB.get_yaxis_transform())
axB.set_ylim(-0.6, len(lad) - 0.0)
axB.set_xlim(-3.4, 1.7)
axB.set_xticks([-3, -2, -1, 0, 1])
axB.set_xticklabels([f"{m}3", f"{m}2", f"{m}1", "0", "1"])
axB.set_xlabel("Log-growth pp/year per SD,\n" + f"2022{S.EN}25 (95% HC3 CI)")
S.clean_ax(axB, grid="x", left=False)

# ================================================================= c  72-specification curve (horizontal)
n = len(sc)
xx = np.arange(1, n + 1)
sigpos = (sc.lo > 0).values
for flag, col, z, lw in ((False, S.GREY_LT, 2, 0.9), (True, S.STABLE, 3, 1.0)):
    sel = sigpos == flag
    axC.vlines(xx[sel], sc.lo[sel], sc.hi[sel], color=col, lw=lw, zorder=z)
axC.plot(xx[~sigpos], sc.b[~sigpos], "o", ms=2.6, mfc=S.INK, mec="none", zorder=4)
axC.plot(xx[sigpos], sc.b[sigpos], "^", ms=4, mfc=S.STABLE, mec=S.INK, mew=.35, zorder=4)
med = sc.b.median()
axC.axhline(0, color=S.INK, lw=0.6, zorder=1)
axC.axhline(OPEN_INDEX_POSTPRE, color=S.GREY, lw=.65, ls=(0, (3, 2)), zorder=1)
axC.axhline(med, color=S.STABLE, lw=0.8, ls=(0, (1, 1.5)), zorder=1)
axC.text(n + 1.6, OPEN_INDEX_POSTPRE, f"Open index\n{S.fmt(OPEN_INDEX_POSTPRE)}\n(subfield)", ha="left", va="center",
         fontsize=S.FS_ANNOT, color=S.INK2, linespacing=1.1)
axC.text(n + 1.6, med, f"Median\n{S.fmt(med)}", ha="left", va="center", fontsize=S.FS_ANNOT,
         color=S.STABLE_TXT, fontweight="bold", linespacing=1.1)
summary = (f"{(sc.b > 0).mean():.0%} of estimates positive; {sigpos.mean():.0%} significantly positive\n"
           f"{(sc.hi < 0).mean():.0%} significantly negative; lowest lower 95% bound {S.fmt(sc.lo.min())}")
axC.text(1, 3.6, summary, ha="left", va="top", fontsize=S.FS_ANNOT, color=S.INK, linespacing=1.2)
axC.text(1, -1.6, "Triangles: 95% HC3 CI excludes zero",
         ha="left", va="center", fontsize=S.FS_ANNOT, color=S.INK2)
axC.set_xlim(0, n + 1)
axC.set_xticks([1, 18, 36, 54, 72])
axC.set_xlabel("Specification, ranked by estimate")
axC.set_ylim(-2.75, 3.7)
axC.set_yticks([-2, -1, 0, 1, 2, 3])
axC.set_yticklabels([f"{m}2", f"{m}1", "0", "1", "2", "3"])
axC.set_ylabel("Post" + m + "pre log-growth pp/year/SD\n(95% HC3 CI)")
S.clean_ax(axC, grid="y")

# ---------------------------------------------------------------- panel letters + titles
fig.canvas.draw()
S.panel_letter(fig, axA, "a", "Exact gradient accounting, 2022" + S.EN + "25")
S.panel_letter(fig, axB, "b", "Same specification, six universes")
S.panel_letter(fig, axC, "c", "72 specifications across 3,322–15,550 journals")

paths = S.save(fig, STEM, formats=("png", "pdf", "eps"))
print("\n".join(paths))
S.audit_pdf(STEM + ".pdf", S.FULL_W)
print(f"decomposition error = {err:.1e}; spec median {med:.2f}; min lo {sc.lo.min():.2f}")
