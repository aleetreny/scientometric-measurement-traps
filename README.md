# Five measurement traps that can manufacture an AI era in bibliometric data

Replication package for the *Quantitative Science Studies* manuscript (Zenodo DOI: https://doi.org/10.5281/zenodo.24844258). The frozen analysis produces 19 evaluations of 15 scored diagnostics and the unscored D2b checklist. The scorecard is in [five_trap_scorecard.csv](analysis/02_five_trap_audit/out/five_trap_scorecard.csv).

## Offline replay

Use Python 3.11.16 and install the pinned packages in a virtual environment. The installation step can use a local wheelhouse. With the dependencies and a TeX Live installation available, replay reads inputs from this checkout and works offline. Run from the repository root.

```sh
python -m pip install -r requirements.txt
shasum -a 256 -c manuscript/snapshot_checksums_sha256.txt
export OFFLINE_REPLAY=1
export OPENBLAS_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1
python analysis/01_balanced_panel/13_balanced_journal_panel.py
python analysis/01_balanced_panel/08_build_ctgov_condition_clocks.py
python analysis/01_balanced_panel/14_scinet_vs_ctgov_clinical_clock.py
for n in 02 02b 02c 03 04 05 06 08 09 10; do
  python analysis/02_five_trap_audit/scripts/"${n}"_*.py || exit
done
python manuscript/build_tables.py
python manuscript/build_si.py
python manuscript/tools/tex_to_md.py
for n in 1 2 3 4 5 6; do
  python "figures/scripts/build_fig${n}_final.py" || exit
done
(
  cd manuscript || exit
  for document in manuscript_qss Supplementary_Information_QSS; do
    for pass in 1 2 3; do
      pdflatex -halt-on-error -interaction=nonstopmode "$document.tex" || exit
    done
  done
)
shasum -a 256 -c manuscript/snapshot_checksums_sha256.txt
```

Script 03 replays the frozen PubMed count requests. A missing query raises an error by default. Setting `OFFLINE_REPLAY=0` permits explicit live acquisition into a separate cache. The programs named `fetch_*.py` under `data/inputs/manuscript_data` are acquisition utilities and write into an ignored local `acquisition/` folder. Figures use the local Helvetica or Arial font when available and a bundled fallback otherwise.

## Frozen inputs and scope

| Files | Provenance |
|---|---|
| `openalex_318_subfields_panel_2015_2026.csv`, `openalex_318_cwts_core_journals.csv` | 2 December 2026 OpenAlex works extracts. The all-venue panel uses articles, preprints and conference papers. The core-journal panel uses `type:article` and `primary_location.source.is_core:true`. Both use the core corpus and the extraction defaults for pulled works and parts. |
| `sources_journals_compact.csv.gz` | 3–4 December OpenAlex `/sources` export of 29,667 journals with more than 1,000 lifetime works. One row per source, keeping the first duplicate if any, with 2015–25 annual source counts, top-topic ID/count pairs and the source metadata used by the balanced-panel builder. Source counts use the source endpoint's scope. |
| `openalex_topic_subfield_mapping.csv`, `scinet_318_subfields_features.csv`, `universes_6_subfield_panel.csv.gz` | SciNet v1.10.0 crosswalk and subfield exposures, and the six frozen subfield panels. Script 10 checks the six domain-FE estimates against script 02b before fitting the common-support contrasts. |
| `analysis/02_five_trap_audit/cache/` | OpenAlex 4 December 2026 topic/year exports and aggregates. The core and all-corpus totals use the same work-type filter, with pulled works excluded and included respectively. The component default applies to both. The source-type file is a separate core-only export. The other-venue export preserves the result rows and lacks archived exact query text. The PubMed JSONL preserves the 4 December E-utilities query strings and counts. |
| `data/inputs/02_peer_review_congestion/` | 2 December editorial-history sample of 28 journals, stratified by journal and year, and derived receipt/acceptance and SciNet comparisons. |
| `data/inputs/03_real_clocks/` | 2 December ClinicalTrials.gov and AEA registry extracts and derived clocks. The MeSH input retains condition and ancestor descriptors for registry records with valid start years 2015–18, keyed by NCT ID. The builder deduplicates each registration–descriptor pair. |
| Three analysis tables in the checksum manifest | Frozen yearly slopes, COVID forensics and shift-share tables used by the supplement. |

The [formatting and exhibit notes](docs/QSS_STYLE_AND_BLUEPRINT.md) describe the displayed estimands. A companion manuscript by the same author, *Hospital clinicians added template database studies without abandoning laboratory research*, examines who produced the 2022–25 growth in open-database biomedical papers and how their research portfolios changed. This study tests how measurement choices affect bibliometric results. The studies use some of the same public sources and search terms. They report distinct estimates, tables and figures. The companion's 92-condition analysis is outside this replication package.
