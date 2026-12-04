"""
Build the three monochrome QSS tables (LaTeX booktabs, black text only, no shading) from the frozen outputs.

  Table 1  Data sources, snapshot dates, query strings and corpus flags      -> tables/table1_data_sources.tex
  Table 2  The Five-Trap Stress Test (19 diagnostics, renumbered T1-T5)     -> tables/table2_stress_test.tex
  Table 3  Estimand ladder across six OpenAlex universes (HC3, field-clustered) -> tables/table3_estimand_ladder.tex

Run:  python manuscript/build_tables.py
"""
import os

import pandas as pd

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.abspath(os.path.join(HERE, ".."))
OUT6 = os.path.join(REPO, "analysis", "02_five_trap_audit", "out")
TAB = os.path.join(HERE, "tables")
os.makedirs(TAB, exist_ok=True)
M = "$-$"


def num(x, nd=2, sign=True):
    s = f"{abs(x):.{nd}f}"
    if x < 0 and float(s) != 0:
        return M + s
    return ("+" + s) if (sign and x > 0) else s


def ci(lo, hi, nd=2):
    return f"[{num(lo, nd)}, {num(hi, nd)}]"


def pval(p):
    if p < 0.001:
        return "$<$0.001"
    return f"{p:.3f}"


def tex_escape(s):
    return (s.replace("&", "\\&").replace("%", "\\%").replace("_", "\\_").replace("#", "\\#"))


def topstack(first, second, align="l"):
    return rf"\begin{{tabular}}[t]{{@{{}}{align}@{{}}}}{first}\\{{{second}}}\end{{tabular}}"


# =============================================================== Table 1
T1_ROWS = [
    ("OpenAlex subfield panel (all venues)", "2 Dec 2026",
     "Articles, preprints and conference papers by primary topic, 2015--26",
     "Core corpus (API default), pulled works excluded",
     "318 subfields; 8.25\\,M works in 2025", "T1"),
    ("OpenAlex CWTS-core articles", "2 Dec 2026",
     "Articles in sources with the CWTS-core flag, 2015--25",
     "Core corpus; pulled works excluded", "315 subfields; 3.36\\,M works in 2025", "T1"),
    ("OpenAlex balanced journal panel", "3--4 Dec 2026",
     "Annual source counts, at least 50 works every year in 2015--25, with baseline volume ratios within a factor of three",
     "Source endpoint scope", "7,802 journals; 2.52\\,M works in 2025", "T1"),
    ("OpenAlex OQL exports", "4 Dec 2026",
     "Works by topic, repositories (2015--25) and other non-journal venues (2022 and 2025)",
     "Core corpus; other-venue query text unavailable", "48,175 topic-year rows (repositories)", "T1"),
    ("OpenAlex yearly totals", "4 Dec 2026",
     "Articles, preprints and conference papers by year, 2015--26; separate source-type counts",
     "Core corpus, pulled excluded; and all corpora with pulled works included", "12 years; 6 labels in the source-type export", "T1, T2"),
    ("OpenAlex concept counts", "4 Dec 2026",
     "Titles and abstracts of articles and reviews, five dataset terms and `delve', 2016--25",
     "Core corpus", "6 series $\\times$ 10 years", "T1"),
    ("PubMed (E-utilities)", "4 Dec 2026",
     "Trial searches and tags, MEDLINE and term counts. Annual by publication and entry dates (2016--25); monthly by entry (Jan 2024--Nov 2026)",
     "Full PubMed; MEDLINE subset flagged", "Yearly and monthly counts", "T1, T3"),
    ("PubMed editorial histories", "2 Dec 2026",
     "Receipt, acceptance and PubMed entry dates, publication years 2016--26",
     "28 journals, sampled by journal and year", "48,458 sampled; 45,400 eligible", "T4, T5"),
    ("ClinicalTrials.gov", "2 Dec 2026",
     "Time from trial start (2015--25) to primary completion",
     "Withdrawn studies excluded; ongoing studies censored at the snapshot", "279,219 raw; 241,064 valid nonwithdrawn; 195,531 in KM", "T4, T5"),
    ("AEA RCT Registry", "2 Dec 2026",
     "Registered economics trials with start and end dates (field and digital interventions)",
     "Completed records with both dates", "549 records", "T4"),
    ("SciNet task database", "v1.10.0 (2026)",
     "Physical-deployment score, log waiting score and model waiting hours",
     "LLM-generated task descriptions, hours-weighted", "318 subfields", "T1, T4"),
]


