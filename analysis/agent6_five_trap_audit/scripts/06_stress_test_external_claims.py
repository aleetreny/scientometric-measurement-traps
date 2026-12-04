"""Mission 1.2 - external stress test of AI-era bibliometric measurements (Traps 1, 3, 4, 5 applied to common claims).
Inputs: out/pubmed_trap_yearly.csv, out/pubmed_trap_monthly.csv (03), cache/mcp/*.json (OpenAlex, 2026-12-04).
"""
import json, os
import numpy as np, pandas as pd

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "..", "out"); CACHE = os.path.join(HERE, "..", "cache")
Y = pd.read_csv(f"{OUT}/pubmed_trap_yearly.csv")
P = Y[Y.datefield == "dp"].pivot(index="year", columns="series", values="n")
PE = Y[Y.datefield == "edat"].pivot(index="year", columns="series", values="n")
oa = json.load(open(f"{CACHE}/mcp/oa_dataset_searches_by_year.json"))
OA = pd.DataFrame(oa["series"]); OA.index = OA.index.astype(int); OA["den"] = pd.Series(oa["denominator"]).set_axis(OA.index)
res = {}

# ---- 1. dataset-surge claims (Spick-type): OpenAlex vs PubMed counts, counts vs shares ----------------
rows = []
pairs = {"nhanes": "nhanes_tiab", "mr": "mr_tiab", "gbd": "gbd_tiab", "faers": "faers_tiab", "ukb": "ukb_tiab", "delve": "delve_tiab"}
for k, pk in pairs.items():
    for (a, b) in [(2022, 2025), (2022, 2024), (2024, 2025)]:
        rows.append(dict(series=k, window=f"{a}->{b}",
                         oa_count_fold=OA.loc[b, k] / OA.loc[a, k], pubmed_dp_count_fold=P.loc[b, pk] / P.loc[a, pk],
                         pubmed_edat_count_fold=(PE.loc[b, pk] / PE.loc[a, pk]) if pk in PE else np.nan,
                         oa_share_fold=(OA.loc[b, k] / OA.loc[b, "den"]) / (OA.loc[a, k] / OA.loc[a, "den"]),
                         pubmed_share_fold=(P.loc[b, pk] / P.loc[b, "all"]) / (P.loc[a, pk] / P.loc[a, "all"]),
                         oa_to_pubmed_ratio_a=OA.loc[a, k] / P.loc[a, pk], oa_to_pubmed_ratio_b=OA.loc[b, k] / P.loc[b, pk]))
D = pd.DataFrame(rows); D.to_csv(f"{OUT}/stress_dataset_surges_openalex_vs_pubmed.csv", index=False)
pd.set_option("display.width", 220)
print("1. Dataset surges, OpenAlex vs PubMed:\n", D.round(2).to_string(index=False))

# denominators
den = pd.DataFrame({"openalex_article_review_core": OA.den, "pubmed_all_dp": P["all"], "pubmed_all_edat": PE["all"],
                    "pubmed_journal_article_pt": P["journal_article_pt"], "pubmed_medline_sb_dp": P["medline_sb"]})
den["medline_share_dp"] = P["medline_sb"] / P["all"]
den.to_csv(f"{OUT}/stress_denominators.csv")
print("\nDenominators (growth 2022->25): ", (den.loc[2025] / den.loc[2022]).round(3).to_dict())
print(den.round(3).to_string())

# ---- 2. LLM-marker prevalence: per-million under different denominators/date fields ----------------------
L = pd.DataFrame({"oa_delve_per_10k": 1e4 * OA.delve / OA.den, "pubmed_delve_per_10k_dp": 1e4 * P.delve_tiab / P["all"],
                  "pubmed_delve_per_10k_edat": 1e4 * PE.delve_tiab / PE["all"]})
L.to_csv(f"{OUT}/stress_llm_marker_prevalence.csv"); print("\n2. 'delve' prevalence per 10k:\n", L.round(2).to_string())

# ---- 3. [tiab] vs [pt] RCT recall over time ------------------------------------------------------------------
R = pd.DataFrame({"rct_pt": P.rct_pt, "rct_tiab_phrase": P.rct_tiab, "phrase_recall_of_pt": P.rct_tiab_and_pt / P.rct_pt,
                  "phrase_precision_vs_pt": P.rct_tiab_and_pt / P.rct_tiab, "pt_missed_by_phrase": P.rct_pt_not_tiab,
                  "broad_recall_of_pt": P.rct_broad_and_pt / P.rct_pt, "broad_tiab": P.rct_broad_tiab,
                  "broad_not_pt_in_medline": P.rct_broad_not_pt_medline, "double_blind_tiab": P.double_blind_tiab,
                  "rct_pt_share_of_all": P.rct_pt / P["all"], "rct_phrase_share_of_all": P.rct_tiab / P["all"]})
R.to_csv(f"{OUT}/stress_rct_tiab_vs_pt.csv"); print("\n3. RCT [tiab] vs [pt]:\n", R.round(3).to_string())
for a, b in [(2016, 2022), (2022, 2025)]:
    print(f"   growth {a}->{b}: [pt] {P.rct_pt[b]/P.rct_pt[a]-1:+.1%}  phrase[tiab] {P.rct_tiab[b]/P.rct_tiab[a]-1:+.1%}  broad[tiab] {P.rct_broad_tiab[b]/P.rct_broad_tiab[a]-1:+.1%}")

# ---- 4. monthly indexing lag of [pt] and MEDLINE status ------------------------------------------------------
M = pd.read_csv(f"{OUT}/pubmed_trap_monthly.csv").pivot(index="ym", columns="series", values="n")
M["pt_completeness_phrase"] = M.rct_tiab_and_pt / M.rct_tiab
M["pt_completeness_broad"] = M.rct_broad_and_pt / M.rct_broad_tiab
M["medline_share"] = M.medline_sb / M["all"]
M.to_csv(f"{OUT}/stress_monthly_pt_indexing_lag.csv"); print("\n4. Monthly [pt] completeness (Entrez month):\n", M.round(3).to_string())

# ---- 5. [dp] vs [edat] for the latest complete year ---------------------------------------------------------------
DE = pd.DataFrame({s: PE[s] / P[s] for s in PE.columns}); DE.to_csv(f"{OUT}/stress_edat_over_dp.csv")
print("\n5. [edat]/[dp] count ratio by year:\n", DE.round(3).to_string())
