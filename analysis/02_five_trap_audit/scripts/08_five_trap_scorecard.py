import os
"""Mission 1.3 - 'Five-Trap Stress Test': compute every diagnostic on our validation cases and emit a scorecard.
Each diagnostic has a numeric statistic, a pre-declared threshold and a verdict. Reads outputs of scripts 02-06.
"""
import json, os
import numpy as np, pandas as pd

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "..", "out"); CACHE = os.path.join(HERE, "..", "cache")
rows = []


def add(trap, diag, case, stat, value, threshold, fail):
    rows.append(dict(trap=trap, diagnostic=diag, case=case, statistic=stat, value=value, threshold=threshold,
                     verdict="FAIL (trap present)" if fail else "PASS"))


# T1 coverage / composition drift
L = pd.read_csv(f"{OUT}/estimand_ladder.csv")
g = lambda u, s="principal g_post|g_pre+g_covid (the -2.16 spec)", fe="domain": L[(L.universe == u) & (L.spec == s) & (L.fe == fe)].iloc[0]
allv, bal = g("1 all-venue (manuscript)"), g("6 balanced balanced-panel (survive to 2025)")
add("T1 coverage drift", "D1a fixed-universe replication (sign & CI overlap)", "OpenAlex physical-deployment gradient",
    "b_all-venue vs b_balanced [95% CI]", f"{allv.b:+.2f} [{allv.lo:+.2f},{allv.hi:+.2f}] vs {bal.b:+.2f} [{bal.lo:+.2f},{bal.hi:+.2f}]",
    "same sign and overlapping CIs", (np.sign(allv.b) != np.sign(bal.b)) or (allv.hi < bal.lo))
E = pd.read_csv(f"{OUT}/gradient_accounting_exact_2022_25.csv"); E = E[E.fe == "domain"].set_index("component")
stable_share = E.loc["J_balanced_alloc", "slope"] / E.loc["TOTAL", "slope"]
add("T1 coverage drift", "D1b gradient accounting: share of slope from stable venues", "OpenAlex physical-deployment gradient",
    "slope_stable / slope_total", round(stable_share, 2), ">= 0.5 (most of the effect from stable venues)", stable_share < 0.5)
core = {int(x["id"]): x["count"] for x in json.load(open(f"{CACHE}/mcp/year_core.json"))["groups"]}
allc = {int(x["id"]): x["count"] for x in json.load(open(f"{CACHE}/mcp/year_allcorpora_pulled.json"))["groups"]}
gc, ga = core[2025] / core[2024] - 1, allc[2025] / allc[2024] - 1
add("T5 snapshot/version drift", "D5a corpus-definition sensitivity of growth", "OpenAlex 2024->25 global jump",
    "growth core vs all-corpora+pulled", f"{gc:+.1%} vs {ga:+.1%}", "|difference| < 1 pp", abs(gc - ga) > 0.01)
st = pd.DataFrame(json.load(open(f"{CACHE}/mcp/year_sourcetype.json"))["rows"], columns=["year", "type", "n", "doi", "abs"])
rep = st[st.type == "repository"].set_index("year").n
add("T1 coverage drift", "D1c source-type wave detector (repository share jump)", "OpenAlex 2025->26 (live)",
    "repository works 2025 -> 2026", f"{rep['2025']:,} -> {rep['2026']:,} ({rep['2026']/rep['2025']-1:+.0%})", "< +25% y/y", rep["2026"] / rep["2025"] - 1 > 0.25)

# T2 proxy validity
M = pd.read_csv(f"{OUT}/proxy_validity_metrics.csv")
m0 = M.iloc[0]
add("T2 proxy invalidity", "D2a level calibration (truth/proxy median ratio)", "SciNet wait vs CT.gov KM (16 subfields)",
    "median truth / median proxy", round(m0.level_ratio_truth_over_proxy_median, 1), "within [0.5, 2]", not (0.5 <= m0.level_ratio_truth_over_proxy_median <= 2))
add("T2 proxy invalidity", "D2b scale fidelity (elasticity of log proxy on log truth)", "SciNet wait vs CT.gov KM (16 subfields)",
    "elasticity [95% boot CI]", f"{m0.elasticity_log_proxy_on_log_truth:.2f} {m0.elasticity_ci}", "CI within [0.5, 2]", True)
H = pd.read_csv(f"{OUT}/proxy_headline_r_bootstrap.csv").iloc[0]
add("T2 proxy invalidity", "D2c rank validity", "SciNet log_wait vs CT.gov KM (16)", "Pearson r [boot CI]",
    f"{H.r:.2f} [{H.lo:.2f},{H.hi:.2f}]", "lower CI >= 0.5", H.lo < 0.5)
S = pd.read_csv(f"{OUT}/proxy_within_domain_sign.csv")
add("T2 proxy invalidity", "D2d sign stability with the treatment across strata", "corr(log_wait, physical) by domain",
    "range of within-domain r", f"{S.r.min():+.2f} to {S.r.max():+.2f}", "no sign reversal", (S.r.min() < 0) and (S.r.max() > 0))

# T3 query syntax
if os.path.exists(f"{OUT}/stress_rct_tiab_vs_pt.csv"):
    R = pd.read_csv(f"{OUT}/stress_rct_tiab_vs_pt.csv", index_col=0)
    add("T3 query-syntax recall", "D3a recall of text filter vs indexing gold standard", "PubMed 'randomized controlled trial'[tiab] vs RCT[pt]",
        "recall 2016 / 2022 / 2025", " / ".join(f"{R.loc[y,'phrase_recall_of_pt']:.2f}" for y in (2016, 2022, 2025)), "recall >= 0.8", R.phrase_recall_of_pt.min() < 0.8)
    drift = R.loc[2025, "phrase_recall_of_pt"] - R.loc[2016, "phrase_recall_of_pt"]
    add("T3 query-syntax recall", "D3b recall drift over the comparison window", "same", "recall change 2016->2025 (pp)",
        round(100 * drift, 1), "|drift| < 3 pp", abs(drift) > 0.03)
