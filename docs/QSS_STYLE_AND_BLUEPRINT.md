# QSS style and overfitting blueprint, Paper 2

*Five measurement traps that can manufacture an AI era in bibliometric data*
Target: **Quantitative Science Studies (MIT Press)**, Article type. Stage 1 lock, 4 December 2026.

This file is the contract for Stage 2: figures 3–5, tables 1–3 and the manuscript are built against it. The numbers come from `AGENTS.md` §2 and `analysis/02_five_trap_audit/agent6_findings.md`. Section 1 marks which rules are QSS's own and which are house choices.

---

## 1. Sources studied

| Source | What it fixes | How verified |
|---|---|---|
| QSS submission guidelines, `direct.mit.edu/qss/pages/submission-guidelines` | All hard rules in §2 | Fetched again on 4 Dec 2026 for this document (Exa page fetch); matches the five-trap audit's reading |
| Delgado-Quirós & Ortega 2024, *QSS* 10.1162/qss_a_00286 | House pattern: ORCIDs in the byline, keywords directly under the abstract, numbered sections ("1. Introduction") | Article page fetched |
| Alonso-Álvarez & van Eck 2025, *QSS* 10.1162/qss.a.396 | Tone: sober, comparative and descriptive; explicit research questions; recommendations for database users; constructive toward OpenAlex | Article page fetched |
| Culbert et al. 2025, Haupka et al. 2026, Simard et al. 2025, Bao et al. 2025 | Same register. Query definitions are transparent, coverage tables carry the evidence, and claims are not causal or alarmist | Through the five-trap audit's audit (§4.2 of the findings). Not re-fetched in Stage 1 |

**Honest limit.** QSS publishes no figure style sheet beyond the rules in §2.4. The visual system in §3 is a house design. It is tuned to the QSS print page (MIT Press single column, about 6.5 in text width) and to the restrained figure style of the exemplar papers.

---

## 2. Manuscript overfitting spec (QSS rules marked **[QSS]**; house choices marked [house])

### 2.1 Length and front matter
- **[QSS]** Article: "typically between 5,000 and 8,000 words". [house] Target **≈ 7,000 words** of main text, excluding references, legends and tables.
- **[QSS]** Abstract **≤ 200 words**. [house] One unstructured paragraph, no citations, no prose colons or em dashes.
- **[QSS]** **Up to 6 keywords**. Proposal: *OpenAlex; bibliometric measurement; database coverage; query recall; right-censoring; generative AI*.
- **[QSS]** Concise title. Names and affiliations on page 1. **[QSS]** ORCID strongly encouraged.
- **[QSS]** Pages, sections and subsections numbered; line numbers suggested.

### 2.2 Section architecture (Methods early, per QSS)
**[QSS]** "methods should be discussed in the first part of your manuscript, not at the end". IMRAD is allowed but not required.

| § | Section | Words | Figure / table |
|---|---|---|---|
| 1 | Introduction (AI-era claims rest on open indexes, LLM proxies and recent cohorts; contribution = accounting method + stress test) | 800 | Fig. 1 |
| 2 | Data and methods (snapshots, corpora, flags; gradient accounting equation; estimand ladder; specification curve; recall/precision; Kaplan–Meier; scorecard thresholds) | 1,400 | Table 1 |
| 3.1 | T1 Coverage and composition drift | 1,100 | Fig. 2, Table 3 |
| 3.2 | T5 Snapshot and corpus drift, plus cross-database counts vs shares | 500 | Fig. 3 |
| 3.3 | T3 Query-recall drift and `[pt]` indexing lag | 700 | Fig. 4 |
| 3.4 | T2 Proxy invalidity | 700 | Fig. 5a |
| 3.5 | T4 Right-censoring and index lag | 700 | Fig. 5b–c |
| 4 | The Five-Trap Stress Test (protocol box + scorecard with negative controls) | 600 | Table 2 |
| 5 | Discussion (what survives; limits; recommendations to users, referees and databases) | 500 | — |
| — | Back matter, **[QSS]** at the end: Acknowledgments, Author contributions (CRediT), Competing interests, Funding, Data availability | — | — |