def table1():
    head = r"""\begin{landscape}
\noindent\begin{minipage}{\linewidth}
\setstretch{1}
\captionsetup{hypcap=false}
\captionof{table}{Data sources, extraction dates and coverage rules. The final column identifies the measurement comparisons that use each source.}
\label{tab:data}
\footnotesize
\setlength{\tabcolsep}{4.5pt}
\renewcommand{\arraystretch}{1.14}
\begin{tabularx}{\linewidth}{@{}L{3.0cm}L{1.8cm}YL{3.8cm}L{3.2cm}l@{}}
\toprule
Source & Snapshot & Query or filter & Corpus and flags & Unit and size & Traps \\
\midrule
"""
    body = []
    for index, (name, date, query, flags, size, traps) in enumerate(T1_ROWS):
        date = date.replace(" Dec 2026", " Dec")
        body.append(" & ".join((name, date, query, flags, size, traps)) + r" \\")
        if index < len(T1_ROWS) - 1:
            gap = 4 if index in (5, 7, 8, 9) else 2
            body.append(rf"\addlinespace[{gap}pt]")
    foot = r"""
\bottomrule
\end{tabularx}
\par\vspace{5pt}
{\footnotesize\raggedright\noindent\textit{Note.} Extraction dates are in December 2026 unless otherwise stated. KM denotes Kaplan--Meier; OQL denotes OpenAlex Query Language. Section 2.6 and Supplementary Section S8 give query details. The 195,531 Kaplan--Meier observations include 151,760 primary completions and 43,771 eligible ongoing trials. Of the eligible editorial histories, 40,099 have a receipt date and 40,937 have an acceptance date. The 222,170 observed intervals include trial completion, results posting, economics trials and editorial review; one record can supply more than one interval type.\par}
\end{minipage}
\end{landscape}
"""
    open(f"{TAB}/table1_data_sources.tex", "w").write(head + "\n".join(body) + foot)


# =============================================================== Table 2
def scorecard_tex(value):
    import re

    value = tex_escape(value).replace("|", "$|$").replace(">=", r"$\geq$").replace("<", "$<$")
    value = re.sub(r"(?<!\w)-(\d)", r"$-$\1", value)
    return re.sub(r"(?<=\w)-(?=\d)", "--", value)


def table2():
    sc = pd.read_csv(f"{OUT6}/five_trap_scorecard.csv")
    counts = sc.verdict_short.value_counts()
    assert len(sc) == 19 and counts.to_dict() == {"FAIL": 16, "PASS": 3}
    headings = {
        "T1": "Venue coverage and composition",
        "T2": "OpenAlex counting rules",
        "T3": "Agreement with PubMed trial tags",
        "T4": "Waiting scores and trial durations",
        "T5": "Incomplete follow-up and delayed indexing",
    }
    lines = []
    cur = None
    for row in sc.itertuples():
        if row.trap_id != cur:
            if row.trap_id == "T4":
                lines.append(r"\pagebreak[4]")
            lines.append(r"\addlinespace[7pt]")
            lines.append(r"\multicolumn{6}{@{}l@{}}{\textbf{" + row.trap_id + ". " + headings[row.trap_id] + r"}}\\*[4pt]")
            cur = row.trap_id
        else:
            lines.append(r"\addlinespace[2pt]")
        case = row.case if row.role == "case" else f"{row.case} ({row.role})"
        diagnostic, value, threshold = row.diagnostic, row.value, row.threshold
        if row.diagnostic_id == "D1a":
            value = topstack("All venues " + scorecard_tex(value.split(" vs ")[0]), "Balanced " + scorecard_tex(value.split(" vs ")[1]), "l")
        elif row.diagnostic_id == "D2a":
            value = topstack(r"Core, exclude pulled +16.7\%", r"All, include pulled +11.3\%", "l")
        elif row.diagnostic_id == "D1d" and "Delve" in case:
            value = topstack("OpenAlex 0.49; PubMed 0.53", r"Relative gap $-$9.0\%", "l")
        elif row.diagnostic_id == "D3a":
            value = topstack("2016 0.24; 2022 0.31", "2025 0.35", "l")
        else:
            value = scorecard_tex(value)
        if row.diagnostic_id in ("D1d", "D1e"):
            threshold = "Absolute relative difference in multiplier < 15%"
        if row.diagnostic_id == "D4b":
            diagnostic = "Elasticity of model days on registry days"
            threshold = "Entire 95% interval within [0.5, 2]"
        if row.diagnostic_id == "D5c":
            diagnostic = "Share of sampled records visible"
            threshold = "At least 95% by both 6 and 12 months"
        cells = [*map(scorecard_tex, (row.diagnostic_id, diagnostic, case, threshold)), value, row.verdict_short.title()]
        lines.append(" & ".join(cells) + r" \\")
    head = r"""\begin{landscape}\singlespacing
\footnotesize
\setlength{\tabcolsep}{4.5pt}
\renewcommand{\arraystretch}{1.10}
\setlength{\LTleft}{0pt}
\setlength{\LTright}{0pt}
\setlength{\LTcapwidth}{\linewidth}
\setlength{\TableBodyWidth}{\dimexpr\linewidth-10\tabcolsep\relax}
\begin{longtable}{@{}L{.055\TableBodyWidth}L{.220\TableBodyWidth}L{.205\TableBodyWidth}L{.190\TableBodyWidth}L{.225\TableBodyWidth}L{.105\TableBodyWidth}@{}}
\caption{Five-Trap Stress Test. Each row compares one observed result with a stated threshold. The 19 rows apply 15 scored diagnostics to different cases or aspects of the same measure.}\label{tab:stress}\\
\toprule
ID & Diagnostic & Case & Threshold & Observed & Verdict \\
\midrule
\endfirsthead
\multicolumn{6}{@{}l@{}}{\textit{Table \thetable, continued}}\\
\toprule
ID & Diagnostic & Case & Threshold & Observed & Verdict \\
\midrule
\endhead
\bottomrule
\endfoot
\bottomrule
\multicolumn{6}{@{}p{\linewidth}@{}}{\vspace{5pt}\raggedright\footnotesize\textit{Note.} Sixteen evaluations missed their thresholds and three met them. D3a and D3b test the level and change of trial-query recall. D2b records the snapshot and settings and is unscored. KM denotes Kaplan--Meier. Slopes are in percentage points per year per standard deviation. The relative difference in multipliers is the OpenAlex multiplier divided by the PubMed multiplier, minus one.}\\
\endlastfoot
"""
    foot = r"""
\end{longtable}
\end{landscape}
"""
    open(f"{TAB}/table2_stress_test.tex", "w").write(head + "\n".join(lines) + foot)


