import os
"""Mission 1.1 - forensic decomposition of the OpenAlex physical-deployment sign flip.

Exact additive "gradient accounting": for SciNet subfield s, annualised arithmetic growth of all-venue output
    y_s = 100 * (N_s,b - N_s,a) / N_s,a / (b - a)  =  sum_k 100 * (K_s,b - K_s,a) / N_s,a / (b - a)
Because OLS is linear in the outcome, slope(y on z | domain FE) = sum_k slope(c_k on z | domain FE) EXACTLY.
Components k (mutually exclusive by construction; residual absorbs the rest):
  R      repositories (exact: OQL topic x year table, source type = repository, article|preprint|conference-paper)
  Jbal   7,802 balanced continuously publishing journals (the balanced-panel analysis min50 stable3x), topic-share allocated
  Jnew   journals essentially absent before 2020 (sum 2015-19 counts < 50), topic-share allocated
  Jold   all other journals with lifetime works > 1000, topic-share allocated
  X      residual = N - R - Jbal - Jnew - Jold  (small journals < 1000 works, conferences, unsourced works,
         book series, type mismatch because source counts_by_year include all work types)
Journal counts are scaled by a year-specific factor so that the large-journal total matches the journal-type
article|preprint|conference-paper total from OpenAlex (uniform across subfields, so it cannot create a gradient).
Also: apples-to-apples estimand table and balanced-panel survivorship robustness.
"""
import json, os
import numpy as np, pandas as pd, statsmodels.formula.api as smf

ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", ".."))
A2 = os.path.join(ROOT, "analysis", "01_balanced_panel")
HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "..", "out")
CACHE = os.path.join(HERE, "..", "cache")
KEYS = ["domain", "field", "subfield"]
YEARS = list(range(2015, 2026))

mp = pd.read_csv(os.path.join(ROOT, "data", "inputs", "05_direction_of_science", "openalex_topic_subfield_mapping.csv"))
feats = pd.read_csv(f"{ROOT}/data/inputs/05_direction_of_science/scinet_318_subfields_features.csv")
tmap = mp.set_index("topic_id")[KEYS]

# --- N: all-venue panel (as used by the manuscript) -------------------------------------------------
p = pd.read_csv(f"{ROOT}/data/inputs/05_direction_of_science/openalex_318_subfields_panel_2015_2026.csv")
N = p.pivot_table(index=KEYS, columns="year", values="works_core", aggfunc="sum")[YEARS]

# --- R: repositories, exact by topic ----------------------------------------------------------------
r = pd.read_csv(f"{CACHE}/oql_repository_topic_year_2015_2025.csv")
r["topic_id"] = r["topic id"].str.replace("T", "").astype(int)
n_repo_raw = len(r)
r = r.merge(mp[["topic_id"] + KEYS], on="topic_id", how="inner")
R = r.pivot_table(index=KEYS, columns="year", values="count", aggfunc="sum").reindex(columns=YEARS).fillna(0)
print(f"Repository crosswalk drops {n_repo_raw - len(r):,} of {n_repo_raw:,} rows")

# --- journals: topic-share allocation ---------------------------------------------------------------
J = pd.read_csv(f"{ROOT}/data/inputs/05_direction_of_science/sources_journals_compact.csv.gz",
                converters={"tops": json.loads}, keep_default_na=False)
bal_ids = set(pd.read_csv(f"{A2}/balanced_journals_min50.csv").id)
pre = J[[f"w_{y}" for y in range(2015, 2020)]].sum(axis=1)
J["cls"] = np.where(J.id.isin(bal_ids), "Jbal", np.where(pre < 50, "Jnew", "Jold"))
print(J.cls.value_counts().to_dict())
# scale factor per year: journal-type article|preprint|conf total (OpenAlex, core corpus, 2026-12-04) / sum of large-journal counts
st = json.load(open(f"{CACHE}/mcp/year_sourcetype.json"))["rows"]
jt = {int(y): n for y, t, n, _, _ in st if t == "journal"}
scale = {y: jt[y] / J[f"w_{y}"].sum() for y in YEARS}
print("journal scale factors:", {y: round(v, 3) for y, v in scale.items()})
alloc = []
for i, row in J.iterrows():
    tt = [(t, c) for t, c in row.tops if t in tmap.index]
    tot = sum(c for _, c in tt)
    if tot == 0:
        continue
    for t, c in tt:
        alloc.append((i, t, c / tot))
