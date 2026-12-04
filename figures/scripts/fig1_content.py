"""Labels and observed comparisons for Figure 1."""
import csv
from collections import Counter
from pathlib import Path

M = "−"
AR = "→"
X = "×"
EN = "–"

STAGES = [
    dict(
        stage="Index ingestion", trap_id="T1", trap="Coverage and\ncomposition drift", diag="D1a–e",
        hero=f"{M}2.17 {AR} +0.87",
        what="2022–25 gradient, all venues vs 7,802 balanced journals",
        fix="Compare venue universes and decompose the slope",
        naive_do="All indexed\nvenues", naive_out=f"{M}2.17\npp/year/SD",
        tested_do="Fixed panel of\n7,802 journals", tested_out="+0.87\npp/year/SD",
        gate="Coverage",
    ),
    dict(
        stage="Snapshot and corpus", trap_id="T2", trap="Snapshot and\ncorpus drift", diag="D2a–b",
        hero="+5.4 pp",
        what=f"2024{AR}25 growth, default core corpus (+16.7%) vs all corpora (+11.3%)",
        fix="Freeze and checksum the snapshot; report date, corpus and flags",
        naive_do="Core corpus\nExclude removed\nrecords", naive_out="growth +16.7%",
        tested_do="All corpora\nInclude removed\nrecords", tested_out="growth +11.3%",
        gate="Corpus policy",
    ),
    dict(
        stage="Query syntax", trap_id="T3", trap="Query-recall drift\nand indexing lag", diag="D3a–c",
        hero="+67%",
        what=f"phrase-[tiab] RCT rise 2016{EN}22 while [pt] RCTs moved {M}0.3%",
        fix="Report annual agreement with publication types",
        naive_do="Exact trial phrase\n2016–22", naive_out="+67.2%",
        tested_do="PubMed trial tag\n2016–22", tested_out="−0.3%",
        gate="Recall and lag",
    ),
    dict(
        stage="Proxy construction", trap_id="T4", trap="Proxy\ncomparison", diag="D4a–d",
        hero=f"20.6{X}",
        what="Ratio of registry duration to model waiting-time medians",
        fix="Compare levels, elasticity and associations",
        naive_do="Model task waits", naive_out=f"Median 38.9 d",
        tested_do="Registry duration", tested_out="Median 799 d",
        gate="Agreement",
    ),
    dict(
        stage="Cohort censoring", trap_id="T5", trap="Right-censoring\nand index-date lag", diag="D5a–c",
        hero="56%",
        what="Relative decrease in means of annual completed-only medians",
        fix="Kaplan–Meier or fixed windows; drop immature cohorts",
        naive_do="Completed only\n2016–19 and\n2023–25", naive_out="581 to 253 d",
        tested_do="Kaplan–Meier\n2015–23", tested_out=f"547{EN}644 d",
        gate="Follow-up",
    ),
]

scorecard = Path(__file__).resolve().parents[2] / "analysis/02_five_trap_audit/out/five_trap_scorecard.csv"
with scorecard.open(newline="") as stream:
    outcomes = Counter(row["verdict_short"] for row in csv.DictReader(stream))
SCORECARD = dict(n_diag=outcomes.total(), n_fail=outcomes["FAIL"], n_pass=outcomes["PASS"])
