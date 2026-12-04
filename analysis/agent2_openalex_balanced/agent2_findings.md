# Agent 2: macro-shock forensics and non-LLM waiting-clock tests

**Scope.** Forensics on the three Round-2 macro nulls (CWTS-core pre-trend, all-venue 2024–25 concentration, SciNet `log_wait` null), plus non-LLM quasi-experimental designs. Everything lives in this folder. No file outside `causal_exploration/agent2_macro_shocks/` was modified.

**Date of run:** 3–4 Dec 2026. Python: `.venv/bin/python`. OpenAlex reached through forced IPv4.

**Data-access constraints met during the run (they affect what was feasible):**
- OpenAlex without an API key now has a shared daily budget of $0.10 per IP (≈1,000 requests at $0.0001). Cursor paging requires a key. I did **not** request a key, because that would mean sending the user's email to OpenAlex. I worked around it with `page=N` over `works_count` slices. The budget ran out once (shared with other agents on this IP) and reset at 00:00 UTC.
- NCBI E-utilities was saturated by other agents' fetchers on the same IP (many HTTP 429 responses). Per-year `esearch` was infeasible, so I switched to the PubMed web "results-by-year" timeline (one request per query, all years). Validation: `"Asthma"[mh]` 2019 = 4,628 on both endpoints. Timeline totals run ≈ 8% above `[dp]` counts **uniformly across series** (they count both e-pub and print years), so within-condition ratio outcomes are unaffected.
- The arXiv API returns `totalResults = 1` when `max_results=0`. I used `max_results=1`.

---

## 0. Bottom line (brutally honest)

1. **The COVID "rebound-masking" hypothesis is falsified.** Inside CWTS-core, high-physical-deployment subfields took a **level hit in 2020** (lab-closure-consistent; robust outside Health Sciences). That gap **never reversed**: there is no rebound to mask anything. The core 2024→25 slope is **+0.22 (P = 0.88)**. Against a clean pre-COVID baseline (2016–19), post (2023–25) − pre = **−0.25 [−1.13, +0.63], P = 0.57**, and 2024–25 alone − pre = **+0.34 (P = 0.78)**. The core CI excludes the all-venue magnitude (−2.3).
2. **The all-venue negative slope is an indexing-composition artefact.** 78% of the 2024→25 subfield-level increase is non-core (Zenodo alone is 9.3% of the global jump; repositories 34%; dozens of sources appear for the first time in 2025 with thousands of back-dated items). The whole all-venue gradient sits in the non-core component (**−5.06** in 2024→25), and **z(physical_deployment) correlates −0.62 with a subfield's non-core share**. A shift-share indexing-exposure control halves the 2022–25 slope (−2.03 → −1.09, P = 0.049) and makes it null with field FE.
3. **Balanced panel of continuously publishing journals (n = 7,802 journals, 2.0–2.5 M works/yr, no newly indexed venues): no negative gradient at all.** Post − pre = **+0.66 [+0.05, +1.27]** (P = 0.035; wrong sign for the hypothesis). 2024→25 is null in every variant (−0.57 to +0.39). The subfield re-aggregation of balanced journals gives **+1.07 (P = 0.001)**.
4. **SciNet `log_wait_paper_hw` fails because it does not measure the waiting clocks in the theory.** It is an LLM estimate of within-task idle time for one "typical instance" (median **22 days per paper**, max 66). It loads on people/regulatory work (r = 0.69 with `medium_people`, 0.67 with `regulatory_restriction`), and its top subfields are epidemiology, public health and nutrition, i.e. exactly the subfields with abundant existing data (NHANES, GBD). Against empirical CT.gov trial clocks for 16 clinical subfields it is directionally right (r = 0.57 on logs) but compressed tenfold (30–49 d vs 476–1,461 d). `physical_deployment` is *not* a waiting clock in medicine (r = −0.37 with empirical trial durations).
5. **Non-LLM Design A (empirical CT.gov trial clocks for 92 MeSH conditions × PubMed composition, 2016–2025) is a well-identified null.** The open-DB share explodes after 2022 in short-, mid- and long-clock conditions alike. The one positive estimate (PPML +0.23 log per SD, P = 0.015) is a 2016–19 catch-up pre-trend in long-clock conditions (event-study 2016 −0.41, P < 0.001; flat 2019–2025). It goes to +0.04 (P = 0.68) with condition trends. RCT shares do not fall more where trials are slower. **Design B (arXiv quarterly)** is directionally suggestive (experimental categories −9 to −10 log points below trend in 2023–24) but n.s. (−6.6, P = 0.23, 8 clusters) and confounded.
6. **Verdict: a causal macro paper is not viable on these data.** The cross-science physical-deployment gradient does not survive either of the two cleanest universes (core, balanced). The defensible framing is descriptive / bounded-mechanism, with the biomedical open-DB evidence as the empirical core and the macro OpenAlex gradient reported as an indexing artefact (or dropped).

