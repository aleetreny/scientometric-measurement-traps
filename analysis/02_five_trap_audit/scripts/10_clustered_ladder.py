"""Field-clustered inference for all six universes of the estimand ladder.
Reads the self-contained subfield-level panel data/inputs/05_direction_of_science/universes_6_subfield_panel.csv.gz
and runs the identical domain-FE specifications with HC3 and with SEs clustered on the 34 SciNet fields.
Output: out/estimand_ladder_clustered.csv
"""
import os

import numpy as np
import pandas as pd
import statsmodels.formula.api as smf
from scipy.stats import t

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.abspath(os.path.join(HERE, "..", "..", ".."))
OUT = os.path.join(HERE, "..", "out")
INP = os.path.join(REPO, "data", "inputs")
KEYS = ["domain", "field", "subfield"]
YEARS = list(range(2015, 2026))
YCOLS = [str(y) for y in YEARS]

feats = pd.read_csv(f"{INP}/05_direction_of_science/scinet_318_subfields_features.csv").set_index(KEYS)
up = pd.read_csv(f"{INP}/05_direction_of_science/universes_6_subfield_panel.csv.gz")

rows = []
for name, grp in up.groupby("universe", sort=True):
    M = grp.set_index(KEYS)[YCOLS].astype(float)
    M.columns = YEARS
    zraw = feats.physical_deployment_paper_hw.reindex(M.index)
    ok = (M[YEARS] >= 20).all(axis=1) & zraw.notna()
    z = (zraw[ok] - zraw[ok].mean()) / zraw[ok].std()
    lg = lambda a, b: 100 * (np.log(M.loc[ok, b]) - np.log(M.loc[ok, a])) / (b - a)
    d = pd.DataFrame({
        "gpre": lg(2015, 2019),
        "gcov": lg(2019, 2022),
        "gpost": lg(2022, 2025),
        "g25": lg(2024, 2025),
        "z": z,
    })
    d["dpp"] = d.gpost - d.gpre
    d = d.join(M.loc[ok].index.to_frame(index=False).set_index(M.loc[ok].index))
    groups = pd.factorize(d.field)[0]
    for lab, f_ in [
        ("principal", "gpost ~ z + gpre + gcov + C(domain)"),
        ("post-pre", "dpp ~ z + C(domain)"),
        ("2024->25", "g25 ~ z + C(domain)"),
        ("pre placebo 2015-19", "gpre ~ z + C(domain)"),
    ]:
        m1 = smf.ols(f_, d).fit(cov_type="HC3")
        m2 = smf.ols(f_, d).fit(cov_type="cluster", cov_kwds={"groups": groups})
        rows.append(dict(
            universe=name, spec=lab, n=int(m1.nobs), b=m1.params.z,
            se_hc3=m1.bse.z, p_hc3=m1.pvalues.z,
            se_field_cluster=m2.bse.z, p_field_cluster=m2.pvalues.z,
            n_clusters=d.field.nunique(),
        ))

res = pd.DataFrame(rows)
lad = pd.read_csv(f"{OUT}/estimand_ladder.csv").query("fe == 'domain'")
for _, r in res.iterrows():
    ref = lad[lad.universe.str.startswith(r.universe[0]) & lad.spec.str.startswith(r.spec.split()[0])]
    assert abs(ref.b.iloc[0] - r.b) < 1e-9, (r.universe, r.spec, ref.b.iloc[0], r.b)
res.to_csv(f"{OUT}/estimand_ladder_clustered.csv", index=False)
print(res[res.spec == "principal"][["universe", "n", "b", "se_hc3", "p_hc3", "se_field_cluster", "p_field_cluster"]].round(4).to_string(index=False))

# Matched subfields, with a common standardisation in each comparison.
panel = {name.split()[0]: grp.set_index(KEYS)[YCOLS].astype(float)
         for name, grp in up.groupby("universe")}
paired_rows = []
for left, right, spec in [("1", "6", "placebo"), ("1", "6", "principal"), ("5", "6", "principal")]:
    a, b = panel[left].align(panel[right], join="inner", axis=0)
    zraw = feats.physical_deployment_paper_hw.reindex(a.index)
    ok = a.ge(20).all(axis=1) & b.ge(20).all(axis=1) & zraw.notna()
    z = (zraw[ok] - zraw[ok].mean()) / zraw[ok].std()
    groups = z.index.get_level_values("field")

    def sample(counts):
        log = np.log(counts.loc[ok])
        return pd.DataFrame(dict(z=z, gpre=25 * (log["2019"] - log["2015"]),
                                 gcov=100 / 3 * (log["2022"] - log["2019"]),
                                 gpost=100 / 3 * (log["2025"] - log["2022"]))).reset_index()

    da, db = sample(a), sample(b)
    if spec == "placebo":
        da["difference"] = da.gpre - db.gpre
        fit = smf.ols("difference ~ z + C(domain)", da).fit(
            cov_type="cluster", cov_kwds={"groups": groups})
        term = "z"
        slope_left = smf.ols("gpre ~ z + C(domain)", da).fit().params.z
        slope_right = smf.ols("gpre ~ z + C(domain)", db).fit().params.z
    else:
        stacked = pd.concat([db.assign(left=0), da.assign(left=1)])
        fit = smf.ols("gpost ~ left * (z + gpre + gcov + C(domain))", stacked).fit(
            cov_type="cluster", cov_kwds={"groups": stacked.field})
        term = "left:z"
        slope_right = fit.params.z
        slope_left = slope_right + fit.params[term]
    delta, se = fit.params[term], fit.bse[term]
    crit = t.ppf(.975, groups.nunique() - 1)
    paired_rows.append(dict(left=left, right=right, spec=spec, n=len(z),
                            b_left=slope_left, b_right=slope_right, delta=delta, se=se,
                            p_normal=fit.pvalues[term], p_t=2 * t.sf(abs(delta / se), groups.nunique() - 1),
                            lo_t=delta - crit * se, hi_t=delta + crit * se))
paired = pd.DataFrame(paired_rows)
paired.to_csv(f"{OUT}/estimand_ladder_paired_common_support.csv", index=False)
print(paired.round(4).to_string(index=False))
