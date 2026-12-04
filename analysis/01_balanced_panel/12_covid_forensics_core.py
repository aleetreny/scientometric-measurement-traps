"""Where does the CWTS-core 2019-22 negative step come from? Drop domains; cumulative levels vs 2019 by sample."""
import pandas as pd, numpy as np, statsmodels.formula.api as smf
from es_common import *
V = "z_physical_deployment_paper_hw"
m = pd.read_csv("panel_wide_core.csv")
rows = []
for lab, sub in [("all", m), ("ex-Health", m[m.domain != "Health Sciences"]), ("ex-Health&Life", m[~m.domain.isin(["Health Sciences", "Life Sciences"])]),
                 ("ex-Arts&Hum", m[m.domain != "Arts & Humanities"]), ("STEM only", m[m.domain.isin(["Physical Sciences", "Life Sciences", "Health Sciences", "Formal Sciences"])]),
                 ("Physical+Life only", m[m.domain.isin(["Physical Sciences", "Life Sciences"])])]:
    sub = sub.copy(); sub[V] = (sub.physical_deployment_paper_hw - sub.physical_deployment_paper_hw.mean()) / sub.physical_deployment_paper_hw.std()
    for dep in ["g_2020", "g_2021", "g_2022", "g_2023", "g_2024", "g_2025", "d_covid_pre", "d_post_pre", "d_post_covid", "cum_2022", "cum_2025"]:
        r = smf.ols(f"{dep} ~ {V} + C(domain)", sub).fit(cov_type="HC3")
        rows.append(dict(sample=lab, n=int(r.nobs), dep=dep, b=r.params[V], p=r.pvalues[V]))
R = pd.DataFrame(rows); R.to_csv("covid_forensics_core_by_sample.csv", index=False)
R["s"] = R.b.round(2).astype(str) + " (" + R.p.round(3).astype(str) + ")"
pd.set_option("display.width", 250)
print(R.pivot_table(index="dep", columns="sample", values="s", aggfunc="first").to_string())
# Health Sciences core growth 2019->20 vs others
for d, g in m.groupby("domain"):
    print(f"{d:20s} core growth 2019->20 {100*(g.n_2020.sum()/g.n_2019.sum()-1):5.1f}%  2021->22 {100*(g.n_2022.sum()/g.n_2021.sum()-1):5.1f}%  2022->25 {100*(g.n_2025.sum()/g.n_2022.sum()-1):5.1f}%  mean phys {g.physical_deployment_paper_hw.mean():.2f}")
