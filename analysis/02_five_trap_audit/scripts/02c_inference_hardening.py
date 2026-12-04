import os
"""Mission 1.4 - inference hardening for the sign-flip numbers.
(a) Field-clustered SEs (subfields nested in 34 SciNet fields are not independent) vs HC3.
(b) Specification curve over the balanced-journal construction (min works x stability ratio x FE x weighting).
(c) Arithmetic checks on headline counts (222,170 composition; SciNet correlations quoted in the manuscript).
"""
import json, os, itertools
import numpy as np, pandas as pd, statsmodels.formula.api as smf

ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", ".."))
A2 = os.path.join(ROOT, "analysis", "01_balanced_panel")
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "out")
KEYS = ["domain", "field", "subfield"]; YEARS = list(range(2015, 2026))
feats = pd.read_csv(f"{ROOT}/data/inputs/05_direction_of_science/scinet_318_subfields_features.csv")

# (a) all-venue principal with field clusters
p = pd.read_csv(f"{ROOT}/data/inputs/05_direction_of_science/openalex_318_subfields_panel_2015_2026.csv")
N = p.pivot_table(index=KEYS, columns="year", values="works_core", aggfunc="sum")[YEARS].reset_index().merge(feats, on=KEYS)
N = N[(N[YEARS] > 0).all(axis=1)].copy()
N["z"] = (N.physical_deployment_paper_hw - N.physical_deployment_paper_hw.mean()) / N.physical_deployment_paper_hw.std()
lg = lambda d, a, b: 100 * (np.log(d[b]) - np.log(d[a])) / (b - a)
N["gpre"], N["gcov"], N["gpost"], N["g25"] = lg(N, 2015, 2019), lg(N, 2019, 2022), lg(N, 2022, 2025), lg(N, 2024, 2025)
N["dpp"] = N.gpost - N.gpre
rows = []
for lab, f_ in [("principal", "gpost ~ z + gpre + gcov + C(domain)"), ("post-pre", "dpp ~ z + C(domain)"), ("2024->25", "g25 ~ z + C(domain)")]:
    m1 = smf.ols(f_, N).fit(cov_type="HC3")
    m2 = smf.ols(f_, N).fit(cov_type="cluster", cov_kwds={"groups": pd.factorize(N.field)[0]})
    rows.append(dict(universe="all-venue", spec=lab, b=m1.params.z, p_hc3=m1.pvalues.z, p_field_cluster=m2.pvalues.z,
                     se_hc3=m1.bse.z, se_cl=m2.bse.z, n_clusters=N.field.nunique()))

# balanced journals (journal-level; the balanced-panel analysis file) with field clusters
B = pd.read_csv(f"{A2}/balanced_journals_min50.csv")
for lab, f_ in [("post-pre (journal level)", "d_post_pre ~ z_phys + C(dom)"), ("2024->25 (journal level)", "g_2025 ~ z_phys + C(dom)")]:
    m1 = smf.ols(f_, B).fit(cov_type="HC3")
    m2 = smf.ols(f_, B).fit(cov_type="cluster", cov_kwds={"groups": pd.factorize(B.fld)[0]})
    rows.append(dict(universe="balanced min50 (7,802 journals)", spec=lab, b=m1.params.z_phys, p_hc3=m1.pvalues.z_phys,
                     p_field_cluster=m2.pvalues.z_phys, se_hc3=m1.bse.z_phys, se_cl=m2.bse.z_phys, n_clusters=B.fld.nunique()))
CL = pd.DataFrame(rows); CL.to_csv(f"{OUT}/inference_field_clusters.csv", index=False)
print(CL.round(4).to_string(index=False))

# (b) specification curve on balanced construction (journal level, post-pre)
mp = pd.read_csv(os.path.join(ROOT, "data", "inputs", "05_direction_of_science", "openalex_topic_subfield_mapping.csv")).merge(feats[KEYS + ["physical_deployment_paper_hw"]], on=KEYS)
tmap = mp.set_index("topic_id")
recs = []
for ln in open(f"{A2}/data_oa/sources_journals.jsonl"):
    for s in json.loads(ln)["results"]:
        cby = {c["year"]: c["works_count"] for c in s.get("counts_by_year") or []}
        tops = [(int(t["id"].split("T")[-1]), t["count"]) for t in (s.get("topics") or [])]
        recs.append(dict(id=s["id"], **{f"w_{y}": cby.get(y, 0) for y in YEARS}, tops=tops))
