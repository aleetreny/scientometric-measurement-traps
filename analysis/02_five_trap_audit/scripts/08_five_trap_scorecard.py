"""Apply the explicitly specified rules for 15 scored diagnostics."""
import json
from pathlib import Path

import numpy as np
import pandas as pd

AUDIT = Path(__file__).resolve().parents[1]
OUT, CACHE = AUDIT / "out", AUDIT / "cache"
TRAPS = {
    "T1": "Venue-universe construction and coverage composition",
    "T2": "Corpus and pulled-work policy sensitivity",
    "T3": "Agreement with PubMed publication types",
    "T4": "Waiting-score and trial-duration interchangeability",
    "T5": "Right-censoring and index-date lag",
}
rows = []


def add(code, label, case, value, threshold, passed, role="case"):
    trap = "T" + code[1]
    rows.append(dict(trap_id=trap, trap=TRAPS[trap], diagnostic_id=code, diagnostic=label,
                     role=role, case=case, value=value, threshold=threshold,
                     verdict_short="PASS" if passed else "FAIL"))


def strictly_below(value, boundary):
    """Treat round-off at a strict boundary as equality."""
    return value < boundary and not np.isclose(value, boundary, rtol=0, atol=1e-12)


def ladder_pair(spec, case, role):
    pairs = ladder.loc[ladder.spec.str.startswith(spec) & ladder.fe.eq("domain")].copy()
    pairs["key"] = pairs.universe.str.split().str[0]
    pairs = pairs.set_index("key")
    assert pairs.index.is_unique
    a, b = pairs.loc["1"], pairs.loc["6"]
    slopes = " vs ".join(f"{r.b:+.2f} [{r.lo:+.2f}, {r.hi:+.2f}]" for r in (a, b))
    passed = np.sign(a.b) == np.sign(b.b) and max(a.lo, b.lo) <= min(a.hi, b.hi)
    add("D1a", "Fixed-venue replication of a gradient", case, slopes,
        "Same sign and overlapping 95% HC3 CIs", passed, role)


ladder = pd.read_csv(OUT / "estimand_ladder.csv")
ladder_pair("principal", "OpenAlex gradient, 2022-25", "case")
ladder_pair("pre placebo", "OpenAlex gradient, 2015-19", "placebo")
accounting = pd.read_csv(OUT / "gradient_accounting_exact_2022_25.csv").query("fe == 'domain'").set_index("component")
total = accounting.loc["TOTAL", "slope"]
stable = accounting.loc["J_balanced_alloc", "slope"]
ratio = stable / total if abs(total) >= 0.1 else np.nan
add("D1b", "Signed balanced contribution / total slope", "OpenAlex gradient, 2022-25",
    f"{ratio:.2f}" if np.isfinite(ratio) else "Undefined near zero",
    "Ratio >= 0.5 and |total slope| >= 0.1 pp/year/SD", ratio >= 0.5)

types = pd.DataFrame(json.loads((CACHE / "mcp/year_sourcetype.json").read_text())["rows"],
                     columns=["year", "type", "n", "doi", "abs"])
rep = types.query("type == 'repository'").set_index("year").n
wave = rep["2026"] / rep["2025"] - 1
add("D1c", "Repository count difference", "2026 to date vs full 2025",
    f"{rep['2025']:,} to {rep['2026']:,} ({wave:+.0%})", "Increase < 25%", strictly_below(wave, .25))

terms = pd.read_csv(OUT / "stress_dataset_surges_openalex_vs_pubmed.csv")
d = terms.query("window == '2022->2025' and series != 'delve'")
count_gap = (d.oa_count_fold / d.pubmed_dp_count_fold - 1).abs().max()
share_gap = (d.oa_share_fold / d.pubmed_share_fold - 1).abs().max()
marker = terms.query("series == 'delve' and window == '2024->2025'").iloc[0]
oa, pm = marker.oa_count_fold, marker.pubmed_dp_count_fold
fold_rule = "|OpenAlex fold / PubMed fold - 1| < 0.15"
add("D1d", "Cross-index count concordance", "Five open-dataset term counts, 2022-25",
    f"{count_gap:.3f} (maximum)", fold_rule, strictly_below(count_gap, .15), "replication")
add("D1d", "Cross-index count concordance", "Delve term counts, 2024-25",
    f"{oa:.2f} vs {pm:.2f}", fold_rule, strictly_below(abs(oa / pm - 1), .15), "replication")
add("D1e", "Cross-index share concordance", "Five open-dataset term shares, 2022-25",
    f"{share_gap:.3f} (maximum)", fold_rule, strictly_below(share_gap, .15))


def growth(name):
    groups = json.loads((CACHE / f"mcp/{name}.json").read_text())["groups"]
    counts = {int(row["id"]): row["count"] for row in groups}
    return counts[2025] / counts[2024] - 1


