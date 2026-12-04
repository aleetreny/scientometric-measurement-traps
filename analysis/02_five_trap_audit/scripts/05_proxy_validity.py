"""T4 waiting-score and trial-duration comparisons.
Uses matched clinical subfields and separate PubMed receipt-to-acceptance summaries.
"""
import os
import numpy as np, pandas as pd
from scipy import stats

ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", ".."))
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "out")
rng = np.random.default_rng(20261204)


def boot_ci(x, y, f, B=5000):
    n = len(x); vals = []
    for _ in range(B):
        i = rng.integers(0, n, n)
        if np.ptp(x[i]) == 0 or np.ptp(y[i]) == 0:
            continue
        vals.append(f(x[i], y[i]))
    return np.percentile(vals, [2.5, 97.5])


def metrics(name, truth, proxy, n_label):
    lt, lp = np.log(truth), np.log(proxy)
    rho = stats.spearmanr(truth, proxy)[0]; r = stats.pearsonr(lt, lp)[0]
    slope = np.polyfit(lt, lp, 1)[0]
    return dict(comparison=name, n=n_label, spearman=rho, spearman_ci=boot_ci(truth, proxy, lambda a, b: stats.spearmanr(a, b)[0]),
                pearson_log=r, pearson_log_ci=boot_ci(lt, lp, lambda a, b: stats.pearsonr(a, b)[0]),
                elasticity_log_proxy_on_log_truth=slope,
                elasticity_ci=boot_ci(lt, lp, lambda a, b: np.polyfit(a, b, 1)[0]),
                truth_range_ratio=truth.max() / truth.min(), proxy_range_ratio=proxy.max() / proxy.min(),
                level_ratio_truth_over_proxy_median=np.median(truth) / np.median(proxy))


rows = []
D = pd.read_csv(f"{ROOT}/analysis/01_balanced_panel/scinet_vs_ctgov_clinical_clock.csv")
rows.append(metrics("SciNet wait_days vs CT.gov KM median (16 clinical subfields)", D.km_median_days.values, D.wait_days.values, len(D)))
# physical deployment as a 'waiting' proxy (the manuscript's main treatment)
rows.append(dict(comparison="SciNet physical_deployment vs CT.gov KM median (16)", n=len(D),
                 spearman=stats.spearmanr(D.km_median_days, D.phys)[0],
                 spearman_ci=boot_ci(D.km_median_days.values, D.phys.values, lambda a, b: stats.spearmanr(a, b)[0]),
                 pearson_log=stats.pearsonr(np.log(D.km_median_days), D.phys)[0]))
# PubMed review clock vs SciNet revision-task time
S = pd.read_csv(f"{ROOT}/data/inputs/02_peer_review_congestion/scinet_subfield_clocks.csv")
S = S[S.n >= 30]
rows.append(metrics(f"SciNet revision_days vs PubMed median receipt->acceptance ({len(S)} subfields, n>=30)",
                    S.p50.values, S.revision_days.values, len(S)))
M = pd.DataFrame(rows)
M.to_csv(f"{OUT}/proxy_validity_metrics.csv", index=False)
pd.set_option("display.width", 250); pd.set_option("display.max_colwidth", 80)
print(M.T.to_string())
# leave-one-out sensitivity for the headline r = 0.57 (n = 16)
loo = [stats.pearsonr(np.log(D.drop(i).km_median_days), D.drop(i).log_wait)[0] for i in D.index]
print("\nLOO Pearson(log KM, log_wait): min %.2f max %.2f; dropping Oncology: %.2f" % (min(loo), max(loo),
      stats.pearsonr(np.log(D[D.subfield != 'Oncology'].km_median_days), D[D.subfield != 'Oncology'].log_wait)[0]))
print("Spearman dropping Oncology: %.2f" % stats.spearmanr(D[D.subfield != 'Oncology'].km_median_days, D[D.subfield != 'Oncology'].log_wait)[0])
# within-domain sign instability of corr(log_wait, physical_deployment) across all 318 subfields
F = pd.read_csv(f"{ROOT}/data/inputs/05_direction_of_science/scinet_318_subfields_features.csv")
sg = F.groupby("domain").apply(lambda g: pd.Series({"n": len(g), "r": stats.pearsonr(g.log_wait_paper_hw, g.physical_deployment_paper_hw)[0]}), include_groups=False)
print("\nWithin-domain corr(log_wait, physical_deployment):\n", sg.round(2))
sg.to_csv(f"{OUT}/proxy_within_domain_sign.csv")
print("\nSciNet wait/paper (days): median %.1f max %.1f" % ((F.wait_hours_paper_hw / 24).median(), (F.wait_hours_paper_hw / 24).max()))
# bootstrap CI for the manuscript's headline r = 0.57 (Pearson of log KM median on log_wait_paper_hw)
x, y = np.log(D.km_median_days.values), D.log_wait.values
r0 = stats.pearsonr(x, y)
ci = boot_ci(x, y, lambda a, b: stats.pearsonr(a, b)[0])
print("\nHeadline Pearson(log KM, log_wait_paper_hw) = %.3f (P = %.3f), bootstrap 95%% CI [%.2f, %.2f]" % (r0[0], r0[1], ci[0], ci[1]))
pd.DataFrame([dict(stat="pearson_logKM_logwait", r=r0[0], p=r0[1], lo=ci[0], hi=ci[1], n=len(D))]).to_csv(f"{OUT}/proxy_headline_r_bootstrap.csv", index=False)

# Descriptive paired-category interval. Shared MeSH ancestry can induce dependence.
ratio_ci = boot_ci(D.km_median_days.values, D.wait_days.values,
                   lambda registry, model: np.median(registry) / np.median(model))
r_aligned = stats.pearsonr(np.log(D.km_median_snapshot_days), D.log_wait).statistic
ratio_aligned = D.km_median_snapshot_days.median() / D.wait_days.median()
pd.DataFrame([dict(ratio_lo=ratio_ci[0], ratio_hi=ratio_ci[1],
                   r_snapshot_aligned=r_aligned, ratio_snapshot_aligned=ratio_aligned)]).to_csv(
    f"{OUT}/proxy_clock_sensitivity.csv", index=False)
