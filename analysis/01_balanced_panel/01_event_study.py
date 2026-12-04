"""Year-by-year dynamic event study of the physical_deployment slope, CWTS-core vs all-venue."""
import pandas as pd, numpy as np, statsmodels.formula.api as smf
from es_common import *
rows = []
for which in ["core", "allv"]:
    m = load_wide(which)
    print(f"\n==== {which}  n={len(m)}  totals:", {y: int(m[f'n_{y}'].sum()) for y in YEARS})
    for fe in ["domain", "field"]:
        for y in YEARS[1:]:
            r = smf.ols(f"g_{y} ~ z_physical_deployment_paper_hw + C({fe})", m).fit(cov_type="HC3")
            v = "z_physical_deployment_paper_hw"; ci = r.conf_int().loc[v]
            rows.append(dict(panel=which, fe=fe, year=f"{y-1}->{y}", b=r.params[v], lo=ci[0], hi=ci[1], p=r.pvalues[v], n=int(r.nobs),
                             total_growth_pct=100*(m[f'n_{y}'].sum()/m[f'n_{y-1}'].sum()-1)))
out = pd.DataFrame(rows)
out.to_csv("es_yearly_slopes.csv", index=False)
pd.set_option("display.width", 200)
print(out.round(3).to_string(index=False))
