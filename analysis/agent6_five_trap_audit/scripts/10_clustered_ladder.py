"""Field-clustered inference for the estimand ladder, for the universes whose subfield panels are stored in
data/inputs/ (universe 1, all venues; universe 4, CWTS-core articles). Same specifications as
02b_estimand_ladder_and_survivorship.py (domain FE), with HC3 and with SEs clustered on the 34 SciNet fields.
Universes 2, 3, 5 and 6 need the OpenAlex topic-to-subfield crosswalk and journal topic profiles, which are
not yet stored in data/inputs/; their field-clustered SEs are therefore not reported here.

Output: out/estimand_ladder_clustered.csv
"""
import os

import numpy as np
import pandas as pd
import statsmodels.formula.api as smf

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.abspath(os.path.join(HERE, "..", "..", ".."))
OUT = os.path.join(HERE, "..", "out")
INP = os.path.join(REPO, "data", "inputs")
KEYS = ["domain", "field", "subfield"]
YEARS = list(range(2015, 2026))

feats = pd.read_csv(f"{INP}/05_direction_of_science/scinet_318_subfields_features.csv").set_index(KEYS)
p = pd.read_csv(f"{INP}/05_direction_of_science/openalex_318_subfields_panel_2015_2026.csv")
N = p.pivot_table(index=KEYS, columns="year", values="works_core", aggfunc="sum")[YEARS]
core = pd.read_csv(f"{INP}/manuscript_data/openalex_318_cwts_core_journals.csv").set_index(KEYS)
core.columns = [int(c.split("_")[-1]) for c in core.columns]
UNIV = {"1 all-venue": N, "4 CWTS-core articles": core.reindex(N.index)}
zraw = feats.physical_deployment_paper_hw.reindex(N.index)

rows = []
for name, M in UNIV.items():
    M = M.astype(float)
    ok = (M[YEARS] >= 20).all(axis=1) & zraw.notna()
    z = (zraw[ok] - zraw[ok].mean()) / zraw[ok].std()
    lg = lambda a, b: 100 * (np.log(M.loc[ok, b]) - np.log(M.loc[ok, a])) / (b - a)
    d = pd.DataFrame({"gpre": lg(2015, 2019), "gcov": lg(2019, 2022), "gpost": lg(2022, 2025), "g25": lg(2024, 2025),
                      "z": z})
    d["dpp"] = d.gpost - d.gpre
    d = d.join(M.loc[ok].index.to_frame(index=False).set_index(M.loc[ok].index))
    groups = pd.factorize(d.field)[0]
    for lab, f_ in [("principal", "gpost ~ z + gpre + gcov + C(domain)"), ("post-pre", "dpp ~ z + C(domain)"),
                    ("2024->25", "g25 ~ z + C(domain)"), ("pre placebo 2015-19", "gpre ~ z + C(domain)")]:
        m1 = smf.ols(f_, d).fit(cov_type="HC3")
        m2 = smf.ols(f_, d).fit(cov_type="cluster", cov_kwds={"groups": groups})
        rows.append(dict(universe=name, spec=lab, n=int(m1.nobs), b=m1.params.z, se_hc3=m1.bse.z, p_hc3=m1.pvalues.z,
                         se_field_cluster=m2.bse.z, p_field_cluster=m2.pvalues.z, n_clusters=d.field.nunique()))
res = pd.DataFrame(rows)
lad = pd.read_csv(f"{OUT}/estimand_ladder.csv").query("fe == 'domain'")
for _, r in res.iterrows():  # reproduce the stored HC3 estimates exactly
    ref = lad[lad.universe.str.startswith(r.universe[0]) & lad.spec.str.startswith(r.spec.split()[0])]
    assert abs(ref.b.iloc[0] - r.b) < 1e-9, (r.universe, r.spec, ref.b.iloc[0], r.b)
res.to_csv(f"{OUT}/estimand_ladder_clustered.csv", index=False)
print(res.round(4).to_string())
