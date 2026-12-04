# Five measurement traps that can manufacture an AI era in bibliometric data

Alejandro Treny Ortega, University College London, London, United Kingdom

## Abstract

Claims that generative AI is reshaping how much, how fast and what kind of science gets produced often rely on open bibliographic databases, keyword queries, model-generated scores and recent cohorts. Because these measurement instruments were themselves changing rapidly after 2022, shifts in the data pipeline can be mistaken for changes in science. Using frozen OpenAlex, PubMed, ClinicalTrials.gov and SciNet extracts from December 2026, we audit five stages of a typical bibliometric workflow. Restricting a cross-field OpenAlex growth analysis from all venues to 7,802 continuously publishing journals reverses the sign of an apparent post-2022 shift away from physical-world fields (from $-2.17$ to $+0.87$ percentage points per year per SD), while OpenAlex corpus settings alone move 2024--25 growth by 5.4 percentage points. In PubMed, a standard text phrase for randomised trials climbs 67\% between 2016 and 2022 while indexed trials remain flat ($-0.3\%$). Model-generated waiting times sit 20.6 times below real clinical-trial durations, and measuring only completed trials creates an apparent 56\% speed-up by ignoring ongoing studies. We turn these audits into a reusable five-trap stress test (16 flags and three passing controls across 19 checks) that helps researchers separate measurement artefacts from findings that hold across databases.

**Keywords.** OpenAlex; bibliometric measurement; database coverage; query recall; right-censoring; generative AI

## 1 Introduction

Researchers are already using publication records to ask whether generative AI has changed what scientists write, who publishes and what they study. Some studies look for signs of large language model (LLM) use in scientific writing or measure adoption across countries (Kobak et al., 2025; Liang et al., 2025; Gray, 2024; Geng and Trotta, 2024; Bao et al., 2025). Others track author output or surges in papers using open health datasets (Kusumegi et al., 2025; Suchak et al., 2025; Spick et al., 2026; Degen et al., 2026). These studies often draw on open indexes, text searches, model-generated scores and early observations of recent cohorts.

A database can miss a stable share of papers and still capture a trend if the papers it covers remain comparable. A trend is harder to interpret when coverage changes, a query finds a different fraction of relevant records each year, or recent studies have had less time to finish. Open indexes differ from Web of Science and Scopus in coverage and metadata (Visser et al., 2021; Martín-Martín et al., 2021; Culbert et al., 2025; Alperin et al., 2024; Delgado-Quirós and Ortega, 2024; Céspedes et al., 2025; Simard et al., 2025; Alonso-Álvarez and van Eck, 2025; Haupka et al., 2026; Zhang et al., 2024). Text filters can miss trials that carry an index tag (Haynes et al., 2005; Askin et al., 2025), and short follow-up can bias estimates of duration (Kaplan and Meier, 1958; Wang, 2013). Growth estimates depend on the database (Larsen and von Ins, 2010; Bornmann et al., 2021), and coverage changes can reverse journal-metric trends and national indicators (Dong, 2026; Ghorbani, 2026).

The years after 2022 saw changes in both research tools and the databases used to study them. OpenAlex succeeded Microsoft Academic Graph as an open bibliographic index in 2022 (Priem et al., 2022; Scheidsteger and Haunschild, 2023). It expanded its ingestion of repositories, preprint servers and regional journals. Its documentation at extraction dates a change in the default corpus to late 2025 (OpenAlex, 2026a). The National Library of Medicine moved MEDLINE indexing to an automated pipeline (Chen et al., 2023; Giustini et al., 2026). In any snapshot, the newest cohorts have had the least time to appear or finish. A comparison across 2022 can therefore pick up changes in measurement alongside changes in research.

We test which venues count, which database settings apply, how records are found, how a model score stands in for a measured quantity, and how much follow-up recent cohorts have (Figure 1).

We ask how much trends change under alternative rules, which results hold up, and what readers need to reproduce the comparisons.

We first ask whether a growth pattern survives when we hold the set of journals fixed. We then change database settings and search rules, compare a model score with measured durations, and include recent cases still awaiting an outcome. Table 2 records how each comparison fares under stated thresholds.

OpenAlex, PubMed and ClinicalTrials.gov supply the settings, dates and status fields for these comparisons. Reporting these choices and checking their effect follows the principles for responsible metrics set out by Hicks et al. (2015).

![Figure 1](../figures/final/Fig1_five_traps_matrix.png)

**Figure 1.** Five ways the measurement design changes the result. Each column compares two measurement choices and gives the corresponding checks in Table 2. T1 compares 2022–25 growth slopes across all indexed venues and a fixed journal panel. Slopes are in percentage points per year per standard deviation of the physical-deployment score. T2 compares two counting rules in the same OpenAlex snapshot. T3 compares changes from 2016 to 2022. T4 compares medians across 16 paired clinical subfields. T5 shows averages of annual completed-only medians for 2016–19 and 2023–25, and the range of annual Kaplan–Meier medians from 2015 to 2023.

## 2 Data and methods

### 2.1 Snapshots and sources

Table 1 records the date and counting rules for each frozen extract. The OpenAlex subfield panels use the 2 December vintage, journal source records were cached on 3–4 December, and the aggregate counts and venue exports use the 4 December vintage (OpenAlex, 2026b). The core corpus is OpenAlex's default collection. The broader collection adds expansion records. OpenAlex calls records retracted, withdrawn or removed by a publisher, host or author pulled works. The works queries use the core corpus and exclude pulled works except in the joint policy comparison. Both use the 4 December component default, which excluded works marked as non-traditional with a parent work. Journal totals come from the source endpoint, which covers a different set of publication types.

PubMed E-utilities counts are from 4 December, and the 28-journal editorial-history sample was frozen on 2 December (National Library of Medicine, 2026b). Of 48,458 sampled histories, 45,400 are eligible. Of those, 40,099 have a receipt date and 40,937 an acceptance date.

From the 2 December registry extract of 279,219 ClinicalTrials.gov rows, 241,064 have a valid start date and were not withdrawn (National Library of Medicine, 2026a). The 2015–25 Kaplan–Meier analysis includes 195,531 observations, comprising 151,760 actual primary completions and 43,771 eligible ongoing trials.

The frozen data include 222,170 observed intervals across trial completion, results posting, economics trials and editorial review. These comprise 151,760 ClinicalTrials.gov start-to-primary-completion intervals, 30,754 primary-completion-to-results-posting intervals, 549 durations from the AEA RCT Registry (American Economic Association, 2026), and 39,107 PubMed receipt-to-acceptance intervals. The clinical comparison in T4 uses 16 paired subfield aggregates. The editorial comparison uses seven.

### 2.2 What the growth model measures

We ask whether fields that rely less on physical work grew faster after 2022, a pattern that could occur if language models speed up cognitive tasks. SciNet (Alamos and Althoff, 2026) uses a language model to rate the physical work involved in producing a typical paper in each of 318 subfields. The score weights tasks by estimated hours (`physical_ deployment_ paper_hw`). We express the score in standard deviations within each sample (*z*ₛ). A negative slope means higher reliance on physical work is associated with slower growth.

For each subfield, we compare annual growth from 2022 to 2025 with earlier growth and with growth in other subfields in the same broad domain. For subfield $s$ let $N_{s,t}$ be indexed works in year $t$ and $g^{ab}_s = 100 [\ln N_{s,b} - \ln N_{s,a}]/(b-a)$ the annualised log growth. The principal specification is

$$
g^{2022,2025}_s = \alpha + \beta z_s + \gamma_1 g^{2015,2019}_s + \gamma_2 g^{2019,2022}_s + \delta_{d(s)} + \varepsilon_s ,
$$

