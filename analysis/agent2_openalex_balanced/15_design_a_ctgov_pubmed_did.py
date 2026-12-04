"""Design A: condition-level continuous DiD (100% non-LLM).
Treatment: z(log KM median start->primary-completion days), CT.gov 2015-18 start cohorts (pre-AI). Alt: z(P[no primary by 730 d]).
Outcomes (PubMed "<MeSH>"[mh], yearly 2016-2025, web timeline counts): within-condition log shares of open-DB (Open-8), retrospective[tiab],
RCT[pt], prospective[tiab]; log retro/RCT, log open8/RCT; log volume.
 (1) OLS cross-section: DiD = mean(2022-25) - mean(2016-21); + oncology dummy; + pre-level; non-oncology only; + condition pre-trend.
     Detrended DiD = mean post deviation from the condition's own 2016-21 linear trend.
 (2) Event study (ref 2021): y_t - y_2021 on z, each year.
 (3) PPML panel: count ~ z x post + condition FE + year FE, offset log(all), clustered by condition."""
import pandas as pd, numpy as np, statsmodels.formula.api as smf, statsmodels.api as sm
D = pd.read_csv("pubmed_condition_year_counts.csv"); S = pd.read_csv("ctgov_selected_conditions.csv")
W = D.pivot_table(index=["term", "year"], columns="series", values="n").reset_index()
W = W.merge(S[["term", "km_median_days", "p_gt730", "n_trials"]], on="term")
ONC = ["Neoplasm", "Carcinoma", "Leukemia", "Lymphoma", "Melanoma", "Myeloma", "Sarcoma", "Glioblastoma", "Myelodysplastic"]
W["onc"] = W.term.str.contains("|".join(ONC)).astype(int)
for c in ["all", "rct", "open8", "retro", "prosp"]: W[f"l_{c}"] = np.log(W[c] + 1)
W["y_open_share"] = 100 * (W.l_open8 - W.l_all); W["y_retro_share"] = 100 * (W.l_retro - W.l_all); W["y_rct_share"] = 100 * (W.l_rct - W.l_all)
W["y_prosp_share"] = 100 * (W.l_prosp - W.l_all); W["y_retro_rct"] = 100 * (W.l_retro - W.l_rct); W["y_open_rct"] = 100 * (W.l_open8 - W.l_rct)
W["y_volume"] = 100 * W.l_all
CD = W.drop_duplicates("term")[["term", "km_median_days", "p_gt730", "onc", "n_trials"]].copy()
CD["z_clock"] = (np.log(CD.km_median_days) - np.log(CD.km_median_days).mean()) / np.log(CD.km_median_days).std()
CD["z_p730"] = (CD.p_gt730 - CD.p_gt730.mean()) / CD.p_gt730.std()
W = W.merge(CD[["term", "z_clock", "z_p730"]], on="term")
print("conditions:", CD.shape[0], " oncology:", CD.onc.sum(), " corr(z_clock, onc) =", round(CD.z_clock.corr(CD.onc), 2))
Y = ["y_open_share", "y_retro_share", "y_rct_share", "y_prosp_share", "y_retro_rct", "y_open_rct", "y_volume"]
PRE, POST = list(range(2016, 2022)), list(range(2022, 2026))
rows = []
for y in Y:
    P = W.pivot_table(index="term", columns="year", values=y).join(CD.set_index("term"))
    P["pre"] = P[PRE].mean(axis=1); P["did"] = P[POST].mean(axis=1) - P.pre
    P["pretrend"] = P[2021] - P[2016]
    tt = np.array(PRE) - 2021
    B = np.polyfit(tt, P[PRE].values.T, 1)
    P["did_dt"] = np.mean([P[t].values - (B[1] + B[0] * (t - 2021)) for t in POST], axis=0)
    for t in [2016, 2017, 2018, 2019, 2020, 2022, 2023, 2024, 2025]: P[f"es_{t}"] = P[t] - P[2021]
    for treat in ["z_clock", "z_p730"]:
        for lab, sub, ctl in [("all", P, ""), ("+onc", P, " + onc"), ("+onc+pre", P, " + onc + pre"), ("non-onc", P[P.onc == 0], ""),
                              ("onc-only", P[P.onc == 1], ""), ("+onc+pretrend", P, " + onc + pretrend")]:
            for dep in ["did", "did_dt"] + [c for c in P.columns if str(c).startswith("es_")]:
                if lab in ("+onc+pretrend", "onc-only", "+onc+pre") and dep.startswith("es_"): continue
                r = smf.ols(f"{dep} ~ {treat}{ctl}", sub).fit(cov_type="HC3"); lo, hi = r.conf_int().loc[treat]
                rows.append(dict(outcome=y, treat=treat, sample=lab, dep=dep, n=int(r.nobs), b=r.params[treat], lo=lo, hi=hi, p=r.pvalues[treat]))
