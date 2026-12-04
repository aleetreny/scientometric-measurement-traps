"""PubMed condition-by-period design counts for 92 MeSH conditions, 2-year bins 2016-17 ... 2024-25 (shared-IP NCBI rate limits forced bins)."""
import pandas as pd, json, sys
from pubmed_client import count
Q_OPEN8 = ('("NHANES"[tiab] OR "National Health and Nutrition Examination Survey"[tiab] OR "MIMIC-III"[tiab] OR "MIMIC-IV"[tiab] '
           'OR "Global Burden of Disease"[tiab] OR "eICU"[tiab] OR "FAERS"[tiab] OR "FDA Adverse Event Reporting System"[tiab] '
           'OR "CHARLS"[tiab] OR "China Health and Retirement Longitudinal Study"[tiab] OR "UK Biobank"[tiab] '
           'OR "Mendelian randomization"[tiab] OR "Mendelian randomisation"[tiab])')
SERIES = {"all": "", "rct": ' AND "Randomized Controlled Trial"[pt]', "open8": f" AND {Q_OPEN8}",
          "retro": ' AND "retrospective"[tiab]', "prosp": ' AND "prospective"[tiab]'}
S = pd.read_csv("ctgov_selected_conditions.csv")
rows = []
for i, term in enumerate(S.term):
    for y in [2016, 2018, 2020, 2022, 2024]:
        for k, q in SERIES.items():
            n = count(f'"{term}"[mh] AND {y}:{y+1}[dp]{q}')
            rows.append(dict(term=term, year=y, series=k, n=n))
    print(i, term, flush=True)
    pd.DataFrame(rows).to_csv("pubmed_condition_year_counts.csv", index=False)
print("done")
