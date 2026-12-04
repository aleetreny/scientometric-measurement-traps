# Agent 6: Paper 2 audit, empirical expansion and journal blueprint

**Paper 2:** *Scientometric measurement traps in AI-era science-of-science studies*

**Run date.** 4 December 2026.
- OpenAlex snapshot: the API "core corpus" default, post-Walden, pulled works excluded unless stated.
- PubMed snapshot: E-utilities on the same day.
- ClinicalTrials.gov snapshot: `dataTimestamp` 2026-12-02.

**Workspace.** All scripts, caches, outputs and figures are in this folder. No file outside `agent6_paper2_audit/` was modified.

**Access constraints.**
- The no-key OpenAlex budget on this IP was almost exhausted by other agents. Two OQL topic×year CSV exports went through the API: about $0.057. Everything else came through the OpenAlex connector at 1–61 credits per call.
- The NCBI E-utilities endpoint was slow for Python clients. A `curl` User-Agent fixed it.
- QSS and *Scientometrics* guidelines were read through Exa; the publishers' own sites refused automated fetches. The *JCE* and *JASIST* guideline pages were unreachable (403).

---

## 0. Executive summary

**Bottom line.** Paper 2 is real, is novel in its integrated form, and is now substantially stronger than a methods note. This session added two traps (*snapshot/version drift* and *query-recall drift*), an exact decomposition of the OpenAlex sign flip, a 72-specification robustness curve and a 19-row diagnostic scorecard (15 traps flagged, 4 negative controls/replications passed). The scorecard shows the traps firing on real AI-era measurements, and it passes where claims genuinely survive.

