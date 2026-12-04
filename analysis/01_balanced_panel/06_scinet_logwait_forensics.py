"""Why does SciNet log_wait_paper_hw fail? Correlation structure, composition, extremes, and outcome tests of alternative SciNet clocks."""
import pandas as pd, numpy as np, statsmodels.formula.api as smf
from es_common import *
f = pd.read_csv(FEATS).copy()
f["chk"] = f.elapsed_hours_paper_hw - f.researcher_hours_paper_hw - f.wait_hours_paper_hw
print("wait = elapsed - hands-on identity max abs dev:", f.chk.abs().max())
cols = ["log_wait_paper_hw", "wait_share_paper_hw", "log_wait_ratio_paper_hw", "log_elapsed_paper_hw", "log_exp_max_wait_per_paper",
        "median_wait_paper", "physical_deployment_paper_hw", "medium_materials_paper_hw", "medium_people_paper_hw", "medium_information_paper_hw",
        "regulatory_restriction_paper_hw", "wait_mech_bio_clock", "wait_mech_human_recruit", "wait_mech_inst_reg_review", "wait_mech_phys_equip_queue",
        "wait_mech_compute_sim", "rl_index_paper_hw", "researcher_hours_paper_hw"]
f["log_researcher_hours"] = np.log(f.researcher_hours_paper_hw)
cols[-1] = "log_researcher_hours"
CP = f[cols].corr(method="pearson"); S = f[cols].corr(method="spearman")
CP.to_csv("scinet_corr_pearson.csv"); S.to_csv("scinet_corr_spearman.csv")
pd.set_option("display.width", 250)
print(CP[["log_wait_paper_hw", "physical_deployment_paper_hw", "medium_materials_paper_hw", "medium_people_paper_hw"]].round(2).to_string())
# decomposition: is log_wait mostly scale (paper size) rather than waiting?
r = smf.ols("log_wait_paper_hw ~ log_researcher_hours", f).fit(); print("\nR2 of log_wait on log hands-on hours:", round(r.rsquared, 3), "slope", round(r.params.iloc[1], 2))
r = smf.ols("log_wait_paper_hw ~ physical_deployment_paper_hw", f).fit(); print("R2 of log_wait on physical_deployment:", round(r.rsquared, 3))
r = smf.ols("log_wait_paper_hw ~ C(domain)", f).fit(); print("R2 of log_wait on domain FE:", round(r.rsquared, 3))
r = smf.ols("physical_deployment_paper_hw ~ C(domain)", f).fit(); print("R2 of phys_dep on domain FE:", round(r.rsquared, 3))
# within-domain correlation
for d, g in f.groupby("domain"):
    print(f"  within {d:22s} n={len(g):3d} r(log_wait, phys)={g.log_wait_paper_hw.corr(g.physical_deployment_paper_hw):+.2f}  r(log_wait, log_handson)={g.log_wait_paper_hw.corr(g.log_researcher_hours):+.2f}")
print("\nTop 12 log_wait subfields:"); print(f.nlargest(12, "log_wait_paper_hw")[["domain", "subfield", "wait_hours_paper_hw", "researcher_hours_paper_hw", "wait_share_paper_hw", "physical_deployment_paper_hw"]].round(2).to_string(index=False))
print("\nBottom 12 log_wait subfields:"); print(f.nsmallest(12, "log_wait_paper_hw")[["domain", "subfield", "wait_hours_paper_hw", "researcher_hours_paper_hw", "wait_share_paper_hw", "physical_deployment_paper_hw"]].round(2).to_string(index=False))
print("\nwait_hours_paper_hw distribution (hours):", f.wait_hours_paper_hw.describe().round(1).to_dict())
print("max wait per paper in days:", (f.wait_hours_paper_hw.max() / 24).round(1), " median days:", (f.wait_hours_paper_hw.median() / 24).round(1))
# outcome tests with alternative SciNet clock definitions, CWTS-core and all-venue, mean post-pre contrast
alts = ["log_wait_paper_hw", "wait_share_paper_hw", "log_wait_ratio_paper_hw", "log_exp_max_wait_per_paper", "wait_mech_bio_clock",
        "wait_mech_human_recruit", "wait_mech_inst_reg_review", "wait_mech_phys_equip_queue", "regulatory_restriction_paper_hw", "physical_deployment_paper_hw"]
rows = []
for which in ["core", "allv"]:
    m = pd.read_csv(f"panel_wide_{which}.csv")
    m = m.merge(f[KEYS + ["log_researcher_hours"]], on=KEYS)
    for a in alts:
        m["zz"] = (m[a] - m[a].mean()) / m[a].std()
        for dep in ["gm_post", "d_post_pre", "g_post"]:
            for ctrl in ["", " + log_researcher_hours"]:
                fml = f"{dep} ~ zz{ctrl} + C(domain)" + (" + g_pre + g_covid" if dep == "g_post" else "")
                r = smf.ols(fml, m).fit(cov_type="HC3")
                rows.append(dict(panel=which, clock=a, dep=dep, ctrl=ctrl.strip(" +") or "none", b=r.params["zz"], p=r.pvalues["zz"]))
R = pd.DataFrame(rows); R.to_csv("scinet_alt_clocks_outcomes.csv", index=False)
R["s"] = R.b.round(2).astype(str) + " (" + R.p.round(3).astype(str) + ")"
print(R[R.ctrl == "none"].pivot_table(index="clock", columns=["panel", "dep"], values="s", aggfunc="first").to_string())