A = pd.DataFrame(alloc, columns=["j", "topic_id", "share"]).merge(mp[["topic_id"] + KEYS], on="topic_id")
A["cls"] = J.loc[A.j, "cls"].values
for y in YEARS:
    A[y] = A.share * J.loc[A.j, f"w_{y}"].values * scale[y]
comp = {"R": R}
for c in ["Jbal", "Jnew", "Jold"]:
    comp[c] = A[A.cls == c].groupby(KEYS)[YEARS].sum()

idx = N.index
for k in comp:
    comp[k] = comp[k].reindex(idx).fillna(0)
comp["X"] = N - sum(comp[k] for k in ["R", "Jbal", "Jnew", "Jold"])

F = feats.set_index(KEYS)[["physical_deployment_paper_hw"]].reindex(idx)
ok = (N > 0).all(axis=1) & F.physical_deployment_paper_hw.notna()
print("subfields used:", ok.sum())
z = (F.physical_deployment_paper_hw - F.physical_deployment_paper_hw[ok].mean()) / F.physical_deployment_paper_hw[ok].std()

# level shares (descriptive)
shares = pd.DataFrame({k: comp[k][ok].sum() / N[ok].sum() for k in comp}).T
shares.to_csv(f"{OUT}/gradient_accounting_component_shares.csv")
print("\nComponent shares of all-venue output (sum over subfields):\n", shares[[2015, 2019, 2022, 2024, 2025]].round(3))

WINDOWS = {"pre_2015_19": (2015, 2019), "post_2022_25": (2022, 2025), "jump_2024_25": (2024, 2025), "covid_2019_22": (2019, 2022)}


def fit(y, d, fe="domain"):
    df = pd.DataFrame({"y": y, "z": z[ok], "domain": d.domain, "field": d.field}).dropna()
    m = smf.ols(f"y ~ z + C({fe})", df).fit(cov_type="HC3")
    lo, hi = m.conf_int().loc["z"]
    return m.params["z"], lo, hi, m.pvalues["z"]


d = idx[ok].to_frame(index=False).set_index(idx[ok])
rows = []
contrib = {}
for wn, (a, b) in WINDOWS.items():
    base = N.loc[ok, a]
    tot = 100 * (N.loc[ok, b] - base) / base / (b - a)
    contrib[(wn, "TOTAL")] = tot
    for k in comp:
        contrib[(wn, k)] = 100 * (comp[k].loc[ok, b] - comp[k].loc[ok, a]) / base / (b - a)
# post - pre (difference of annualised arithmetic growth) is also exactly additive
for k in list(comp) + ["TOTAL"]:
    contrib[("post_minus_pre", k)] = contrib[("post_2022_25", k)] - contrib[("pre_2015_19", k)]
for fe in ["domain", "field"]:
    for (wn, k), y in contrib.items():
        b_, lo, hi, pv = fit(y, d, fe)
        rows.append(dict(window=wn, component=k, fe=fe, slope=b_, lo=lo, hi=hi, p=pv, mean_contrib=y.mean()))
res = pd.DataFrame(rows)
# check additivity
chk = res[res.component != "TOTAL"].groupby(["window", "fe"]).slope.sum() - res[res.component == "TOTAL"].set_index(["window", "fe"]).slope
print("\nmax additivity error:", float(chk.abs().max()))
res.to_csv(f"{OUT}/gradient_accounting_slopes.csv", index=False)
pd.set_option("display.width", 200)
res["s"] = res.slope.round(2).astype(str) + " [" + res.lo.round(2).astype(str) + "," + res.hi.round(2).astype(str) + "] p=" + res.p.round(3).astype(str)
print(res[res.fe == "domain"].pivot_table(index="component", columns="window", values="s", aggfunc="first").to_string())
print(res[res.fe == "field"].pivot_table(index="component", columns="window", values="s", aggfunc="first").to_string())

