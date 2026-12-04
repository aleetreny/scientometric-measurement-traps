"""Select a disease-descriptor set: mostly assigned as a leaf term (share_leaf>=0.3), >=150 pre-AI trials, then drop nesting
(if A is an ancestor of B in >=80% of B-leaf trials, drop the ancestor A when B has >=150 trials; keep A only if no child kept)."""
import json, pandas as pd, numpy as np
O = pd.read_csv("ctgov_condition_clocks_pre2019.csv")
C = O[(O.share_leaf >= 0.3)].copy()  # mostly assigned directly as a condition term
M = [json.loads(l) for l in open("data_ctgov/ctgov_mesh_2015_2021.jsonl")]
leaf_trials = {}; anc_of = {}
for r in M:
    a = {m for m, _ in r["anc"]} | {m for m, _ in r["mesh"]}
    for mid, _ in r["mesh"]:
        leaf_trials.setdefault(mid, []).append(a)
ids = set(C.mesh_id)
drop = set()
for b in ids:
    L = leaf_trials.get(b, [])
    if not L: continue
    for a in ids:
        if a == b: continue
        share = np.mean([a in s for s in L])
        if share >= 0.8:   # a is an ancestor of b: keep the larger unit unless child covers >=50% of parent trials
            na = int(C.loc[C.mesh_id == a, "n_trials"].iloc[0]); nb = int(C.loc[C.mesh_id == b, "n_trials"].iloc[0])
            drop.add(a if nb >= 0.5 * na else b)
NON_DISEASE = {"Disease", "Recurrence", "Neoplasm Metastasis", "Personal Satisfaction", "Communication", "Motor Activity", "Agnosia",
               "Feeding Behavior", "Medication Adherence", "Sedentary Behavior", "Weight Loss", "Stress, Psychological", "Fibrosis",
               "Smoking", "Tobacco Use", "Smoking Cessation", "Hemorrhage", "Vomiting", "Fatigue"}
S = C[~C.mesh_id.isin(drop) & ~C.term.isin(NON_DISEASE)].copy()
S.to_csv("ctgov_selected_conditions.csv", index=False)
print(len(C), "candidates;", len(drop), "dropped as ancestors;", len(S), "selected")
print(S[["term", "n_trials", "km_median_days", "p_gt730", "share_leaf"]].sort_values("km_median_days").round(2).to_string(index=False))