R = pd.DataFrame(rows); R.to_csv("designA_results.csv", index=False); W.to_csv("designA_panel.csv", index=False)
pd.set_option("display.width", 260); pd.set_option("display.max_columns", 30)
R["s"] = R.b.round(2).astype(str) + " [" + R.lo.round(1).astype(str) + "," + R.hi.round(1).astype(str) + "] p=" + R.p.round(3).astype(str)
print("\n--- DiD (mean 2022-25 minus mean 2016-21), log points x100 per SD of log trial clock ---")
print(R[(R.treat == "z_clock") & (R.dep == "did")].pivot_table(index="outcome", columns="sample", values="s", aggfunc="first").to_string())
print("\n--- Detrended DiD (deviation from own 2016-21 linear trend) ---")
print(R[(R.treat == "z_clock") & (R.dep == "did_dt")].pivot_table(index="outcome", columns="sample", values="s", aggfunc="first").to_string())
print("\n--- alt treatment z(P no primary by 730d), DiD ---")
print(R[(R.treat == "z_p730") & (R.dep == "did")].pivot_table(index="outcome", columns="sample", values="s", aggfunc="first").to_string())
print("\n--- Event study, +onc, ref 2021 ---")
E = R[(R.treat == "z_clock") & (R["sample"] == "+onc") & R.dep.str.startswith("es_")]
E2 = E.assign(s2=E.b.round(2).astype(str) + " (" + E.p.round(3).astype(str) + ")")
print(E2.pivot_table(index="outcome", columns="dep", values="s2", aggfunc="first").to_string())
# PPML panel
pp = []
for ser in ["open8", "retro", "rct", "prosp"]:
    Wp = W.copy(); Wp["post"] = (Wp.year >= 2022).astype(int)
    for treat in ["z_clock"]:
        for lab, sub in [("all", Wp), ("non-onc", Wp[Wp.onc == 0])]:
            sub = sub.copy(); sub["zx"] = sub[treat] * sub.post; sub["oncx"] = sub.onc * sub.post
            f = f"{ser} ~ zx + C(term) + C(year)" + (" + oncx" if lab == "all" else "")
            m = smf.glm(f, sub, family=sm.families.Poisson(), offset=np.log(sub["all"])).fit(cov_type="cluster", cov_kwds={"groups": pd.factorize(sub.term)[0]})
            lo, hi = m.conf_int().loc["zx"]
            pp.append(dict(series=ser, sample=lab, b=m.params["zx"], lo=lo, hi=hi, p=m.pvalues["zx"]))
PP = pd.DataFrame(pp); PP.to_csv("designA_ppml.csv", index=False)
print("\n--- PPML: count ~ z_clock x post + cond FE + year FE (+ onc x post), offset log(all), cluster cond; coef = log change per SD ---")
print(PP.round(3).to_string(index=False))
CD["terc"] = pd.qcut(CD.z_clock, 3, labels=["short", "mid", "long"])
A = W.merge(CD[["term", "terc"]], on="term").groupby(["terc", "year"], observed=True)[["all", "rct", "open8", "retro", "prosp"]].sum()
for c in ["open8", "retro", "rct", "prosp"]: A[f"{c}_%"] = 100 * A[c] / A["all"]
A.to_csv("designA_tercile_composition.csv")
print("\n--- Aggregate composition by clock tercile (% of condition-MeSH papers) ---")
print(A[[c for c in A.columns if c.endswith("%")]].round(2).unstack(0).to_string())
print(CD.groupby("terc", observed=True).km_median_days.agg(["min", "median", "max", "count"]))
