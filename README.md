# Five measurement traps that can manufacture an AI era in bibliometric data

Self-contained replication package, audit scripts, frozen OpenAlex/PubMed caches, figures, and manuscript files for **Paper 2** (target: *Quantitative Science Studies* → *PLOS Biology* Meta-Research → *Scientometrics*).


## Repository Structure

- `analysis/agent2_openalex_balanced/` — 7,802 balanced-journal panel (`balanced_journals_min50.csv`), core vs non-core decomposition, shift-share control, COVID forensics, and SciNet `log_wait` checks.
- `analysis/agent6_five_trap_audit/` — Exact additive gradient accounting, 72-specification curve, PubMed `[tiab]`/`[pt]` recall-drift & indexing-lag scripts, CT.gov Kaplan–Meier right-censoring, proxy validity, snapshot/corpus drift, and the 19-diagnostic **Five-Trap Stress Test** (`out/five_trap_scorecard.csv`).
- `data/inputs/` — Frozen, self-contained input tables (`clinical_trials.csv.gz`, `aea_trials.csv.gz`, `pubmed_histories.csv.gz`, `scinet_318_subfields_features.csv`, `openalex_318_subfields_panel_2015_2026.csv`, `openalex_318_cwts_core_journals.csv`, `pubmed_rct_pt_check.csv`).
- `figures/` — QSS publication-ready figures (`6.5 in` / `3.25 in`, ≥300 DPI).
- `manuscript/` — QSS manuscript, tables, supplementary information, and cover letter.
- `docs/` — QSS formatting and review guidelines.

## Companion Manuscript

A strictly separated behavioural/institutional companion manuscript (**Paper 1**, repository `clinician-database-boom`, targeting *Nature Human Behaviour*) examines who drove the post-2020 expansion of open-database biomedical studies using an individual-level longitudinal cohort. The two manuscripts share no tables, figures, or results and are disclosed to both editors.
