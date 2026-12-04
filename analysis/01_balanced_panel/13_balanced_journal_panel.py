"""Balanced panel of continuously publishing OpenAlex journals (no newly indexed venues).
Journal j: yearly works from counts_by_year; physical-deployment exposure = topic-count-weighted mean over its top-25 topics,
mapped topic->SciNet subfield (318). Two designs:
 (A) journal-level: growth contrasts on z_phys_j with modal-domain / modal-field FE, HC3 (and WLS by 2019 volume)
 (B) subfield-level: balanced-journal subfield output = sum_j share_js * works_jt, then the paper's subfield regressions."""
import json, pandas as pd, numpy as np, statsmodels.formula.api as smf
from es_common import *
mp = pd.read_csv(os.path.join(ROOT, "data", "inputs", "05_direction_of_science", "openalex_topic_subfield_mapping.csv"))
f = pd.read_csv(FEATS)[KEYS + ["physical_deployment_paper_hw", "medium_materials_paper_hw", "log_wait_paper_hw", "medium_people_paper_hw"]]
mp = mp.merge(f, on=KEYS)
tmap = mp.set_index("topic_id")
recs = []
for ln in open("data_oa/sources_journals.jsonl"):
    for s in json.loads(ln)["results"]:
        cby = {c["year"]: c["works_count"] for c in s.get("counts_by_year") or []}
        tops = [(int(t["id"].split("T")[-1]), t["count"]) for t in (s.get("topics") or [])]
        recs.append(dict(id=s["id"], name=s["display_name"], is_core=s.get("is_core"), doaj=s.get("is_in_doaj"), country=s.get("country_code"),
                         publisher=s.get("host_organization_name"), **{f"w_{y}": cby.get(y, 0) for y in YEARS}, tops=tops))
J = pd.DataFrame(recs).drop_duplicates("id")
print("journals fetched:", len(J))
# topic profile
prof = []
for i, r in J.iterrows():
    tt = [(t, c) for t, c in r.tops if t in tmap.index]
    tot = sum(c for _, c in tt)
    if tot == 0: continue
    for t, c in tt:
        row = tmap.loc[t]
        prof.append((r.id, row.domain, row.field, row.subfield, c / tot, row.physical_deployment_paper_hw, row.medium_materials_paper_hw, row.log_wait_paper_hw, row.medium_people_paper_hw))
P = pd.DataFrame(prof, columns=["id", "domain", "field", "subfield", "share", "phys", "mat", "lwait", "people"])
agg = P.groupby("id").apply(lambda g: pd.Series({"phys": np.average(g.phys, weights=g.share), "mat": np.average(g.mat, weights=g.share),
                                                 "lwait": np.average(g.lwait, weights=g.share), "people": np.average(g.people, weights=g.share),
                                                 "dom": g.groupby("domain").share.sum().idxmax(), "fld": g.groupby("field").share.sum().idxmax(),
                                                 "top_share": g.groupby("subfield").share.sum().max()}), include_groups=False).reset_index()
J = J.merge(agg, on="id")
W = J[[f"w_{y}" for y in YEARS]]
J["minw"] = W.min(axis=1)
def build(J, minw, ratio):
    B = J[(J.minw >= minw)].copy()
    B = B[(B.w_2019 / B.w_2015).between(1 / ratio, ratio) & (B.w_2022 / B.w_2019).between(1 / ratio, ratio)]
    return B
