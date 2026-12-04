"""Trap 3 (query syntax) and Trap 4 (indexing lag) PubMed counts. Snapshot = run date (Dec 2026).
Outputs out/pubmed_trap_yearly.csv and out/pubmed_trap_monthly.csv (long format)."""
import os, sys, calendar
import pandas as pd
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from eutils import count

OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "out")
YEARS = range(2016, 2026)

RCT_TIAB = '"randomized controlled trial"[tiab] OR "randomised controlled trial"[tiab]'
RCT_PT = '"randomized controlled trial"[pt]'
RCT_BROAD = '((randomized[tiab] OR randomised[tiab] OR randomly[tiab]) AND (trial[tiab] OR trials[tiab]))'
SERIES = {
    "all": None,
    "journal_article_pt": '"journal article"[pt]',
    "medline_sb": 'medline[sb]',
    "rct_tiab": RCT_TIAB,
    "rct_pt": RCT_PT,
    "rct_tiab_and_pt": f'({RCT_TIAB}) AND {RCT_PT}',
    "rct_pt_not_tiab": f'{RCT_PT} NOT ({RCT_TIAB})',
    "rct_broad_tiab": RCT_BROAD,
    "rct_broad_and_pt": f'{RCT_BROAD} AND {RCT_PT}',
    "rct_broad_not_pt_medline": f'{RCT_BROAD} NOT {RCT_PT} AND medline[sb]',
    "double_blind_tiab": '"double-blind"[tiab] OR "double blind"[tiab]',
    "nhanes_tiab": 'NHANES[tiab] OR "National Health and Nutrition Examination Survey"[tiab]',
    "mr_tiab": '"Mendelian randomization"[tiab] OR "Mendelian randomisation"[tiab]',
    "gbd_tiab": '"Global Burden of Disease"[tiab]',
    "faers_tiab": 'FAERS[tiab] OR "Adverse Event Reporting System"[tiab]',
    "ukb_tiab": '"UK Biobank"[tiab]',
    "delve_tiab": 'delve[tiab] OR delves[tiab] OR delving[tiab]',
}
EDAT_SERIES = ["all", "rct_tiab", "rct_pt", "nhanes_tiab", "mr_tiab", "delve_tiab", "medline_sb"]


def q(series, yr_clause):
    s = SERIES[series]
    return yr_clause if s is None else f"({s}) AND {yr_clause}"


rows = []
for y in YEARS:
    for k in SERIES:
        rows.append(dict(series=k, year=y, datefield="dp", n=count(q(k, f"{y}[dp]"))))
    for k in EDAT_SERIES:
        rows.append(dict(series=k, year=y, datefield="edat", n=count(q(k, f'"{y}/01/01"[edat] : "{y}/12/31"[edat]'))))
    print("year", y, flush=True)
pd.DataFrame(rows).to_csv(os.path.join(OUT, "pubmed_trap_yearly.csv"), index=False)

# monthly [edat] Jan 2024 .. Nov 2026: completeness of indexer-assigned [pt] and of MEDLINE indexing for recent months
mrows = []
for y in (2024, 2025, 2026):
    for m in range(1, 13):
        if y == 2026 and m > 11:
            break
        last = calendar.monthrange(y, m)[1]
        clause = f'"{y}/{m:02d}/01"[edat] : "{y}/{m:02d}/{last}"[edat]'
        for k in ["all", "medline_sb", "rct_tiab", "rct_tiab_and_pt", "rct_broad_tiab", "rct_broad_and_pt"]:
            mrows.append(dict(series=k, ym=f"{y}-{m:02d}", n=count(q(k, clause))))
    print("monthly", y, flush=True)
pd.DataFrame(mrows).to_csv(os.path.join(OUT, "pubmed_trap_monthly.csv"), index=False)
print("done")