[house] §3 follows pipeline order, so the 3.x numbering does not follow trap IDs. See open decision D2 in §6.

### 2.3 References, data and review
- **[QSS]** First submission: author–year references; **numbered references not allowed**. **[QSS]** Revision: APA style, Word (single column, 12 pt serif, double spaced, MathType equations) or LaTeX.
- **[QSS]** **All data essential to reproduce the key findings** must sit in a public repository with a DOI; "available on request" is not acceptable. [house] Use a Zenodo deposit containing the frozen OQL CSV exports, the `cache/mcp/*.json` connector responses with their OQL, the E-utilities caches, `data/inputs/` and all scripts. **[QSS]** Cite each dataset in the text and in the reference list (with DOI). This includes our own Zenodo deposit, OpenAlex snapshot, ClinicalTrials.gov and PubMed.
- **[QSS]** A Data Availability Statement is mandatory. [house] It states the snapshot date (4 Dec 2026), the corpus (core, pulled excluded unless stated) and that OpenAlex changes its default component-exclusion rule on 7 Dec 2026. Checksums are in the Zenodo deposit.
- **[QSS]** CRediT contributions are required. **[QSS]** Competing interests must be declared. **[QSS]** CC BY licence. **[QSS]** APC charged on acceptance.
- **[QSS]** Single-anonymous review: author names are disclosed to reviewers. On acceptance, the reports, responses and decision letters are published (Web of Science). [house] So write the response letter as a public document.
- **[QSS]** Preprinting every version is strongly encouraged. [house] Post to MetaArXiv or arXiv cs.DL at submission.
- **[QSS]** Supplementary material ≤ 100 MB, any suitable format.

### 2.4 Figures and tables (QSS hard rules)
- **[QSS]** EPS, JPG or TIFF; 300 dpi desirable; ≤ 10 MB per file; lettering legible at publication size **no larger than 7 × 10 in**; supplied as separate files as well as inline.
- **[QSS]** Separate panels labelled clearly and fully referred to in the legend.
- **[QSS]** Tables are real tables (not images, not CSV) and **use no colour**.

### 2.5 Cover letter (≤ 300 words, **[QSS]** "preferably no more than 300")
1. Significance and QSS fit: an accounting method and a validated stress test for AI-era bibliometric claims, built on OpenAlex flags that enable the fixes.
2. **[QSS] Mandatory companion disclosure** ("Related submissions at other journals must be brought to the attention of the editor"). Use the verified text in `agent6_findings.md` §4.5 verbatim, with the Paper 1 title and journal filled in, and attach Paper 1 for confidential reference.
3. Data availability: Zenodo DOI.
4. Suggested reviewers and any exclusions with reasons.

### 2.6 Tone (house, from the exemplars)
Sober and descriptive-quantitative. Constructive toward OpenAlex: the traps are on the user side, and OpenAlex's corpus, pulled and parts flags are what make the fixes possible. No "AI is destroying science" framing. No Kobak/Liang marker clichés beyond the cross-database replication test. No em dashes and no prose colons. True minus signs; CIs in square brackets; P values as *P* = 0.011.

### 2.7 Zero-overlap guard with Paper 1 (from `AGENTS.md` §4)
No Open-8 census result. Aggregate OpenAlex/PubMed counts for the five open datasets appear **only** as the count-vs-share replication test (Fig. 3a). No RCR/iCite. No figure or table appears in both papers.

---

## 3. Visual system (locked)

Implementation: `figures/qss_art_style.py`. Every figure script imports it and calls `apply_qss_style()`, then `save()`, then `audit_pdf()`.