core, expanded = growth("year_core"), growth("year_allcorpora_pulled")
add("D2a", "Joint corpus and pulled-work sensitivity", "OpenAlex totals, 2024-25",
    f"{core:+.1%} vs {expanded:+.1%}", "|Growth difference| < 1 pp",
    strictly_below(abs(core - expanded), .01))

recall = pd.read_csv(OUT / "stress_rct_tiab_vs_pt.csv", index_col=0).phrase_recall_of_pt
drift = recall.loc[2025] - recall.loc[2016]
add("D3a", "Phrase recall against [pt]", "PubMed RCT query, 2016-25",
    " / ".join(f"{recall.loc[y]:.2f}" for y in (2016, 2022, 2025)),
    "Recall >= 0.8 in every year", recall.min() >= .8)
add("D3b", "Change in phrase recall", "PubMed RCT query, 2016-25",
    f"{100 * drift:+.1f} pp", "|Drift| < 3 pp", strictly_below(abs(drift), .03))
monthly = pd.read_csv(OUT / "stress_monthly_pt_indexing_lag.csv", index_col=0).pt_completeness_broad
tag_ratio = monthly.loc["2026-06":"2026-11"].mean() / monthly.loc["2024-01":"2024-12"].mean()
add("D3c", "Broad-query [pt] agreement ratio", "Jun-Nov 2026 vs 2024 mean",
    f"{tag_ratio:.2f}", "Ratio >= 0.95", tag_ratio >= .95)

metrics = pd.read_csv(OUT / "proxy_validity_metrics.csv").iloc[0]
ratio = metrics.level_ratio_truth_over_proxy_median
lo, hi = np.fromstring(metrics.elasticity_ci.strip("[]"), sep=" ")
add("D4a", "Registry / model median ratio", "SciNet and ClinicalTrials.gov, 16 subfields",
    f"{ratio:.1f}", "Ratio within [0.5, 2]", .5 <= ratio <= 2)
add("D4b", "Elasticity of model score on registry duration", "Same 16 subfields",
    f"{metrics.elasticity_log_proxy_on_log_truth:.2f} [{lo:.2f}, {hi:.2f}]",
    "95% CI within [0.5, 2]", .5 <= lo <= hi <= 2)
assoc = pd.read_csv(OUT / "proxy_headline_r_bootstrap.csv").iloc[0]
add("D4c", "Pearson association on log scale", "Same 16 subfields",
    f"{assoc.r:.2f} [{assoc.lo:.2f}, {assoc.hi:.2f}]",
    "Lower 95% bound >= 0.5", assoc.lo >= .5)
domain = pd.read_csv(OUT / "proxy_within_domain_sign.csv").r
add("D4d", "Waiting and physical-deployment scores", "Correlations within six domains",
    f"{domain.min():+.2f} to {domain.max():+.2f}", "No sign reversal",
    not (domain.min() < 0 < domain.max()))

annual = pd.read_csv(OUT / "censoring_ctgov_by_start_year.csv").set_index("start_year")
pooled = pd.read_csv(OUT / "censoring_ctgov_pooled.csv", index_col=0).iloc[:, 0]
for start, end, suffix, role in [(2015, 2025, "2015_25", "case"), (2015, 2017, "2015_17", "negative control")]:
    completed = pooled[f"completed_only_median_{suffix}"]
    km = pooled[f"pooled_km_median_{suffix}" if role == "case" else f"km_median_{suffix}"]
    ratio = completed / km
    add("D5a", "Pooled completed-only / KM median", f"CT.gov starts, {start}-{end}",
        f"{completed:.0f} / {km:.0f} = {ratio:.3f}", "Ratio within [0.9, 1.1]",
        .9 <= ratio <= 1.1, role)
recent = annual.loc[2023:2025].share_censored
add("D5b", "Cohort share censored", "CT.gov starts, 2023 / 2024 / 2025",
    " / ".join(f"{v:.2f}" for v in recent), "Every share < 0.05", all(strictly_below(share, .05) for share in recent))

visibility = pd.read_csv(OUT / "censoring_pubmed_received_completeness.csv").set_index("months_before_snapshot").iloc[:, 0]
add("D5c", "Receipt-to-Entrez lag ECDF", "Observed 2018-21 receipts, 28 journals",
    f"{visibility[6]:.2f} at 6 mo / {visibility[12]:.2f} at 12 mo",
    "ECDF >= 0.95 at both 6 and 12 months", (visibility.loc[[6, 12]] >= .95).all())

scorecard = pd.DataFrame(rows)
scorecard.to_csv(OUT / "five_trap_scorecard.csv", index=False)
print(scorecard.verdict_short.value_counts().to_string())
