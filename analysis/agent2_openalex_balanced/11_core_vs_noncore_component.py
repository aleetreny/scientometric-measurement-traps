"""Split all-venue subfield counts into CWTS-core journal articles and the non-core remainder (non-core journals + repositories
+ preprints + conference papers) and run the yearly slope on each component. Shows where the all-venue gradient lives."""
import pandas as pd, numpy as np, statsmodels.formula.api as smf
from es_common import *
V = "z_physical_deployment_paper_hw"
core = pd.read_csv(CORE); p = pd.read_csv(ALLV)
allv = p.pivot_table(index=KEYS, columns="year", values="works_core", aggfunc="sum").reset_index()
f = pd.read_csv(FEATS)
m = allv.merge(core, on=KEYS).merge(f[KEYS + ["physical_deployment_paper_hw"]], on=KEYS)
for y in YEARS:
    m[f"nc_{y}"] = m[y] - m[f"core_j_{y}"]; m[f"c_{y}"] = m[f"core_j_{y}"]; m[f"a_{y}"] = m[y]
m = m[(m[[f"nc_{y}" for y in YEARS] + [f"c_{y}" for y in YEARS]] > 0).all(axis=1)].copy()
m[V] = (m.physical_deployment_paper_hw - m.physical_deployment_paper_hw.mean()) / m.physical_deployment_paper_hw.std()
rows = []
for comp, lab in [("a", "all-venue"), ("c", "CWTS-core articles"), ("nc", "non-core remainder")]:
    for y in YEARS[1:]:
        m["g"] = 100 * np.log(m[f"{comp}_{y}"] / m[f"{comp}_{y-1}"])
        r = smf.ols(f"g ~ {V} + C(domain)", m).fit(cov_type="HC3")
        rows.append(dict(component=lab, year=f"{y-1}->{y}", b=r.params[V], p=r.pvalues[V], total_growth=100 * (m[f"{comp}_{y}"].sum() / m[f"{comp}_{y-1}"].sum() - 1)))
    # pooled post-pre
    m["d"] = (100 * np.log(m[f"{comp}_2025"] / m[f"{comp}_2022"]) / 3) - (100 * np.log(m[f"{comp}_2019"] / m[f"{comp}_2015"]) / 4)
    r = smf.ols(f"d ~ {V} + C(domain)", m).fit(cov_type="HC3")
    rows.append(dict(component=lab, year="post(22-25)-pre(15-19) ann.", b=r.params[V], p=r.pvalues[V], total_growth=np.nan))
R = pd.DataFrame(rows); R.to_csv("core_vs_noncore_yearly_slopes.csv", index=False)
print(R.round(3).to_string(index=False))
sh = {y: m[f"nc_{y}"].sum() / m[f"a_{y}"].sum() for y in YEARS}; print("non-core share of all-venue:", {k: round(v, 3) for k, v in sh.items()})
# share of the 2024->25 subfield-level all-venue increase that is non-core
d_nc = m.nc_2025 - m.nc_2024; d_a = m.a_2025 - m.a_2024
print("non-core share of 2024->25 increase (318 subfields):", round(d_nc.sum() / d_a.sum(), 3))
m["nc_share_2022"] = m.nc_2022 / m.a_2022
print("corr(z_phys, non-core share 2022):", round(m[V].corr(m.nc_share_2022), 3))

# Shift-share indexing control: predicted all-venue growth if each subfield's core and non-core components grew at aggregate rates
print("\n=== all-venue slope with shift-share indexing-exposure control ===")
out = []
for y0, y1, lab in [(2024, 2025, "2024->25"), (2023, 2024, "2023->24"), (2022, 2025, "2022->25 ann.")]:
    k = (y1 - y0)
    gc = m[f"c_{y1}"].sum() / m[f"c_{y0}"].sum(); gn = m[f"nc_{y1}"].sum() / m[f"nc_{y0}"].sum()
    s = m[f"nc_{y0}"] / m[f"a_{y0}"]
    m["pred"] = 100 * np.log((1 - s) * gc + s * gn) / k
    m["g"] = 100 * np.log(m[f"a_{y1}"] / m[f"a_{y0}"]) / k
    m["nc_share0"] = s
    for fml, tag in [(f"g ~ {V} + C(domain)", "baseline"), (f"g ~ {V} + pred + C(domain)", "+ shift-share predicted growth"),
                     (f"g ~ {V} + nc_share0 + C(domain)", "+ base-year non-core share"), (f"g ~ {V} + nc_share0 + C(field)", "+ non-core share, field FE")]:
        r = smf.ols(fml, m).fit(cov_type="HC3")
        out.append(dict(window=lab, spec=tag, b=r.params[V], lo=r.conf_int().loc[V][0], hi=r.conf_int().loc[V][1], p=r.pvalues[V]))
O = pd.DataFrame(out); O.to_csv("allvenue_shiftshare_control.csv", index=False); print(O.round(3).to_string(index=False))