The six SciNet domains have separate intercepts $\delta_{d(s)}$. The slope β is in percentage points per year per standard deviation (pp/year/SD). We fit ordinary least squares and use HC3 standard errors, which allow unequal residual variance and adjust for observations with unusual predictor values (MacKinnon and White, 1985). We also cluster standard errors across 34 SciNet fields because related subfields may share shocks (Cameron and Miller, 2015). We calculate clustered *P* values from the standard normal distribution and check a $t$ distribution with 33 degrees of freedom. The other contrasts compare 2022–25 with 2015–19, isolate 2024–25, or use 2015–19 alone as a pre-period placebo.

### 2.3 Which venues contribute to the growth slope?

We split the change in indexed output into venue contributions using the same starting count for each component. Fitting the same linear model to each component makes their slopes add to the overall slope.

$$
y_s = \frac{100\,(N_{s,b}-N_{s,a})}{N_{s,a}\,(b-a)} = \sum_k c_{ks}, \qquad c_{ks} = \frac{100\,(K_{s,b}-K_{s,a})}{N_{s,a}\,(b-a)} ,
$$

Here $K_{s,t}$ counts works in component $k$. The accounting starts with all-venue counts $N$ from 2 December and subtracts mapped repository ($R$) and other non-journal venue counts ($O$) from 4 December. The archived $O$ export covers conference and book series, ebook platforms, other and unsourced records. The crosswalk drops 383 of 48,175 repository rows and 70 of 8,634 other-venue rows.

Inside the implied journal remainder $J=N-R-O$, we allocate the balanced journals to subfields using contemporary topic shares. We first scale the annual source counts to the 4 December journal-type work totals. Source counts use a different publication-type scope from the work panel. The outside-balanced residual is $N-R-O-J_{\mathrm{balanced,alloc}}$. Unmapped rows, allocation error and mixed-vintage or type alignment can enter the residual.

D1b divides the signed balanced slope by the signed total, a ratio that may be negative or exceed one. We require a total magnitude of at least 0.1 percentage points per year per standard deviation so a small denominator cannot produce a pass.

### 2.4 Record sets and model sensitivity

We fit the same model to six sets of OpenAlex records (Table 3). Large journals have more than 1,000 lifetime works and are allocated by topic shares. CWTS-core articles come from sources flagged as core by OpenAlex using a list from the Centre for Science and Technology Studies (CWTS). The through-2025 panel includes 7,802 journals with at least 50 indexed works every year from 2015 to 2025. The 2019/2015 and 2022/2019 volume ratios must each lie between one third and three, inclusive. The 2015–22 panel relaxes the annual count requirement after 2022 and allows journals to exit. In all six sets a subfield must have at least 20 works every year.

We fit 72 journal-level models (Steegen et al., 2016; Simonsohn et al., 2020) across 3,322–15,550 journals. The outcome is mean annual log growth in 2023–25 minus mean annual log growth in 2016–19, with extreme growth values capped at the 1st and 99th percentiles in each fit. The exposure is each journal's topic-weighted SciNet score, standardised within its specification. The 72 fits cross three minimum annual counts (20, 50 or 100), three stability rules (ratios within a factor of two, a factor of three, or no bound), enforcement of the volume gate through 2022 or 2025, domain or field effects, and unweighted or square-root 2019 volume weighting. All fits require positive annual counts so that log growth is defined.

### 2.5 Database settings and agreement across indexes

We change two OpenAlex settings together on the 4 December snapshot, the selected corpus and whether pulled records are counted. We count articles, preprints and conference papers under the core corpus with pulled works excluded and across all corpora with pulled works included. Both totals use the component default. A separate core-only export has six labelled source types.

For D1d and D1e we count title-abstract mentions of NHANES, Mendelian randomisation, Global Burden of Disease, FAERS and UK Biobank over 2022–25, and of `delve`, `delves` or `delving` over 2024–25. OpenAlex includes articles and reviews and PubMed counts use full PubMed titles and abstracts (`[tiab]`) by publication date (`[dp]`). The corpora share records and can differ in abstract coverage. For both counts and shares, we divide the last year by the first. The resulting growth multipliers agree when the absolute relative difference is strictly below 15%. Shares normalise by each database's own total, using the corresponding OpenAlex article and review denominator and the full PubMed total. The frozen query definitions are documented in Supplementary Section S8.

### 2.6 Recall, precision and indexing lag

We use PubMed's randomised-trial publication type as a practical reference. The search uses the tag `"randomized controlled trial"` in the publication-type field (`[pt]`). Both publishers and MEDLINE indexers can supply tags (National Library of Medicine, 2026c). The exact search finds the phrase “randomized controlled trial” with either US or UK spelling in titles and abstracts. The broad search combines randomized, randomised or randomly with trial or trials in the same fields. Recall is the share of tagged trials found by the query. Precision is the share of query hits that have the tag. Both are measured by publication year.

We group recent records by Entrez entry date (when records entered PubMed, `[edat]`) and use all query hits without restricting the subset (`[sb]`). For each month from January 2024 to November 2026, we calculate the share of broad-query hits already carrying the trial tag. D3c divides the mean monthly fraction for June–November 2026 by the 2024 mean. These months group different records by their Entrez dates, so indexing lag, coverage, composition and publisher tagging can all affect the ratio.

### 2.7 Waiting scores and trial durations

We pair 16 SciNet clinical subfields with trial registrations starting in 2015–18 using Medical Subject Headings (MeSH). We keep one row per registration and descriptor, including condition descriptors and their ancestors. A registration can contribute to multiple categories through shared MeSH ancestry. The historical clock censors statuses including unknown and suspended on 1 October 2025 while classifying events by actual primary durations in the later extract. Across eligible starts, 365 such events occur after the censoring reference. We also compute a clock with events and statuses aligned to 2 December 2026.

SciNet supplies a log waiting score that averages logged waits across tasks, and a second measure that converts the hours-weighted average wait to days. The ratio compares median registry calendar duration with median hours-weighted model waiting time in days (D4a). The elasticity regresses log model days on log registry days (D4b). D4c uses Pearson association between the log waiting score and log registry duration, and we also report Spearman association for the day-scale quantities. The paired-category percentile bootstrap uses 5,000 resamples and treats categories as independent. D4d compares within-domain associations with physical deployment.

### 2.8 Right-censoring

Some trials were still ongoing when we froze the registry. Their total duration was unknown, but we knew how long they had been followed. This is right-censoring. The completed-only median uses observed primary completion dates. Kaplan–Meier (Kaplan and Meier, 1958) adds eligible ongoing trials censored at 2 December 2026.

Terminated, suspended and unknown-status registrations with an actual primary completion contribute events. Without one, those statuses are excluded from the main analysis. The sensitivity adds unknown-status observations censored at the snapshot with a 3,650-day duration cap. We also compare observed completion by 365 days for 2016–19 and 2023–24 starts with full opportunity for one year of follow-up, using Wilson intervals.

For PubMed we estimate the fraction of papers visible by each cutoff using receipt-to-Entrez delays from sampled eligible records with observed dates and lags in 0–3,650 days. The reference includes 2018–21 receipts. D5c requires visibility to reach 95% by both six and twelve months after receipt. Applying the reference distribution to a recent receipt cohort assumes comparable sampled journal composition and lag behaviour.

### 2.9 The stress test

An evaluation records whether a comparison meets its stated threshold (Table 2). The threshold sets a tolerance for its case. D1a uses the same descriptive criterion in both windows, requiring the same sign and overlapping marginal 95% HC3 intervals. We also estimate an unscored paired slope contrast with field-clustered uncertainty on common subfields and a common exposure scale. D5a applies the same ratio of pooled medians in the principal and mature-cohort cases. D1a, D1d and D5a each appear twice. D3a and D3b test the level and change of one measure, trial-query recall. This gives 19 evaluations of 15 scored diagnostics. D2b records the snapshot date, corpus, pulled-work and component flags and known rule changes without scoring them.

### 2.10 Software and reproducibility

The replication package gives the frozen inputs, dependency versions and the order in which to run the scripts. Each figure script checks plotted values against saved estimates. The script for Figure 2 also checks that the venue contributions sum to the overall slope. The analyses use Python, pandas, NumPy, SciPy and statsmodels. The Kaplan–Meier estimator is implemented from its definition. Bootstrap intervals use 5,000 resamples with a fixed seed.