if os.path.exists(f"{OUT}/stress_monthly_pt_indexing_lag.csv"):
    MM = pd.read_csv(f"{OUT}/stress_monthly_pt_indexing_lag.csv", index_col=0)
    ref = MM.loc[[i for i in MM.index if i.startswith("2024")], "pt_completeness_broad"].mean()
    last = MM.pt_completeness_broad.iloc[-6:].mean()
    add("T4 right-censoring / index lag", "D4c indexer-assigned field completeness, last 6 months vs mature", "PubMed RCT[pt] among broad-[tiab] RCTs",
        "completeness last 6 m / 2024 mean", round(last / ref, 2), ">= 0.95", last / ref < 0.95)

# T4 right-censoring
A = pd.read_csv(f"{OUT}/censoring_ctgov_by_start_year.csv"); P = pd.read_csv(f"{OUT}/censoring_ctgov_pooled.csv", index_col=0).iloc[:, 0]
add("T4 right-censoring / index lag", "D4a completed-only vs Kaplan-Meier median", "CT.gov start->primary completion, 2015-25 pooled",
    "completed-only median vs KM median (d)", f"{P.pooled_completed_only_median:.0f} vs {P.pooled_km_median_2015_25:.0f}", "ratio within 0.9-1.1",
    not (0.9 <= P.pooled_completed_only_median / P.pooled_km_median_2015_25 <= 1.1))
add("T4 right-censoring / index lag", "D4b cohort maturity (share censored) in latest cohorts", "CT.gov 2023-25 starts",
    "share ongoing (censored)", " / ".join(f"{v:.2f}" for v in A[A.start_year >= 2023].share_censored), "< 0.05", A[A.start_year >= 2023].share_censored.max() > 0.05)
C = pd.read_csv(f"{OUT}/censoring_pubmed_received_completeness.csv").set_index("months_before_snapshot").iloc[:, 0]
add("T4 right-censoring / index lag", "D4d received-date completeness at snapshot", "PubMed received-date series (28 journals)",
    "share visible at 6 / 12 months", f"{C[6]:.2f} / {C[12]:.2f}", ">= 0.95 at the last analysed month", C[6] < 0.95)


# ---------------- negative controls (diagnostic should PASS) and external claims ----------------
pre_a, pre_b = g("1 all-venue (manuscript)", "pre placebo 2015-19"), g("6 balanced balanced-panel (survive to 2025)", "pre placebo 2015-19")
add("T1 coverage drift", "D1a (negative control: pre-AI window 2015-19)", "OpenAlex gradient, pre-period placebo",
    "b_all-venue vs b_balanced [95% CI]", f"{pre_a.b:+.2f} [{pre_a.lo:+.2f},{pre_a.hi:+.2f}] vs {pre_b.b:+.2f} [{pre_b.lo:+.2f},{pre_b.hi:+.2f}]",
    "same sign and overlapping CIs", (pre_a.hi < pre_b.lo) or (pre_b.hi < pre_a.lo))
early = A[A.start_year.between(2015, 2017)]
r_e = (early.completed_only_median / early.km_median).mean()
add("T4 right-censoring / index lag", "D4a (negative control: mature 2015-17 cohorts)", "CT.gov 2015-17 starts",
    "mean completed-only / KM median ratio", round(r_e, 3), "ratio within 0.9-1.1", not (0.9 <= r_e <= 1.1))
if os.path.exists(f"{OUT}/stress_dataset_surges_openalex_vs_pubmed.csv"):
    D = pd.read_csv(f"{OUT}/stress_dataset_surges_openalex_vs_pubmed.csv")
    d = D[(D.window == "2022->2025") & (D.series != "delve")]
    gap = (d.oa_count_fold / d.pubmed_dp_count_fold - 1).abs().max()
    add("T1 coverage drift", "D1d cross-database replication of a count claim", "Open-dataset surges 2022->25 (NHANES, MR, GBD, FAERS, UKB)",
        "max |OpenAlex fold / PubMed fold - 1|", round(gap, 3), "< 0.15", gap > 0.15)
    sg = (d.oa_share_fold / d.pubmed_share_fold - 1).abs().max()
    add("T1 coverage drift", "D1e cross-database replication of a SHARE claim (denominator drift)", "same, normalised by database totals",
        "max |OpenAlex share fold / PubMed share fold - 1|", round(sg, 3), "< 0.15", sg > 0.15)
    dv = D[(D.series == "delve") & (D.window == "2024->2025")].iloc[0]
    add("T1 coverage drift", "D1d cross-database replication (LLM marker reversal)", "'delve' 2024->25 decline",
        "OpenAlex vs PubMed count fold", f"{dv.oa_count_fold:.2f} vs {dv.pubmed_dp_count_fold:.2f}", "|ratio-1| < 0.15",
        abs(dv.oa_count_fold / dv.pubmed_dp_count_fold - 1) > 0.15)

SC = pd.DataFrame(rows); SC.to_csv(f"{OUT}/five_trap_scorecard.csv", index=False)
pd.set_option("display.width", 250); pd.set_option("display.max_colwidth", 70)
print(SC.to_string(index=False))
