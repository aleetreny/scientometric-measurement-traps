import os
"""Exploratory figures for the Paper 2 audit (not publication-final). Palette: reference categorical slots 1-3 + gray."""
import json, os
import numpy as np, pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "..", "out"); FIG = os.path.join(HERE, "..", "figs"); CACHE = os.path.join(HERE, "..", "cache")
BLUE, ORANGE, AQUA, GRAY, INK, INK2 = "#257de0", "#f47230", "#00b894", "#9c9c9c", "#191919", "#666666"
plt.rcParams.update({"font.size": 8, "axes.spines.top": False, "axes.spines.right": False, "axes.edgecolor": INK2,
                     "axes.labelcolor": INK, "xtick.color": INK2, "ytick.color": INK2, "font.family": "DejaVu Sans"})

# ---- Fig A: gradient accounting (exact 2022-25) ------------------------------------------------------
E = pd.read_csv(f"{OUT}/gradient_accounting_exact_2022_25.csv")
E = E[E.fe == "domain"].set_index("component")
order = ["R_repositories", "O_conf_bookseries_unsourced", "J_nonbalanced_exact_minus_alloc", "J_balanced_alloc", "TOTAL"]
lab = {"R_repositories": "Repositories", "O_conf_bookseries_unsourced": "Conference, book series,\nunsourced",
       "J_nonbalanced_exact_minus_alloc": "Journals outside\nbalanced panel", "J_balanced_alloc": "7,802 balanced\njournals",
       "TOTAL": "All-venue total"}
L = pd.read_csv(f"{OUT}/estimand_ladder.csv")
L = L[(L.fe == "domain") & (L.spec.str.startswith("principal"))].set_index("universe")
fig, ax = plt.subplots(1, 2, figsize=(7.6, 3.0), gridspec_kw={"width_ratios": [1.05, 1]})
y = np.arange(len(order))[::-1]
for yi, k in zip(y, order):
    r = E.loc[k]; c = INK if k == "TOTAL" else (ORANGE if r.slope < 0 else BLUE)
    ax[0].barh(yi, r.slope, color=c, height=0.55)
    ax[0].plot([r.lo, r.hi], [yi, yi], color=INK2, lw=1)
    ax[0].text(r.hi + 0.1 if r.slope > 0 else r.lo - 0.1, yi, f"{r.slope:+.2f}", va="center", ha="left" if r.slope > 0 else "right", color=INK, fontsize=7)
ax[0].set_yticks(y, [lab[k] for k in order]); ax[0].axvline(0, color=INK2, lw=0.6)
ax[0].set_xlabel("Contribution to 2022–25 slope on z(physical)\n(pp/yr per s.d., domain FE, HC3 95% CI)")
ax[0].set_title("a  Exact gradient accounting", loc="left", fontsize=8.5, fontweight="bold")
ax[0].set_xlim(-6.0, 2.8)
uni = L.index.tolist()[::-1]
yy = np.arange(len(uni))
for yi, u in zip(yy, uni):
    r = L.loc[u]; c = ORANGE if r.b < 0 else BLUE
    ax[1].plot([r.lo, r.hi], [yi, yi], color=c, lw=1.5); ax[1].plot(r.b, yi, "o", color=c, ms=5, mec="white", mew=1)
ax[1].set_yticks(yy, [u.split(" ", 1)[1].replace(" (", "\n(") for u in uni], fontsize=7)
ax[1].axvline(0, color=INK2, lw=0.6)
ax[1].set_xlabel("Slope on z(physical), principal spec\n(domain FE, HC3 95% CI)")
ax[1].set_title("b  Same spec, cleaner universes", loc="left", fontsize=8.5, fontweight="bold")
fig.tight_layout(); fig.savefig(f"{FIG}/figA_sign_flip_forensics.png", dpi=300); plt.close(fig)