**Table 1.** Data sources, extraction dates and coverage rules. The final column identifies the measurement comparisons that use each source.

| Source | Snapshot | Query or filter | Corpus and flags | Unit and size | Traps |
|---|---|---|---|---|---|
| OpenAlex subfield panel (all venues) | 2 Dec | Articles, preprints and conference papers by primary topic, 2015–26 | Core corpus (API default), pulled works excluded | 318 subfields; 8.25 M works in 2025 | T1 |
| OpenAlex CWTS-core articles | 2 Dec | Articles in sources with the CWTS-core flag, 2015–25 | Core corpus; pulled works excluded | 315 subfields; 3.36 M works in 2025 | T1 |
| OpenAlex balanced journal panel | 3–4 Dec | Annual source counts, at least 50 works every year in 2015–25, with baseline volume ratios within a factor of three | Source endpoint scope | 7,802 journals; 2.52 M works in 2025 | T1 |
| OpenAlex OQL exports | 4 Dec | Works by topic, repositories (2015–25) and other non-journal venues (2022 and 2025) | Core corpus; other-venue query text unavailable | 48,175 topic-year rows (repositories) | T1 |
| OpenAlex yearly totals | 4 Dec | Articles, preprints and conference papers by year, 2015–26; separate source-type counts | Core corpus, pulled excluded; and all corpora with pulled works included | 12 years; 6 labels in the source-type export | T1, T2 |
| OpenAlex concept counts | 4 Dec | Titles and abstracts of articles and reviews, five dataset terms and ‘delve’, 2016–25 | Core corpus | 6 series × 10 years | T1 |
| PubMed (E-utilities) | 4 Dec | Trial searches and tags, MEDLINE and term counts. Annual by publication and entry dates (2016–25); monthly by entry (Jan 2024–Nov 2026) | Full PubMed; MEDLINE subset flagged | Yearly and monthly counts | T1, T3 |
| PubMed editorial histories | 2 Dec | Receipt, acceptance and PubMed entry dates, publication years 2016–26 | 28 journals, sampled by journal and year | 48,458 sampled; 45,400 eligible | T4, T5 |
| ClinicalTrials.gov | 2 Dec | Time from trial start (2015–25) to primary completion | Withdrawn studies excluded; ongoing studies censored at the snapshot | 279,219 raw; 241,064 valid nonwithdrawn; 195,531 in KM | T4, T5 |
| AEA RCT Registry | 2 Dec | Registered economics trials with start and end dates (field and digital interventions) | Completed records with both dates | 549 records | T4 |
| SciNet task database | v1.10.0 (2026) | Physical-deployment score, log waiting score and model waiting hours | LLM-generated task descriptions, hours-weighted | 318 subfields | T1, T4 |

*Note.* Extraction dates are in December 2026 unless otherwise stated. KM denotes Kaplan–Meier; OQL denotes OpenAlex Query Language. Section 2.6 and Supplementary Section S8 give query details. The 195,531 Kaplan–Meier observations include 151,760 primary completions and 43,771 eligible ongoing trials. Of the eligible editorial histories, 40,099 have a receipt date and 40,937 have an acceptance date. The 222,170 observed intervals include trial completion, results posting, economics trials and editorial review; one record can supply more than one interval type.

**Table 2.** Five-Trap Stress Test. Each row compares one observed result with a stated threshold. The 19 rows apply 15 scored diagnostics to different cases or aspects of the same measure.