---

## 1. COVID / rebound forensics (CWTS-core vs all-venue, 2015→2025)

Scripts: `es_common.py`, `01_event_study.py`, `02_levels_event_study.py`, `12_covid_forensics_core.py`.
Outputs: `es_yearly_slopes.csv`, `es_levels_ref2019.csv`, `es_pooled_period_contrasts.csv`, `covid_forensics_core_by_sample.csv`, `panel_wide_{core,allv}.csv`, `fig_event_studies_exploratory.png`.

All-venue 2024→25 = −3.348, which replicates the dossier's −3.35 exactly.

### 1a. Year-by-year slope (Δlog growth on z(physical_deployment), HC3)

| Year | Core, domain FE | Core, field FE | All-venue, domain FE | All-venue, field FE | Core total growth | All-venue total growth |
|---|---|---|---|---|---|---|
| 15→16 | +0.90 (0.49) | +0.72 (0.71) | +0.45 (0.56) | +0.73 (0.53) | +4.3% | 0.0% |
| 16→17 | −0.72 (0.33) | +1.07 (0.32) | +1.15 (0.08) | +1.70 (0.19) | +1.9% | −3.2% |
| 17→18 | −0.65 (0.50) | −1.90 (0.19) | −0.10 (0.86) | −0.89 (0.38) | +3.3% | +1.5% |
| 18→19 | −0.05 (0.95) | +0.45 (0.73) | −0.29 (0.56) | −0.13 (0.89) | +6.2% | +4.7% |
| 19→20 | **−2.20 (0.08)** | −0.62 (0.77) | −0.77 (0.64) | +0.53 (0.83) | +10.1% | +3.1% |
| 20→21 | −0.05 (0.97) | +1.33 (0.51) | −0.02 (0.97) | +0.24 (0.83) | +3.9% | −3.2% |
| 21→22 | −1.27 (0.23) | **−3.61 (0.046)** | +1.21 (0.11) | +1.09 (0.36) | −0.2% | −6.3% |
| 22→23 | +0.37 (0.60) | −0.47 (0.67) | −1.32 (0.09) | **−2.51 (0.033)** | +0.3% | +7.6% |
| 23→24 | −1.73 (0.20) | −1.94 (0.29) | **−1.33 (0.041)** | −1.11 (0.27) | +8.7% | +10.5% |
| 24→25 | **+0.22 (0.88)** | −0.27 (0.88) | **−3.35 (0.0004)** | −2.22 (0.26) | +8.4% | +17.0% |

### 1b. Levels event study (balanced; b_t = slope of log n_t − log n_2019 on z; equivalent to subfield FE + FE×year)

- **Core, domain FE**, cumulative vs 2019: 2020 −2.2, 2021 −2.3, **2022 −3.5 (P = 0.03)**, 2023 −3.2, 2024 −4.9, 2025 −4.7 (P = 0.03). The gap opens in 2020–22 and widens only slowly afterwards. Pre-period coefficients (2015–18) are all within ±1.4 and n.s.
- **Core, detrended** (subfield-specific 2015–19 linear trends removed): 2022 −2.8 (P = 0.06), 2025 −3.2 (P = 0.07).
- **All-venue**: flat until 2022 (+0.4), then 2023 −0.9, 2024 −2.2, **2025 −5.6 (P = 0.005)**. Detrended 2025 = −7.7.

### 1c. Pooled period contrasts (mean annual growth, z = physical deployment)

| Contrast | Core, domain FE | Core, field FE | All-venue, domain FE | All-venue, field FE |
|---|---|---|---|---|
| covid(20–22) − pre(16–19) | **−1.05 [−2.01, −0.08] P = 0.034** | −1.05 (0.18) | −0.16 (0.76) | +0.26 (0.75) |
| post(23–25) − covid(20–22) | +0.79 [−0.58, +2.17] P = 0.26 | +0.07 (0.95) | −2.14 (0.022) | −2.56 (0.097) |
| **post(23–25) − pre(16–19)** | **−0.25 [−1.13, +0.63] P = 0.57** | −0.98 [−2.51, +0.55] P = 0.21 | −2.30 [−3.53, −1.07] P < 0.001 | −2.30 (0.018) |
| **g_2025 − pre(16–19)** | **+0.34 [−2.04, +2.72] P = 0.78** | −0.35 (0.83) | −3.65 (<0.001) | −2.57 (0.18) |
| mean g 2023–24 − pre | −0.55 (0.55) | −1.29 (0.31) | −1.63 (0.009) | −2.16 (0.017) |
| post − pre, controlling own COVID dip | −0.31 (0.52) | −1.07 (0.19) | −2.36 (<0.001) | −2.21 (0.012) |