1. **The sign flip has an exact anatomy.** I decomposed the all-venue 2022–25 slope (arithmetic-growth version −2.78 pp/yr per s.d.; log version −2.17, the manuscript's "−2.16"). The decomposition is exact and additive (error 3×10⁻¹⁵):
   - Repositories: **−0.98** (35%).
   - Conference, book series and unsourced records: **−0.54** (19%).
   - Journals: **−1.27**. Within journals, the 7,802 balanced journals contribute **+1.28**, and all journals outside the balanced panel contribute **−2.54**.

   The negative gradient therefore comes entirely from venue churn: repositories plus the long tail of small, irregular and newly indexed journals. Before 2020 every component is ≈ 0.
   - Large journals that are new since 2020 are 10.5% of 2025 output but contribute only +0.07.
   - The culprit is the long tail of journals too small to enter the list of 29,667 journals with >1,000 lifetime works.
2. **Same estimand, cleaner universes.** The manuscript compares a subfield-level **−2.16** with a journal-level **+0.66**, which are different estimands. Applying one specification (subfield-level `g_post | g_pre, g_covid`, domain FE) across universes gives:

   | Universe | Slope |
   |---|---|
   | All-venue | −2.17 |
   | All-venue minus repositories | −1.80 |
   | Large journals only | +0.24 |
   | CWTS core | −0.49 (n.s.) |
   | Balanced, survival to 2025 required | **+0.87 [+0.33, +1.40]** |
   | Balanced on 2015–22 only (exits allowed) | +0.91 |

   - The result is **not** a survivorship artefact.
   - **72-specification curve** for the balanced journal panel: median +0.50, 88% of specifications positive, **none significantly negative**. The lowest lower CI bound is −1.27, so every specification rejects the all-venue −2.30.
   - **Statistical hole:** with field-clustered SEs, the headline +0.66 has **P = 0.077** (HC3: 0.035). The defensible wording is "null to weakly positive; every specification excludes the all-venue magnitude". Do not write "significantly positive".
3. **Trap 5 (new): snapshot and corpus drift.** The same OpenAlex filter gives a 2024→25 jump of **+16.7%** in the default core corpus and **+11.3%** with `corpus=all` plus pulled works. Further drift is already visible or scheduled:
   - Repository works in 2026 are already **2,098,075** against 1,085,801 in 2025 (+93%) with a month of the year left. The next "AI-era surge" artefact is already in the index.
   - OpenAlex changes its default rule for excluding components on **7 December 2026**, three days after this snapshot. Any OpenAlex numbers in Paper 2 must report the snapshot date, corpus and pulled/parts flags.
4. **External stress test (fair in both directions).**
   - **Count claims survive.** Spick-type surges for open datasets replicate across databases. The 2022→25 count fold changes in OpenAlex vs PubMed are NHANES 2.84 vs 2.71, MR 4.53 vs 4.29, GBD 3.43 vs 3.70, FAERS 3.31 vs 3.66 and UKB 2.45 vs 2.39 (max gap 9.5%).
   - **Share claims do not.** The OpenAlex article+review denominator grew **+35%** in 2022–25, against **+5.5%** for PubMed `[dp]`. Share-based fold changes therefore differ by up to **30%**. For MR in 2024→25 the sign of the share change flips between databases (0.97 vs 1.02).
   - **The 2025 "delve" collapse is real.** The 2024→25 count folds are 0.49 (OpenAlex) and 0.53 (PubMed). It is not an indexing artefact.
5. **Trap 3 is bigger than the manuscript says, and it is a drift.**
   - The phrase `"randomized controlled trial"[tiab]` captured **23.8% of `[pt]` RCTs in 2016 and 35.4% in 2025**, a recall drift of +11.6 pp.
   - Phrase counts rose **+67%** in 2016→22 while `[pt]` RCTs were flat (−0.3%). A `[tiab]`-based "RCT boom" is almost entirely recall drift.
   - `[pt]` is not a neutral gold standard either: the MEDLINE-indexed share of PubMed fell from 78.7% (2016) to 58.3% (2025).
   - **Monthly indexing lag:** `[pt]` completeness among RCT-like `[tiab]` records falls from about 0.35 (mature months) to **0.13 in Nov 2026**, and the MEDLINE-indexed share of new records falls from 0.64 to 0.30. `[pt]` series fake an RCT collapse at the right edge (§2.4).
6. **Trap 4 is quantified on Paper 2's own registry.**
   - Completed-only median trial duration falls **626 → 168 days** from 2015 to 2025 starts. Kaplan–Meier medians are flat at about 550–640 days for 2015–2023 starts.
   - A naive 2016–19 vs 2023–25 comparison manufactures a **56% "AI-era acceleration"**.
   - The manuscript's headline "432 days" is the pooled completed-only median. The pooled KM median is **630 days** (+46%).
   - PubMed received-date series are **58%** complete 6 months before a snapshot and **94%** at 12 months. The median received→Entrez lag is 163 days in a 28-journal general sample (the 121–158 d quoted in the brief comes from the Open-8 China sample).
7. **Trap 2 is sharper than "tenfold compression".**
   - Against CT.gov KM medians in 16 clinical subfields, SciNet's clock sits **20.6×** below the truth in level.
   - Its elasticity is **0.31** [−0.01, 0.56].
   - The headline r = 0.57 has a bootstrap CI of **[0.01, 0.83]** (n = 16).
   - Its correlation with the treatment variable flips sign across domains (−0.42 to +0.77).
8. **Fifth trap decision.** **NIH iCite RCR inversion goes to Paper 1.** The data are the Open-8 corpus, and Agent 4's split already assigns "RCR non-discrimination" to Paper 1. Paper 2's fifth trap is **snapshot/version drift**, which is generic, new and demonstrable without any Paper 1 data.
9. **Novelty verdict.** Individually, coverage differences (Culbert 2025; Alperin 2024), RCT search-filter recall (Haynes 2005; Askin 2025) and censoring are known. Two items are close to us:
   - Dong 2026 (*IEEE Access*): JCR metric trends reversing with coverage expansion.
   - Ghorbani 2026 (Zenodo preprint): OpenAlex coverage break for Iran.

   **What is strictly new and publishable:**
   - (i) exact gradient accounting of an AI-era cross-sectional slope by venue stability;
   - (ii) a documented sign reversal of an AI-era gradient across a 72-specification fixed-venue panel;
   - (iii) quantified corpus/snapshot drift of AI-era growth (Walden core vs all);
   - (iv) validation of an LLM-generated "waiting clock" proxy against 222,170 registry records;
   - (v) *recall drift* (not recall level) as a trend generator in PubMed;
   - (vi) an integrated, validated, reusable five-trap scorecard with negative controls.
10. **Journal verdict.**
    - **#1 *Quantitative Science Studies*.** Article of 5,000–8,000 words, ≤200-word abstract, APA, mandatory open data, single-anonymous review with published reports.
    - **#2 *PLOS Biology* Meta-Research** (reach option with no length limit).
    - **#3 *Scientometrics*** (safe fallback; explicit anti-salami clause).

    Full spec in §4.

---

## 1. Corrections to the brief and inventory (read first)

| Brief says | Verified | Source |
|---|---|---|
| 222,170 records = "ClinicalTrials.gov, CERN HEPData, HST, JWST, arXiv" | **Wrong.** 222,170 = CT.gov primary completion 151,760 + CT.gov results posting 30,754 + AEA field 410 + AEA digital 139 + PubMed submission→acceptance 39,107 (sum verified = 222,170). FOIA contributes 198 agency medians; JWST contributes two calendar milestones. HEPData, HST and arXiv are **not** in the manuscript ("CERN" grep hits are inside "concerns"). | `manuscript_nhb.tex` l.110–121, 224–228; `out/log_02c.txt` |
| "slope flips from −2.16 to +0.66" | **Estimand mismatch.** −2.16 is the subfield-level `g_post ~ z + g_pre + g_covid + C(domain)` (reproduced: −2.166, P = 3.5×10⁻⁵). +0.66 is a journal-level, unweighted post−pre contrast over 7,802 journals. The like-for-like pair is **−2.17 vs +0.87** (same spec, balanced re-aggregation), or −2.30 vs +1.07 (post−pre). | `out/estimand_ladder.csv` |
| Received→Entrez lag 121–158 d | Holds for Agent 4's Open-8 China sample. In the generic 28-journal PubMed history sample (receipts 2018–21, n = 17,397) the median is **163 d**; accepted→Entrez is 23 d. | `out/censoring_pubmed_lag_by_receipt_year.csv` |
| CT.gov primary completion "IQR 197–824" (manuscript l.119) | Registry table and my recomputation give **IQR 189–860** (median 432 matches). Results posting: manuscript says 384–811, table says 393–816. **Reconcile before any submission.** | `research_data/03_.../tables/clinical_distributions.csv`; `out/censoring_ctgov_pooled.csv` |
| "SciNet compresses CT.gov clocks tenfold" | The median truth/proxy level ratio is **20.6×**. Range ratio: 3.07 for the truth vs 1.63 for the proxy. Elasticity 0.31. "Tenfold" understates the level gap and misdescribes the dispersion. | `out/proxy_validity_metrics.csv` |
| "unadjusted −2.03" (manuscript) | Reproduces as −2.00 on 318 subfields (−2.03 with Agent 2's sample filter). Immaterial, but state the sample rule. | `out/log_02.txt` |

---

## 2. Mission 1: audit and empirical expansion

### 2.1 Forensic decomposition of the OpenAlex sign flip (`scripts/02_gradient_accounting.py`)

**Method: "gradient accounting".**
- For each SciNet subfield, annualised arithmetic growth y_s = 100·(N_s,b − N_s,a)/N_s,a/(b−a) is the sum of component contributions c_ks = 100·(K_s,b − K_s,a)/N_s,a/(b−a).
- OLS is linear in the outcome, so slope(y on z | FE) = Σ_k slope(c_k on z | FE) exactly.
- This decomposition is new to the literature as far as I can find, and it is reusable for any "AI-era gradient".

**Components.**
- **R (repositories):** exact topic×year table via one OQL CSV export (`cache/oql_repository_topic_year_2015_2025.csv`, 48,175 rows).
- **O (conference, book series, ebook, other, unknown source):** exact for 2022 and 2025 (`cache/oql_othervenue_topic_2022_2025.csv`).
- **J (journals):** exact by subtraction, J = N − R − O. Zero negative cells.
- **Within J:** the 7,802 balanced journals are allocated by topic shares, as in Agent 2, scaled to article-type counts with a uniform year factor.

**Exact decomposition, 2022→25** (domain FE, HC3; `out/gradient_accounting_exact_2022_25.csv`):

| Component | Mean contribution (pp/yr) | Slope on z(physical) [95% CI] | Field-FE slope |
|---|---|---|---|
| All-venue total | 13.7 | **−2.78 [−4.24, −1.33]** | −3.09 (P = 0.036) |
| Repositories | 4.2 | −0.98 [−1.70, −0.27] | −0.71 (n.s.) |
| Conference, book series, unsourced | 1.3 | −0.54 [−0.91, −0.17] | −0.63 (P = 0.033) |
| Journals (exact) | 8.2 | −1.27 [−2.39, −0.14] | −1.75 (P = 0.058) |
| – balanced 7,802 journals | 2.9 | **+1.28 [+0.68, +1.88]** | +0.87 (n.s.) |
| – all other journals | 5.3 | **−2.54 [−3.90, −1.19]** | −2.62 (P = 0.024) |

**Allocated finer split of journals** (all years; `out/gradient_accounting_slopes.csv`):
- **Pre-period 2015–19:** every component ≈ 0 (total +0.25, n.s.).
- **2024→25:** repositories −2.00, residual (small journals + conference + unsourced) −4.78, balanced +1.70, large old journals +0.65, large new journals +0.46.
- **Large journals with no output before 2020:** these "newly indexed" titles grew from 0.4% (2015) to **10.5% of all-venue output (2025)**, yet their gradient contribution is only +0.07 [−0.58, +0.72].

**Correlation of z(physical) with 2022 component shares:** repositories −0.53, other venues −0.17, journals +0.43; within journals, balanced +0.52 and residual −0.41. Low-physical subfields (humanities, law, social science) carry their output in exactly the venues that churn.

**Interpretation for Paper 2.** "Newly indexed journals" is the wrong story. The correct one: a cross-science gradient computed on an open, expanding index loads on the subfields whose literature lives in repositories and in a long tail of small or irregular journals. Those venues churn for indexing reasons, and the churn correlates −0.5 with the treatment. Stable venues show the opposite sign.

**Snapshot-composition facts** (OpenAlex core corpus, `cache/mcp/year_sourcetype.json`, `figs/figB_*`):
- Indexed by 2019 = 1: journals 1.41 (2025), repositories 1.50 (2025) and **2.91 (2026, year incomplete)**, conferences 1.24.
- DOI coverage among works rose from 52.9% (2015) to 90.3% (2022), then fell to 86.8% (2025).

### 2.2 Estimand ladder, survivorship, clustering, specification curve (`02b`, `02c`)

**Same specification across universes** (subfield level, domain FE, HC3; `out/estimand_ladder.csv`):

| Universe (2025 works) | Principal `g_post \| g_pre,g_covid` | post − pre | 2024→25 | pre placebo 2015–19 |
|---|---|---|---|---|
| 1 all-venue (8.25 M) | **−2.17 [−3.19, −1.14]** | −2.30 | −3.35 | +0.30 (n.s.) |
| 2 all-venue minus repositories (7.22 M) | −1.80 [−2.86, −0.75] | −2.05 | −2.01 | +0.49 |
| 3 large journals, allocated (5.09 M) | +0.24 [−0.65, +1.14] | +0.04 | +1.43 | +0.01 |
| 4 CWTS-core articles (3.36 M) | −0.49 [−1.32, +0.34] | −0.07 | −1.02 | −0.34 |
| 5 balanced on 2015–22 only, exits allowed (2.56 M) | **+0.91 [+0.35, +1.46]** | +1.01 | +1.10 | **−0.40 (P = 0.03)** |
| 6 balanced, survival to 2025 (2.52 M) | **+0.87 [+0.33, +1.40]** | +1.07 | +1.34 | **−0.49 (P = 0.011)** |

**Weak spots to disclose.**
1. **Pre-trend in the balanced universes.** Their pre placebos are negative and significant, so part of the positive post−pre is reversal of a negative pre-trend. The principal spec, which conditions on g_pre, still gives +0.87. Report the principal estimate, not post−pre, as the headline.
2. **Field FE.** With field FE the balanced estimates are +0.27/+0.28 (n.s.), and the all-venue estimate stays negative (−1.91, P = 0.022). The *sign flip* survives; the *positive* estimate does not.
3. **Clustered inference** (`out/inference_field_clusters.csv`). The journal-level +0.66 has P = 0.035 (HC3) and **0.077 (34 field clusters)**. The all-venue estimates stay below 0.002 under clustering.
4. **Specification curve** (`out/spec_curve_balanced_journals.csv`; 72 specs = min works {20, 50, 100} × stability {2×, 3×, none} × survival-to-2025 {yes, no} × FE {domain, field} × weighting {none, √volume}):
   - median +0.50, range [−0.39, +1.53];
   - 88% positive, 10% significantly positive, **0% significantly negative**;
   - **the minimum lower CI bound across all 72 specs is −1.27, above the all-venue −2.30.**

   This is the robust, citable sentence.
5. **Exposure look-ahead.** Journal topic profiles are current (they include 2023–25 output). The bias is mild, but disclose it.

**Recommended Paper 2 wording.**
> "On an open, expanding index, the AI-era physical-deployment gradient is −2.17 (P < 10⁻⁴). On 7,802 continuously publishing journals under the identical specification it is +0.87 [+0.33, +1.40]. Across 72 balanced-panel specifications none is negative at 5% and every 95% interval excludes the open-index estimate."

### 2.3 External stress test of AI-era measurements (`scripts/06_stress_test_external_claims.py`)

The test is deliberately fair: it shows where drift matters and where claims survive.

**(a) Open-dataset surges (the Spick *JCE* 2026 claim type).** Title/abstract counts for the same concepts in OpenAlex (article+review, core corpus) and PubMed (`[tiab]`, `[dp]`); `out/stress_dataset_surges_openalex_vs_pubmed.csv`.

| 2022→25 fold | NHANES | MR | GBD | FAERS | UK Biobank |
|---|---|---|---|---|---|
| OpenAlex count | 2.84 | 4.53 | 3.43 | 3.31 | 2.45 |
| PubMed count (`[dp]`) | 2.71 | 4.29 | 3.70 | 3.66 | 2.39 |
| OpenAlex share (÷ OA total) | 2.10 | 3.35 | 2.54 | 2.45 | 1.81 |
| PubMed share (÷ PubMed total) | 2.57 | 4.07 | 3.50 | 3.47 | 2.26 |

- **Verdict: count-based surge claims survive** cross-database replication (max |gap| 9.5%). OpenAlex/PubMed count ratios are 0.92–1.13 throughout.
- **Share-based claims are denominator-dependent** (gap up to 29.5%). The OpenAlex article+review total grew +35.3% in 2022→25; PubMed `[dp]` grew +5.5% and `[edat]` +10.4%.
- MR 2024→25 share change: **0.97 in OpenAlex vs 1.02 in PubMed**, a "decline" vs "plateau" sign difference created purely by the denominator.
- Spick et al. report counts and ARIMA excess, so their headline survives. Any claim of the form "X% of the literature" built on OpenAlex totals does not, unless the denominator is a stable panel.

**(b) LLM-marker prevalence ("delve").**
- 2024→25 count fold: OpenAlex 0.49, PubMed 0.53 (`[dp]`) and 0.49 (`[edat]`). The **2025 reversal is real**, not an artefact.
- Prevalence *levels* differ 1.5–3.6× between databases depending on the year (per 10k: OpenAlex 94.9 vs PubMed 53.3 in 2024; 3.08 vs 0.88 in 2016). Cross-paper comparisons of LLM prevalence are not portable across indexes.
- Peak year and timing agree.

**(c) Kusumegi *Science* 2025.** It uses arXiv/bioRxiv/SSRN author panels, not index totals, so the five traps do not directly apply. The verified Renault–Bergeaud–Bosquet comment (arXiv:2605.17979) already shows an event-time construction artefact. Paper 2 should cite it as an example of an AI-era measurement trap of a sixth kind (outcome-triggered sampling). The manuscript already uses pre-treatment seeding to avoid it. I did not re-analyse Kusumegi.

### 2.4 Trap 3: query syntax, recall drift and `[pt]` indexing lag (`out/stress_rct_tiab_vs_pt.csv`, `out/stress_monthly_pt_indexing_lag.csv`)

**Yearly results.**

| Year | RCT `[pt]` | Phrase `[tiab]` | Phrase recall of `[pt]` | Phrase precision vs `[pt]` | Broad `[tiab]` recall of `[pt]` | MEDLINE share of PubMed |
|---|---|---|---|---|---|---|
| 2016 | 28,529 | 9,752 | **0.238** | 0.697 | 0.568 | 0.787 |
| 2019 | 26,154 | 12,453 | 0.268 | 0.562 | 0.629 | 0.751 |
| 2022 | 28,455 | 16,309 | 0.314 | 0.548 | 0.714 | 0.685 |
| 2025 | 30,920 | 20,695 | **0.354** | 0.530 | 0.742 | 0.583 |

- **Growth 2016→22:** `[pt]` −0.3%; phrase `[tiab]` **+67.2%**; broad `[tiab]` +57.9%. **Growth 2022→25:** `[pt]` +8.7%; phrase +26.9%; broad +19.9%.
- The manuscript frames the trap as a *level* problem (`[tiab]` misses NEJM-style "randomized, double-blind" wording). The bigger problem is **recall drift**: authors increasingly write the canonical phrase, as reporting guidelines intend. A phrase-based series therefore manufactures a trend. Any `[tiab]` "RCT share fell/rose after ChatGPT" claim is uninterpretable without a recall-drift correction.
- **`[pt]` is not neutral either.** NLM assigns `[pt]` at MEDLINE indexing, and the MEDLINE share of PubMed fell from 78.7% to 58.3% (2016→2025 `[dp]`), so the `[pt]` denominator coverage drifts. The RCT `[pt]` share of all PubMed fell from 2.2% to 1.6%, partly because of this. Recommended practice: restrict both numerator and denominator to `medline[sb]`, or report both definitions.
- 2025 `[pt]` = 30,920 matches the manuscript's `data/pubmed_rct_pt_check.csv` exactly.

**Monthly indexing lag** (Entrez months Jan 2024 to Nov 2026, snapshot 4 Dec 2026; `out/stress_monthly_pt_indexing_lag.csv`):
- Among broad-`[tiab]` RCT records, the share also carrying RCT `[pt]` is 0.34–0.36 through 2024 and 0.31–0.37 in 2025.
- It then collapses over the last five months: **0.22 (Aug 2026), 0.20, 0.17, 0.13 (Nov 2026)**.
- For the phrase filter it falls from about 0.51–0.54 to **0.23** (Nov 2026).
- The MEDLINE-indexed share of new PubMed records falls from 0.64 (Jan 2024) to **0.30 (Nov 2026)**.
- **Scorecard D4c:** last-6-month completeness is **0.58** of the 2024 mature level → **FAIL**.
- **Consequence:** a `[pt]`-based series shows a spurious "RCT collapse" in the most recent months exactly when a `[tiab]`-based series shows a spurious rise. Neither syntax is safe at the right edge. Use a ≥ 12-month maturity buffer, or restrict to `medline[sb]` records whose indexing is complete.
- There is also a slow secular decline (0.35 → 0.30 between 2024 and early 2026). It is consistent with a growing non-MEDLINE (PMC-only) share, not only lag. Separating the two needs indexing-status dates (`[mhda]`), which was not attempted.

### 2.5 Trap 4: right-censoring and index lags (`scripts/04_right_censoring.py`)

**ClinicalTrials.gov** (279,219 registrations; valid starts, withdrawn excluded; `out/censoring_ctgov_by_start_year.csv`):

| Start year | Completed-only median (d) | KM median (d) | Share censored (ongoing) |
|---|---|---|---|
| 2015 | 626 | 639 | 0.02 |
| 2017 | 594 | 623 | 0.04 |
| 2019 | 575 | 644 | 0.08 |
| 2021 | 456 | 564 | 0.14 |
| 2022 | 395 | 547 | 0.20 |
| 2023 | 336 | 560 | 0.31 |
| 2024 | 254.5 | 721* | 0.47 |
| 2025 | 168 | n/a | 0.65 |

\*Unreliable: about half the cohort is censored at ≤1,066 days of follow-up.

- **Pooled 2015–25:** completed-only median **432 d** [IQR 189–860], the manuscript's number; KM median **630 d**; KM 2015–18 cohorts 619 d. Sensitivity treating "unknown"-status trials as censored gives KM medians of 670–876 d.
- **Spurious-trend demonstration:** completed-only median 2016–19 starts 581 d vs 2023–25 starts 253 d, a **56% fake "acceleration"**.
- **Negative control:** for mature 2015–17 cohorts, completed-only/KM = 0.97, so the diagnostic passes.
- **Manuscript implication (outside my write scope; for the authors):** the "432 days … right-censored lower bounds" sentence is honest. Paper 2 should nevertheless lead with KM (≈630 d) and show the completed-only collapse as the trap.

**PubMed editorial histories** (48,458 sampled; `out/censoring_pubmed_*`):
- Received→Entrez lag, receipts 2018–21: median 163 d, P75 ≈ 235 d, P90 ≈ 320 d.
- Completeness of a received-date series at snapshot: 0% at 0 months, 18% at 3, **58% at 6**, 84% at 9, **94% at 12**, 98.7% at 18.
- Two-sided truncation of naive review durations from a publication-year sampling frame:
  - 2016 receipts: naive median 394 d (left truncation; only slow papers published by 2018).
  - 2026 receipts: naive median 109 d (right truncation).
  - Fixed-window (≤365 d, Jan–Aug receipts) medians are stable at 128–142 d.

### 2.6 Trap 2: proxy validity of LLM-generated clocks (`scripts/05_proxy_validity.py`)

| Metric | SciNet `wait` vs CT.gov KM (16 clinical subfields) |
|---|---|
| Level ratio (truth/proxy medians) | **20.6×** |
| Range ratio, truth vs proxy | 3.07 vs 1.63 |
| Elasticity (log proxy on log truth) | **0.31 [−0.01, 0.56]** |
| Pearson log–log (`log_wait_paper_hw`) | 0.57 (P = 0.022), **bootstrap CI [0.01, 0.83]**; leave-one-out range 0.40–0.67 |
| Spearman | 0.37 [−0.22, 0.79]; dropping oncology 0.30 |
| `physical_deployment` vs trial clock | Spearman −0.24, Pearson(log) −0.37 |
| Within-domain corr(`log_wait`, `physical`) | −0.42 (Health), −0.39 (Physical), −0.18 (Life), −0.08 (Formal), +0.45 (Social), +0.77 (Arts & Humanities) |

- A second validation, SciNet `revision_days` vs PubMed receipt→acceptance, covers only 7 subfields with n ≥ 30 and has the wrong sign (Spearman −0.52). It is too small to headline, but it is consistent.
- **Paper 2 wording:** "The LLM clock ranks clinical subfields weakly (r = 0.57, 95% CI 0.01–0.83), sits 21-fold below registry clocks, carries 31% of their log-variation, and correlates with the analysis treatment with opposite signs across domains."

### 2.7 The Five-Trap Stress Test: a reusable protocol (`scripts/08_five_trap_scorecard.py`, `out/five_trap_scorecard.csv`)

Each diagnostic has a pre-declared statistic and threshold. The scorecard was run on our cases **and on negative controls**, so it is shown to discriminate rather than always fail.

| Trap | Diagnostic (statistic → threshold) | Case → verdict |
|---|---|---|
| **T1 Coverage/composition drift** | D1a: re-estimate on a fixed-venue balanced panel; same sign and overlapping CI required | OpenAlex gradient −2.17 vs +0.87 → **FAIL**. Pre-AI placebo +0.30 vs −0.49, CIs overlap → **PASS** (negative control) |
| | D1b: gradient accounting; share of the slope from stable venues ≥ 0.5 | −0.46 → **FAIL** |
| | D1c: source-type wave detector; any source type > +25% y/y | Repositories +93% (2025→26) → **FAIL** (live warning) |
| | D1d/e: cross-database replication of counts / of shares (< 15% gap) | Dataset counts 9.5% → **PASS**; "delve" reversal 0.49 vs 0.53 → **PASS**; shares 29.5% → **FAIL** |
| **T2 Proxy invalidity** | D2a level ratio in [0.5, 2]; D2b elasticity CI in [0.5, 2]; D2c rank r lower CI ≥ 0.5; D2d no within-stratum sign reversal with the treatment | 20.6× / 0.31 / 0.01 / −0.42…+0.77 → **FAIL ×4** |
| **T3 Query-syntax recall** | D3a recall vs indexed gold standard ≥ 0.8; D3b recall drift over the window < 3 pp | 0.24–0.35; +11.6 pp → **FAIL ×2** |
| **T4 Right-censoring / index lag** | D4a completed-only/KM median in [0.9, 1.1]; D4b censored share of cohorts < 5%; D4c `[pt]` completeness of recent months ≥ 95% of mature; D4d received-date completeness ≥ 95% at the last month analysed | 432 vs 630 → **FAIL**; mature 2015–17 cohorts 0.97 → **PASS** (negative control); 0.31–0.65 → **FAIL**; `[pt]` last-6-month completeness 0.58 of mature → **FAIL**; 0.58 at 6 m → **FAIL** |
| **T5 Snapshot/version drift** | D5a corpus/flag sensitivity of growth < 1 pp; D5b report snapshot date, corpus, pulled and parts flags (checklist) | +16.7% vs +11.3% → **FAIL** |

**Generalisable checklist for referees** (one line per trap; this is the "box" for the paper):
1. **T1** Re-estimate on a fixed set of continuously indexed venues. Decompose the effect by venue stability. Replicate counts in a second index. Never report shares over an open index's total.
2. **T2** Before using any proxy (LLM-rated or otherwise) as a treatment, report its level ratio, elasticity, bootstrap rank CI and stratum-wise sign against ground truth.
3. **T3** Report recall of every text filter against an indexed gold standard *for each year*. A recall drift above the effect size voids the trend.
4. **T4** Use survival estimators or fixed follow-up windows. Report cohort maturity. Drop months with completeness < 95% under the empirical index-lag CDF.
5. **T5** Freeze snapshots. Report corpus/flags and the query date. Re-run on the alternative corpus. State known upstream rule changes (OpenAlex Walden Nov 2025; component rule 7 Dec 2026; MEDLINE automated indexing).

### 2.8 Hardening list for existing Paper 2 numbers (priority order)

1. **Replace "−2.16 → +0.66"** with the like-for-like "−2.17 → +0.87" plus the 72-spec curve. State that +0.66 is P = 0.077 under field clustering.
2. **Disclose the balanced-panel negative pre-trend** (−0.49, P = 0.011). Headline the conditional principal spec.
3. **Correct the CT.gov IQRs** (189–860 and 393–816) or document the alternative quantile definition. Lead with KM 630 d.
4. **Replace "tenfold compression"** with 20.6× level, 0.31 elasticity and r CI [0.01, 0.83].
5. **Fix the 222,170 description** wherever the brief or other documents mention HEPData/HST/arXiv.
6. **Report the OpenAlex snapshot metadata.** The panel was fetched 2 Dec 2026 (core corpus, pulled excluded). The component-exclusion rule changes on 7 Dec 2026, so freeze the extracts with checksums in the Zenodo deposit.
7. **Re-run the exact decomposition for all years.** The topic×year O table exists only for 2022 and 2025; it needs three more OQL exports (≈$0.15 with an OpenAlex key, which requires the user's email, so it was not requested).
8. **Fix `[pt]` share analyses.** They should restrict to `medline[sb]` or show both, because MEDLINE coverage drifts −20 pp.
9. **Show field-clustered SEs alongside HC3.** Subfields are nested in 34 fields and are not independent. This session did it for the key estimates.

### 2.9 Fifth-trap decision (clean)

- **NIH iCite RCR inversion → Paper 1 only.** It is measured on Open-8 papers (Paper 1's census) and answers a Paper 1 question (is the genre's impact discounted?).
- **Paper 2 may mention citation-window right-censoring generically, without RCR data or Open-8 numbers.** One sentence with literature, e.g. Wang 2013, plus iCite's own "provisional" flag for recent years.
- **Paper 2's fifth trap is snapshot/version drift** (§2.1, §2.7). It needs no Paper 1 data and is new.

---

## 3. Mission 2: literature and novelty audit (2020–2026)

Every item below was resolved this session through the OpenAlex connector (`resolve_references`/semantic search) or PubMed `esummary`. "Unverified" means I could not resolve it.

### 3.1 Prior art by trap

| Trap | Already published (cite; do not claim) | Closest to us |
|---|---|---|
| **T1 Coverage** | **OpenAlex vs WoS/Scopus coverage and metadata:**<br>• Culbert et al. 2025 *Scientometrics* (doi:10.1007/s11192-025-05293-3)<br>• Alperin et al. 2024 arXiv:2404.17663<br>• Delgado-Quirós & Ortega 2024 *QSS* (10.1162/qss_a_00286)<br>• Céspedes et al. 2025 *JASIST* (10.1002/asi.24979)<br>• Simard et al. 2025 *QSS* (10.1162/qss.a.1)<br>• Alonso-Álvarez & van Eck 2025 *QSS* (10.1162/qss.a.396)<br>• Zhang et al. 2024 *Scientometrics* (10.1007/s11192-023-04923-y) and 2026 *Scientometrics* (10.1007/s11192-026-05664-4)<br>• Haupka et al. 2026 *QSS* (10.1162/qss.a.406)<br>• Scheidsteger & Haunschild 2023 *EPI*<br>• Visser, van Eck & Waltman 2021 *QSS* (10.1162/qss_a_00112)<br>• Martín-Martín et al. 2021 *Scientometrics*<br><br>**Growth vs coverage:**<br>• Larsen & von Ins 2010 *Scientometrics*<br>• Bornmann, Haunschild & Mutz 2021 *HSSC* | • **Dong 2026 *IEEE Access* (10.1109/access.2026.3740118):** "coverage expansion coincides with reversed journal-metric trends", conceptually closest.<br>• **Ghorbani 2026 Zenodo preprint (10.5281/zenodo.23448562):** OpenAlex coverage break after 2021 affects Iranian indicators.<br>• Jahn 2025 blog "Decreasing affiliation metadata coverage in OpenAlex".<br>• Haupka 2026 blog "Walden: what has changed in OpenAlex?".<br>• Stephen, Faria & Kulczycki 2026: questionable journals in OpenAlex (STI-ENID). |
| **T2 Proxy** | • Thelwall 2024/2025: LLMs as research-quality raters.<br>• SciNet (Althoff et al.) is cited in the manuscript; it was **not resolvable in OpenAlex**, so cite the GitHub release and v1.10.0 DOI if one exists. | No paper validates LLM-generated *time/waiting* scores against registry clocks (searched). |
| **T3 Query syntax** | • Haynes et al. 2005 *BMJ* (RCT search filters).<br>• Chen, Bullard & Giustini 2023 *JMLA* (MTI vs human indexing).<br>• **Askin, Ostapyk & Epp 2025 *JMLA*, "Filtering failure"** (10.5195/jmla.2025.1972), plus their 2026 follow-up.<br>• Giustini et al. 2026 *JMLA* scoping review of automated MEDLINE indexing (10.5195/jmla.2026.2406).<br>• Smalheiser et al. 2026 *Database* on publication-type indexing.<br>• Irwin & Rackham 2016 on time-to-indexing. | Askin 2025 documents automated-indexing filter failures for systematic reviews. **Nobody frames recall *drift* as a trend generator for AI-era counts.** |
| **T4 Censoring** | • Textbook survival analysis.<br>• Björk & Solomon 2013 *J Informetr* (publication delays).<br>• Huisman & Smits 2017 *Scientometrics*.<br>• Wang 2013 *Scientometrics* (citation windows).<br>• CT.gov status-reporting discrepancies: Jones et al. 2017 *BMJ Open*. | Application to "AI-era speed-up" claims with registry KM is not found. |
| **T5 Snapshot drift** | • OpenAlex documentation (corpus, pulled, parts).<br>• Haupka 2026 blog.<br>• Scheidsteger & Haunschild 2023 (MAG→OpenAlex switch). | Quantification of corpus-choice effects on AI-era growth rates is not found. |
| **AI-era measurement** | • Kobak et al. 2025 *Sci Adv* (10.1126/sciadv.adt3813).<br>• Liang et al. 2025 *NHB* (10.1038/s41562-025-02273-8).<br>• Gray 2024 arXiv:2403.16887.<br>• Geng & Trotta 2024 arXiv:2404.08627.<br>• Juzek & Ward 2024 arXiv:2412.11385.<br>• Bao, Sun & Teplitskiy 2025 *QSS* (10.1162/qss_a_00368).<br>• Kusumegi et al. 2025 *Science* 390:1240 (PMID 41411417), and Renault, Bergeaud & Bosquet 2026 comment (arXiv:2605.17979).<br>• Spick et al. 2026 *JCE* 193:112203 (PMID 41740900).<br>• Suchak et al. 2025 *PLoS Biol* (PMID 40338847).<br>• Degen, Riebler & Held 2026 *JCE* 199:112464 (PMID 42624337).<br>• Hanson et al. 2024 *QSS* (strain). | No paper audits AI-era bibliometric claims across these five measurement layers. |

Agent 4 previously listed **Hao, Xu, Li & Evans, *Nature* 2026** as unverified; I did not verify it either. **Spick 2026** does not resolve in OpenAlex by free text, but the PMID and DOI are verified in PubMed (*J Clin Epidemiol* 193:112203). That itself illustrates the coverage lag of a 2026 *JCE* paper in OpenAlex.

### 3.2 Brutally honest novelty matrix

| Claim in Paper 2 | Status | Novelty for the paper |
|---|---|---|
| OpenAlex coverage differs from WoS/Scopus and its metadata are incomplete | Published (many) | **None**; background only |
| Coverage expansion can reverse bibliometric trends | Published in principle (Dong 2026 for JCR metrics; Ghorbani 2026 for national counts; Larsen & von Ins 2010 for growth) | Low as a *principle*; **high as an AI-era demonstration with a sign flip** |
| Exact additive **gradient accounting** of a cross-sectional AI-era slope into venue-stability components | Not found | **New, method contribution** |
| 72-spec balanced-panel curve rejecting the open-index magnitude in every spec | Not found | **New** |
| Corpus/snapshot (Walden core vs all; pulled; parts) changes AI-era growth by ~5 pp; 2026 repository wave | Documented by OpenAlex; not quantified for trend claims | **New quantification; timely** |
| Count claims replicate across OpenAlex/PubMed while share claims do not | Not found as a systematic test | **New and useful** (a defence of Spick-type counts plus a warning for shares) |
| LLM-generated waiting/time proxies fail validation against 222,170 registry records | Not found | **New** (SciNet is itself 2026) |
| `[tiab]` RCT filters miss trials | Published (Haynes 2005; filter literature) | Low |
| **Recall drift** of text filters manufactures trends (+67% phrase vs −0.3% `[pt]`) | Not found as a trend generator | **New** |
| MEDLINE/`[pt]` coverage drift (78.7% → 58.3%) and monthly indexing lag | Partly known (Askin 2025; NLM notes) | Medium (quantified for trend use) |
| Completed-only medians fake a speed-up; KM fixes it | Textbook principle | Low as principle; **medium as a registry demonstration with a 56% fake acceleration** |
| Integrated Five-Trap scorecard with thresholds and negative controls | Not found (Leiden Manifesto-style principles exist, but no quantitative scorecard) | **New, the citable "tool"** |

**Overall.** About 60% of the paper's sentences restate known principles. The publishable core is new and is exactly what makes the paper citable: gradient accounting, the AI-era sign flip, the recall-drift and corpus-drift quantifications, the proxy validation and the validated scorecard. Frame the contribution as *"a stress test and accounting method"*, not as *"OpenAlex has coverage problems"*.

---

## 4. Mission 3: judge verdict and journal blueprint

### 4.1 Ranking with honest odds

These are judgement-based estimates for the paper as blueprinted in §4.3, not data.

| Journal | Fit | Desk → review | Acceptance (any round) | Comment |
|---|---|---|---|---|
| ***Quantitative Science Studies*** | Excellent: methods, OpenAlex-centred, open-data culture; its readers are the OpenAlex-critique community (Culbert, Haupka, van Eck, Simard all publish there) | **≈ 75%** | **≈ 50%** | Verified: Articles typically 5,000–8,000 words; abstract ≤ 200 words; author-year → APA; mandatory open data with DOI; single-anonymous; reports published on acceptance |
| ***PLOS Biology* (Meta-Research)** | Good if framed around biomedical research evaluation; editors already published Suchak 2025 | ≈ 35% | ≈ 20% | No length/figure limits; Vancouver; data without restriction; higher visibility |
| ***Scientometrics*** | Good | ≈ 80% | ≈ 50–55% | Verified: single-blind; abstract 150–250 words; 4–6 keywords; figures 84/174 mm; anti-salami clause; lower prestige |
| *J Clin Epidemiol* | Good for T3/T4 and Spick-type users; weaker for T1/T2 cross-science material | ≈ 40% | ≈ 25% | Guidelines not retrievable (403); would need a clinical-epidemiology reframing |
| *JASIST* | Good | ≈ 55% | ≈ 30% | Guidelines not retrievable (403); slow |
| *Research Synthesis Methods* | Partial (T3 search filters, T4) | ≈ 30% | ≈ 20% | Verified: abstract ≤ 250 words; required Highlights; AMA; single-anonymous; APC £1,960 / $2,740 |
| *Nature Communications* (Article) | Weak-to-moderate; needs a "general-science" hook | ≈ 15% | ≈ 6% | Possible only with a much broader multi-claim audit |
| *PNAS* (Brief Report) | Moderate hook ("indexing manufactures an AI era") | ≈ 15% | ≈ 6% | Needs a member/contributor path |
| *Nature Methods* | Off scope (lab methods) | < 5% | < 2% | Do not submit |
| *Research Policy* | Off scope (no policy/innovation question) | ≈ 10% | ≈ 5% | Do not submit |

**Verdict.**
- **#1 QSS** (highest expected value: acceptance × the citation flow of OpenAlex-methods papers; e.g. Culbert 2025 has 368 citations).
- **#2 *PLOS Biology* Meta-Research.** If the authors prefer a reach-first strategy, submit here first and fall back to QSS. It costs about 2–3 months.
- **#3 *Scientometrics*.**

### 4.2 Journal-overfitting spec for QSS (verified 4 Dec 2026 at direct.mit.edu/qss/pages/submission-guidelines)

**Verified requirements.**
- **Article type:** "Articles: original theoretical, empirical, or methodological research (typically between 5,000 and 8,000 words)". Target **7,000 words** of main text, excluding references.
- **Abstract:** "limited to 200 words". Unstructured in practice. Up to six keywords.
- **First submission:** no strict formatting; single Word/PDF; author-year references (numbered references not allowed). Methods must come early: "methods should be discussed in the first part of your manuscript, not at the end".
- **At revision:** APA style; Word (single column, 12 pt serif, double-spaced) or LaTeX; numbered sections.
- **Figures:** EPS/JPG/TIFF; "High-resolution (300 dpi) figures are desirable"; ≤ 10 MB per file; legible at publication size "no larger than 7x10 inches". Tables must be real tables with **no colours**.
- **Open science:** QSS "requires authors to openly share all data essential for reproducing the key findings", in a repository with a DOI (Zenodo suggested). Code is "strongly recommended". A Data Availability Statement is mandatory. Data sets must be cited in the reference list.
- **Peer review:**
  - Desk screen by the Editor-in-Chief or an Associate Editor, then two or three reviewers.
  - **Author names are disclosed to reviewers; reviewers are anonymous.**
  - Target: review within five weeks.
  - **Reviews, responses and decision letters are published on acceptance** (Web of Science/Publons).
  - Preprinting every version is "strongly encouraged".
- **Other:** cover letter ≤ 300 words; CRediT contributions required; ORCID strongly encouraged; CC BY. "Related submissions at other journals must be brought to the attention of the editor", so the Paper 1 disclosure is **mandatory** here. An APC is charged on acceptance (amount not stated on the page; check at submission).

**Not stated by QSS (recommendations, not rules).**
- Figures designed at **6.5 in (165 mm)** full width or **3.25 in (83 mm)** half width; 7–9 pt sans-serif at final size; RGB; colour-blind-safe palette.
- **5 main figures** of 2–4 panels each; **3 tables** in the main text.
- Supplementary material ≤ 100 MB (verified limit).

**Tone of recent QSS papers on this topic** (Culbert 2025, Haupka 2026, Alonso-Álvarez & van Eck 2025, Simard 2025, Delgado-Quirós & Ortega 2024): sober, descriptive-quantitative, heavy on transparent query definitions and coverage tables, and with explicit practical recommendations to database users. Avoid causal-economics framing and avoid "AI is destroying science" rhetoric. The paper should be **constructive toward OpenAlex**: the traps are user-side, and OpenAlex's corpus flags *enable* the fixes.

**Three candidate titles.**
1. **"Five measurement traps that can manufacture an AI era in bibliometric data"**
2. **"When the index moves: coverage drift, proxy clocks and censoring as sources of false AI-era signals"**
3. **"Stable venues, real clocks, mature cohorts: a stress test for AI-era science-of-science claims"**

### 4.3 Section outline (≈ 7,000 words)

| § | Section | Words | Content | Status |
|---|---|---|---|---|
| 1 | Introduction | 800 | AI-era claims rest on open indexes, LLM proxies and recent cohorts; five traps; contribution = accounting method + scorecard | To write |
| 2 | Data and methods (early, per QSS) | 1,400 | OpenAlex panels (all-venue, CWTS-core, balanced 7,802; snapshot/corpus flags); SciNet; CT.gov 279,219 registrations; AEA; PubMed histories (48,458) and E-utilities counts; gradient accounting (equation); KM; recall/precision; scorecard thresholds | Data exist; methods text to write |
| 3.1 | T1 Coverage drift | 1,100 | Decomposition, estimand ladder, spec curve, cross-database counts vs shares | **Built this session** (+ Agent 2) |
| 3.2 | T2 Proxy validity | 700 | SciNet vs registry clocks; within-domain sign flips | Built (Agent 2 + this session) |
| 3.3 | T3 Query-syntax recall drift | 700 | `[tiab]` vs `[pt]` recall drift; MEDLINE coverage drift; monthly `[pt]` lag | Built this session |
| 3.4 | T4 Right-censoring and index lags | 700 | CT.gov completed-only vs KM; received-date completeness; truncated review clocks | Built this session |
| 3.5 | T5 Snapshot/version drift | 500 | Core vs all corpora; pulled/parts; 2026 repository wave; MEDLINE automation | Built (partly); add a frozen-snapshot re-run |
| 4 | The Five-Trap Stress Test | 600 | Box/table with statistic, threshold, how-to-run (OQL/E-utilities snippets); scorecard with negative controls | Built (`08`) |
| 5 | Discussion | 500 | What survives (dataset counts, LLM-marker timing); limits; recommendations for databases and referees | To write |

**Required ancillaries:** Data Availability (Zenodo DOI with frozen OQL CSVs, E-utilities caches and scripts), CRediT, Competing interests, and a **Companion-manuscript disclosure**.

### 4.4 Figure-by-figure blueprint (5 main figures, 3 tables)

| Fig | Panels | Data / script | Status |
|---|---|---|---|
| **1** Conceptual: five traps along the measurement pipeline (index → query → proxy → cohort → snapshot) | 1 schematic | — | **To build** (vector) |
| **2** T1 anatomy of the sign flip | a. exact gradient accounting bars; b. estimand ladder; c. spec curve (72 specs); d. source-type growth index 2015–26 | `02`, `02b`, `02c`, `cache/mcp/year_sourcetype.json`; draft `figs/figA_*`, `figs/figB_*` | a, b, d drafted; c to plot |
| **3** T1/T5 cross-database and corpus tests | a. counts vs shares, OpenAlex vs PubMed (5 datasets); b. "delve" per 10k in both; c. core vs all-corpora totals | `06`; draft `figs/figD_*` c, `figs/figB_*` a | Drafted |
| **4** T3 query recall drift | a. RCT `[pt]` vs phrase vs broad `[tiab]` index; b. recall by year; c. monthly `[pt]` completeness | `03`, `06`; draft `figs/figD_*` a–b | Drafted (c after monthly run) |
| **5** T2 + T4 clocks | a. SciNet vs KM (16 subfields, log–log with 1:1 line); b. CT.gov completed-only vs KM by start year; c. PubMed received-date completeness CDF | `05`, `04`; draft `figs/figC_*` | Drafted (a to plot) |

| Table | Content | Status |
|---|---|---|
| **1** | Data sources, snapshot dates, query strings, corpus flags | To compile from scripts |
| **2** | Five-Trap Stress Test: statistic, threshold, how to compute, our verdicts and negative controls | `out/five_trap_scorecard.csv` |
| **3** | Estimand ladder (same spec × six universes) | `out/estimand_ladder.csv` |

The SI carries Agent 2's COVID forensics, the shift-share control, field-FE versions, clustering, leave-one-out and the full spec curve.

### 4.5 Strict non-overlap contract with Paper 1

**Paper 2 may use:**
- OpenAlex aggregate panels: all-venue, core, balanced, source-type and corpus totals.
- SciNet features.
- CT.gov registry durations (KM/completed-only) and AEA.
- PubMed editorial histories (28-journal sample).
- PubMed and OpenAlex *aggregate yearly counts* for five open datasets and LLM markers, **only** as cross-database replication tests.
- PubMed RCT `[tiab]`/`[pt]`/MEDLINE counts at PubMed-wide level.

**Paper 2 must not contain:**
- Any Open-8 census result: totals, composition, China/hospital/career/senior-author shares, provinces, policy timing, structural breaks in Open-8 or LLM series, journal absorption/megajournal shares, database hopping or substitution, within-person switching, the 92-condition Design A dose-response, or RCR/iCite results.
- Paper 2 may state only that "template open-database genres grew rapidly (Spick et al. 2026; Suchak et al. 2025; companion manuscript)".

**Paper 1 must not contain:**
- The gradient accounting, estimand ladder or spec curve.
- The proxy-validity metrics.
- The recall-drift or MEDLINE-coverage analysis, the corpus/snapshot analysis, or the scorecard.
- Paper 1 may carry **one sentence**: "Open-index growth gradients are dominated by indexing composition (companion manuscript)". Its CT.gov material is the Design A null only.

**Shared inputs** (CT.gov registry pull, PubMed E-utilities) serve different estimands:
- Paper 1 uses them for disease-level dose–response.
- Paper 2 uses them for estimator bias and recall. No table or figure appears in both papers.

**Text reuse:** none beyond the data-source descriptions, which are rewritten.

**Disclosure text for the Paper 2 editor (QSS cover letter):**
> "A companion manuscript by the same author(s), '[Paper 1 title]', is under consideration at [journal]. It studies who produced the 2022–2025 growth of open-database biomedical papers and why (institutional, career and timing analyses). The present manuscript does not report any result of that study. It uses only aggregate, publicly reproducible counts to test measurement procedures, and its OpenAlex, SciNet, registry-clock and PubMed-indexing analyses do not appear in the companion. We attach the companion manuscript for the editor's confidential reference."

**Disclosure text for the Paper 1 editor:**
> "A companion methods manuscript, '[Paper 2 title]', is under consideration at [journal]. It examines measurement artefacts (indexing coverage, LLM-generated proxies, query recall, right-censoring, database snapshots) in AI-era bibliometrics. Apart from one cited sentence on indexing composition, the present manuscript reports none of its analyses. The two papers share no tables, figures or results, and each stands alone. The companion is attached for confidential reference."

---

## 5. Files

**Scripts** (run from this folder with `.venv/bin/python`):

| Script | What it does | Data |
|---|---|---|
| `scripts/02_gradient_accounting.py` | Allocated and exact decomposition | Local + 2 OQL CSVs in `cache/` |
| `scripts/02b_estimand_ladder_and_survivorship.py` | Estimand ladder and survivorship check | Local |
| `scripts/02c_inference_hardening.py` | Clusters, 72-spec curve, arithmetic checks | Local |
| `scripts/03_fetch_pubmed_traps.py` | PubMed fetch | E-utilities via `scripts/eutils.py`; cache `cache/esearch_counts.jsonl` |
| `scripts/04_right_censoring.py` | CT.gov KM and PubMed histories | Local |
| `scripts/05_proxy_validity.py` | Proxy-validity metrics | Local |
| `scripts/06_stress_test_external_claims.py` | External stress test | PubMed outputs + `cache/mcp/*.json` |
| `scripts/07_figures.py` | Exploratory figures | `figs/` |
| `scripts/08_five_trap_scorecard.py` | Scorecard | `out/five_trap_scorecard.csv` |

**Caches.**
- `cache/mcp/*.json`: verbatim OpenAlex connector responses of 4 Dec 2026 (each includes its OQL).
- `cache/oql_*.csv`: OQL CSV exports.
- `cache/corpus.md`, `cache/llms.txt`: OpenAlex corpus documentation as fetched.

**Outputs.** All CSVs and logs are in `out/`.