# =============================================================== Table 3
def pair(first, second):
    return topstack(first, second, "r")


def table3():
    lad = pd.read_csv(f"{OUT6}/estimand_ladder.csv").query("fe == 'domain'")
    cl = pd.read_csv(f"{OUT6}/estimand_ladder_clustered.csv")
    names = {"1": "1. All venues", "2": "2. All venues excluding repositories", "3": "3. Large journals ($>$1,000 works)",
             "4": "4. CWTS-core articles", "5": "5. Balanced 2015--22, exits allowed",
             "6": "6. Balanced, survival to 2025 (7,802 journals)"}
    rows = []
    names.update({"2": "2. Excl. repositories", "3": "3. Large journals", "5": "5. Balanced 2015--22",
                  "6": "6. Balanced to 2025"})
    for u in "123456":
        d = lad[lad.universe.str.startswith(u)].set_index("spec")
        pr = d.loc[[s_ for s_ in d.index if s_.startswith("principal")][0]]
        se_hc3 = (pr.hi - pr.lo) / (2 * 1.959964)
        c = cl[cl.universe.str.startswith(u) & (cl.spec == "principal")]
        fld = pair(f"{c.se_field_cluster.iloc[0]:.2f}", f"({pval(c.p_field_cluster.iloc[0])})")
        pp, g25, plc = d.loc["post-pre"], d.loc["2024->25"], d.loc["pre placebo 2015-19"]
        rows.append(" & ".join([
            names[u] + f" ({pr.works_2025 / 1e6:.2f})", pair(num(pr.b), ci(pr.lo, pr.hi)), pair(f"{se_hc3:.2f}", f"({pval(pr.p)})"), fld,
            num(pp.b), num(g25.b), pair(num(plc.b), f"({pval(plc.p)})")]) + r" \\")
    head = r"""\begin{table}[!tbp]
\centering
\begin{minipage}{\linewidth}
\singlespacing
\caption{Growth and reliance on physical work across six sets of OpenAlex records. The main model estimates 2022--25 annual log growth after adjusting for earlier growth and broad scientific domains. Slopes give the change in annual growth associated with a one-standard-deviation higher physical-deployment score.}
\label{tab:ladder}
\footnotesize
\setlength{\tabcolsep}{4.5pt}
\renewcommand{\arraystretch}{1.12}
\begin{tabularx}{\linewidth}{@{}YR{85pt}R{47pt}R{52pt}R{45pt}R{42pt}R{57pt}@{}}
\toprule
 & \multicolumn{3}{c}{\shortstack{2022--25 growth, adjusted for\\earlier growth}} & \multicolumn{3}{c}{Other time contrasts} \\
\cmidrule(lr){2-4}\cmidrule(lr){5-7}
Record set (2025 works, millions) & Slope [95\% CI] & \shortstack{HC3\\SE / $P$} & \shortstack{Field\\SE / $P$} & \shortstack{Post\\minus pre} & 2024--25 & \shortstack{2015--19\\placebo} \\
\midrule
"""
    foot = r"""
\bottomrule
\end{tabularx}
\par\vspace{5pt}
{\footnotesize\raggedright\noindent\textit{Note.} Each sample includes 314--318 subfields with at least 20 records in every year. Bracketed intervals use heteroskedasticity-robust HC3 standard errors. Field-clustered standard errors use 34 clusters, with $P$ values calculated from the standard normal distribution. Placebo $P$ values use HC3. The pre, pandemic and post windows are 2015--19, 2019--22 and 2022--25.\par}
\end{minipage}
\end{table}
"""
    open(f"{TAB}/table3_estimand_ladder.tex", "w").write(head + "\n\\addlinespace[4pt]\n".join(rows) + foot)


table1()
table2()
table3()
print("tables written to", TAB)
for f in sorted(os.listdir(TAB)):
    print(" ", f)
