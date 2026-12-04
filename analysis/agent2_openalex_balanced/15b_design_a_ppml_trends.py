"""Design A robustness: PPML with condition-specific linear trends, and PPML event study (z x year, ref 2021), offset log(all)."""
import pandas as pd, numpy as np, statsmodels.formula.api as smf, statsmodels.api as sm
W = pd.read_csv("designA_panel.csv"); W["post"] = (W.year >= 2022).astype(int); W["zx"] = W.z_clock * W.post; W["oncx"] = W.onc * W.post
W["tr"] = W.year - 2021
rows = []
for ser in ["open8", "retro", "rct", "prosp"]:
    for lab, f in [("FE only", f"{ser} ~ zx + oncx + C(term) + C(year)"),
                   ("+ cond linear trends", f"{ser} ~ zx + oncx + C(term) + C(year) + C(term):tr")]:
        m = smf.glm(f, W, family=sm.families.Poisson(), offset=np.log(W["all"])).fit(cov_type="cluster", cov_kwds={"groups": pd.factorize(W.term)[0]})
        lo, hi = m.conf_int().loc["zx"]; rows.append(dict(series=ser, spec=lab, b=m.params["zx"], lo=lo, hi=hi, p=m.pvalues["zx"]))
    # event study
    Wx = W.copy(); terms = []
    for y in range(2016, 2026):
        if y == 2021: continue
        Wx[f"z{y}"] = Wx.z_clock * (Wx.year == y); Wx[f"o{y}"] = Wx.onc * (Wx.year == y); terms += [f"z{y}", f"o{y}"]
    m = smf.glm(f"{ser} ~ " + " + ".join(terms) + " + C(term) + C(year)", Wx, family=sm.families.Poisson(), offset=np.log(Wx["all"])).fit(
        cov_type="cluster", cov_kwds={"groups": pd.factorize(Wx.term)[0]})
    for y in range(2016, 2026):
        if y == 2021: continue
        rows.append(dict(series=ser, spec=f"ES {y}", b=m.params[f"z{y}"], lo=m.conf_int().loc[f"z{y}"][0], hi=m.conf_int().loc[f"z{y}"][1], p=m.pvalues[f"z{y}"]))
R = pd.DataFrame(rows); R.to_csv("designA_ppml_trends_es.csv", index=False)
R["s"] = R.b.round(3).astype(str) + " (" + R.p.round(3).astype(str) + ")"
print(R.pivot_table(index="spec", columns="series", values="s", aggfunc="first").to_string())