| Element | Spec |
|---|---|
| Canvas | **6.5 in** full width (`FULL_W`) or **3.25 in** half width (`HALF_W`); height ≤ 9 in (leaves room for the legend inside 7 × 10 in). Saved at exact size, never `bbox_inches="tight"` |
| Output | Review: 300 dpi PNG + vector PDF (`figures/drafts/`). Production: vector PDF + EPS + 300 dpi LZW TIFF (`figures/final/`, Stage 2) |
| Font | Helvetica (Arial fallback per glyph; Arial supplies the →), TrueType embedded (`pdf.fonttype = 42`) |
| Sizes at final scale | Tick labels 7.5 pt; axis labels 8 pt; annotations 7.5 pt; panel titles 8.5 pt bold; panel letters 9 pt bold lowercase (a, b, c, d) without brackets. **Floor 7.5 pt**, enforced by `audit_pdf` |
| Semantic colour (the same in all five figures) | **Vermillion `#D55E00`** = the estimate or signal a trap produces (open index, naive workflow). **Blue `#0072B2`** = the estimate under the stress-tested design (fixed panel, Kaplan–Meier, gold standard). **Greys** = context, intermediate universes, references. Text in those hues uses darkened companions (`#B34700`, `#005A8C`) for contrast on white |
| Accent series | Okabe–Ito orange `#E69F00` (conferences), reddish purple `#CC79A7` (book series), bluish green `#009E73` and sky `#56B4E9` (spares). Never more than 4 hues in one panel |
| Marks | Lines 1.2–1.4 pt; CIs as plain whiskers or bands, no caps; points 4 pt with white edge; dashed segments only for incomplete periods (2026 to date) or reference values |
| Axes | No top or right spines; light grid (`#E6E6E6`) on the value axis only; zero line in ink whenever a sign matters |
| Labels | Direct labels at line ends or in a right-hand "ledger" column of values. Legends only when direct labelling is impossible. No overlapping text (audited) |
| Forbidden | 3-D, shadows, gradients, decorative icons, rainbow maps, red–green contrasts, colour-only encoding of significance without a second cue |
| Tables | `TABLE_RULES`: black text only, three horizontal rules, decimal-aligned numbers, units in headers, CIs in brackets, footnotes a), b) |

**QA gate (`audit_pdf`).** The PDF must have exactly the declared width, no glyph below 7.5 pt, no pairwise text-span overlap and nothing off the page. Schematics also run `Canvas.check_containment()`, so every text stays inside its box. All three Stage 1 drafts **PASS**.

---

## 4. Figure blueprint (5 main figures)

All paths are relative to the repository root. `A6 = analysis/02_five_trap_audit`, `A2 = analysis/01_balanced_panel`.

### Figure 1. The five traps along the measurement pipeline (schematic, 6.5 in)
Two options are drafted for the author's choice (§5). The text is shared from `figures/scripts/fig1_content.py`, so both options carry identical numbers.

| Element | Source |
|---|---|
| −2.17 → +0.87 | `A6/out/estimand_ladder.csv` (principal, domain FE, universes 1 and 6) |
| +16.7% vs +11.3% (gap 5.4 pp) | `A6/out/five_trap_scorecard.csv` row D5a; `A6/cache/mcp/year_core.json`, `year_allcorpora_pulled.json` |
| +67% vs −0.3% | `A6/out/stress_rct_tiab_vs_pt.csv` (2016 → 2022) |
| 20.6×, elasticity 0.31 | `A6/out/proxy_validity_metrics.csv`; scorecard D2a–b |
| 56%, KM flat 550–640 d | `A6/out/censoring_ctgov_by_start_year.csv` |
| 19 / 15 / 4 | `A6/out/five_trap_scorecard.csv` (19 rows: 15 FAIL, 4 PASS) |

### Figure 2. Trap 1, anatomy of the OpenAlex sign flip (4 panels, 6.5 × 5.62 in), **drafted**
Script: `figures/scripts/build_fig2_sign_flip.py`.

