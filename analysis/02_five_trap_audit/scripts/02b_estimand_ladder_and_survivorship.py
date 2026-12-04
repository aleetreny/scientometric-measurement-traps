import os
"""Mission 1.4 hardening of the sign flip.
(a) Estimand ladder: the SAME subfield-level specifications applied to successively cleaner universes
    (the manuscript compares a subfield-level -2.16 with a journal-level +0.66: different estimands).
(b) Survivorship: the balanced-panel analysis's balanced panel conditions on >=50 works in EVERY year through 2025 (selection on
    post-period outcomes). Re-define balance on 2015-2022 only and let journals shrink/exit afterwards.
"""
import json, os
import numpy as np, pandas as pd, statsmodels.formula.api as smf

ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", ".."))
A2 = os.path.join(ROOT, "analysis", "01_balanced_panel")
HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "..", "out"); CACHE = os.path.join(HERE, "..", "cache")
KEYS = ["domain", "field", "subfield"]; YEARS = list(range(2015, 2026))
mp = pd.read_csv(os.path.join(ROOT, "data", "inputs", "05_direction_of_science", "openalex_topic_subfield_mapping.csv"))
feats = pd.read_csv(f"{ROOT}/data/inputs/05_direction_of_science/scinet_318_subfields_features.csv").set_index(KEYS)
tmap = mp.set_index("topic_id")[KEYS]

p = pd.read_csv(f"{ROOT}/data/inputs/05_direction_of_science/openalex_318_subfields_panel_2015_2026.csv")
N = p.pivot_table(index=KEYS, columns="year", values="works_core", aggfunc="sum")[YEARS]
core = pd.read_csv(f"{ROOT}/data/inputs/manuscript_data/openalex_318_cwts_core_journals.csv").set_index(KEYS)
core.columns = [int(c.split("_")[-1]) for c in core.columns]
r = pd.read_csv(f"{CACHE}/oql_repository_topic_year_2015_2025.csv"); r["topic_id"] = r["topic id"].str.replace("T", "").astype(int)
R = r.merge(mp[["topic_id"] + KEYS], on="topic_id").pivot_table(index=KEYS, columns="year", values="count", aggfunc="sum").reindex(index=N.index, columns=YEARS).fillna(0)

recs = []
for ln in open(f"{A2}/data_oa/sources_journals.jsonl"):
    for s in json.loads(ln)["results"]:
        cby = {c["year"]: c["works_count"] for c in s.get("counts_by_year") or []}
        tops = [(int(t["id"].split("T")[-1]), t["count"]) for t in (s.get("topics") or [])]
        recs.append(dict(id=s["id"], **{f"w_{y}": cby.get(y, 0) for y in YEARS}, tops=tops))
J = pd.DataFrame(recs).drop_duplicates("id").reset_index(drop=True)
alloc = []
for i, row in J.iterrows():
    tt = [(t, c) for t, c in row.tops if t in tmap.index]; tot = sum(c for _, c in tt)
    for t, c in tt:
        alloc.append((i, t, c / tot))
A = pd.DataFrame(alloc, columns=["j", "topic_id", "share"]).merge(mp[["topic_id"] + KEYS], on="topic_id")
for y in YEARS:
    A[y] = A.share * J.loc[A.j, f"w_{y}"].values


def reagg(mask):
    return A[np.asarray(mask)[A.j.values]].groupby(KEYS)[YEARS].sum().reindex(N.index).fillna(0)


W = J[[f"w_{y}" for y in YEARS]].values
bal_agent2 = J.id.isin(set(pd.read_csv(f"{A2}/balanced_journals_min50.csv").id)).values
pre_only = (J[[f"w_{y}" for y in range(2015, 2023)]].min(axis=1) >= 50) & \
           (J.w_2019 / J.w_2015).between(1 / 3, 3) & (J.w_2022 / J.w_2019).between(1 / 3, 3)
pre_only = pre_only.values
all_large = np.ones(len(J), bool)
print("balanced (balanced-panel, survive to 2025):", bal_agent2.sum(), "| balanced on 2015-22 only:", pre_only.sum(),
      "| of which shrink below 50 in some 2023-25 year:", (pre_only & ~(J[[f"w_{y}" for y in (2023, 2024, 2025)]].min(axis=1) >= 50).values).sum())

UNIV = {
    "1 all-venue (manuscript)": N,
    "2 all-venue minus repositories": N - R,
    "3 large journals (>1000 works), allocated": reagg(all_large),
    "4 CWTS-core articles (is_core, type:article)": core.reindex(N.index),
    "5 balanced on 2015-22 only (exits allowed)": reagg(pre_only),
    "6 balanced balanced-panel (survive to 2025)": reagg(bal_agent2),
}
zraw = feats.physical_deployment_paper_hw.reindex(N.index)
rows = []
for name, M in UNIV.items():
    M = M.astype(float)
    ok = (M[YEARS] >= 20).all(axis=1) & zraw.notna()
    z = (zraw[ok] - zraw[ok].mean()) / zraw[ok].std()
    lg = lambda a, b: 100 * (np.log(M.loc[ok, b]) - np.log(M.loc[ok, a])) / (b - a)
    d = pd.DataFrame({"gpre": lg(2015, 2019), "gcov": lg(2019, 2022), "gpost": lg(2022, 2025), "g25": lg(2024, 2025), "z": z})
    d["dpp"] = d.gpost - d.gpre
    d = d.join(M.loc[ok].index.to_frame(index=False).set_index(M.loc[ok].index))
    for lab, f_ in [("principal g_post|g_pre+g_covid (the -2.16 spec)", "gpost ~ z + gpre + gcov + C({fe})"),
                    ("post-pre", "dpp ~ z + C({fe})"), ("2024->25", "g25 ~ z + C({fe})"), ("pre placebo 2015-19", "gpre ~ z + C({fe})")]:
        for fe in ["domain", "field"]:
            m = smf.ols(f_.format(fe=fe), d).fit(cov_type="HC3"); lo, hi = m.conf_int().loc["z"]
            rows.append(dict(universe=name, n=int(m.nobs), spec=lab, fe=fe, b=m.params["z"], lo=lo, hi=hi, p=m.pvalues["z"],
                             works_2025=float(M.loc[ok, 2025].sum())))
res = pd.DataFrame(rows)
res.to_csv(f"{OUT}/estimand_ladder.csv", index=False)
res["s"] = res.b.map("{:+.2f}".format) + " [" + res.lo.map("{:+.2f}".format) + "," + res.hi.map("{:+.2f}".format) + "] p=" + res.p.map("{:.3f}".format)
pd.set_option("display.width", 250); pd.set_option("display.max_colwidth", 60)
for fe in ["domain", "field"]:
    print(f"\n=== FE = {fe} ===")
    print(res[res.fe == fe].pivot_table(index="universe", columns="spec", values="s", aggfunc="first").to_string())
print(res.groupby("universe")[["n", "works_2025"]].first())