# ---- Fig B: OpenAlex snapshot/corpus drift --------------------------------------------------------------
core = {int(g["id"]): g["count"] for g in json.load(open(f"{CACHE}/mcp/year_core.json"))["groups"]}
allc = {int(g["id"]): g["count"] for g in json.load(open(f"{CACHE}/mcp/year_allcorpora_pulled.json"))["groups"]}
st = pd.DataFrame(json.load(open(f"{CACHE}/mcp/year_sourcetype.json"))["rows"], columns=["year", "type", "n", "doi", "abs"])
st.year = st.year.astype(int)
fig, ax = plt.subplots(1, 2, figsize=(7.2, 2.6))
yrs = list(range(2015, 2027))
ax[0].plot(yrs, [core[y] / 1e6 for y in yrs], color=BLUE, lw=2, label="core corpus (API default)")
ax[0].plot(yrs, [allc[y] / 1e6 for y in yrs], color=ORANGE, lw=2, label="all corpora + pulled")
ax[0].set_ylabel("Works (millions)"); ax[0].legend(frameon=False, fontsize=7)
ax[0].set_title("a  Same filter, two OpenAlex views", loc="left", fontsize=8.5, fontweight="bold")
for tt, c in [("journal", BLUE), ("repository", ORANGE), ("conference", AQUA)]:
    s = st[st.type == tt].set_index("year").n
    ax[1].plot(s.index, s / s.loc[2019], color=c, lw=2, label=tt)
ax[1].axhline(1, color=GRAY, lw=0.6); ax[1].set_ylabel("Index (2019 = 1)"); ax[1].legend(frameon=False, fontsize=7)
ax[1].set_title("b  Growth by source type (core corpus)", loc="left", fontsize=8.5, fontweight="bold")
fig.tight_layout(); fig.savefig(f"{FIG}/figB_openalex_corpus_and_sourcetype_drift.png", dpi=300); plt.close(fig)

# ---- Fig C: right-censoring -------------------------------------------------------------------------------
A = pd.read_csv(f"{OUT}/censoring_ctgov_by_start_year.csv")
C = pd.read_csv(f"{OUT}/censoring_pubmed_received_completeness.csv")
fig, ax = plt.subplots(1, 2, figsize=(7.2, 2.6))
ax[0].plot(A.start_year, A.completed_only_median, color=ORANGE, lw=2, marker="o", ms=4, label="completed trials only")
ax[0].plot(A.start_year, A.km_median, color=BLUE, lw=2, marker="o", ms=4, label="Kaplan–Meier (ongoing censored)")
ax[0].set_xlabel("Trial start year"); ax[0].set_ylabel("Median start→primary completion (days)")
ax[0].legend(frameon=False, fontsize=7); ax[0].set_ylim(0, 800)
ax[0].set_title("a  ClinicalTrials.gov: censoring fakes a speed-up", loc="left", fontsize=8.5, fontweight="bold")
ax[1].plot(C.months_before_snapshot, 100 * C.share_of_eventual_records_visible, color=BLUE, lw=2, marker="o", ms=4)
ax[1].axhline(95, color=GRAY, lw=0.6, ls="--"); ax[1].text(25, 90, "95% completeness", color=INK2, fontsize=7)
ax[1].set_xlabel("Months between receipt and snapshot"); ax[1].set_ylabel("% of eventual records visible")
ax[1].set_title("b  PubMed received-date series completeness", loc="left", fontsize=8.5, fontweight="bold")
fig.tight_layout(); fig.savefig(f"{FIG}/figC_right_censoring.png", dpi=300); plt.close(fig)
print("figs written")

# ---- Fig D: PubMed query-syntax and denominator traps ------------------------------------------------
if os.path.exists(f"{OUT}/stress_rct_tiab_vs_pt.csv"):
    R = pd.read_csv(f"{OUT}/stress_rct_tiab_vs_pt.csv", index_col=0)
    Dn = pd.read_csv(f"{OUT}/stress_denominators.csv", index_col=0)
    S = pd.read_csv(f"{OUT}/stress_dataset_surges_openalex_vs_pubmed.csv")
    fig, ax = plt.subplots(1, 3, figsize=(7.6, 2.6))
    for col, c, lb in [("rct_pt", BLUE, "RCT [pt] (indexed)"), ("rct_tiab_phrase", ORANGE, "\"randomized controlled trial\" [tiab]")]:
        ax[0].plot(R.index, R[col] / R.loc[2016, col], color=c, lw=2, label=lb)
    ax[0].axhline(1, color=GRAY, lw=0.6); ax[0].set_ylabel("Index (2016 = 1)"); ax[0].legend(frameon=False, fontsize=6.5)
    ax[0].set_title("a  Two 'RCT counts'", loc="left", fontsize=8.5, fontweight="bold")
    ax[1].plot(R.index, 100 * R.phrase_recall_of_pt, color=ORANGE, lw=2, marker="o", ms=3)
    ax[1].set_ylabel("% of [pt] RCTs matched by phrase"); ax[1].set_ylim(0, 45)
    ax[1].set_title("b  Recall drifts upward", loc="left", fontsize=8.5, fontweight="bold")
    d = S[(S.window == "2022->2025") & (S.series != "delve")].set_index("series")
    x = np.arange(len(d)); w = 0.2
    for i, (col, c, lb) in enumerate([("oa_count_fold", BLUE, "OpenAlex count"), ("pubmed_dp_count_fold", AQUA, "PubMed count"),
                                       ("oa_share_fold", ORANGE, "OpenAlex share"), ("pubmed_share_fold", GRAY, "PubMed share")]):
        ax[2].bar(x + (i - 1.5) * w, d[col], width=w * 0.9, color=c, label=lb)
    ax[2].set_xticks(x, [s.upper() for s in d.index], fontsize=7); ax[2].set_ylabel("Fold change 2022→25")
    ax[2].set_ylim(0, 6.2); ax[2].legend(frameon=False, fontsize=6, ncol=2); ax[2].set_title("c  Counts agree, shares don't", loc="left", fontsize=8.5, fontweight="bold")
    fig.tight_layout(); fig.savefig(f"{FIG}/figD_pubmed_query_and_denominator_traps.png", dpi=300); plt.close(fig)
    print("figD written")

