"""
Figure 1 (final, approved option B): two-track matrix, naive workflow vs stress-tested workflow.
Top track: a standard open-index AI-era study manufactures a false signal at every stage.
Middle row: the trap gate (Five-Trap Stress Test diagnostics) at that stage.
Bottom track: the stress-tested design, with the corrected estimate; genuine signals pass.
QSS full width 6.5 in, PNG 300 dpi + PDF.

Run:  .venv/bin/python figures/scripts/build_fig1_final.py
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.abspath(os.path.join(HERE, "..", ".."))
sys.path.insert(0, os.path.join(REPO, "figures"))
sys.path.insert(0, HERE)
import qss_art_style as S  # noqa: E402
from fig1_content import STAGES, SCORECARD  # noqa: E402

STEM = os.path.join(REPO, "figures", "final", "Fig1_five_traps_matrix")
S.apply_qss_style()

W, H = S.FULL_W, 2.80
cv = S.Canvas(W, H)

LM, RM = 0.30, 0.06
OW, GO, GAP = 1.10, 0.15, 0.12
N = len(STAGES)
CW = (W - LM - RM - OW - GO - GAP * (N - 1)) / N
PAD = 0.05

R_HEAD = (2.44, 0.32)
R_NAIVE = (1.56, 0.78)
R_GATE = (0.98, 0.42)
R_TEST = (0.06, 0.78)
OX = W - RM - OW


def col_x(i):
    return LM + i * (CW + GAP)


# ---------------------------------------------------------------- track labels (rotated)
for (y, h), lab, col in ((R_NAIVE, "Naive", S.ARTEFACT_TXT), (R_GATE, "Gate", S.INK2),
                         (R_TEST, "Stress-tested", S.STABLE_TXT)):
    cv.ax.text(LM / 2 - 0.02, y + h / 2, lab, rotation=90, ha="center", va="center",
               fontsize=S.FS_ANNOT, color=col, fontweight="bold")

for i, st in enumerate(STAGES):
    x = col_x(i)
    cx = x + CW / 2
    # stage header
    y, h = R_HEAD
    cv.text(cx, y + h / 2, S.wrap(f"{i + 1}  {st['stage']}", 14), size=S.FS_ANNOT, color=S.INK, weight="bold",
            ha="center", va="center", within=(x, y, x + CW, y + h), pad=0.0, ls=1.05)
    cv.line([x, x + CW], [y - 0.02, y - 0.02], color=S.INK, lw=0.8)

    # naive box
    y, h = R_NAIVE
    cv.box(x, y, CW, h, fc=S.ARTEFACT_TINT, ec=S.ARTEFACT, lw=0.7, r=0.04)
    cv.text(x + PAD, y + h - PAD, S.wrap(st["naive_do"], 16), size=S.FS_ANNOT, color=S.INK,
            within=(x, y, x + CW, y + h), pad=0.03, ls=1.15)
    cv.text(x + PAD, y + PAD, st["naive_out"], size=S.FS_ANNOT, color=S.ARTEFACT_TXT, weight="bold",
            va="bottom", within=(x, y, x + CW, y + h), pad=0.03)

    # gate chip
    gy, gh = R_GATE
    gx0, gx1 = x + 0.06, x + CW - 0.06
    cv.box(gx0, gy, gx1 - gx0, gh, fc="white", ec=S.INK2, lw=0.6, r=0.04)
    cv.text((gx0 + gx1) / 2, gy + gh - 0.05, f"{st['trap_id']}  {st['diag']}", size=S.FS_ANNOT, color=S.INK,
            weight="bold", ha="center", within=(gx0, gy, gx1, gy + gh), pad=0.02)
    cv.text((gx0 + gx1) / 2, gy + 0.05, st["gate"], size=S.FS_ANNOT, color=S.INK2, ha="center", va="bottom",
            within=(gx0, gy, gx1, gy + gh), pad=0.02)
    cv.arrow(cx, R_NAIVE[0] - 0.01, cx, gy + gh + 0.01, color=S.ARTEFACT, lw=0.9, ms=6)
    cv.arrow(cx, gy - 0.01, cx, R_TEST[0] + R_TEST[1] + 0.01, color=S.STABLE, lw=0.9, ms=6)

    # stress-tested box
    y, h = R_TEST
    cv.box(x, y, CW, h, fc=S.STABLE_TINT, ec=S.STABLE, lw=0.7, r=0.04)
    cv.text(x + PAD, y + h - PAD, S.wrap(st["tested_do"], 16), size=S.FS_ANNOT, color=S.INK,
            within=(x, y, x + CW, y + h), pad=0.03, ls=1.15)
    cv.text(x + PAD, y + PAD, st["tested_out"], size=S.FS_ANNOT, color=S.STABLE_TXT, weight="bold",
            va="bottom", within=(x, y, x + CW, y + h), pad=0.03)

    # horizontal flow arrows within each track
    x_next = x + CW + (GAP if i < N - 1 else GO)
    for (y, h), col in ((R_NAIVE, S.ARTEFACT), (R_TEST, S.STABLE)):
        cv.arrow(x + CW + 0.012, y + h / 2, x_next - 0.012, y + h / 2, color=col, lw=0.9, ms=6)

# ---------------------------------------------------------------- outcome column
sc = SCORECARD
y, h = R_HEAD
cv.text(OX + OW / 2, y + h / 2, "Outcome", size=S.FS_ANNOT, color=S.INK, weight="bold", ha="center",
        va="center", within=(OX, y, OX + OW, y + h), pad=0.0)
cv.line([OX, OX + OW], [y - 0.02, y - 0.02], color=S.INK, lw=0.8)

y, h = R_NAIVE
cv.box(OX, y, OW, h, fc=S.ARTEFACT, ec=S.ARTEFACT, lw=0.7, r=0.04)
cv.text(OX + PAD, y + h - PAD, "A manufactured\nAI era", size=S.FS_LABEL, color="white", weight="bold",
        within=(OX, y, OX + OW, y + h), pad=0.03, ls=1.1)
cv.text(OX + PAD, y + PAD, "5 of 5 stages\nproduce a false signal", size=S.FS_ANNOT, color="white", va="bottom",
        within=(OX, y, OX + OW, y + h), pad=0.03, ls=1.1)

y, h = R_GATE
cv.text(OX + PAD, y + h / 2, f"{sc['n_diag']} diagnostics,\npre-declared\nthresholds", size=S.FS_ANNOT,
        color=S.INK2, va="center", within=(OX, y, OX + OW, y + h), pad=0.0, ls=1.1)

y, h = R_TEST
cv.box(OX, y, OW, h, fc=S.STABLE, ec=S.STABLE, lw=0.7, r=0.04)
cv.text(OX + PAD, y + h - PAD, f"{sc['n_fail']} traps caught", size=S.FS_LABEL, color="white", weight="bold",
        within=(OX, y, OX + OW, y + h), pad=0.03)
cv.text(OX + PAD, y + PAD, f"{sc['n_pass']} checks pass;\ncount surges and\n‘delve’ drop replicate",
        size=S.FS_ANNOT, color="white", va="bottom", within=(OX, y, OX + OW, y + h), pad=0.03, ls=1.1)

bad = cv.check_containment()
print("containment:", "OK" if not bad else bad)
paths = S.save(cv.fig, STEM, formats=("png", "pdf", "eps"))
print("\n".join(paths))
S.audit_pdf(STEM + ".pdf", S.FULL_W)