| Panel | Content | Source |
|---|---|---|
| a | Waterfall of the exact additive accounting, 2022–25 slope (domain FE, HC3): repositories −0.98, conference/book series/unsourced −0.54, journals outside balanced panel −2.54, 7,802 balanced journals +1.28, total −2.78. The script asserts the decomposition error is < 10⁻⁹ (observed 8.9 × 10⁻¹⁶) | `A6/out/gradient_accounting_exact_2022_25.csv` (`fe == domain`) |
| b | Estimand ladder: same principal spec across six universes with 95% CIs; −2.17, −1.80, +0.24, −0.49, +0.91 (exits allowed), +0.87 | `A6/out/estimand_ladder.csv` (`spec` starts with "principal", `fe == domain`) |
| c | 72-spec curve, ranked estimates with 95% CIs; blue = significantly positive; dashed vermillion line at the open-index −2.30; median +0.50; 88% positive, 10% significantly positive, 0% significantly negative, lowest lower CI −1.27 | `A6/out/spec_curve_balanced_journals.csv`; −2.30 asserted against `estimand_ladder.csv` (universe 1, post−pre, domain FE) |
| d | OpenAlex source-type index 2015–2026 (2019 = 1): journals 1.41 and conferences 1.24 in 2025; repositories 1.50 in 2025 and **2.91 in 2026 to date (+93% y/y)**; 2026 drawn dashed with open markers | `A6/cache/mcp/year_sourcetype.json` (types article/preprint/conference-paper, core corpus, fetched 4 Dec 2026) |

**Draft legend (for Stage 2).** "(a) Exact additive decomposition of the 2022–25 cross-subfield slope of annualised growth on physical deployment (pp per year per s.d.; domain fixed effects; HC3). Bars accumulate from zero; components sum exactly to the total. Whiskers are 95% CIs of each component, drawn from the bar's starting point. (b) The same subfield-level specification (*g*_post given *g*_pre and *g*_covid, domain FE) estimated in six universes; values at right. (c) Seventy-two journal-level specifications on the balanced panel (minimum works × stability ratio × survival × fixed effects × weighting), ranked by estimate; blue whiskers are 95% CIs excluding zero; the dashed line marks the open-index post−pre estimate. (d) Indexed works by OpenAlex source type relative to 2019 (core corpus, snapshot 4 December 2026); open markers show 2026 to date."

**Disclosure to keep in the legend or text.** Panel c's estimates are journal-level post−pre contrasts. The −2.30 reference is the subfield-level post−pre estimate. The comparison follows the five-trap audit's wording ("every spec excludes the all-venue magnitude"), but the legend must name the two estimands.

### Figure 3. T5 and T1, corpus drift and cross-database replication (3 panels, 6.5 in)
| Panel | Content | Source |
|---|---|---|
| a | Count folds vs share folds, 2022→25, OpenAlex vs PubMed for NHANES, MR, GBD, FAERS, UKB (dumbbells; counts within 9.5%, shares up to 29.5% apart) | `A6/out/stress_dataset_surges_openalex_vs_pubmed.csv`; denominators `A6/out/stress_denominators.csv` |
| b | "delve" per 10k, OpenAlex vs PubMed `[dp]`/`[edat]`, 2016–2025 (timing and 2025 drop replicate: 0.49 vs 0.53) | `A6/out/stress_llm_marker_prevalence.csv` |
| c | OpenAlex totals by year, default core corpus vs all corpora + pulled (2024→25 +16.7% vs +11.3%) | `A6/cache/mcp/year_core.json`, `A6/cache/mcp/year_allcorpora_pulled.json` |

### Figure 4. T3, query-recall drift and `[pt]` indexing lag (3 panels, 6.5 in)
| Panel | Content | Source |
|---|---|---|
| a | Index (2016 = 1): RCT `[pt]`, phrase `[tiab]`, broad `[tiab]` (+67.2% vs −0.3% by 2022) | `A6/out/stress_rct_tiab_vs_pt.csv` |
| b | Phrase and broad recall of `[pt]` by year (0.238 → 0.354) with the MEDLINE share of PubMed (0.787 → 0.583) | `A6/out/stress_rct_tiab_vs_pt.csv`, `A6/out/stress_denominators.csv` |
| c | Monthly `[pt]` completeness among RCT-like `[tiab]` records, Jan 2024–Nov 2026 (≈ 0.35 → 0.13) and MEDLINE share of new records (0.64 → 0.30) | `A6/out/stress_monthly_pt_indexing_lag.csv` |

