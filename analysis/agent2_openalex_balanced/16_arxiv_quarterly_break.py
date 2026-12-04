"""Design B: arXiv quarterly counts 2019Q1-2025Q4. Category-specific linear trend fitted on 2019Q1-2022Q3 (pre-ChatGPT, ChatGPT = 30 Nov 2022),
post-period deviation from own trend; compare groups. Also DiD log count (experimental vs digital/theory) with category + quarter FE."""
import json, pandas as pd, numpy as np, statsmodels.formula.api as smf
R = pd.DataFrame([json.loads(l) for l in open("data_arxiv/arxiv_quarterly.jsonl")]).dropna()
R["t"] = R.yq.str[:4].astype(int) * 4 + R.yq.str[-1].astype(int) - 1
R["post"] = (R.yq >= "2023Q1").astype(int); R["ln"] = 100 * np.log(R.n)
t0 = 2022 * 4 + 3  # 2022Q4 index
out = []
for cat, g in R.groupby("cat"):
    pre = g[g.yq <= "2022Q3"]
    if len(pre) < 8: continue
    b = np.polyfit(pre.t, pre.ln, 1)
    g = g.assign(dev=g.ln - np.polyval(b, g.t))
    out.append(dict(cat=cat, grp=g.grp.iloc[0], pre_trend_pct_per_yr=4 * b[0], dev_2023=g[g.yq.str[:4] == "2023"].dev.mean(),
                    dev_2024=g[g.yq.str[:4] == "2024"].dev.mean(), dev_2025=g[g.yq.str[:4] == "2025"].dev.mean(),
                    n_2019=g[g.yq.str[:4] == "2019"].n.sum(), n_2022=g[g.yq.str[:4] == "2022"].n.sum(), n_2025=g[g.yq.str[:4] == "2025"].n.sum()))
O = pd.DataFrame(out).sort_values("grp"); O.to_csv("arxiv_trend_breaks.csv", index=False)
pd.set_option("display.width", 220); print(O.round(1).to_string(index=False))
print(O.groupby("grp")[["pre_trend_pct_per_yr", "dev_2023", "dev_2024", "dev_2025"]].mean().round(1))
# DiD: experimental/observational vs theory (exclude digital whose topic IS LLMs)
R["phys"] = R.grp.isin(["experimental", "observational"]).astype(int)
for comp, sub in [("phys vs theory", R[R.grp.isin(["experimental", "observational", "theory"])]),
                  ("phys vs digital", R[R.grp.isin(["experimental", "observational", "digital"])])]:
    sub = sub.copy(); sub["trend_cat"] = sub.t - sub.t.min()
    r = smf.ols("ln ~ phys:post + C(cat) + C(yq) + C(cat):trend_cat", sub).fit(cov_type="cluster", cov_kwds={"groups": sub["cat"]})
    print(f"{comp}: phys x post (log pts, cat FE + quarter FE + cat trends) = {r.params['phys:post']:+.2f}, cluster P = {r.pvalues['phys:post']:.3f}, n cats = {sub.cat.nunique()}")
