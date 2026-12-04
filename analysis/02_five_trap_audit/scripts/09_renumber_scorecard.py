"""Renumber the Five-Trap Stress Test to strict pipeline order (index -> snapshot -> query -> proxy -> cohort).

Old IDs (audit order)            New IDs (pipeline order)
  T1 coverage drift   D1a-e   ->   T1 coverage and composition drift   D1a-e
  T5 snapshot drift   D5a-b   ->   T2 snapshot and corpus drift        D2a-b
  T3 query recall     D3a-b   ->   T3 query-syntax recall drift and indexing lag  D3a-b
  T4 [pt] lag         D4c     ->   T3 (indexing lag)                    D3c
  T2 proxy            D2a-d   ->   T4 proxy invalidity                  D4a-d
  T4 censoring        D4a,b,d ->   T5 right-censoring and index-date lag D5a, D5b, D5c

Input : out/five_trap_scorecard.csv     Output: out/five_trap_scorecard_renumbered.csv
Values, thresholds and verdicts are copied unchanged; only labels and order change.
"""
import os
import re

import pandas as pd

OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "out")
sc = pd.read_csv(f"{OUT}/five_trap_scorecard.csv")

TRAP_NAMES = {
    "T1": "T1 coverage and composition drift",
    "T2": "T2 snapshot and corpus drift",
    "T3": "T3 query-syntax recall drift and indexing lag",
    "T4": "T4 proxy invalidity",
    "T5": "T5 right-censoring and index-date lag",
}
# old diagnostic code -> new diagnostic code
DMAP = {"D1a": "D1a", "D1b": "D1b", "D1c": "D1c", "D1d": "D1d", "D1e": "D1e",
        "D5a": "D2a",
        "D3a": "D3a", "D3b": "D3b", "D4c": "D3c",
        "D2a": "D4a", "D2b": "D4b", "D2c": "D4c", "D2d": "D4d",
        "D4a": "D5a", "D4b": "D5b", "D4d": "D5c"}

rows = []
for _, r in sc.iterrows():
    old = re.match(r"(D\d[a-e])", r.diagnostic).group(1)
    new = DMAP[old]
    d = r.to_dict()
    d["old_trap"] = r.trap
    d["old_diagnostic_id"] = old
    d["diagnostic_id"] = new
    d["trap_id"] = "T" + new[1]
    d["trap"] = TRAP_NAMES[d["trap_id"]]
    d["diagnostic"] = new + r.diagnostic[len(old):]
    d["role"] = ("negative control" if "negative control" in r.diagnostic
                 else "replication" if r.verdict.startswith("PASS") else "trap case")
    d["verdict_short"] = "PASS" if r.verdict.startswith("PASS") else "FAIL"
    rows.append(d)

new = pd.DataFrame(rows)
# tidy one numpy-printed interval (values unchanged, rounded to 2 dp as in the audit text)
new["value"] = new["value"].replace({"0.31 [-0.01486248  0.55984282]": "0.31 [-0.01,0.56]"})
role_order = {"trap case": 0, "replication": 1, "negative control": 2}
new["_k"] = new.diagnostic_id + new.role.map(role_order).astype(str)
new = new.sort_values(["_k", "case"]).drop(columns="_k").reset_index(drop=True)
cols = ["trap_id", "trap", "diagnostic_id", "diagnostic", "role", "case", "statistic", "value", "threshold",
        "verdict", "verdict_short", "old_trap", "old_diagnostic_id"]
new = new[cols]
assert len(new) == 19 and (new.verdict_short == "FAIL").sum() == 15 and (new.verdict_short == "PASS").sum() == 4
new.to_csv(f"{OUT}/five_trap_scorecard_renumbered.csv", index=False)
print(new[["trap_id", "diagnostic_id", "role", "value", "verdict_short", "old_diagnostic_id"]].to_string())
print(new.groupby("trap_id").verdict_short.value_counts().unstack(fill_value=0))