J = pd.DataFrame(recs).drop_duplicates("id").reset_index(drop=True)
ph, dom, fld = [], [], []
for t in J.tops:
    tt = [(tid, c) for tid, c in t if tid in tmap.index]; tot = sum(c for _, c in tt)
    if tot == 0:
        ph.append(np.nan); dom.append(None); fld.append(None); continue
    w = np.array([c / tot for _, c in tt]); rr = tmap.loc[[tid for tid, _ in tt]]
    ph.append(float(np.dot(w, rr.physical_deployment_paper_hw.values)))
    dom.append(pd.Series(w, index=rr.domain.values).groupby(level=0).sum().idxmax())
    fld.append(pd.Series(w, index=rr.field.values).groupby(level=0).sum().idxmax())
J["phys"], J["dom"], J["fld"] = ph, dom, fld
J = J.dropna(subset=["phys"])
spec = []
for minw, ratio, cond_post, fe, wls in itertools.product([20, 50, 100], [2.0, 3.0, 1e9], [True, False], ["dom", "fld"], [False, True]):
    yrs_req = YEARS if cond_post else list(range(2015, 2023))
    S = J[(J[[f"w_{y}" for y in yrs_req]].min(axis=1) >= minw)]
    S = S[(S.w_2019 / S.w_2015).between(1 / ratio, ratio) & (S.w_2022 / S.w_2019).between(1 / ratio, ratio)].copy()
    S = S[(S[[f"w_{y}" for y in YEARS]] > 0).all(axis=1)]  # need logs; exits to zero dropped (rare)
    S["z"] = (S.phys - S.phys.mean()) / S.phys.std()
    for y in YEARS[1:]:
        S[f"g{y}"] = 100 * np.log(S[f"w_{y}"] / S[f"w_{y-1}"])
    S["d"] = S[[f"g{y}" for y in (2023, 2024, 2025)]].mean(axis=1) - S[[f"g{y}" for y in range(2016, 2020)]].mean(axis=1)
    S["d"] = S.d.clip(S.d.quantile(.01), S.d.quantile(.99))
    m = (smf.wls(f"d ~ z + C({fe})", S, weights=np.sqrt(S.w_2019)) if wls else smf.ols(f"d ~ z + C({fe})", S)).fit(cov_type="HC3")
    spec.append(dict(min_works=minw, stability_ratio=ratio, require_survival_to_2025=cond_post, fe=fe, wls_sqrt_vol=wls,
                     n=int(m.nobs), b=m.params.z, lo=m.conf_int().loc["z"][0], hi=m.conf_int().loc["z"][1], p=m.pvalues.z))
SC = pd.DataFrame(spec).sort_values("b"); SC.to_csv(f"{OUT}/spec_curve_balanced_journals.csv", index=False)
print(f"\nSpec curve ({len(SC)} specs): median b = {SC.b.median():+.2f}; range [{SC.b.min():+.2f}, {SC.b.max():+.2f}]; "
      f"share b>0: {(SC.b > 0).mean():.2f}; share significantly <0 at 5%: {((SC.hi < 0)).mean():.2f}; significantly >0: {((SC.lo > 0)).mean():.2f}")
print("min lower-CI across specs: %.2f (all-venue post-pre = -2.30)" % SC.lo.min())

# (c) arithmetic checks
parts = {"CT.gov primary completion": 151760, "CT.gov results posting": 30754, "AEA field": 410, "AEA digital": 139, "PubMed review": 39107}
print("\n222,170 composition check:", sum(parts.values()), parts)
from scipy import stats
print("corr(log_wait, medium_people) =", round(stats.pearsonr(feats.log_wait_paper_hw, feats.medium_people_paper_hw)[0], 3),
      "| corr(log_wait, regulatory_restriction) =", round(stats.pearsonr(feats.log_wait_paper_hw, feats.regulatory_restriction)[0], 3) if "regulatory_restriction" in feats else "")