### 1d. Where the core COVID step comes from (`12_covid_forensics_core.py`)

The 2019→20 negative core slope is **not** the COVID-paper surge in Health Sciences. It survives excluding Health (−2.07, P = 0.004), excluding Health + Life (−1.94, P = 0.001) and inside Physical + Life only (−1.68, P = 0.013). covid − pre is −0.81 to −1.18 (P ≤ 0.04) in every subsample. This fits a lab-closure level shock in high-physical-deployment fields.

**Answer to the key hypothesis.** A masking story needs (i) a positive post-COVID rebound for high-physical fields in 2022–24 and (ii) a negative AI effect revealed once the rebound ends in 2024–25. Neither appears. post − covid is +0.4 to +0.8 and never significant (no rebound). 2024→25 in core is +0.22 (domain FE) and −0.27 (field FE). Against the clean 2015–19 baseline, nothing post-2022 differs (−0.25, P = 0.57). The core CI [−1.13, +0.63] **rejects an effect as large as the all-venue −2.3**. Caveat: the core field-FE point estimate (−0.98, CI [−2.51, +0.55]) is ≈ 40% of the all-venue effect and cannot rule out a moderate effect. Core is underpowered within fields (MDE ≈ 2.2 at 80% power with field FE; ≈ 1.3 with domain FE).

---

## 2. The 2024–25 OpenAlex jump and balanced-journal panels

Scripts: `oa_client.py`, `03_fetch_jump_decomposition.py`, `11_core_vs_noncore_component.py`, `04_fetch_sources.py`, `13_balanced_journal_panel.py`.
Outputs: `jump_by_*.csv`, `jump_decomposition_raw.csv`, `core_vs_noncore_yearly_slopes.csv`, `allvenue_shiftshare_control.csv`, `balanced_journal_results.csv`, `balanced_journal_yearly_slopes.csv`, `balanced_journals_min50.csv`, `data_oa/`.

### 2a. Decomposition of the global 2024→25 jump (+1.21 M works, `type:article|preprint|conference-paper`)

| Dimension | Share of 2024→25 increase |
|---|---|
| Type: article / preprint / conference | 81.5% / 11.2% / 7.2% |
| Source type: journal / **repository** / conference | 59.6% / **34.0%** / 1.4% |
| **`is_core` false / true** | **74.1% / 21.3%** |
| `is_in_doaj` false / true | 81.3% / 14.2% |
| OA status: **green** / closed / hybrid / gold / diamond | **34.5%** / 23.0% / 19.8% / 13.4% / 12.5% |
| Language: English / German / Russian / Chinese / Ukrainian | 70.9% / 6.2% / 5.6% / 2.7% / 2.0% |
| No DOI | 22.8% |

Top single sources of the increase: **Zenodo +112 k (9.3%)** (21 k in 2024 → 133 k in 2025), SSRN +45 k, Universitätsbibliothek Tübingen *Theologisch-praktische Quartalschrift* +31 k (zero before 2025; a digitised back-file stamped 2025), arXiv +25 k, OSF Preprints +24 k, Tübingen *Stimmen der Zeit* +19 k, Scientific Reports +16 k, World Conference of Earthquake Engineering +9 k (new in 2025), CyberLeninka, Belarusian State University repository, and many newly indexed publishers (Lectito, RSIS, Academic Science Publications…). German-language works nearly doubled in a single year (83 k → 157 k), which is an indexing signature rather than a change in research output.

### 2b. Core vs non-core components of the subfield panel

Non-core remainder = all-venue − CWTS-core articles (non-core journals + repositories + preprints + conference papers).

| Component | 22→23 | 23→24 | **24→25** | post(22–25) − pre(15–19), annualised |
|---|---|---|---|---|
| All-venue | −1.36 (0.08) | −1.36 (0.036) | **−3.36 (<0.001)** | −2.33 (<0.001) |
| CWTS-core articles | +0.37 (0.60) | −1.73 (0.20) | **+0.22 (0.88)** | −0.25 (0.57) |
| Non-core remainder | −0.84 (0.51) | −2.23 (0.023) | **−5.06 (0.005)** | −2.45 (0.002) |

- 78.3% of the 2024→25 subfield-level increase is non-core.
- Non-core share of all-venue output: 65% (2015) → 52% (2022) → 59% (2025). The jump reverses a 2015–22 coverage decline.
- **corr(z_phys, subfield non-core share in 2022) = −0.62.** Low-physical subfields (humanities, law, social sciences) publish much more in non-core venues, so any non-core indexing wave mechanically produces a negative physical-deployment slope.

Shift-share indexing-exposure control (predicted subfield growth if core and non-core components each grew at their aggregate rates):

