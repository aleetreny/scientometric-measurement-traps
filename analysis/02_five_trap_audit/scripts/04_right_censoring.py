"""Trap 5 - temporal right-censoring and index-date lags, demonstrated on Paper 2's own waiting-clock registries.
A. ClinicalTrials.gov (279,219 registrations, snapshot 2026-12-02): completed-only medians vs Kaplan-Meier by start year.
B. PubMed editorial histories (48,458 sampled records): received->Entrez lag, snapshot completeness of received-date
   series, and the truncation bias of naive receipt-cohort review durations.
"""
import os
import numpy as np, pandas as pd
from statsmodels.stats.proportion import proportion_confint

ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", ".."))
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "out")
SNAP_CT = pd.Timestamp("2026-12-02")


def km_median(t, e):
    """Kaplan-Meier median (and S at 365/730 d). t durations (days), e event indicator."""
    t = np.asarray(t, float); e = np.asarray(e, bool)
    order = np.argsort(t); t, e = t[order], e[order]
    uniq = np.unique(t[e])
    n_at = len(t); S = 1.0; med = np.nan; s365 = s730 = np.nan
    i = 0
    surv = []
    for u in uniq:
        at_risk = (t >= u).sum(); d = ((t == u) & e).sum()
        S *= 1 - d / at_risk
        surv.append((u, S))
        if np.isnan(med) and S <= 0.5:
            med = u
    s = pd.Series([v for _, v in surv], index=[u for u, _ in surv])
    s365 = s[s.index <= 365].iloc[-1] if (s.index <= 365).any() else 1.0
    s730 = s[s.index <= 730].iloc[-1] if (s.index <= 730).any() else 1.0
    return med, 1 - s365, 1 - s730


# ---------------- A. ClinicalTrials.gov -----------------------------------------------------------------
t = pd.read_csv(f"{ROOT}/data/inputs/03_real_clocks/clinical_trials.csv.gz", low_memory=False,
                parse_dates=["start", "primary"])
t = t[t.valid_start & (t.status != "WITHDRAWN")].copy()
ongoing = {"RECRUITING", "ACTIVE_NOT_RECRUITING", "NOT_YET_RECRUITING", "ENROLLING_BY_INVITATION"}
t["event"] = (t.primary_type == "ACTUAL") & t.primary_days.notna() & (t.primary_days >= 0)
# main KM universe: events + ongoing (censored at snapshot). Terminated/suspended/unknown without actual primary excluded
# (as the balanced-panel analysis did); sensitivity: unknown-status records censored at the snapshot with a 3,650-day cap.
t["cens_days"] = (SNAP_CT - t.start).dt.days
t["start_year"] = t.start.dt.year
rows = []
for y, g in t.groupby("start_year"):
    if y < 2015 or y > 2025:
        continue
    comp = g[g.event]
    main = pd.concat([comp.assign(T=comp.primary_days, E=True),
                      g[~g.event & g.status.isin(ongoing)].assign(T=lambda d: d.cens_days, E=False)])
    med, p365, p730 = km_median(main["T"], main["E"])
    sens = pd.concat([main, g[~g.event & (g.status == "UNKNOWN")].assign(T=lambda d: d.cens_days.clip(upper=3650), E=False)])
    med_s, _, _ = km_median(sens["T"], sens["E"])
    rows.append(dict(start_year=y, n_completed=len(comp), completed_only_median=comp.primary_days.median(),
                     completed_only_p75=comp.primary_days.quantile(.75), n_ongoing_censored=int((~main.E).sum()),
                     share_censored=float((~main.E).mean()), km_median=med, km_p_done_365=p365, km_p_done_730=p730,
                     km_median_unknown_censored=med_s, max_followup_days=int(g.cens_days.max())))
A = pd.DataFrame(rows)
# pooled 2015-2025: the manuscript's headline construction vs KM
comp = t[t.event & t.start_year.between(2015, 2025)]
main = pd.concat([comp.assign(T=comp.primary_days, E=True),
                  t[~t.event & t.status.isin(ongoing) & t.start_year.between(2015, 2025)].assign(T=lambda d: d.cens_days, E=False)])
pm, p365, p730 = km_median(main["T"], main["E"])
early = t[t.event & t.start_year.between(2015, 2018)]
emain = pd.concat([early.assign(T=early.primary_days, E=True),
                   t[~t.event & t.status.isin(ongoing) & t.start_year.between(2015, 2018)].assign(T=lambda d: d.cens_days, E=False)])
em, _, _ = km_median(emain["T"], emain["E"])
pooled = dict(pooled_completed_only_n=len(comp), pooled_completed_only_median=comp.primary_days.median(),
              pooled_completed_q25=comp.primary_days.quantile(.25), pooled_completed_q75=comp.primary_days.quantile(.75),
              pooled_km_median_2015_25=pm, km_2015_18_median=em, km_p_done_365_pooled=p365, km_p_done_730_pooled=p730)
