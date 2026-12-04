"""Exploratory (non-production) figure: yearly physical-deployment slopes, domain FE, 95% CI, three OpenAlex universes."""
import pandas as pd, matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
E = pd.read_csv("es_yearly_slopes.csv"); B = pd.read_csv("balanced_journal_yearly_slopes.csv"); N = pd.read_csv("core_vs_noncore_yearly_slopes.csv")
fig, ax = plt.subplots(1, 2, figsize=(11, 4), sharey=True)
series = [("All-venue (52.9M works)", E[(E.panel == "allv") & (E.fe == "domain")], "#c0392b"),
          ("CWTS-core journal articles", E[(E.panel == "core") & (E.fe == "domain")], "#2c3e50"),
          ("Balanced journals (n=7,802, journal-level)", B[(B["sample"] == "balanced_min50_stable3x") & (B.fe == "dom")], "#27ae60")]
for i, (lab, d, col) in enumerate(series):
    x = range(len(d)); off = (i - 1) * 0.18
    ax[0].errorbar([k + off for k in x], d.b, yerr=[d.b - d.lo, d.hi - d.b], fmt="o", color=col, label=lab, capsize=2, ms=4)
ax[0].set_xticks(range(10)); ax[0].set_xticklabels([y.replace("->", "–")[2:] if False else y[-4:] for y in E.year.unique()], rotation=0, fontsize=8)
ax[0].axhline(0, color="grey", lw=0.6); ax[0].axvspan(3.5, 6.5, color="#f5cba7", alpha=0.3, label="COVID years"); ax[0].axvline(6.5, color="k", ls="--", lw=0.7)
ax[0].set_ylabel("Slope of annual log growth on z(physical deployment)\n(log points per SD, domain FE, HC3 95% CI)"); ax[0].legend(fontsize=7, loc="lower left")
ax[0].set_title("a  Year-by-year slope (growth from previous year)", fontsize=9, loc="left")
for lab, col in [("all-venue", "#c0392b"), ("CWTS-core articles", "#2c3e50"), ("non-core remainder", "#e67e22")]:
    d = N[(N.component == lab) & (~N.year.str.startswith("post"))]
    ax[1].plot(range(10), d.b, "o-", color=col, label=lab, ms=4)
ax[1].axhline(0, color="grey", lw=0.6); ax[1].axvline(6.5, color="k", ls="--", lw=0.7)
ax[1].set_xticks(range(10)); ax[1].set_xticklabels([y[-4:] for y in E.year.unique()], fontsize=8); ax[1].legend(fontsize=7)
ax[1].set_title("b  All-venue slope decomposed: core vs non-core components", fontsize=9, loc="left")
plt.tight_layout(); plt.savefig("fig_event_studies_exploratory.png", dpi=160)
print("saved")