specs = {"balanced_min20": (20, 1e9), "balanced_min50_stable3x": (50, 3.0), "balanced_min100_stable2x": (100, 2.0)}
rows, yrows = [], []
for lab, (mw, ra) in specs.items():
    B = build(J, mw, ra).copy()
    for z in ["phys", "mat", "lwait", "people"]:
        B["z_" + z] = (B[z] - B[z].mean()) / B[z].std()
    for y in YEARS[1:]: B[f"g_{y}"] = 100 * np.log(B[f"w_{y}"] / B[f"w_{y-1}"])
    B["gm_pre"] = B[[f"g_{y}" for y in range(2016, 2020)]].mean(axis=1); B["gm_covid"] = B[[f"g_{y}" for y in range(2020, 2023)]].mean(axis=1)
    B["gm_post"] = B[[f"g_{y}" for y in range(2023, 2026)]].mean(axis=1)
    B["d_post_pre"] = B.gm_post - B.gm_pre; B["d_post_covid"] = B.gm_post - B.gm_covid; B["d_covid_pre"] = B.gm_covid - B.gm_pre
    B["d_2425_pre"] = B.g_2025 - B.gm_pre
    for c in ["gm_post", "d_post_pre", "d_post_covid", "d_covid_pre", "d_2425_pre"] + [f"g_{y}" for y in YEARS[1:]]:
        B[c] = B[c].clip(B[c].quantile(0.01), B[c].quantile(0.99))  # trim journal-level outliers (ceasing/merging titles)
    print(f"\n=== {lab}: n journals = {len(B)}  (core share {B.is_core.mean():.2f}); total works 2015 {B.w_2015.sum():,} 2022 {B.w_2022.sum():,} 2025 {B.w_2025.sum():,}")
    for z in ["z_phys", "z_mat", "z_people", "z_lwait"]:
        for dep in ["gm_post", "d_post_pre", "d_post_covid", "d_covid_pre", "d_2425_pre"]:
            for fe in ["dom", "fld"]:
                for wls in [False, True]:
                    if wls: r = smf.wls(f"{dep} ~ {z} + C({fe})", B, weights=np.sqrt(B.w_2019)).fit(cov_type="HC3")
                    else: r = smf.ols(f"{dep} ~ {z} + C({fe})", B).fit(cov_type="HC3")
                    lo, hi = r.conf_int().loc[z]
                    rows.append(dict(sample=lab, n=int(r.nobs), treat=z, dep=dep, fe=fe, wls=wls, b=r.params[z], lo=lo, hi=hi, p=r.pvalues[z]))
    for y in YEARS[1:]:
        for fe in ["dom", "fld"]:
            r = smf.ols(f"g_{y} ~ z_phys + C({fe})", B).fit(cov_type="HC3"); lo, hi = r.conf_int().loc["z_phys"]
            yrows.append(dict(sample=lab, fe=fe, year=f"{y-1}->{y}", b=r.params["z_phys"], lo=lo, hi=hi, p=r.pvalues["z_phys"],
                              agg_growth=100 * (B[f"w_{y}"].sum() / B[f"w_{y-1}"].sum() - 1)))
    if lab == "balanced_min50_stable3x":
        B.drop(columns=["tops"]).to_csv("balanced_journals_min50.csv", index=False)
        # (B) subfield-level reaggregation
        Pm = P[P.id.isin(B.id)].merge(B[["id"] + [f"w_{y}" for y in YEARS]], on="id")
        S = Pm.assign(**{f"n_{y}": Pm.share * Pm[f"w_{y}"] for y in YEARS}).groupby(KEYS)[[f"n_{y}" for y in YEARS]].sum().reset_index()
        S = S.merge(pd.read_csv(FEATS)[KEYS + ["physical_deployment_paper_hw"]], on=KEYS)
        S = S[(S[[f"n_{y}" for y in YEARS]] >= 20).all(axis=1)].copy()
        S["z"] = (S.physical_deployment_paper_hw - S.physical_deployment_paper_hw.mean()) / S.physical_deployment_paper_hw.std()
        for y in YEARS[1:]: S[f"g_{y}"] = 100 * np.log(S[f"n_{y}"] / S[f"n_{y-1}"])
        S["gpre"] = 100 * np.log(S.n_2019 / S.n_2015) / 4; S["gcov"] = 100 * np.log(S.n_2022 / S.n_2019) / 3; S["gpost"] = 100 * np.log(S.n_2025 / S.n_2022) / 3
        S["dpp"] = S.gpost - S.gpre
        print(f"  (B) subfield re-aggregation n={len(S)}")
        for dep, ctl in [("gpre", ""), ("gpost", " + gpre + gcov"), ("dpp", ""), ("g_2025", ""), ("g_2024", ""), ("g_2023", "")]:
            for fe in ["domain", "field"]:
                r = smf.ols(f"{dep} ~ z{ctl} + C({fe})", S).fit(cov_type="HC3"); lo, hi = r.conf_int().loc["z"]
                rows.append(dict(sample="SUBFIELD re-agg of balanced_min50", n=int(r.nobs), treat="z_phys", dep=dep + ctl, fe=fe, wls=False, b=r.params["z"], lo=lo, hi=hi, p=r.pvalues["z"]))
R = pd.DataFrame(rows); R.to_csv("balanced_journal_results.csv", index=False)
Y = pd.DataFrame(yrows); Y.to_csv("balanced_journal_yearly_slopes.csv", index=False)
pd.set_option("display.width", 250)
R["s"] = R.b.round(2).astype(str) + " [" + R.lo.round(2).astype(str) + "," + R.hi.round(2).astype(str) + "] p=" + R.p.round(3).astype(str)
print(R[(R.treat == "z_phys") & (~R.wls)].pivot_table(index=["sample", "dep"], columns="fe", values="s", aggfunc="first").to_string())
print(R[(R.treat != "z_phys") & (~R.wls) & (R.fe == "dom")].pivot_table(index=["treat", "dep"], columns="sample", values="s", aggfunc="first").to_string())
print(R[(R.treat == "z_phys") & (R.wls) & (R.fe == "dom")][["sample", "dep", "s"]].to_string(index=False))
Y["s"] = Y.b.round(2).astype(str) + " (" + Y.p.round(3).astype(str) + ")"
print(Y.pivot_table(index="year", columns=["sample", "fe"], values="s", aggfunc="first").to_string())