mature = main.loc[main.start_year.between(2015, 2017)]
pooled["completed_only_median_2015_25"] = comp.primary_days.median()
pooled["completed_only_median_2015_17"] = mature.loc[mature.E, "T"].median()
pooled["km_median_2015_17"], _, _ = km_median(mature["T"], mature["E"])
fixed_rows = []
for start, end in [(2016, 2019), (2023, 2024)]:
    window = main.loc[main.start_year.between(start, end)]
    assert window.loc[~window.E, "T"].ge(365).all()
    n_done = int((window.E & window["T"].le(365)).sum())
    lo, hi = proportion_confint(n_done, len(window), method="wilson")
    fixed_rows.append(dict(start=start, end=end, n=len(window), events_by365=n_done,
                           share=n_done / len(window), lo=lo, hi=hi))
pd.DataFrame(fixed_rows).to_csv(f"{OUT}/censoring_ctgov_fixed365.csv", index=False)
A.to_csv(f"{OUT}/censoring_ctgov_by_start_year.csv", index=False)
pd.Series(pooled).to_csv(f"{OUT}/censoring_ctgov_pooled.csv")
print(A.round(3).to_string(index=False)); print(pooled)
# naive "AI-era speed-up" a referee might be shown
pre = A[A.start_year.between(2016, 2019)].completed_only_median.mean(); post = A[A.start_year.between(2023, 2025)].completed_only_median.mean()
print(f"Naive completed-only median 2016-19 starts {pre:.0f} d vs 2023-25 starts {post:.0f} d -> spurious {100*(1-post/pre):.0f}% 'acceleration'")

# ---------------- B. PubMed editorial histories ----------------------------------------------------------
h = pd.read_csv(f"{ROOT}/data/inputs/02_peer_review_congestion/pubmed_histories.csv.gz", low_memory=False,
                parse_dates=["received", "accepted", "entrez"])
h = h[h.eligible == True].copy()
h["lag_rec_entrez"] = (h.entrez - h.received).dt.days
h["lag_acc_entrez"] = (h.entrez - h.accepted).dt.days
v = h[h.lag_rec_entrez.between(0, 3650)].copy()
v["ry"] = v.received.dt.year
lagtab = v.groupby("ry").lag_rec_entrez.describe(percentiles=[.25, .5, .75, .9])
print("\nreceived->Entrez lag by receipt year (sampled by publication year; recent receipt years are truncated):\n", lagtab.round(0))
# reference lag distribution: receipts 2018-2021 (fully mature by Dec 2026, sample frame pubyear 2018-2026)
reference = v[v.ry.between(2018, 2021)]
ref = reference.lag_rec_entrez
freq = ref.value_counts().sort_index()
pd.DataFrame({"lag_days": freq.index, "ecdf": freq.cumsum().values / len(ref)}).to_csv(
    f"{OUT}/censoring_pubmed_receipt_entrez_ecdf.csv", index=False)
journal_col = next(col for col in ["journal", "journal_title"] if col in reference.columns)
by_journal = reference.assign(at6=ref <= 30.44 * 6, at12=ref <= 30.44 * 12).groupby(journal_col)
print("Editorial lag sensitivity by journal (at least 30 observed receipts):")
print(by_journal[["at6", "at12"]].mean().loc[by_journal.size() >= 30].agg(["min", "max"]).to_string())
ecdf = lambda x: float((ref <= x).mean())
comp_rows = [dict(months_before_snapshot=m, share_of_eventual_records_visible=ecdf(30.44 * m)) for m in [0, 1, 2, 3, 4, 6, 9, 12, 18, 24, 36]]
C = pd.DataFrame(comp_rows)
print("\nCompleteness of a received-date series at snapshot (reference receipts 2018-21, n=%d):\n" % len(ref), C.round(3).to_string(index=False))
C.to_csv(f"{OUT}/censoring_pubmed_received_completeness.csv", index=False)
lagtab.to_csv(f"{OUT}/censoring_pubmed_lag_by_receipt_year.csv")
# naive receipt-cohort review time (all observed accepted) vs fixed-window (accept within 365 d, receipt Jan-Aug)
h["rev"] = (h.accepted - h.received).dt.days
w = h[h.rev.between(0, 3650)].copy(); w["ry"] = w.received.dt.year
naive = w.groupby("ry").rev.median()
fixed = w[(w.received.dt.month <= 8) & (w.rev <= 365)].groupby("ry").rev.median()
cnt = w.groupby("ry").rev.size()
RV = pd.DataFrame({"n": cnt, "naive_median_review_days": naive, "fixed_window_365_median": fixed}).loc[2016:2026]
print("\nReview duration by receipt year:\n", RV.round(0).to_string())
RV.to_csv(f"{OUT}/censoring_pubmed_review_by_receipt_year.csv")
print("\nMedian received->Entrez lag, receipts 2018-21:", ref.median(), "| accepted->Entrez median:", v[v.ry.between(2018, 2021)].lag_acc_entrez.median())