### Figure 5. T2 and T4, proxy clocks and censored cohorts (3 panels, 6.5 in)
| Panel | Content | Source |
|---|---|---|
| a | SciNet `wait` vs CT.gov KM median, 16 clinical subfields, log–log with 1:1 line and fitted elasticity 0.31 [−0.01, 0.56]; 20.6× level gap; r = 0.57 [0.01, 0.83] | `A2/scinet_vs_ctgov_clinical_clock.csv`; `A6/out/proxy_headline_r_bootstrap.csv`; `A6/out/proxy_validity_metrics.csv`; inset or side strip of within-domain r (−0.42 … +0.77) from `A6/out/proxy_within_domain_sign.csv` |
| b | CT.gov completed-only vs Kaplan–Meier median by start year 2015–2025 with share censored (626 → 168 d vs flat 550–640 d) | `A6/out/censoring_ctgov_by_start_year.csv`; pooled 432 vs 630 d from `A6/out/censoring_ctgov_pooled.csv` |
| c | Completeness of a PubMed received-date series vs months before snapshot (58% at 6 m, 94% at 12 m) | `A6/out/censoring_pubmed_received_completeness.csv`; optional lag by receipt year `A6/out/censoring_pubmed_lag_by_receipt_year.csv` |

**Data caveat to settle before Fig. 5a.** `proxy_validity_metrics.csv` reports Pearson(log) = **0.514** (on `wait_days`). The headline **0.57 [0.01, 0.83]** is in `proxy_headline_r_bootstrap.csv` (on `log_wait_paper_hw`). Plot and report one variable consistently, and name it in the legend.

---

## 5. Table blueprint (3 main tables, monochrome)

| Table | Content | Source |
|---|---|---|
| 1 | Data sources: database, snapshot date, query string or OQL, corpus/pulled/parts flags, unit, n | OQL strings in `A6/cache/mcp/*.json` ("oql" field) and `A6/cache/oql_*.csv`; E-utilities queries in `A6/scripts/03_fetch_pubmed_traps.py`; CT.gov `dataTimestamp` 2026-12-02; `data/inputs/02_peer_review_congestion/pubmed_histories.csv.gz` (n = 48,458) |
| 2 | Five-Trap Stress Test: trap, diagnostic, statistic, threshold, case, value, verdict (15 FAIL, 4 PASS incl. negative controls); plus D5b checklist as a protocol row | `A6/out/five_trap_scorecard.csv` |
| 3 | Estimand ladder: 6 universes × {principal, post−pre, 2024→25, pre placebo 2015–19}, domain FE (field FE in SI), 2025 works | `A6/out/estimand_ladder.csv` |

The SI carries field-FE and clustered versions (`A6/out/inference_field_clusters.csv`), the allocated finer split (`A6/out/gradient_accounting_slopes.csv`), component-share correlations (`A6/out/gradient_accounting_corr_z_share2022.csv`) and the balanced-panel analysis's COVID forensics and shift-share control.

---

## 6. Decisions for the author before Stage 2

| # | Decision | Recommendation |
|---|---|---|
| D1 | Fig. 1 option A (pipeline) or B (two-track matrix) | See the rationale in the Stage 1 summary. A reads as a methods "map" for the whole paper; B argues the result (naive vs tested) at a glance |
| D2 | Trap IDs follow the scorecard (T1 coverage, T2 proxy, T3 query, T4 censoring, T5 snapshot), so the pipeline reads T1, T5, T3, T2, T4 | Renumber to pipeline order (T1 coverage, T2 snapshot, T3 query, T4 proxy, T5 censoring) **before** Stage 2 builds Table 2 and the text; then update `fig1_content.py` and the scorecard labels in one pass |
| D3 | Fig. 2 visual language: semantic vermillion/blue, ledger columns of values, waterfall for panel a | Approve as the house language for Figs 3–5 |
| D4 | Hero numbers in Fig. 1 are capped at 9 pt by the 7.5–9 pt rule | Keep 9 pt; the colour and weight carry the emphasis |
| D5 | Fig. 2d shows 2026 to date (incomplete year) | Keep, because it is the live D1c warning; the legend states the snapshot date and that 2026 is partial |
