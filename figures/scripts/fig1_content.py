"""
Single source of truth for the Figure 1 text (both design options), so the numbers cannot drift
between options. Every number is traceable to analysis/agent6_five_trap_audit/out/five_trap_scorecard.csv
or agent6_findings.md (verified 4 Dec 2026).

Stage order follows the measurement pipeline, and trap IDs follow it strictly (T1 index ... T5 cohort),
matching analysis/agent6_five_trap_audit/out/five_trap_scorecard_renumbered.csv.
"""
M = "−"
AR = "→"
X = "×"
EN = "–"

STAGES = [
    dict(
        stage="Index ingestion", trap_id="T1", trap="Coverage and\ncomposition drift", diag="D1a–e",
        hero=f"{M}2.17 {AR} +0.87",
        what="AI-era gradient on the open index vs 7,802 stable journals",
        fix="Re-estimate on a fixed-venue panel; decompose by venue stability",
        naive_do="All-venue open-index totals", naive_out=f"slope {M}2.17",
        tested_do="Fixed panel of\n7,802 journals", tested_out="slope +0.87",
        gate="Coverage drift",
    ),
    dict(
        stage="Snapshot and corpus", trap_id="T2", trap="Snapshot and\ncorpus drift", diag="D2a–b",
        hero="+5.4 pp",
        what=f"2024{AR}25 growth, default core corpus (+16.7%) vs all corpora (+11.3%)",
        fix="Freeze and checksum the snapshot; report date, corpus and flags",
        naive_do="Live API,\ndefault corpus", naive_out="growth +16.7%",
        tested_do="Frozen snapshot\n(all corpora)", tested_out="growth +11.3%",
        gate="Snapshot drift",
    ),
    dict(
        stage="Query syntax", trap_id="T3", trap="Query-recall drift\nand indexing lag", diag="D3a–c",
        hero="+67%",
        what=f"phrase-[tiab] RCT rise 2016{EN}22 while [pt] RCTs moved {M}0.3%",
        fix="Report filter recall against an indexed gold standard every year",
        naive_do="Title/abstract phrase query", naive_out="RCTs +67%",
        tested_do="Recall vs [pt] gold standard per year", tested_out=f"RCTs {M}0.3%",
        gate="Recall and lag",
    ),
    dict(
        stage="Proxy construction", trap_id="T4", trap="Proxy\ninvalidity", diag="D4a–d",
        hero=f"20.6{X}",
        what="LLM waiting clock below registry clocks; elasticity 0.31",
        fix="Validate level, elasticity, rank CI and stratum signs",
        naive_do="LLM-rated waiting clock", naive_out=f"20.6{X} too short",
        tested_do="222,170\nregistry clocks", tested_out="proxy rejected",
        gate="Proxy validity",
    ),
    dict(
        stage="Cohort censoring", trap_id="T5", trap="Right-censoring\nand index-date lag", diag="D5a–c",
        hero="56%",
        what="fake trial speed-up from completed-only medians",
        fix="Kaplan–Meier or fixed windows; drop immature cohorts",
        naive_do="Completed\ntrials only", naive_out="56% speed-up",
        tested_do="Kaplan–Meier,\nall trials", tested_out=f"flat 547{EN}644 d",
        gate="Censoring, lag",
    ),
]

SCORECARD = dict(n_diag=19, n_fail=15, n_pass=4)
