"""External validation: SciNet LLM clocks vs empirical CT.gov pre-AI KM median trial durations for ~15 clinical subfields (manual MeSH crosswalk)."""
import os
import pandas as pd, numpy as np
from scipy import stats
from es_common import FEATS, HERE
O = pd.read_csv(os.path.join(HERE, "ctgov_condition_clocks_pre2019.csv")).set_index("term")
f = pd.read_csv(FEATS).set_index("subfield")
XW = {"Anesthesiology & Pain Medicine": "Pain", "Cardiology & Cardiovascular Medicine": "Cardiovascular Diseases",
      "Dentistry & Oral Health": "Stomatognathic Diseases", "Dermatology": "Skin Diseases", "Endocrinology & Metabolism": "Endocrine System Diseases",
      "Gastroenterology & Hepatology": "Digestive System Diseases", "Infectious Disease": "Infections", "Nephrology & Urology": "Urologic Diseases",
      "Neurology & Neurosurgery": "Nervous System Diseases", "Obstetrics & Gynecology": "Pregnancy Complications", "Oncology": "Neoplasms",
      "Ophthalmology & Otolaryngology": "Eye Diseases", "Psychiatry & Mental Health": "Mental Disorders", "Pulmonary & Critical Care": "Respiratory Tract Diseases",
      "Orthopedics & Rehabilitation": "Musculoskeletal Diseases", "Clinical Nutrition, Dietetics & Obesity": "Nutritional and Metabolic Diseases"}
rows = []
for sf, mesh in XW.items():
    if mesh not in O.index: print("missing", mesh); continue
    rows.append(dict(subfield=sf, mesh=mesh, km_median_days=O.loc[mesh, "km_median_days"], p_gt730=O.loc[mesh, "p_gt730"], n_trials=O.loc[mesh, "n_trials"],
                     km_median_snapshot_days=O.loc[mesh, "km_median_snapshot_days"], log_wait=f.loc[sf, "log_wait_paper_hw"], wait_days=f.loc[sf, "wait_hours_paper_hw"] / 24, phys=f.loc[sf, "physical_deployment_paper_hw"],
                     people=f.loc[sf, "medium_people_paper_hw"], human_recruit=f.loc[sf, "wait_mech_human_recruit"], max_wait=f.loc[sf, "log_exp_max_wait_per_paper"]))
D = pd.DataFrame(rows); D.to_csv(os.path.join(HERE, "scinet_vs_ctgov_clinical_clock.csv"), index=False)
print(D.round(2).to_string(index=False))
for c in ["log_wait", "wait_days", "phys", "people", "human_recruit", "max_wait"]:
    r, p = stats.spearmanr(D.km_median_days, D[c]); r2, p2 = stats.pearsonr(np.log(D.km_median_days), D[c])
    print(f"  {c:14s} vs empirical KM median: Spearman {r:+.2f} (P={p:.2f}); Pearson(log) {r2:+.2f} (P={p2:.2f}); n={len(D)}")
print("SciNet wait per paper (days) range:", D.wait_days.min().round(0), "-", D.wait_days.max().round(0), " vs empirical KM median", D.km_median_days.min(), "-", D.km_median_days.max())