| Window | Baseline | + shift-share predicted growth | + base-year non-core share | + non-core share, field FE |
|---|---|---|---|---|
| 2024→25 | −3.36 (<0.001) | −2.59 (0.014) | −2.61 (0.013) | −1.42 (0.47) |
| 2023→24 | −1.36 (0.036) | −0.74 (0.26) | −0.75 (0.25) | −0.52 (0.62) |
| 2022→25 annualised | −2.03 (<0.001) | **−1.09 (0.049)** | −1.14 (0.039) | −1.14 (0.25) |

### 2c. Balanced panel of continuously publishing journals

Construction: all OpenAlex `type:journal` sources with lifetime `works_count > 1000` (29,667 journals; pulled via `/sources` with `counts_by_year` and top-25 topics). The exposure is the journal's topic-count-weighted mean of SciNet physical deployment, with topics mapped to the 318 subfields. Journals are assigned to a modal domain and field for FE. Growth outcomes are trimmed at 1/99%.

- `balanced_min20`: ≥ 20 works every year 2015–2025 → 14,960 journals (72% core).
- `balanced_min50_stable3x`: ≥ 50 works every year, plus 2019/2015 and 2022/2019 volume ratios within [1/3, 3] → **7,802 journals (80% core; 1.98 M works in 2015, 2.17 M in 2022, 2.52 M in 2025)**.
- `balanced_min100_stable2x`: ≥ 100 every year, ratios within [½, 2] → 3,322 journals.

Journal-level z(phys), modal-domain FE, HC3:

| Contrast | min20 | **min50 stable 3×** | min100 stable 2× |
|---|---|---|---|
| post(23–25) − pre(16–19) | −0.22 (0.54) | **+0.66 [+0.05, +1.27] P = 0.035** | +0.41 (0.23) |
| post − covid | −0.28 (0.47) | +0.95 (0.008) | +0.77 (0.046) |
| covid − pre | +0.19 (0.58) | −0.32 (0.28) | −0.37 (0.23) |
| g_2025 − pre | −0.12 (0.84) | +0.53 (0.34) | −0.29 (0.65) |
| mean g 2023–25 (level) | −0.47 (0.067) | +0.14 (0.60) | +0.18 (0.54) |