# ---- Fig E: spec curve + SciNet proxy vs registry ------------------------------------------------------
SC = pd.read_csv(f"{OUT}/spec_curve_balanced_journals.csv").sort_values("b").reset_index(drop=True)
Dp = pd.read_csv(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "01_balanced_panel", "scinet_vs_ctgov_clinical_clock.csv"))
fig, ax = plt.subplots(1, 2, figsize=(7.6, 2.7))
x = np.arange(len(SC))
ax[0].vlines(x, SC.lo, SC.hi, color=GRAY, lw=0.8)
ax[0].plot(x, SC.b, "o", color=BLUE, ms=3)
ax[0].axhline(0, color=INK2, lw=0.6); ax[0].axhline(-2.30, color=ORANGE, lw=1.2, ls="--")
ax[0].text(1, -2.15, "all-venue post−pre = −2.30", color=ORANGE, fontsize=7)
ax[0].set_xlabel("72 balanced-panel specifications (sorted)"); ax[0].set_ylabel("post−pre slope on z(physical)")
ax[0].set_title("a  Specification curve", loc="left", fontsize=8.5, fontweight="bold")
ax[1].loglog(Dp.km_median_days, Dp.wait_days, "o", color=BLUE, ms=5, mec="white")
lim = [20, 3000]; ax[1].plot(lim, lim, color=GRAY, lw=0.8, ls="--"); ax[1].text(250, 400, "1:1", color=INK2, fontsize=7)
ax[1].set_xlim(*lim); ax[1].set_ylim(*lim)
ax[1].set_xlabel("Registry KM median trial duration (days)"); ax[1].set_ylabel("SciNet LLM wait per paper (days)")
ax[1].set_title("b  LLM proxy vs registry clock (16 subfields)", loc="left", fontsize=8.5, fontweight="bold")
fig.tight_layout(); fig.savefig(f"{FIG}/figE_speccurve_and_proxy.png", dpi=300); plt.close(fig)
print("figE written")

# ---- Fig F: monthly [pt] indexing lag -------------------------------------------------------------------
if os.path.exists(f"{OUT}/stress_monthly_pt_indexing_lag.csv"):
    MM = pd.read_csv(f"{OUT}/stress_monthly_pt_indexing_lag.csv")
    xm = pd.to_datetime(MM.ym)
    fig, ax = plt.subplots(figsize=(4.2, 2.6))
    ax.plot(xm, 100 * MM.pt_completeness_broad, color=BLUE, lw=2, label="RCT [pt] among broad-[tiab] RCTs")
    ax.plot(xm, 100 * MM.medline_share, color=ORANGE, lw=2, label="MEDLINE-indexed share of all records")
    ax.set_ylim(0, 70); ax.set_ylabel("%"); ax.legend(frameon=False, fontsize=6.5, loc="lower left")
    ax.set_title("Indexing lag at the right edge (Entrez month)", loc="left", fontsize=8.5, fontweight="bold")
    fig.autofmt_xdate(); fig.tight_layout(); fig.savefig(f"{FIG}/figF_monthly_pt_indexing_lag.png", dpi=300); plt.close(fig)
    print("figF written")