# log-growth reproduction of manuscript numbers (sanity)
lg = lambda a, b: 100 * (np.log(N.loc[ok, b]) - np.log(N.loc[ok, a])) / (b - a)
dd = pd.DataFrame({"g25": lg(2024, 2025), "gpost": lg(2022, 2025), "gpre": lg(2015, 2019), "gcov": lg(2019, 2022), "z": z[ok], "domain": d.domain})
for f_ in ["g25 ~ z + C(domain)", "gpost ~ z + C(domain)", "gpost ~ z + gpre + gcov + C(domain)"]:
    m = smf.ols(f_, dd).fit(cov_type="HC3")
    print(f"[sanity log] {f_:40s} b={m.params['z']:+.3f} p={m.pvalues['z']:.2g}")

# corr of z with component base shares
cs = pd.DataFrame({k: comp[k].loc[ok, 2022] / N.loc[ok, 2022] for k in comp})
cs["z"] = z[ok]
print("\ncorr(z_phys, component share in 2022):\n", cs.corr()["z"].round(3))
cs.corr()["z"].to_csv(f"{OUT}/gradient_accounting_corr_z_share2022.csv")

# ---------------------------------------------------------------------------------------------------
# EXACT three-way decomposition for 2022->2025 (no allocation): R (repositories) + O (conference, book series,
# ebook platform, other, unknown source) + J (journals = N - R - O, exact up to snapshot differences)
o = pd.read_csv(f"{CACHE}/oql_othervenue_topic_2022_2025.csv")
o["topic_id"] = o["topic id"].str.replace("T", "").astype(int)
other_mapped = o.merge(mp[["topic_id"] + KEYS], on="topic_id")
print(f"Other-venue crosswalk drops {len(o) - len(other_mapped):,} of {len(o):,} rows")
O = other_mapped.pivot_table(index=KEYS, columns="year", values="count", aggfunc="sum").reindex(index=idx, columns=[2022, 2025]).fillna(0)
Jx = N[[2022, 2025]] - R[[2022, 2025]] - O
print("\nExact 2022/2025 totals: N", N[[2022, 2025]].sum().to_dict(), "R", R[[2022, 2025]].sum().to_dict(), "O", O.sum().to_dict(), "J", Jx.sum().to_dict())
print("negative J cells:", int((Jx < 0).sum().sum()))
base = N.loc[ok, 2022]
ex = {"TOTAL": 100 * (N.loc[ok, 2025] - base) / base / 3,
      "R_repositories": 100 * (R.loc[ok, 2025] - R.loc[ok, 2022]) / base / 3,
      "O_conf_bookseries_unsourced": 100 * (O.loc[ok, 2025] - O.loc[ok, 2022]) / base / 3,
      "J_journals_exact": 100 * (Jx.loc[ok, 2025] - Jx.loc[ok, 2022]) / base / 3}
# within J: balanced (allocated, scaled to article-type with the year factor) vs all other journals (exact minus allocated)
jb = comp["Jbal"]
ex["J_balanced_alloc"] = 100 * (jb.loc[ok, 2025] - jb.loc[ok, 2022]) / base / 3
ex["J_nonbalanced_exact_minus_alloc"] = ex["J_journals_exact"] - ex["J_balanced_alloc"]
# Change only the annual scaling of the journal counts, holding the denominator and support fixed.
raw_balanced_growth = jb.loc[ok, 2025] / scale[2025] - jb.loc[ok, 2022] / scale[2022]
ex["J_balanced_alloc_unscaled"] = 100 * raw_balanced_growth / base / 3
ex["J_nonbalanced_residual_unscaled"] = ex["J_journals_exact"] - ex["J_balanced_alloc_unscaled"]
erows = []
for fe in ["domain", "field"]:
    for k, y in ex.items():
        b_, lo, hi, pv = fit(y, d, fe)
        erows.append(dict(window="post_2022_25_exact", component=k, fe=fe, slope=b_, lo=lo, hi=hi, p=pv, mean_contrib=y.mean()))
E = pd.DataFrame(erows); E.to_csv(f"{OUT}/gradient_accounting_exact_2022_25.csv", index=False)
print(E.round(3).to_string(index=False))
sh = pd.DataFrame({"R": R.loc[ok, 2022] / N.loc[ok, 2022], "O": O.loc[ok, 2022] / N.loc[ok, 2022], "J": Jx.loc[ok, 2022] / N.loc[ok, 2022], "z": z[ok]})
print("corr(z, 2022 share):", sh.corr()["z"].round(3).to_dict())
