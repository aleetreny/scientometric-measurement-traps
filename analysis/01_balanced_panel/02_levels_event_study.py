"""Levels event study on balanced panel, equivalent to log n_{s,t} = a_s + g_{FE,t} + b_t z_s:
   b_t = slope of [ln n_t - ln n_2019] on z + C(FE), HC3 (one obs per subfield => robust = cluster by subfield).
   Variant 'dt': subtract subfield-specific linear trend fitted on 2015-2019 only (pre-COVID detrending).
   Pooled period contrasts on mean annual growth: post(2023-25), covid(2020-22), pre(2016-19); and 2024-25 alone vs 2016-19."""
import pandas as pd, numpy as np, statsmodels.formula.api as smf
from es_common import *
V = "z_physical_deployment_paper_hw"
TREATS = [V, "z_medium_materials_paper_hw", "z_medium_people_paper_hw", "z_log_wait_paper_hw"]
def fit(m, y, x, fe):
    r = smf.ols(f"{y} ~ {x} + C({fe})", m).fit(cov_type="HC3")
    lo, hi = r.conf_int().loc[x]; return r.params[x], lo, hi, r.pvalues[x], int(r.nobs)
rows, pooled = [], []
for which in ["core", "allv"]:
    m = load_wide(which)
    yrs = np.array([2015, 2016, 2017, 2018, 2019])
    lnpre = np.log(m[[f"n_{y}" for y in yrs]].values) * 100
    slope = np.polyfit(yrs - 2019, lnpre.T, 1)  # 2 x S
    for y in YEARS:
        m[f"cum_{y}"] = 100 * (np.log(m[f"n_{y}"]) - np.log(m["n_2019"]))
        m[f"cumdt_{y}"] = m[f"cum_{y}"] - slope[0] * (y - 2019)
    m["gm_pre"] = m[[f"g_{y}" for y in range(2016, 2020)]].mean(1)
    m["gm_covid"] = m[[f"g_{y}" for y in range(2020, 2023)]].mean(1)
    m["gm_post"] = m[[f"g_{y}" for y in range(2023, 2026)]].mean(1)
    m["gm_post2324"] = m[[f"g_{y}" for y in range(2023, 2025)]].mean(1)
    m["d_post_pre"] = m.gm_post - m.gm_pre
    m["d_post_covid"] = m.gm_post - m.gm_covid
    m["d_covid_pre"] = m.gm_covid - m.gm_pre
    m["d_2425_pre"] = m.g_2025 - m.gm_pre
    m["d_2324_pre"] = m.gm_post2324 - m.gm_pre
    m["d_post_pre_ctrlcovid"] = m.d_post_pre  # with covid dip as control below
    for fe in ["domain", "field"]:
        for y in YEARS:
            if y == 2019: continue
            for dep in ["cum", "cumdt"]:
                b, lo, hi, p, n = fit(m, f"{dep}_{y}", V, fe)
                rows.append(dict(panel=which, fe=fe, dep=dep, year=y, b=b, lo=lo, hi=hi, p=p, n=n))
        for zz in TREATS:
            for dep, lab in [("gm_post", "mean g 2023-25 (level)"), ("d_post_pre", "post(23-25) - pre(16-19)"),
                             ("d_post_covid", "post(23-25) - covid(20-22)"), ("d_covid_pre", "covid(20-22) - pre(16-19)"),
                             ("d_2425_pre", "g_2025 - pre(16-19)"), ("d_2324_pre", "mean g 2023-24 - pre(16-19)")]:
                b, lo, hi, p, n = fit(m, dep, zz, fe)
                pooled.append(dict(panel=which, fe=fe, treat=zz, contrast=lab, b=b, lo=lo, hi=hi, p=p, n=n))
            # post-pre controlling for subfield's own COVID dip (covid - pre)
            r = smf.ols(f"d_post_pre ~ {zz} + d_covid_pre + C({fe})", m).fit(cov_type="HC3")
            lo, hi = r.conf_int().loc[zz]
            pooled.append(dict(panel=which, fe=fe, treat=zz, contrast="post-pre | ctrl own COVID dip", b=r.params[zz], lo=lo, hi=hi, p=r.pvalues[zz], n=int(r.nobs)))
    m.to_csv(f"panel_wide_{which}.csv", index=False)
R = pd.DataFrame(rows); R.to_csv("es_levels_ref2019.csv", index=False)
P = pd.DataFrame(pooled); P.to_csv("es_pooled_period_contrasts.csv", index=False)
pd.set_option("display.width", 250)
R["s"] = R.b.round(2).astype(str) + " (" + R.p.round(3).astype(str) + ")"
print(R.pivot_table(index="year", columns=["panel", "fe", "dep"], values="s", aggfunc="first").to_string())
P["s"] = P.b.round(2).astype(str) + " [" + P.lo.round(2).astype(str) + "," + P.hi.round(2).astype(str) + "] p=" + P.p.round(3).astype(str)
print(P[P.treat == V].pivot_table(index="contrast", columns=["panel", "fe"], values="s", aggfunc="first").to_string())
print(P[(P.fe == "domain")].pivot_table(index=["treat", "contrast"], columns=["panel"], values="s", aggfunc="first").to_string())