| ID | Diagnostic | Case | Threshold | Observed | Verdict |
|---|---|---|---|---|---|
| D1a | Fixed-venue replication of a gradient | OpenAlex gradient, 2022–25 | Same sign and overlapping 95% HC3 CIs | \begin{tabular}[t]{@{}l@{}}All venues −2.17 [−3.19, −1.14]<br>{Balanced +0.87 [+0.33, +1.40]\end{tabular} | Fail |
| D1a | Fixed-venue replication of a gradient | OpenAlex gradient, 2015–19 (placebo) | Same sign and overlapping 95% HC3 CIs | \begin{tabular}[t]{@{}l@{}}All venues +0.30 [−0.34, +0.94]<br>{Balanced −0.49 [−0.88, −0.11]\end{tabular} | Fail |
| D1b | Signed balanced contribution / total slope | OpenAlex gradient, 2022–25 | Ratio ≥ 0.5 and \|total slope\| ≥ 0.1 pp/year/SD | −0.46 | Fail |
| D1c | Repository count difference | 2026 to date vs full 2025 | Increase < 25% | 1,085,801 to 2,098,075 (+93%) | Fail |
| D1d | Cross-index count concordance | Five open-dataset term counts, 2022–25 (replication) | Absolute relative difference in multiplier < 15% | 0.095 (maximum) | Pass |
| D1d | Cross-index count concordance | Delve term counts, 2024–25 (replication) | Absolute relative difference in multiplier < 15% | \begin{tabular}[t]{@{}l@{}}OpenAlex 0.49; PubMed 0.53<br>{Relative gap −9.0%}\end{tabular} | Pass |
| D1e | Cross-index share concordance | Five open-dataset term shares, 2022–25 | Absolute relative difference in multiplier < 15% | 0.295 (maximum) | Fail |
| D2a | Joint corpus and pulled-work sensitivity | OpenAlex totals, 2024–25 | \|Growth difference\| < 1 pp | \begin{tabular}[t]{@{}l@{}}Core, exclude pulled +16.7%<br>{All, include pulled +11.3%}\end{tabular} | Fail |
| D3a | Phrase recall against [pt] | PubMed RCT query, 2016–25 | Recall ≥ 0.8 in every year | \begin{tabular}[t]{@{}l@{}}2016 0.24; 2022 0.31<br>{2025 0.35}\end{tabular} | Fail |
| D3b | Change in phrase recall | PubMed RCT query, 2016–25 | \|Drift\| < 3 pp | +11.6 pp | Fail |
| D3c | Broad-query [pt] agreement ratio | Jun-Nov 2026 vs 2024 mean | Ratio ≥ 0.95 | 0.58 | Fail |
| D4a | Registry / model median ratio | SciNet and ClinicalTrials.gov, 16 subfields | Ratio within [0.5, 2] | 20.6 | Fail |
| D4b | Elasticity of model days on registry days | Same 16 subfields | Entire 95% interval within [0.5, 2] | 0.31 [−0.01, 0.56] | Fail |
| D4c | Pearson association on log scale | Same 16 subfields | Lower 95% bound ≥ 0.5 | 0.57 [0.01, 0.83] | Fail |
| D4d | Waiting and physical-deployment scores | Correlations within six domains | No sign reversal | −0.42 to +0.77 | Fail |
| D5a | Pooled completed-only / KM median | CT.gov starts, 2015–2025 | Ratio within [0.9, 1.1] | 432 / 630 = 0.686 | Fail |
| D5a | Pooled completed-only / KM median | CT.gov starts, 2015–2017 (negative control) | Ratio within [0.9, 1.1] | 608 / 634 = 0.959 | Pass |
| D5b | Cohort share censored | CT.gov starts, 2023 / 2024 / 2025 | Every share < 0.05 | 0.31 / 0.47 / 0.65 | Fail |
| D5c | Share of sampled records visible | Observed 2018–21 receipts, 28 journals | At least 95% by both 6 and 12 months | 0.58 at 6 mo / 0.94 at 12 mo | Fail |

*Note.* Sixteen evaluations missed their thresholds and three met them. D3a and D3b test the level and change of trial-query recall. D2b records the snapshot and settings and is unscored. KM denotes Kaplan–Meier. Slopes are in percentage points per year per standard deviation. The relative difference in multipliers is the OpenAlex multiplier divided by the PubMed multiplier, minus one.

## 3 Results

### 3.1 T1. Growth by venue coverage

Across all OpenAlex venues, output grew faster after 2022 in subfields that rely less on physical work. Across 318 subfields, a one-standard-deviation higher physical-deployment score was associated with 2.17 percentage points less annual growth in 2022–25 after conditioning on earlier growth (Equation 1; β = −2.17 [−3.19, −1.14], *P* < 0.001 with HC3 and with field clusters; Table 3). The post minus pre contrast is −2.30 and the 2024–25 contrast −3.35. The pre-period placebo is +0.30 [−0.34, +0.94], with an interval spanning zero.

The arithmetic decomposition shows which venue counts contribute to the all-venue pattern (Figure 2a). On the arithmetic growth scale of Equation 2, the 2022–25 slope is −2.78 [−4.24, −1.33] percentage points per year per standard deviation. Repositories contribute −0.98 [−1.70, −0.27], or 35% of the total. The mapped other-venue export contributes −0.54 [−0.91, −0.17], or 19%. The largest negative contribution is the outside-balanced residual, at −2.54 [−3.90, −1.19]. The 7,802 balanced journals contribute in the opposite direction, at +1.28 [+0.68, +1.88]. The four components sum to the total with a numerical error below 10⁻¹⁴. Holding the denominator and support fixed, removing annual journal-count scaling changes the balanced contribution to +0.81 [+0.43, +1.18] and the outside-balanced residual to −2.07 [−3.28, −0.86]. The signed ratio of the balanced slope to the total is −0.46, far below the threshold of 0.5 in D1b. The 2015–19 total is +0.25.

Large journals with fewer than 50 recorded works across 2015–19 account for 10.5% of allocated 2025 output and contribute +0.07 [−0.58, +0.72] to the 2022–25 slope. The count criterion describes the archive's historical volume. Subfields with low physical-deployment scores tend to have a higher repository share of 2022 output (correlation −0.52); the correlation with the balanced journal share is +0.52. Differences in venue coverage and publication activity can both affect the observed composition.

The same model gives a positive slope in the fixed panel (+0.87, 95% HC3 interval +0.33 to +1.40). It stays positive when journals can exit after 2022 (+0.91, interval +0.35 to +1.46). Restricting the all-venue and fixed-panel estimates to the same 314 subfields gives slopes of −1.98 and +0.87. Subtracting the fixed-panel slope from the all-venue slope gives −2.84 (95% field-clustered interval −4.30 to −1.39). The paired contrast between the two balanced slopes is +0.042 (95% field-clustered $t_{33}$ interval −0.193 to +0.276). The main comparison fails D1a because the signs differ and the marginal intervals do not overlap. Removing repositories alone gives −1.80. Restricting to large journals gives +0.24 [−0.65, +1.14], and to CWTS-core articles −0.49 [−1.32, +0.34] (field-clustered $P=0.29$; Figure 2b).

The two samples already differ before 2022. In the through-2025 panel the pre-period slope is −0.49 [−0.88, −0.11], compared with +0.30 [−0.34, +0.94] for all venues. The placebo fails D1a because the signs differ even though the intervals overlap. On 314 common subfields the paired placebo difference (all venues minus balanced journals) is +0.623, field-clustered SE 0.298, normal-reference $P=0.0365$ and $t_{33}$-reference $P=0.0443$. With field fixed effects the balanced principal point estimates shrink to +0.27 and +0.28 with intervals spanning both signs. The all-venue estimate stays negative (−1.91, HC3 $P=0.022$; Supplementary Table S3).

Most of the 72 journal-level models give a positive estimate (Figure 2c). The 72 journal-level estimates have a median of +0.50 and range from −0.39 to +1.53. Of these, 88% are positive and 10% have intervals entirely above zero. None has an interval entirely below zero. The lowest lower 95% bound across all 72 is −1.27. The −2.30 line comes from the separate subfield analysis and gives context for the magnitude. For the journal-level estimate used in earlier work on this panel (+0.66), the HC3 *P* value is 0.035 but the field-clustered *P* value is 0.077, consistent with a small positive point estimate and an interval that spans zero.

Part of the pattern is associated with the 2022 mix of core and non-core venues. Adding growth predicted from that mix moves the 2022–25 slope from −2.03 to −1.09 ($P=0.049$). With the base-year non-core share and field fixed effects, the estimate is −1.14 and its 95% HC3 interval spans zero (−3.07 to +0.80; Supplementary Table S5). Both coverage and publishing activity can affect this comparison.

We checked whether the fixed-venue estimate masks a rebound in laboratory fields. Year-by-year slopes describe the timing in the CWTS-core sample (Supplementary Section S1). Among CWTS-core articles the slope drops in 2019–20 (−2.20, *P* = 0.08), and the contrast between pandemic and pre-pandemic growth is −1.05 [−2.01, −0.08], consistent with laboratory closures in high-physical fields. This step survives the exclusion of the health sciences (−2.07, *P* = 0.004). The later CWTS-core contrasts have intervals spanning zero. Post minus pandemic growth is +0.79 (*P* = 0.26), the 2024–25 slope is +0.22 (*P* = 0.88), and post minus pre growth is −0.25 [−1.13, +0.63], an interval that excludes the open-index −2.30. The all-venue slope is most negative at −3.35 in 2024–25, the year in which venues outside the CWTS core supplied 78% of the subfield-level increase. The larger all-venue gradient coincides with growth outside the CWTS core.

![Figure 2](../figures/final/Fig2_coverage_sign_flip.png)

**Figure 2.** The growth slope reverses in a fixed journal panel. (a) Contributions to the 2022–25 arithmetic growth slope. The outside-balanced residual is what remains after subtracting mapped repositories, other mapped venues and allocated balanced journals from the all-venue total. All-venue counts are from 2 December 2026 and the venue exports are from 4 December. (b) Estimates of the same adjusted subfield model across six record sets, with 95% HC3 intervals in panels a and b. (c) Estimates from 72 journal-level fits. The dashed all-venue line is a subfield estimate on different records and is shown for context. Triangles mark journal estimates whose 95% HC3 interval excludes zero.

**Table 3.** Growth and reliance on physical work across six sets of OpenAlex records. The main model estimates 2022–25 annual log growth after adjusting for earlier growth and broad scientific domains. Slopes give the change in annual growth associated with a one-standard-deviation higher physical-deployment score.

| Record set (2025 works, millions) | Slope [95% CI] | HC3<br>SE / *P* | Field<br>SE / *P* | Post<br>minus pre | 2024–25 | 2015–19<br>placebo |
|---|---|---|---|---|---|---|
| 1. All venues (8.25) | \begin{tabular}[t]{@{}r@{}}−2.17<br>[−3.19, −1.14]\end{tabular} | \begin{tabular}[t]{@{}r@{}}0.52<br>(<0.001)\end{tabular} | \begin{tabular}[t]{@{}r@{}}0.58<br>(<0.001)\end{tabular} | −2.30 | −3.35 | \begin{tabular}[t]{@{}r@{}}+0.30<br>(0.354)\end{tabular} |
| 2. Excl. repositories (7.22) | \begin{tabular}[t]{@{}r@{}}−1.80<br>[−2.86, −0.75]\end{tabular} | \begin{tabular}[t]{@{}r@{}}0.54<br>(<0.001)\end{tabular} | \begin{tabular}[t]{@{}r@{}}0.73<br>(0.013)\end{tabular} | −2.05 | −2.01 | \begin{tabular}[t]{@{}r@{}}+0.49<br>(0.166)\end{tabular} |
| 3. Large journals (5.09) | \begin{tabular}[t]{@{}r@{}}+0.24<br>[−0.65, +1.14]\end{tabular} | \begin{tabular}[t]{@{}r@{}}0.46<br>(0.598)\end{tabular} | \begin{tabular}[t]{@{}r@{}}0.64<br>(0.704)\end{tabular} | +0.04 | +1.43 | \begin{tabular}[t]{@{}r@{}}+0.01<br>(0.984)\end{tabular} |
| 4. CWTS-core articles (3.36) | \begin{tabular}[t]{@{}r@{}}−0.49<br>[−1.32, +0.34]\end{tabular} | \begin{tabular}[t]{@{}r@{}}0.42<br>(0.251)\end{tabular} | \begin{tabular}[t]{@{}r@{}}0.46<br>(0.291)\end{tabular} | −0.07 | −1.02 | \begin{tabular}[t]{@{}r@{}}−0.34<br>(0.368)\end{tabular} |
| 5. Balanced 2015–22 (2.56) | \begin{tabular}[t]{@{}r@{}}+0.91<br>[+0.35, +1.46]\end{tabular} | \begin{tabular}[t]{@{}r@{}}0.28<br>(0.001)\end{tabular} | \begin{tabular}[t]{@{}r@{}}0.31<br>(0.003)\end{tabular} | +1.01 | +1.10 | \begin{tabular}[t]{@{}r@{}}−0.40<br>(0.030)\end{tabular} |
| 6. Balanced to 2025 (2.52) | \begin{tabular}[t]{@{}r@{}}+0.87<br>[+0.33, +1.40]\end{tabular} | \begin{tabular}[t]{@{}r@{}}0.27<br>(0.001)\end{tabular} | \begin{tabular}[t]{@{}r@{}}0.31<br>(0.005)\end{tabular} | +1.07 | +1.34 | \begin{tabular}[t]{@{}r@{}}−0.49<br>(0.011)\end{tabular} |

*Note.* Each sample includes 314–318 subfields with at least 20 records in every year. Bracketed intervals use heteroskedasticity-robust HC3 standard errors. Field-clustered standard errors use 34 clusters, with *P* values calculated from the standard normal distribution. Placebo *P* values use HC3. The pre, pandemic and post windows are 2015–19, 2019–22 and 2022–25.

### 3.2 T2. OpenAlex counting rules and cross-index agreement

The number of repository records dated 2026 was already 93% above the full 2025 count in the 4 December snapshot. The incomplete 2026 year had 2,098,075 works against 1,085,801 in 2025, or 2.91 and 1.50 times the 2019 count (Figure 3a). The difference exceeds the 25% tolerance in D1c. The share of records with a DOI varies by year, from 52.9% in 2015 to 90.3% in 2022 and 86.8% in 2025. A DOI restriction therefore changes the fraction of output counted.

One OpenAlex snapshot gives two answers for 2024–25 growth. Under the API default, which since late 2025 is a core corpus with pulled works excluded, OpenAlex works of type article, preprint or conference paper grew by 16.7% from 2024 to 2025 (7,218,412 to 8,426,334). With all corpora and pulled works included, the same filter gives 11.3% (8,465,141 to 9,422,052; Figure 3b). The policies differ by 5.4 percentage points, against a strict threshold below one point in D2a. The comparison varies both flags jointly. Earlier years show smaller gaps in both directions. A reported growth rate needs its counting rules and snapshot date to be reproducible. As of 4 December 2026 OpenAlex had scheduled a change to component exclusion for 7 December 2026 (OpenAlex, 2026a). Earlier platform transitions changed bibliometric metadata in comparable ways (Scheidsteger and Haunschild, 2023).

The two databases give similar changes in raw title-and-abstract counts. Across five dataset terms, growth multipliers differ by at most 9.5%. Both indexes also show roughly a halving of the count for `delve` and its variants in 2024–25 (multipliers 0.49 and 0.53). Both checks meet the 15% tolerance (D1d; Figure 3c). The individual multipliers are in the replication package. The prevalence of `delve` per 10,000 papers differs between databases by a factor of 1.5 to 3.5, depending on the year.

The picture changes when counts are expressed as shares of each database. Over 2022–25, the OpenAlex article-and-review denominator grew 35.3%, compared with 5.5% for full PubMed by publication date. The five dataset-share multipliers are 18% to 30% lower in OpenAlex (maximum gap 29.5%, D1e). The 2024–25 Mendelian randomisation share falls slightly in OpenAlex (0.97) and rises slightly in PubMed (1.02). Grouping the PubMed denominator by Entrez entry date gives growth of 10.4% over 2022–25.

![Figure 3](../figures/final/Fig3_snapshot_and_crossdb.png)

**Figure 3.** OpenAlex counting rules change growth estimates, and database totals change measured shares. (a) Indexed articles, preprints and conference papers at selected source types, relative to each type's 2019 count. Open markers show the incomplete 2026 publication year in the 4 December snapshot. (b) Growth from the previous year under two joint choices of corpus and whether to include pulled records. (c) The relative difference in growth multipliers between OpenAlex and PubMed, calculated as $100 \times (\text{OpenAlex multiplier} / \text{PubMed multiplier} - 1)$. Points compare title-and-abstract counts and their shares of each database. The grey band shows the ±15% agreement threshold. The five dataset terms use 2022–25 and the `‘delve’' series uses 2024–25.

### 3.3 T3. Finding randomised trials in PubMed

A phrase search suggests that randomised trials became much more common before widespread use of generative AI. Figure 4a compares three series for PubMed publication years 2016 to 2025. Records tagged `"randomized controlled trial"[pt]` numbered 28,529 in 2016 and 28,455 in 2022, a change of −0.3%. Over the same years the phrase filter grew from 9,752 to 16,309 hits (+67.2%) and the broad filter by 57.9%. From 2022 to 2025 the gap persists (`[pt]` +8.7%, phrase +26.9%).

The exact phrase found fewer than one-quarter of tagged trials in 2016 (23.8%) and just over one-third in 2025 (35.4%), with 31.4% in 2022. Recall changed by 11.6 percentage points. A smaller share of phrase hits carried the tag in 2025 (53%, down from 70%). The phrase falls below the 80% recall threshold every year and exceeds the three-point tolerance for drift (D3a and D3b). Broad-query recall rises from 57% to 74% (Haynes et al., 2005).

The phrase count rose because agreement with the publication-type tag changed. Phrase hits equal the `[pt]` count times recall divided by precision. Of 2016–22 phrase log growth, −0.5% comes from the change in tagged counts, 53.8% from recall and 46.8% from inverse precision, up to rounding. The corresponding shares for 2016–25 are approximately 11%, 53% and 37%. This arithmetic attributes the difference between observed series to their changing agreement.

Records added recently were less likely to carry the trial tag. About one-third of broad-query hits carried it in 2024. By November 2026 it was about one in eight. The MEDLINE share of PubMed falls from 78.7% of 2016 publication records to 58.3% of 2025 records. The share tagged as randomised trials falls from 2.2% to 1.6%. The tagged fraction among broad-query hits ranged from 0.31 to 0.37 in 2024 and 2025. It was 0.22 in August 2026 and about 0.12 in November. The June–November 2026 broad-hit fraction is 0.58 times its 2024 mean (D3c, FAIL). The phrase-hit fraction and the MEDLINE share also fall at the right edge (Figure 4b). Indexing delays can contribute to these patterns along with publisher tagging and differences between monthly cohorts.

PubMed can group records by publication date or by the date they entered the database. Grouping by entry date gives annual totals 10–14% smaller in 2016–25, and the ratio differs for tagged trials (0.79 to 0.87). Changing date fields can therefore change the estimated trial share. If a comparison uses the MEDLINE subset (`medline[sb]`), restrict both numerator and denominator to it and use the same date field.

![Figure 4](../figures/final/Fig4_query_recall_drift.png)

**Figure 4.** A title-and-abstract search and PubMed's trial tag give different trends. (a) Each series is divided by its own 2016 count. The exact-phrase count grew 67.2% from 2016 to 2022, while the publication-type count changed by $-0.3$%. (b) For each month of PubMed entry, the two query curves show the fraction of search hits with the trial tag. The MEDLINE curve gives the fraction of all new PubMed records in MEDLINE. The dotted line is the broad query's 2024 average and shading marks June–November 2026.

### 3.4 T4. Do model waiting scores track trial duration?

SciNet estimates how long researchers wait within tasks such as recruitment, securing approvals or getting equipment. We compare that score with the calendar time from trial start to recorded primary completion across 16 matched clinical subfields. Language models also generate other bibliometric variables, including research-quality ratings (Thelwall, 2024).

Across the matched subfields, the registry duration was about 21 times the model estimate (Figure 5). The median registry duration (799 days across the 16 subfields) is 20.6 times the median SciNet waiting time per paper expressed in days (38.9 days) (D4a, threshold within a factor of two).

Model days vary less across subfields. Registry medians range over a factor of 3.07 (476 to 1,461 days) but the proxy only over a factor of 1.63 (30 to 49 days), and the elasticity of the log proxy on the log registry clock is 0.31 [−0.01, 0.56] (D4b, threshold 0.5 to 2).

The log waiting score that enters SciNet-based analyses, `log_wait_paper_hw`, correlates 0.57 with the log registry clock (*P* = 0.022), but the bootstrap interval is [0.01, 0.83] and leave-one-out estimates range from 0.40 to 0.67 (D4c, threshold lower bound 0.5). For the day measures, the rank correlation is 0.37 [−0.22, 0.79]. The bootstrap interval for the median ratio is [16.9, 23.3]. Under the snapshot-aligned clock, Pearson *r* rounds to 0.57 and the median ratio rounds to 20.6.

The relation between SciNet's waiting and physical-work scores depends on field. Across all 318 subfields the correlation between the SciNet waiting score and the physical-deployment score changes sign by domain, from −0.42 in the health sciences and −0.39 in the physical sciences to +0.45 in the social sciences and +0.77 in the arts and humanities (D4d). A pooled model can obscure these differences when it uses either score as a predictor. The physical-deployment score itself correlates −0.37 with the log registry clock in the clinical subfields, in a comparison of distinct constructs.

Within SciNet, more waiting is associated with more work involving people and more regulatory restrictions. Across the 318 subfields it correlates 0.69 with the share of work that involves people and 0.67 with regulatory restriction, and −0.59 with cognitive complexity. Its highest values are in maternal and child health epidemiology, global health and community nutrition, subfields rich in reusable survey data. The hours-weighted waiting time has a median of 22 days per paper across all subfields and a maximum of 66 days, an order of magnitude below the trial clocks of the clinical subfields. The pattern is consistent with a model score for waiting within tasks. Trial duration also includes recruitment, conduct and follow-up.

The tests give little support for substituting the waiting score for calendar duration. Validating task estimates would require directly observed waits for comparable tasks. The seven-subfield editorial comparison likewise gives little basis for substituting model revision estimates for time from receipt to acceptance (Supplementary Section S6).

![Figure 5](../figures/final/Fig5_proxy_validity.png)

**Figure 5.** Estimated task waits and registered trial durations measure different intervals. (a) Each point pairs the SciNet log waiting score with the Kaplan–Meier median from trial start to primary completion in one of 16 clinical subfields. The fitted line and Pearson correlation use the log score and log registry days. The percentile interval uses 5,000 paired-category bootstrap resamples. The ratio of medians, rank correlation and elasticity use the separate SciNet day measure, calculated from the hours-weighted mean waiting time. (b) Correlation between the SciNet log waiting score and physical-deployment score within each of six domains. Sample sizes appear in parentheses.

### 3.5 T5. Incomplete follow-up and delayed indexing

Recent trials look shorter if we count only trials that already finished. Completed-only medians range from 626 days in 2015 to 168 days in 2025. The unweighted mean of annual completed-only medians is 581 days in 2016–19 and 253 days in 2023–25, a 56% relative decrease. Kaplan–Meier medians range from 547 to 644 days through 2023 and Figure 6a ends the series there. The 2024 estimate of 721 days is omitted because follow-up is limited (47% censoring and at most 1,066 days of follow-up). The 2025 median could not be estimated (65% censored). At the common 365-day horizon, observed completion is 33.3% (95% Wilson interval [32.9%, 33.6%]) in 2016–19 and 36.1% [35.7%, 36.6%] in 2023–24 among the eligible analysis observations. The fixed-horizon comparison and the median ratio address different features of duration.

Pooled over 2015–25 starts, the completed-only median is 432 days (interquartile range 189 to 860), while the Kaplan–Meier median is 630 days (D5a, FAIL). The completed-only median is 31% lower than the pooled Kaplan–Meier median. For trials started in 2015–17, nearly all of which have finished, the pooled medians are 608 and 634 days, a ratio of 0.959 (D5a control, PASS). Treating unknown-status trials as censored raises the Kaplan–Meier medians to between 670 and 876 days (Supplementary Section S7).

Publication records also take time to become visible. For eligible sampled records from the 28 editorial journals, the median receipt-to-Entrez lag is 163 days among observed 2018–21 receipts, and the median acceptance-to-Entrez lag is 23 days. The empirical receipt-to-Entrez lag distribution reaches 18% at three months, 58% at six, 84% at nine and 94% at twelve. Both tested buffers miss the 95% D5c threshold. Among journals with at least 30 observed reference receipts, six-month shares range from 9% to 98%, and twelve-month shares from 62% to 100%. The pooled ECDF assigns equal weight to sampled records and conditions on observed publication and date fields.

At the edges of the sample, observed review durations look very different. Receipt-cohort medians of observed review times are 394 days in 2016 and 109 days in 2026, at opposite edges of the publication-year sampling frame. Restricting to January–August receipts with observed acceptance within 365 days yields medians of 128–142 days in 2018–25. That restriction still conditions on acceptance and visibility, which can select durations differently by receipt year (Björk and Solomon, 2013; Huisman and Smits, 2017; Wang, 2013).

![Figure 6](../figures/final/Fig6_right_censoring.png)

**Figure 6.** Recent cohorts have less time to finish trials or appear in PubMed. (a) Trial durations by start year. Orange points use completed trials. Blue points use Kaplan–Meier estimates that include eligible ongoing trials up to the snapshot. The 2024 estimate was 721 days and is omitted from the plot because follow-up was limited. The 2025 median could not be estimated. (b) Among sampled papers received in 2018–21 with observed dates, 58% appeared in PubMed within six months of receipt and 94% within a year. The dashed line marks the 95% threshold.

## 4 The Five-Trap Stress Test

Table 2 asks whether each finding holds when we change a measurement choice by a stated amount.

Sixteen of 19 evaluations missed their thresholds. Two comparisons of raw term counts across databases and the comparison restricted to older trial cohorts met theirs. The pre-period placebo failed the venue agreement check, and the snapshot checklist is unscored.

- **T1.** For a result that could change with coverage, repeat the estimate on a fixed set of venues. Show what each venue group contributes. Compare raw counts in a second index and, for a share, compare results using the corresponding denominators.
- **T2.** Save the dated snapshot and query text, and record a checksum. Report corpus and exclusion flags. Repeat the query under alternative settings and document known changes to database rules.
- **T3.** For each year, compare the search with a named benchmark. Use the same date field and index subset for numerator and denominator. Show whether agreement for recent records departs from historical levels.
- **T4.** Before substituting a model score for an observed quantity, compare their levels, how closely changes in the two measures track each other and how uncertain their association is. Repeat within relevant fields.
- **T5.** For durations, include ongoing cases or compare cohorts over the same follow-up window. Report how much of each cohort is censored. For publication counts, check how long records take to appear before setting a cutoff for recent cohorts.

Each check can be run with the OpenAlex corpus and source-type filters, the PubMed `[pt]` and `[sb]` fields and the ClinicalTrials.gov status field. None requires proprietary data.

The verdicts depend on the tolerance. The joint-policy gap is 5.4 percentage points against a one-point threshold. The two count comparisons pass at 15% and would fail at 7.5%. The dataset-share comparison would pass at 30%. For D1a we also compare the slopes directly on the same subfields, accounting for their shared observations.

Name the outcome before choosing the check. For dataset shares, report the denominator and coverage policy. For research speed, identify the target duration, its observation window and how ongoing cases enter the analysis.

## 5 Discussion

Across five examples, plausible changes in coverage, search or follow-up changed what the data seemed to say. The clearest example is the reversal of the growth slope in a fixed journal panel. The comparisons also show where the underlying question changes. Waiting within a task covers a different interval from a trial's full calendar duration. These designs measure sensitivity to the instrument and leave the effect of generative AI on research practice unidentified.

Raw counts for the same search terms changed by similar factors in both indexes, even though the databases overlap and differ in coverage. Interpretation of mentions as evidence of paper quality, formulaic methods or LLM authorship requires separate validation (Kobak et al., 2025; Liang et al., 2025; Spick et al., 2026; Suchak et al., 2025). A fixed author cohort (Kusumegi et al., 2025) controls author composition while its publication outcomes remain sensitive to coverage and query definitions (Renault et al., 2026).

The venue comparison depends on a model-generated physical-work score, current topic allocations and extracts taken on different dates. Comparing subfields within narrower fields moves the balanced-panel estimates toward zero and reduces their precision.

We calculate field-clustered *P* values using a standard normal approximation. Using a $t$ distribution with 33 degrees of freedom changes the large-journal 2024–25 comparison from $P=0.0492$ to $P=0.0577$.

The clinical bootstrap treats categories as independent even though MeSH categories overlap. The Kaplan–Meier estimates assume independent censoring within the eligible sample. The editorial lag analysis conditions on publication and observed dates.

Authors can report the snapshot, counting rules and follow-up for each result and show which findings survive an alternative design. Reviewers can ask for the checks relevant to each claim. Open indexes already expose settings that support many of these comparisons. Versioned snapshots and dates for indexer-assigned fields would make them easier to reproduce.

The tools used to study scientific change are themselves changing. Repeating an analysis under a well-described alternative helps identify which conclusions depend on those tools.

## Acknowledgments

I thank the teams behind OpenAlex, PubMed and the MEDLINE indexing programme, ClinicalTrials.gov and the AEA RCT Registry for maintaining open data and documentation.

## Author contributions

Alejandro Treny Ortega contributed in ten CRediT roles (Conceptualization, Data curation, Formal analysis, Investigation, Methodology, Software, Validation, Visualization, Writing – original draft, Writing – review & editing).

## Competing interests

The author has no competing interests.

## Funding information

The author received no specific funding for this work.

## Use of AI-assisted tools

The author conceived the study, formulated the research questions and empirical design, directed all analyses, wrote and revised the manuscript, verified every dataset, script, reference and numerical result, and takes full responsibility for the work. AI-assisted software (Google Antigravity with underlying large language models) was used under the author's direct supervision for literature exploration, Python data-processing and plotting code, and language editing.

## Data availability

The Zenodo replication package contains the frozen database extracts, SciNet scores, intermediate data, and scripts to reproduce the analyses and figures (Treny Ortega, 2026; <https://doi.org/10.5281/zenodo.24844258>). A SHA-256 manifest records file checksums. The package documents which queries are archived and explains the scope of each extract. OpenAlex data are released under CC0 (OpenAlex, 2026b).

## Companion manuscript

A companion manuscript by the same author, *Hospital clinicians added template database studies without abandoning laboratory research*, examines who produced the 2022–25 growth in open-database biomedical papers and how their research portfolios changed. This study tests how measurement choices affect bibliometric results. The studies use some of the same public sources and search terms. They report distinct estimates, tables and figures. The companion's 92-condition analysis is outside this replication package.

## References

Alamos, C., & Althoff, L. (2026). *SciNet: The Anatomy of Science* (Version 1.10.0) [Data set]. GitHub. <https://github.com/lukasalthoff/scinet/tree/69973ad2cf21a34298b1f7f600f2c3820989113e>

Alonso-Álvarez, P., & van Eck, N. J. (2025). Coverage and metadata completeness and accuracy of African research publications in OpenAlex: A comparative analysis. *Quantitative Science Studies*, *6*, 1336–1357. <https://doi.org/10.1162/qss.a.396>

Alperin, J. P., Portenoy, J., Demes, K., Larivière, V., & Haustein, S. (2024). *An analysis of the suitability of OpenAlex for bibliometric analyses* (arXiv:2404.17663). arXiv. <https://doi.org/10.48550/arXiv.2404.17663>

American Economic Association. (2026). *AEA RCT Registry* (2 December extract) [Data set]. <https://www.socialscienceregistry.org/>

Askin, N., Ostapyk, T., & Epp, C. (2025). Filtering failure: The impact of automated indexing in Medline on retrieval of human studies for knowledge synthesis. *Journal of the Medical Library Association*, *113*(1), 58–64. <https://doi.org/10.5195/jmla.2025.1972>

Bao, H., Sun, M., & Teplitskiy, M. (2025). Where there's a will there's a way: ChatGPT is used more for science in countries where it is prohibited. *Quantitative Science Studies*, *6*, 716–731. <https://doi.org/10.1162/qss_a_00368>

Björk, B.-C., & Solomon, D. (2013). The publishing delay in scholarly peer-reviewed journals. *Journal of Informetrics*, *7*(4), 914–923. <https://doi.org/10.1016/j.joi.2013.09.001>

Bornmann, L., Haunschild, R., & Mutz, R. (2021). Growth rates of modern science: A latent piecewise growth curve approach to model publication numbers from established and new literature databases. *Humanities and Social Sciences Communications*, *8*, Article 224. <https://doi.org/10.1057/s41599-021-00903-w>

Cameron, A. C., & Miller, D. L. (2015). A practitioner's guide to cluster-robust inference. *Journal of Human Resources*, *50*(2), 317–372. <https://doi.org/10.3368/jhr.50.2.317>

Céspedes, L., Kozlowski, D., Pradier, C., Holmberg Sainte-Marie, M., Shokida, N. S., Benz, P., Poitras, C., Ninkov, A. B., Ebrahimy, S., Ayeni, P., Filali, S., Li, B., & Larivière, V. (2025). Evaluating the linguistic coverage of OpenAlex: An assessment of metadata accuracy and completeness. *Journal of the Association for Information Science and Technology*, *76*(6), 884–895. <https://doi.org/10.1002/asi.24979>

Chen, Y. Y., Bullard, J., & Giustini, D. (2023). Automated indexing using NLM's Medical Text Indexer (MTI) compared to human indexing in Medline: A pilot study. *Journal of the Medical Library Association*, *111*(3), 684–695. <https://doi.org/10.5195/jmla.2023.1588>

Culbert, J. H., Hobert, A., Jahn, N., Haupka, N., Schmidt, M. A., Donner, P., & Mayr, P. (2025). Reference coverage analysis of OpenAlex compared to Web of Science and Scopus. *Scientometrics*, *130*(4), 2475–2492. <https://doi.org/10.1007/s11192-025-05293-3>

Degen, P. M., Riebler, A., & Held, L. (2026). Paper mill or paper mine? A tentative answer to the sharp increase in research papers based on the Global Burden of Disease database. *Journal of Clinical Epidemiology*, *199*, Article 112464. <https://doi.org/10.1016/j.jclinepi.2026.112464>

Delgado-Quirós, L., & Ortega, J. L. (2024). Completeness degree of publication metadata in eight free-access scholarly databases. *Quantitative Science Studies*, *5*(1), 31–49. <https://doi.org/10.1162/qss_a_00286>

Dong, D.-Y. (2026). When coverage expansion coincides with reversed journal-metric trends: A multidimensional robustness analysis of a provisional JCR snapshot. *IEEE Access*, *14*, 156116–156126. <https://doi.org/10.1109/ACCESS.2026.3740118>

Geng, M., & Trotta, R. (2024). *Is ChatGPT transforming academics' writing style?* (arXiv:2404.08627). arXiv. <https://doi.org/10.48550/arXiv.2404.08627>

Ghorbani, P. (2026). *A coverage break in open bibliometric data: How records outside Crossref and DataCite disappeared from OpenAlex after 2021, and why national indicators for Iran are affected* [Preprint]. Zenodo. <https://doi.org/10.5281/zenodo.23448562>

Giustini, D., Amar-Zifkin, A., Chen, E., & Kung, J. Y. (2026). Automated indexing in MEDLINE and the Medical Text Indexer (MTI), 2000–2025: A scoping review. *Journal of the Medical Library Association*, *114*(3), 191–207. <https://doi.org/10.5195/jmla.2026.2406>

Gray, A. (2024). *ChatGPT `‘contamination’': Estimating the prevalence of LLMs in the scholarly literature* (arXiv:2403.16887). arXiv. <https://doi.org/10.48550/arXiv.2403.16887>

Haupka, N., Culbert, J. H., Schniedermann, A., Jahn, N., & Mayr, P. (2026). Analysis of the publication and document types in OpenAlex, Web of Science, Scopus, PubMed and Semantic Scholar. *Quantitative Science Studies*, *7*, 179–194. <https://doi.org/10.1162/qss.a.406>

Haynes, R. B., McKibbon, K. A., Wilczynski, N. L., Walter, S. D., & Werre, S. R. (2005). Optimal search strategies for retrieving scientifically strong studies of treatment from Medline: Analytical survey. *BMJ*, *330*(7501), 1179. <https://doi.org/10.1136/bmj.38446.498542.8F>

Hicks, D., Wouters, P., Waltman, L., de Rijcke, S., & Rafols, I. (2015). Bibliometrics: The Leiden Manifesto for research metrics. *Nature*, *520*(7548), 429–431. <https://doi.org/10.1038/520429a>

Huisman, J., & Smits, J. (2017). Duration and quality of the peer review process: The author's perspective. *Scientometrics*, *113*(1), 633–650. <https://doi.org/10.1007/s11192-017-2310-5>

Kaplan, E. L., & Meier, P. (1958). Nonparametric estimation from incomplete observations. *Journal of the American Statistical Association*, *53*(282), 457–481. <https://doi.org/10.1080/01621459.1958.10501452>

Kobak, D., González-Márquez, R., Horvát, E.-Á., & Lause, J. (2025). Delving into LLM-assisted writing in biomedical publications through excess vocabulary. *Science Advances*, *11*(27), eadt3813. <https://doi.org/10.1126/sciadv.adt3813>

Kusumegi, K., Yang, X., Ginsparg, P., de Vaan, M., Stuart, T. E., & Yin, Y. (2025). Scientific production in the era of large language models. *Science*, *390*(6779), 1240–1243. <https://doi.org/10.1126/science.adw3000>

Larsen, P. O., & von Ins, M. (2010). The rate of growth in scientific publication and the decline in coverage provided by Science Citation Index. *Scientometrics*, *84*(3), 575–603. <https://doi.org/10.1007/s11192-010-0202-z>

Liang, W., Zhang, Y., Wu, Z., Lepp, H., Ji, W., Zhao, X., Cao, H., Liu, S., He, S., Huang, Z., Yang, D., Potts, C., Manning, C. D., & Zou, J. (2025). Quantifying large language model usage in scientific papers. *Nature Human Behaviour*, *9*(12), 2599–2609. <https://doi.org/10.1038/s41562-025-02273-8>

MacKinnon, J. G., & White, H. (1985). Some heteroskedasticity-consistent covariance matrix estimators with improved finite sample properties. *Journal of Econometrics*, *29*(3), 305–325. <https://doi.org/10.1016/0304-4076(85)90158-7>

Martín-Martín, A., Thelwall, M., Ordu\ na-Malea, E., & Delgado López-Cózar, E. (2021). Google Scholar, Microsoft Academic, Scopus, Dimensions, Web of Science, and OpenCitations' COCI: A multidisciplinary comparison of coverage via citations. *Scientometrics*, *126*(1), 871–906. <https://doi.org/10.1007/s11192-020-03690-4>

National Library of Medicine. (2026a). *ClinicalTrials.gov* (2 December extract) [Data set]. <https://clinicaltrials.gov/>

National Library of Medicine. (2026b). *PubMed* (2–4 December extracts) [Data set]. <https://pubmed.ncbi.nlm.nih.gov/>

National Library of Medicine. (2026c). *PubMed user guide*. <https://pubmed.ncbi.nlm.nih.gov/help/>

OpenAlex. (2026a). *Deprecations*. <https://help.openalex.org/api/deprecations/>

OpenAlex. (2026b). *OpenAlex* (2 and 4 December extracts) [Data set]. <https://openalex.org/>

Priem, J., Piwowar, H., & Orr, R. (2022). *OpenAlex: A fully-open index of scholarly works, authors, venues, institutions, and concepts* (arXiv:2205.01833). arXiv. <https://doi.org/10.48550/arXiv.2205.01833>

Renault, T., Bergeaud, A., & Bosquet, C. (2026). Scientific production in the era of large language models: Outcome-triggered treatment timing and spurious event-study dynamics. *Proceedings of the National Academy of Sciences*, *123*, e2618638123. <https://doi.org/10.1073/pnas.2618638123>

Scheidsteger, T., & Haunschild, R. (2023). Which of the metadata with relevance for bibliometrics are the same and which are different when switching from Microsoft Academic Graph to OpenAlex? *Profesional de la Información*, *32*(2), e320209. <https://doi.org/10.3145/epi.2023.mar.09>

Simard, M.-A., Basson, I., Hare, M., Larivière, V., & Mongeon, P. (2025). Examining the geographic and linguistic coverage of gold and diamond open access journals in OpenAlex, Scopus, and Web of Science. *Quantitative Science Studies*, *6*, 732–752. <https://doi.org/10.1162/qss.a.1>

Simonsohn, U., Simmons, J. P., & Nelson, L. D. (2020). Specification curve analysis. *Nature Human Behaviour*, *4*(11), 1208–1214. <https://doi.org/10.1038/s41562-020-0912-z>

Spick, M. P., Onoja, A., Harrison, C., Stender, S., Byrne, J. A., & Geifman, N. (2026). Quantifying new threats to health and biomedical literature integrity from rapidly scaled publications and problematic research. *Journal of Clinical Epidemiology*, *193*, Article 112203. <https://doi.org/10.1016/j.jclinepi.2026.112203>

Steegen, S., Tuerlinckx, F., Gelman, A., & Vanpaemel, W. (2016). Increasing transparency through a multiverse analysis. *Perspectives on Psychological Science*, *11*(5), 702–712. <https://doi.org/10.1177/1745691616658637>

Suchak, T., Aliu, A. E., Harrison, C., Zwiggelaar, R., Geifman, N., & Spick, M. (2025). Explosion of formulaic research articles, including inappropriate study designs and false discoveries, based on the NHANES US national health database. *PLOS Biology*, *23*(5), e3003152. <https://doi.org/10.1371/journal.pbio.3003152>

Thelwall, M. (2024). Can ChatGPT evaluate research quality? *Journal of Data and Information Science*, *9*(2), 1–21. <https://doi.org/10.2478/jdis-2024-0013>

Treny Ortega, A. (2026). *Replication package for “Five measurement traps that can manufacture an AI era in bibliometric data”* (Version 1.0.0) [Data set and code]. Zenodo. <https://doi.org/10.5281/zenodo.24844258>

Visser, M., van Eck, N. J., & Waltman, L. (2021). Large-scale comparison of bibliographic data sources: Scopus, Web of Science, Dimensions, Crossref, and Microsoft Academic. *Quantitative Science Studies*, *2*(1), 20–41. <https://doi.org/10.1162/qss_a_00112>

Wang, J. (2013). Citation time window choice for research impact evaluation. *Scientometrics*, *94*(3), 851–872. <https://doi.org/10.1007/s11192-012-0775-9>

Zhang, L., Cao, Z., Shang, Y., Sivertsen, G., & Huang, Y. (2024). Missing institutions in OpenAlex: Possible reasons, implications, and solutions. *Scientometrics*, *129*(10), 5869–5891. <https://doi.org/10.1007/s11192-023-04923-y>
