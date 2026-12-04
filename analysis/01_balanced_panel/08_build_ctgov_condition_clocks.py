"""Condition-level (MeSH) empirical waiting clocks from ClinicalTrials.gov, strictly pre-AI start cohorts 2015-2018.
Clock measures per MeSH descriptor (trial counted under each of its condition MeSH terms AND their ancestors):
  km_median_days : historical Kaplan-Meier duration to actual primary completion, with ongoing statuses censored at 1 October 2025
  km_median_snapshot_days : duration with event dates and censoring aligned to the 2 December 2026 registry extract
  med_completed  : median primary_days among trials with actual primary completion
  p_gt730        : KM survival at 730 d (share still without primary completion at 2 yr)
Restricted to descriptors with >=150 eligible trials."""
import os

import pandas as pd, numpy as np
from es_common import HERE, ROOT
T = pd.read_csv(f"{ROOT}/data/inputs/03_real_clocks/clinical_trials.csv.gz", low_memory=False,
                usecols=["nct", "status", "start", "primary", "primary_type", "primary_days", "valid_start", "stop", "phase", "allocation",
                         "sponsor_group", "enrollment", "purpose"])
T["start"] = pd.to_datetime(T.start, errors="coerce"); T["primary"] = pd.to_datetime(T.primary, errors="coerce")
T = T[T.valid_start & T.start.dt.year.between(2015, 2018)].copy()
CUT = pd.Timestamp("2025-10-01")
ONGOING_STATUSES = ["RECRUITING", "ACTIVE_NOT_RECRUITING", "NOT_YET_RECRUITING", "ENROLLING_BY_INVITATION", "UNKNOWN", "SUSPENDED"]
ongoing = T.status.isin(ONGOING_STATUSES)
T["event"] = T.primary_type.eq("ACTUAL") & T.primary_days.notna()
print("Historical-clock events dated after the censoring reference:", int((T.event & T.primary.gt(CUT)).sum()))
T["dur"] = np.where(T.event, T.primary_days, np.where(ongoing, (CUT - T.start).dt.days, np.nan))
T = T[T.dur.notna() & (T.dur >= 0)]
print("eligible trials (2015-18 starts, event or censored-ongoing):", len(T), " events:", int(T.event.sum()))
MM = pd.read_csv(f"{ROOT}/data/inputs/03_real_clocks/ctgov_mesh_2015_2018.csv.gz")
MM = MM.drop_duplicates(["nct", "mesh_id"])
X = MM.merge(T, on="nct")
def km(d, e):
    o = np.argsort(d); d = d[o]; e = e[o]; n = len(d); S = 1.0; med = np.nan; s730 = np.nan
    ut = np.unique(d[e])
    for t in ut:
        nrisk = (d >= t).sum(); dev = ((d == t) & e).sum()
        Snew = S * (1 - dev / nrisk)
        if np.isnan(s730) and t > 730: s730 = S
        if np.isnan(med) and Snew <= 0.5: med = t
        S = Snew
    if np.isnan(s730): s730 = S
    return med, s730
# Compare the historical construction with a single cutoff aligned to the frozen statuses.
SNAPSHOT = pd.Timestamp("2026-12-02")
X["snapshot_event"] = X.event & X.primary.le(SNAPSHOT)
X["snapshot_dur"] = np.where(
    X.snapshot_event, X.primary_days,
    np.where(X.status.isin(ONGOING_STATUSES),
             (SNAPSHOT - X.start).dt.days, np.nan),
)
out = []
for (mid, term), g in X.groupby(["mesh_id", "term"]):
    if len(g) < 150: continue
    med, s730 = km(g.dur.values.astype(float), g.event.values.astype(bool))
    aligned = g[g.snapshot_dur.notna()]
    snapshot_med, _ = km(aligned.snapshot_dur.to_numpy(float), aligned.snapshot_event.to_numpy(bool))
    out.append(dict(km_median_snapshot_days=snapshot_med, mesh_id=mid, term=term, n_trials=len(g), n_events=int(g.event.sum()), km_median_days=med,
                    med_completed=g.loc[g.event, "dur"].median(), p_gt730=s730,
                    share_leaf=(g.kind == "leaf").mean(), share_industry=(g.sponsor_group == "industry").mean() if "industry" in set(g.sponsor_group) else np.nan,
                    share_rand=(g.allocation == "RANDOMIZED").mean(), med_enroll=g.enrollment.median(),
                    share_phase3=g.phase.fillna("").str.contains("PHASE3").mean()))
O = pd.DataFrame(out).sort_values("n_trials", ascending=False)
O.to_csv(os.path.join(HERE, "ctgov_condition_clocks_pre2019.csv"), index=False)
print(len(O), "MeSH descriptors with >=150 trials")
print(O[["term", "n_trials", "km_median_days", "med_completed", "p_gt730", "share_leaf"]].head(40).round(2).to_string(index=False))
print(O[["km_median_days", "med_completed", "p_gt730"]].corr().round(2))
print(T.sponsor_group.value_counts().head())
