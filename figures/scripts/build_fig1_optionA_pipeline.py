"""
Figure 1, design option A: horizontal five-stage measurement pipeline.
Each column = one stage of an AI-era bibliometric study; rows = trap entering there, the empirical
false signal it produced, and the diagnostic that catches it. QSS full width 6.5 in, PNG 300 dpi + PDF.

Run:  .venv/bin/python figures/scripts/build_fig1_optionA_pipeline.py
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.abspath(os.path.join(HERE, "..", ".."))
sys.path.insert(0, os.path.join(REPO, "figures"))
sys.path.insert(0, HERE)
import qss_art_style as S  # noqa: E402
from fig1_content import STAGES, SCORECARD  # noqa: E402

STEM = os.path.join(REPO, "figures", "drafts", "Fig1_optionA_pipeline")
S.apply_qss_style()

W, H = S.FULL_W, 3.56
cv = S.Canvas(W, H)

LM = 0.30           # left column for rotated row labels
RM = 0.06
GAP = 0.13
N = len(STAGES)
CW = (W - LM - RM - GAP * (N - 1)) / N
PAD = 0.06

# row geometry (bottom y, height)
R_STAGE = (3.06, 0.44)
R_TRAP = (2.48, 0.44)
R_SIGNAL = (1.52, 0.82)
R_FIX = (0.56, 0.80)
R_BAR = (0.08, 0.34)


def col_x(i):
    return LM + i * (CW + GAP)


# ---------------------------------------------------------------- rotated row labels
for (y, h), lab, col in ((R_STAGE, "Stage", S.INK2), (R_TRAP, "Trap", S.ARTEFACT_TXT),
                         (R_SIGNAL, "False signal", S.ARTEFACT_TXT), (R_FIX, "Diagnostic", S.STABLE_TXT)):
    cv.ax.text(LM / 2 - 0.02, y + h / 2, lab, rotation=90, ha="center", va="center",
               fontsize=S.FS_ANNOT, color=col, fontweight="bold")

for i, st in enumerate(STAGES):
    x = col_x(i)
    cx = x + CW / 2

    # stage box (pipeline)
    y, h = R_STAGE
    cv.box(x, y, CW, h, fc=S.INK, ec=S.INK, lw=0.6, r=0.04)
    cv.text(x + PAD, y + h - PAD + 0.005, f"{i + 1}", size=S.FS_ANNOT, color="#BDBDBD", weight="bold",
            within=(x, y, x + CW, y + h), pad=0.03)
    cv.text(cx + 0.04, y + h / 2, S.wrap(st["stage"], 12), size=S.FS_LABEL, color="white", weight="bold",
            ha="center", va="center", within=(x, y, x + CW, y + h), pad=0.03)
    if i < N - 1:
        cv.arrow(x + CW + 0.015, y + h / 2, x + CW + GAP - 0.015, y + h / 2, color=S.INK, lw=0.9, ms=6)

    # connector stage -> trap
    cv.line([cx, cx], [R_TRAP[0] + R_TRAP[1], R_STAGE[0]], color=S.GREY, lw=0.6)

    # trap box
    y, h = R_TRAP
    cv.box(x, y, CW, h, fc=S.ARTEFACT_TINT, ec=S.ARTEFACT, lw=0.7, r=0.04)
    cv.text(x + PAD, y + h / 2, st["trap_id"], size=S.FS_LABEL, color=S.ARTEFACT_TXT, weight="bold",
            va="center", within=(x, y, x + CW, y + h), pad=0.03)
    cv.text(x + PAD + 0.22, y + h / 2, st["trap"], size=S.FS_ANNOT, color=S.ARTEFACT_TXT, va="center",
            within=(x, y, x + CW, y + h), pad=0.03, ls=1.1)

    # connector trap -> signal
    cv.line([cx, cx], [R_SIGNAL[0] + R_SIGNAL[1], R_TRAP[0]], color=S.GREY, lw=0.6)

    # false-signal box
    y, h = R_SIGNAL
    cv.box(x, y, CW, h, fc="white", ec=S.ARTEFACT, lw=0.7, r=0.04)
    cv.text(cx, y + h - PAD, st["hero"], size=S.FS_LETTER, color=S.ARTEFACT_TXT, weight="bold",
            ha="center", within=(x, y, x + CW, y + h), pad=0.03)
    cv.text(cx, y + h - PAD - 0.20, S.wrap(st["what"], 20), size=S.FS_ANNOT, color=S.INK2, ha="center",
            within=(x, y, x + CW, y + h), pad=0.03, ls=1.2)

    # arrow signal -> fix
    cv.arrow(cx, R_SIGNAL[0] - 0.01, cx, R_FIX[0] + R_FIX[1] + 0.01, color=S.STABLE, lw=0.9, ms=6)

    # diagnostic box
    y, h = R_FIX
    cv.box(x, y, CW, h, fc=S.STABLE_TINT, ec=S.STABLE, lw=0.7, r=0.04)
    cv.text(x + PAD, y + h - PAD, st["diag"], size=S.FS_ANNOT, color=S.STABLE_TXT, weight="bold",
            within=(x, y, x + CW, y + h), pad=0.03)
    cv.text(x + PAD, y + h - PAD - 0.15, S.wrap(st["fix"], 20), size=S.FS_ANNOT, color=S.INK,
            within=(x, y, x + CW, y + h), pad=0.03, ls=1.2)

    # connector fix -> stress-test bar
    cv.line([cx, cx], [R_BAR[0] + R_BAR[1], R_FIX[0]], color=S.STABLE, lw=0.6)

# ---------------------------------------------------------------- stress-test bar
y, h = R_BAR
x0, x1 = LM, W - RM
cv.box(x0, y, x1 - x0, h, fc="white", ec=S.STABLE, lw=0.9, r=0.04)
sc = SCORECARD
cv.text((x0 + x1) / 2, y + h / 2,
        f"Five-Trap Stress Test:  {sc['n_diag']} pre-declared diagnostics,  "
        f"{sc['n_fail']} flag a trap,  {sc['n_pass']} negative controls and replications pass",
        size=S.FS_LABEL, color=S.STABLE_TXT, weight="bold", ha="center", va="center",
        within=(x0, y, x1, y + h), pad=0.03)

bad = cv.check_containment()
print("containment:", "OK" if not bad else bad)
paths = S.save(cv.fig, STEM)
print("\n".join(paths))
S.audit_pdf(STEM + ".pdf", S.FULL_W)
