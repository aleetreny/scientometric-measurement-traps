"""Figure 1. Five measurement comparisons and the scorecard tally."""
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

W, H = S.FULL_W, 3.12
cv = S.Canvas(W, H)

LM, RM, GAP = 0.93, 0.06, 0.09
N = len(STAGES)
CW = (W - LM - RM - GAP * (N - 1)) / N
PAD = 0.05

R_HEAD = (2.77, 0.32)
R_NAIVE = (1.86, 0.81)
R_GATE = (1.24, 0.45)
R_TEST = (0.30, 0.81)



def col_x(i):
    return LM + i * (CW + GAP)


# Set the three common row labels horizontally.
for (y, h), label, color in ((R_NAIVE, "First\nmeasurement", S.ARTEFACT_TXT),
                             (R_GATE, "Check", S.INK2),
                             (R_TEST, "Second\nmeasurement", S.STABLE_TXT)):
    cv.text(0.03, y + h / 2, label, size=8.5, color=color, weight="bold", va="center",
            within=(0, y, LM, y + h), pad=0.0)

for i, st in enumerate(STAGES):
    x = col_x(i)
    cx = x + CW / 2
    # stage header
    y, h = R_HEAD
    cv.text(cx, y + h / 2, S.wrap(st['stage'], 14), size=8.5, color=S.INK, weight="bold",
            ha="center", va="center", within=(x, y, x + CW, y + h), pad=0.0, ls=1.05)
    cv.line([x, x + CW], [y - 0.02, y - 0.02], color=S.INK, lw=0.8)

    # first measurement
    y, h = R_NAIVE
    cv.box(x, y, CW, h, fc=S.ARTEFACT_TINT, ec=S.ARTEFACT, lw=0.7, r=0.04)
    cv.text(x + PAD, y + h - PAD, st["naive_do"], size=8.5, color=S.INK,
            within=(x, y, x + CW, y + h), pad=0.03, ls=1.15)
    cv.text(x + PAD, y + PAD, st["naive_out"], size=8.5, color=S.ARTEFACT_TXT, weight="bold",
            va="bottom", within=(x, y, x + CW, y + h), pad=0.03)

    # gate chip
    gy, gh = R_GATE
    gx0, gx1 = x + 0.06, x + CW - 0.06
    cv.box(gx0, gy, gx1 - gx0, gh, fc="white", ec=S.INK2, lw=0.6, r=0.04)
    cv.text((gx0 + gx1) / 2, gy + gh - 0.05, f"{st['trap_id']}  {st['diag']}", size=8.5, color=S.INK,
            weight="bold", ha="center", within=(gx0, gy, gx1, gy + gh), pad=0.02)
    cv.text((gx0 + gx1) / 2, gy + 0.05, st["gate"], size=8.5, color=S.INK2, ha="center", va="bottom",
            within=(gx0, gy, gx1, gy + gh), pad=0.02)

    # second measurement
    y, h = R_TEST
    cv.box(x, y, CW, h, fc=S.STABLE_TINT, ec=S.STABLE, lw=0.7, r=0.04)
    cv.text(x + PAD, y + h - PAD, st["tested_do"], size=8.5, color=S.INK,
            within=(x, y, x + CW, y + h), pad=0.03, ls=1.15)
    cv.text(x + PAD, y + PAD, st["tested_out"], size=8.5, color=S.STABLE_TXT, weight="bold",
            va="bottom", within=(x, y, x + CW, y + h), pad=0.03)

sc = SCORECARD
assert (sc["n_diag"], sc["n_fail"], sc["n_pass"]) == (19, 16, 3)
cv.text(W / 2, 0.14, f"{sc['n_fail']} of {sc['n_diag']} evaluations missed their thresholds",
        size=9, color=S.INK, weight="bold", ha="center", va="center")

bad = cv.check_containment()
assert not bad, bad
print("containment: OK")
paths = S.save(cv.fig, STEM, formats=("png", "pdf", "eps"))
print("\n".join(paths))
S.audit_pdf(STEM + ".pdf", S.FULL_W)