- Field FE gives the same picture: min50 post − pre is +0.62 (P = 0.11).
- With WLS by √(2019 volume), min50 post − pre is +0.88 (P = 0.015).
- Year-by-year (min50, domain FE): 22→23 −0.32 (0.51), 23→24 +0.71 (0.18), **24→25 +0.00 (0.99)**.
- **Subfield re-aggregation** (balanced-journal output allocated to subfields by topic shares, 314 subfields, the paper's specification): pre-placebo −0.49 (P = 0.011; a negative pre-trend), principal g_post | g_pre + g_covid = **+0.87 [+0.33, +1.40] P = 0.001**, post − pre = **+1.07 (P = 0.001)**, 2024→25 = +1.34 (P = 0.011). With field FE, all are null (+0.28 to +0.68).
- Other SciNet dimensions in balanced journals: materials −0.11 to +0.53 (n.s.); people −0.40 to +0.05 (n.s.); `log_wait` −0.13 to +0.65 (n.s.).

**Conclusion of §2.** Once newly indexed venues are excluded by construction, the negative physical-deployment gradient disappears and, if anything, reverses. The all-venue result cannot be presented as evidence of reallocation. At best it is a statement about what OpenAlex newly indexed in 2023–25.

Caveats: (i) journals are classified by time-invariant topic profiles, so within-journal shifts in topic or design mix are not captured. That is a different mechanism, one the PubMed within-condition design (§4) addresses. (ii) `counts_by_year` counts all work types in a journal, including paratext. (iii) Journals with < 1,000 lifetime works are excluded by the size cut.

---

## 3. Why SciNet `log_wait_paper_hw` fails

Scripts: `06_scinet_logwait_forensics.py`, `14_scinet_vs_ctgov_clinical_clock.py`.
Outputs: `scinet_corr_pearson.csv`, `scinet_corr_spearman.csv`, `scinet_alt_clocks_outcomes.csv`, `scinet_vs_ctgov_clinical_clock.csv`.

What it is: `wait_hours_paper_hw` = elapsed − hands-on hours (identity holds to 1e-13), summed over paper-level tasks with hours weights. Per `METHODOLOGY.md`, the LLM estimates, step by step, "a typical instance" of each task done by "a researcher of average skill" with no AI help, assuming the steps run sequentially. It therefore captures **idle time inside task instances** (incubation, waiting for a reply, instrument queue), not trial accrual, follow-up, grant cycles or data-release calendars.

- Scale: median **22.4 days per paper**, max 65.6 days (Clinical Neuroscience). The empirical ClinicalTrials.gov KM median start-to-primary-completion is 476–2,099 days by condition.
- Pearson correlations of `log_wait_paper_hw`: `medium_people` **+0.69**, `regulatory_restriction` +0.67, `wait_mech_human_recruit` +0.55, `wait_mech_bio_clock` +0.48, `physical_deployment` **+0.45**, `medium_materials` +0.23, `medium_information` −0.64, `wait_mech_phys_equip_queue` +0.23, `wait_mech_compute_sim` −0.15. Domain FE explain 48% of its variance (vs 74% for physical deployment).
- **Within-domain sign flips.** Corr(log_wait, phys) is +0.77 in Arts & Humanities and +0.45 in Social Sciences, but **−0.42 in Health Sciences and −0.39 in Physical Sciences**. Inside the sciences, high-waiting subfields are the *less* lab-physical ones.
- Top-12 `log_wait` subfields: Maternal/Child Epidemiology, Global Health, Clinical Neuroscience, Public Health Nutrition, Health Systems & Policy, Maternal & Child Nutrition, Chronic Disease Epidemiology, Internal Medicine, Clinical Nutrition, Nephrology, Neurology, Oncology. These are dominated by **epidemiology and public health, the subfields where NHANES, GBD, UK Biobank and CHARLS papers boom**. A positive or zero coefficient on `log_wait` is then exactly what an existing-data boom predicts: the variable is confounded with secondary-data abundance. Bottom-12 are all law and philosophy.
- **External validation against empirical clocks** (16 clinical subfields matched by hand to CT.gov MeSH branches, 2015–18 start cohorts):

| SciNet variable | Corr with log empirical KM median trial duration |
|---|---|
| `log_wait_paper_hw` | **+0.57 (P = 0.02)**; Spearman +0.36 (0.17) |
| `wait_hours/24` | +0.49 (0.05) |
| `physical_deployment` | **−0.37 (0.16)** |
| `medium_people` | −0.43 (0.10) |
| `wait_mech_human_recruit` | −0.19 (0.47) |

So within medicine `log_wait` ranks subfields roughly right but compresses a 3× empirical range (476–1,461 days) into 30–49 days. `physical_deployment`, the treatment in the main OpenAlex test, does not proxy clinical waiting at all.

- **Alternative SciNet clocks as treatments** (domain FE; post − pre; core / all-venue): `log_wait` −0.25 / +0.33, `wait_share` −0.51 / −0.46, `log_wait_ratio` −0.56 / −0.63, `log_exp_max_wait` −0.61 / −0.17, `wait_mech_bio_clock` −0.00 / −0.84, `wait_mech_human_recruit` −0.28 / −1.07 (P = 0.054), `wait_mech_phys_equip_queue` +1.02 / −0.04, `regulatory_restriction` +0.09 / −0.93. **None** is significant in core. All-venue gives one marginal result (human recruitment). There is no SciNet waiting construct that produces the predicted gradient in a clean universe.

---

## 4. Design A: ClinicalTrials.gov condition-level waiting clocks × PubMed composition (100% non-LLM)

Scripts: `05_fetch_ctgov_mesh.py`, `08_build_ctgov_condition_clocks.py`, `09_select_conditions.py`, `10b_fetch_pubmed_timeline.py`, `15_design_a_ctgov_pubmed_did.py`.
Outputs: `ctgov_condition_clocks_pre2019.csv` (424 MeSH descriptors), `ctgov_selected_conditions.csv` (92), `pubmed_condition_year_counts.csv`, `designA_results.csv`, `designA_panel.csv`, `designA_tercile_composition.csv`.

**Treatment.** For every MeSH condition descriptor (CT.gov `conditionBrowseModule` meshes + ancestors for 159,297 interventional trials started 2015–2021, pulled live), the Kaplan–Meier median start-to-primary-completion time among **2015–2018 start cohorts only** (strictly pre-AI; 66,352 eligible trials, 57,440 actual primary completions). Ongoing trials are censored at Oct 2025; terminated and withdrawn trials are excluded. KM median, completed-trial median and P(no primary completion by 730 d) correlate at r ≥ 0.97.

**Condition set.** 92 descriptors with ≥ 150 trials that are mostly assigned directly (leaf share ≥ 0.3). Nesting is resolved by keeping the larger unit unless the child covers ≥ 50% of the parent's trials, and 19 non-disease descriptors (behaviours, symptoms) are excluded. These rules were set before seeing any outcome. KM medians range from 245 d (influenza) to 2,099 d (ALL); oncology is 21 of the long-clock descriptors.

**Outcomes** (PubMed `"<term>"[mh]`, 2016–2025): log shares within condition of (a) Open-8 open-DB papers, (b) `retrospective[tiab]`, (c) RCT [pt], (d) `prospective[tiab]`, plus the retro/RCT and open8/RCT ratios and log volume. Pooled DiD = mean(2022–25) − mean(2016–21). Event study ref = 2021. HC3; one obs per condition.

Data notes. 92 × 5 series × 10 years from the PubMed timeline. `"Depressive Disorder, Major"` was renamed in current MeSH and is queried as `"Major Depressive Disorder"[mh]`. MeSH-indexed condition volume *falls* from 2022 to 2025 (516 k → 425 k summed), an indexing lag, so only within-condition ratio outcomes are interpretable. The treatment is strongly collinear with oncology (corr(z_clock, oncology) = 0.78; 22 oncology descriptors), so every spec is also shown with an oncology × post control and excluding oncology.

**Raw composition by clock tercile (% of condition-MeSH papers mentioning an Open-8 resource):**

| Tercile (KM median) | 2016 | 2019 | 2021 | 2022 | 2025 | 2016→21 | 2021→25 |
|---|---|---|---|---|---|---|---|
| short (245–698 d, n = 31) | 0.67 | 0.79 | 1.04 | 1.48 | 5.14 | 1.6× | 4.9× |
| mid (700–1,002 d, n = 30) | 0.33 | 0.53 | 0.55 | 0.89 | 3.61 | 1.7× | 6.6× |
| long (1,035–2,099 d, n = 31) | 0.07 | 0.17 | 0.27 | 0.41 | 1.56 | 3.9× | 5.8× |

The open-DB share explodes after 2022 in **every** tercile. In levels it is *highest* in short-clock conditions (cardiometabolic and lifestyle conditions are where NHANES, UK Biobank and CHARLS have outcomes). The retrospective share rises everywhere (short 6.8 → 9.7%, long 8.8 → 12.5%) and the RCT share is flat.

**Pooled DiD, mean(2022–25) − mean(2016–21), ×100 log points per SD of log clock (HC3, n = 92):**

| Outcome | all | + onc×post | non-oncology (n = 70) | + onc + own pre-trend | **detrended** (+ onc) |
|---|---|---|---|---|---|
| log open-DB share | +8.6 (0.089) | +12.4 (0.12) | +15.4 (0.056) | +7.6 (0.38) | **−28.2 (0.066)** |
| log open8/RCT | +6.6 (0.21) | +12.4 (0.14) | +13.7 (0.11) | +8.2 (0.38) | −29.4 (0.075) |
| log retrospective share | −1.8 (0.15) | −1.4 (0.52) | −1.7 (0.46) | +2.0 (0.31) | +7.2 (0.009) |
| log retro/RCT | −3.8 (0.13) | −1.4 (0.72) | −3.4 (0.41) | +1.5 (0.69) | +6.1 (0.23) |
| log RCT share | +2.0 (0.29) | −0.0 (0.99) | +1.7 (0.56) | −0.2 (0.95) | +1.1 (0.78) |
| log prospective share | −1.2 (0.35) | −4.3 (0.066) | −5.0 (0.049) | −3.2 (0.18) | −0.2 (0.94) |
| log volume | +0.0 (0.98) | +1.3 (0.70) | +1.9 (0.59) | −0.5 (0.78) | −1.5 (0.53) |

The alternative treatment z(P[no primary completion by 730 d]) gives the same pattern (open share +14.2, P = 0.08 with onc; RCT share +0.1, P = 0.98).

**PPML panel** (count ~ z × post + condition FE + year FE + onc × post, offset log(all), clustered by condition; coefficient = log change per SD):

| Series | FE only | **+ condition linear trends** |
|---|---|---|
| Open-8 | **+0.226 [+0.04, +0.41] P = 0.015** | **+0.038 (P = 0.68)** |
| retrospective | +0.006 (0.81) | +0.041 (0.086) |
| RCT | −0.027 (0.65) | +0.037 (0.33) |
| prospective | −0.018 (0.33) | −0.003 (0.93) |

**PPML event study, Open-8 (ref 2021):** 2016 **−0.41 (P < 0.001)**, 2017 −0.39 (< 0.001), 2018 −0.30 (< 0.001), 2019 −0.09 (0.21), 2020 +0.01 (0.91), 2022 +0.09 (0.10), 2023 +0.14 (0.09), 2024 +0.03 (0.71), 2025 +0.08 (0.45). The OLS event study on the log share looks the same: 2016 −34.6 (P = 0.001), 2017 −23.0 (0.002), 2022 +9.0 (0.045), 2023 +1.7, 2024 −5.2, 2025 +10.2 (all n.s.).

**Verdict on Design A.** It is the cleanest non-LLM, pre-determined, continuous waiting-clock treatment we have, and it **does not show a post-2022 dose-response**. The only "positive" estimate (PPML FE-only +0.23) is a catch-up **pre-trend**: long-clock conditions (mostly oncology) were already gaining open-DB share much faster during 2016–2019, from tiny bases. Their relative gain stops by 2019, before any LLM. With condition trends the post coefficient is +0.04 (P = 0.68), and detrended OLS is *negative*. RCT shares do not fall more where trials are slower. A referee would read this as a well-identified **null**: the post-2022 open-database boom is roughly **uniform across conditions with very different empirical trial clocks**. That is consistent with a supply-side shock to secondary-paper production (AI, paper mills, new data releases), but **not** with the specific prediction that the shift scales with the length of the primary waiting clock.

Limitations: the condition-level clock is an *interventional* trial clock. Observational primary studies (cohorts) have different clocks, and open-DB coverage of conditions (which conditions NHANES, UK Biobank or GBD can study) is a strong unmeasured moderator that is plausibly correlated with the clock (it is lower for cancers).

---

## 5. Design B: arXiv quarterly break (2019Q1–2025Q4)

Script: `07_fetch_arxiv_quarterly.py`, `16_arxiv_quarterly_break.py`. Output: `arxiv_trend_breaks.csv`, `data_arxiv/arxiv_quarterly.jsonl`.
(The monthly design was replaced by quarterly bins because the arXiv API needs ≥ 3 s between calls and the IP was shared. 12 categories × 28 quarters; `cat:` includes cross-lists.)

Each category's log count is compared with its own linear trend over 2019Q1–2022Q3. Deviations are in log points ×100 (annual mean of quarters):

| Category | Group | Pre-trend %/yr | Dev 2023 | Dev 2024 | Dev 2025 | n 2019 → 2022 → 2025 |
|---|---|---|---|---|---|---|
| cs.CL | digital | +17.7 | +19.5 | **+48.4** | **+44.7** | 5,393 → 8,971 → 23,767 |
| cs.LG | digital | +13.5 | −4.9 | +0.3 | +1.8 | 19,293 → 28,723 → 46,033 |
| econ.GN | digital | +26.1 | −36.4 | −48.1 | −41.1 | 360 → 719 → 1,372 |
| hep-th | theory | +2.2 | −1.4 | +2.9 | +5.6 | 6,848 → 7,167 → 8,173 |
| gr-qc | theory | +5.5 | −1.1 | −2.2 | +2.0 | |
| math.AG | theory | +0.4 | +7.6 | +11.8 | +20.4 | |
| hep-ex | experimental | +6.9 | −16.6 | −17.7 | −13.5 | 2,656 → 3,289 → 3,409 |
| nucl-ex | experimental | −0.1 | −2.4 | −7.0 | +8.5 | |
| physics.ins-det | experimental | +2.9 | −13.0 | −15.6 | −2.2 | |
| cond-mat.mtrl-sci | experimental | +5.2 | −3.1 | −1.4 | +8.4 | |
| astro-ph.GA | observational (archival surveys) | +1.2 | +4.8 | +9.7 | +20.5 | |
| q-bio.PE | bio | +1.7 | −21.3 | −20.2 | −12.0 | |

Group means of the deviation: experimental −8.8 / −10.4 / +0.3 (2023/24/25); theory +1.7 / +4.2 / +9.3; digital −7.3 / +0.2 / +1.8.
DiD (log count, category FE + quarter FE + category-specific trends, clustered by category): experimental/observational × post vs theory **−6.6 (P = 0.23, 8 clusters)**; vs digital −4.2 (P = 0.77).

**Verdict on Design B.** It is directionally suggestive (experimental categories fall about 10 log points below trend in 2023–24 while theory sits slightly above trend) but **not significant**, and with 8–12 clusters even a correct p-value would need a wild bootstrap. It is also unstable (experimental is back on trend in 2025) and identification is weak:
- cs.CL's break is topic demand (LLMs *are* its subject), not production speed.
- econ.GN collapses below an explosive pre-trend.
- astro-ph.GA (archival-survey reuse) rising fits the existing-data story, but one category is an anecdote.
- `cat:` counts include cross-lists, which have themselves been growing.

A *Nature*/*PNAS* referee would not accept this as causal evidence. At most it belongs in an SI figure.

---

## 6. Honest causal-architecture verdict

Scores are 1–5 (5 = best). "Strength" means how strongly the *numbers support the paper's hypothesis*, not statistical precision.

| # | Design | (i) Identification credibility to an NHB/Nature/PNAS referee | (ii) Empirical support for the hypothesis | Result |
|---|---|---|---|---|
| 1 | **Balanced continuously publishing journals** (7,802 journals; no new venues) | **4** (closes the indexing channel by construction; transparent; weak point is a time-invariant topic exposure built on SciNet) | **1** (null or *positive*) | post − pre +0.66 (P = 0.035, wrong sign); 2024→25 +0.00; subfield re-agg +1.07 (P = 0.001) |
| 2 | **Design A: CT.gov empirical trial clocks × PubMed composition** (92 conditions, 100% non-LLM, pre-determined) | **4** (clean continuous treatment, within-condition shares, testable pre-trends; weak points are oncology collinearity and open-DB coverage by condition) | **1** (null; the positive FE result is a 2016–19 pre-trend) | PPML open-DB +0.23 (P = 0.015) → +0.04 (P = 0.68) with trends; RCT share null |
| 3 | **CWTS-core event study vs clean 2015–19 baseline** | **3.5** (stable universe; FE + detrending; COVID shock identified; but SciNet treatment, 317 units, field-FE power ≈ 2.2) | **1** (null; rejects all-venue magnitude) | post − pre −0.25 (P = 0.57); 2024–25 − pre +0.34; CI excludes −2.3 |
| 4 | **COVID lab-closure shock in CWTS-core** (side finding) | 3 | n/a (a real effect, but not about AI) | 2019→20 −1.7 to −2.2 (P ≤ 0.013 ex-Health); covid − pre −1.05 (P = 0.034); no rebound |
| 5 | **All-venue OpenAlex gradient** (paper's current principal) | **1** (driven by non-core indexing; exposure correlated −0.62 with non-core share; shift-share control halves it) | 3 at face value → **1** after forensics | −2.30 → −1.09 (P = 0.049) with shift-share; null with field FE; 78% of 2024→25 increase is non-core |
| 6 | **arXiv quarterly break** | **1.5** (12 categories, topic-demand confound, cross-lists) | 2 (right direction, n.s., unstable) | experimental vs theory −6.6 (P = 0.23) |
| 7 | **SciNet `log_wait` and alternative LLM clocks** | **1** (LLM-generated, measures within-task idle time, confounded with data-rich epidemiology) | 1 | all null in core; tenfold compressed vs empirical trial clocks |

**Is a causal paper viable?** No, not as a cross-science causal claim. The data force the following framing.

1. **Drop or demote the OpenAlex physical-deployment gradient as reallocation evidence.** In the two universes that a referee would consider clean (CWTS-core and balanced journals), the post-2022 gradient is null and its CIs exclude the all-venue magnitude. The all-venue slope is best described as *"OpenAlex's 2023–25 indexing expansion, which disproportionately added non-core humanities and social-science venues."* Reporting it as a finding, even with caveats, invites a desk-level objection. If it is kept, the honest sentence is that it does **not** survive a balanced-venue panel.
2. **The empirical core of the paper is the biomedical open-database surge.** It is real and large: open-DB share ×5–7 in every clock tercile from 2021 to 2025, Kobak markers 10.8×, crowding and citation erosion. But Design A shows this surge is **not graded by the empirical primary-study waiting clock across conditions**. That is evidence *against* the specific "waiting-clock asymmetry → reallocation" mechanism as the dominant driver, and *for* a broad supply shock in secondary-paper production (LLM-assisted analysis and writing, paper mills, MR/NHANES templates, data releases), within which waiting clocks may matter at the margin.
3. **Honest framing options:**
   - (a) **Descriptive + bounded mechanism**: "AI-era growth concentrates in reusable digital assets; waiting clocks are long and unchanged; direct dose–response tests across clinical conditions and venues are null." This is publishable in *PLOS Biology*, *QSS* or *Research Policy*, and possibly *NHB* as an Analysis article with a descriptive title.
   - (b) **Move to within-researcher identification** (author-level LLM adoption → switch from primary to secondary designs, e.g. via OpenAlex author IDs plus Kobak markers), which is the only design here with a plausible path to causal language. This is not attempted in this agent's scope.
   - (c) Keep the theory as an explicit *framework* whose cross-sectional prediction (shift ∝ waiting clock) was **tested and not supported**. That is an informative null an NHB editor may value more than a fragile positive.
4. **Things the paper must not claim:** that physical-deployment fields lost share because of AI; that SciNet `log_wait` measures waiting; that 2024–25 marks an "AI inflection" in OpenAlex.

**Reproducibility.** Each numbered script runs standalone from this folder with `.venv/bin/python`:
- `01`, `02`, `11`, `12`, `13`, `06`, `14`, `15`, `15b`, `16`, `17` read only local files.
- `03`, `04` call OpenAlex (≈ 230 requests in total).
- `05` calls CT.gov (≈ 160 pages).
- `10b` calls the PubMed web timeline (460 pages).
- `07` calls the arXiv API (336 calls).
- Raw API caches are in `data_oa/`, `data_ctgov/`, `data_pubmed/` and `data_arxiv/`. Superseded fetchers (`10_fetch_pubmed_conditions.py`, `07_fetch_arxiv_monthly.py`) were abandoned because of shared-IP rate limits and are kept only for transparency.
