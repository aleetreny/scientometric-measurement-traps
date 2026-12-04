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


# =============================================================== Table 1
T1_ROWS = [
    ("OpenAlex subfield panel (all venues)", "2 Dec 2026",
     "Articles, preprints and conference papers, 2015--2026, by primary topic mapped to 318 SciNet subfields",
     "Core corpus (API default); pulled works excluded",
     "318 subfields; 8.25\\,M works in 2025", "T1"),
    ("OpenAlex CWTS-core articles", "2 Dec 2026",
     "\\texttt{type:article}, \\texttt{primary\\_location.\\allowbreak source.\\allowbreak is\\_core:true}, 2015--2025",
     "Core corpus; pulled works excluded", "315 subfields; 3.36\\,M works in 2025", "T1"),
    ("OpenAlex balanced journal panel", "3--4 Dec 2026",
     "Journal records (\\texttt{counts\\_by\\_year}); $\\geq$50 works in every year 2015--2025; 2019/2015 and 2022/2019 volume ratios within [1/3, 3]",
     "Source endpoint scope", "7,802 journals; 2.52\\,M works in 2025", "T1"),
    ("OpenAlex OQL exports", "4 Dec 2026",
     "Repository works by topic and year, 2015--2025; other non-journal venue works by topic, 2022 and 2025",
     "Core corpus; other-venue query text unavailable", "48,175 topic-year rows (repositories)", "T1"),
    ("OpenAlex yearly totals", "4 Dec 2026",
     "Articles, preprints and conference papers by year, 2015--2026; separate core-only export by source type",
     "Core corpus, pulled excluded; and all corpora with pulled works included", "12 years; 6 labels in the source-type export", "T1, T2"),
    ("OpenAlex concept counts", "4 Dec 2026",
     "Title-abstract counts of NHANES, Mendelian randomisation, Global Burden of Disease, FAERS, UK Biobank and `delve', article or review, 2016--2025",
     "Core corpus", "6 series $\\times$ 10 years", "T1"),
    ("PubMed (E-utilities)", "4 Dec 2026",
     "\\texttt{\"randomized controlled trial\"[pt]}; phrase \\texttt{[tiab]} filter; broad \\texttt{[tiab]} filter; \\texttt{medline[sb]}; dataset and `delve' \\texttt{[tiab]} counts; by \\texttt{[dp]} and \\texttt{[edat]}, 2016--2025, and monthly \\texttt{[edat]}, Jan 2024--Nov 2026",
     "Full PubMed; MEDLINE subset flagged", "Yearly and monthly counts", "T1, T3"),
    ("PubMed editorial histories", "2 Dec 2026",
     "Received, accepted and Entrez dates for articles in 28 journals, publication years 2016--2026",
     "Sampled within journal and year", "48,458 sampled; 45,400 eligible", "T4, T5"),
    ("ClinicalTrials.gov", "2 Dec 2026",
     "Registrations with a valid start date, 2015--2025 starts; start to primary completion",
     "Withdrawn studies excluded; ongoing studies censored at the snapshot", "279,219 raw; 241,064 valid nonwithdrawn; 195,531 in KM", "T4, T5"),
    ("AEA RCT Registry", "2 Dec 2026",
     "Registered economics trials with start and end dates (field and digital interventions)",
     "Completed records with both dates", "549 records", "T4"),
    ("SciNet task database", "v1.10.0 (2026)",
     "Subfield features \\texttt{physical\\_\\allowbreak deployment\\_\\allowbreak paper\\_hw}, \\texttt{log\\_wait\\_\\allowbreak paper\\_hw} and \\texttt{wait\\_hours\\_\\allowbreak paper\\_hw}",
     "LLM-generated task descriptions, hours-weighted", "318 subfields", "T1, T4"),
]


def table1():
    head = r"""\begin{landscape}\singlespacing
\centering
\captionsetup{hypcap=false}
\captionof{table}{Data sources, snapshot dates, queries and corpus flags.}
\label{tab:data}
\footnotesize
\renewcommand{\arraystretch}{1.05}
\begin{tabularx}{\linewidth}{@{}>{\raggedright\arraybackslash}p{3.0cm}>{\raggedright\arraybackslash}p{1.5cm}>{\raggedright\arraybackslash}X>{\raggedright\arraybackslash}p{4.0cm}>{\raggedright\arraybackslash}p{3.2cm}l@{}}
\toprule
Source & Snapshot & Query or filter & Corpus and flags & Unit and size & Traps \\
\midrule
"""
    body = "\n".join(" & ".join(r) + r" \\" for r in T1_ROWS)
    foot = r"""
\bottomrule
\end{tabularx}
\par\smallskip
\begin{minipage}{\linewidth}\footnotesize
\textit{Note.} Query strings for the PubMed filters are given in Section 2.6. All OpenAlex counts refer to frozen extracts with SHA-256 checksums and query text where available in the replication package. The 195,531 Kaplan--Meier observations include 151,760 actual primary completions and 43,771 eligible ongoing trials. Of the eligible editorial histories, 40,099 have a receipt date and 40,937 have an acceptance date.
\end{minipage}
\end{landscape}
"""
    open(f"{TAB}/table1_data_sources.tex", "w").write(head + body + foot)


# =============================================================== Table 2
def scorecard_tex(value):
    import re

    value = tex_escape(value).replace("|", "$|$").replace(">=", r"$\geq$").replace("<", "$<$")
    value = re.sub(r"(?<!\w)-(\d)", r"$-$\1", value)
    return re.sub(r"(?<=\w)-(?=\d)", "--", value)


def table2():
    sc = pd.read_csv(f"{OUT6}/five_trap_scorecard.csv")
    assert len(sc) == 19
    lines = []
    cur = None
    for _, row in sc.iterrows():
        if row.trap_id != cur:
            if row.trap_id == "T5":
                lines.append(r"\pagebreak[4]")
            elif cur is not None:
                lines.append(r"\addlinespace[3pt]")
            lines.append(r"\multicolumn{6}{@{}l}{\textit{" + row.trap_id + " " + row.trap + r"}} \\*")
            cur = row.trap_id
        verdict = row.verdict_short
        if row.role != "case":
            role = "control" if row.role == "negative control" else row.role
            verdict += f" ({role})"
        cells = [row.diagnostic_id, row.diagnostic, row.case, row.threshold, row.value, verdict]
        lines.append(" & ".join(map(scorecard_tex, cells)) + r" \\")
    counts = sc.verdict_short.value_counts()
    head = r"""\begin{landscape}\singlespacing
\footnotesize
\renewcommand{\arraystretch}{1.1}
\setlength{\LTcapwidth}{\linewidth}
\begin{longtable}{@{}l>{\raggedright\arraybackslash}p{4.8cm}>{\raggedright\arraybackslash}p{4.6cm}>{\raggedright\arraybackslash}p{4.0cm}>{\raggedright\arraybackslash}p{4.3cm}>{\raggedright\arraybackslash}p{2.2cm}@{}}
\caption{The Five-Trap Stress Test. 19 evaluations of 15 scored diagnostics, with explicitly specified thresholds.}\label{tab:stress}\\
\toprule
ID & Diagnostic & Case & Threshold & Observed & Verdict \\
\midrule
\endfirsthead
\multicolumn{6}{@{}l}{\textit{Table \thetable, continued}}\\
\toprule
ID & Diagnostic & Case & Threshold & Observed & Verdict \\
\midrule
\endhead
\bottomrule
\endfoot
"""
    foot = r"""
\end{longtable}
\vspace{-6pt}
\noindent\begin{minipage}{\linewidth}\footnotesize
\textit{Note.} """ + f"{counts.FAIL} evaluations fail and {counts.PASS} pass." + r""" D3a and D3b evaluate the level and drift of a single phrase-recall diagnostic. D2b is an unscored reporting checklist covering the snapshot date, corpus, pulled-work and component flags, and known upstream changes. KM, Kaplan--Meier.
\end{minipage}
\end{landscape}
"""
    open(f"{TAB}/table2_stress_test.tex", "w").write(head + "\n".join(lines) + foot)


# =============================================================== Table 3
def table3():
    lad = pd.read_csv(f"{OUT6}/estimand_ladder.csv").query("fe == 'domain'")
    cl = pd.read_csv(f"{OUT6}/estimand_ladder_clustered.csv")
    inf = pd.read_csv(f"{OUT6}/inference_field_clusters.csv")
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
        fld = f"{c.se_field_cluster.iloc[0]:.2f} ({pval(c.p_field_cluster.iloc[0])})" if len(c) else "n.a."
        pp, g25, plc = d.loc["post-pre"], d.loc["2024->25"], d.loc["pre placebo 2015-19"]
        rows.append(" & ".join([
            names[u] + f" ({pr.works_2025 / 1e6:.2f})", f"{num(pr.b)} {ci(pr.lo, pr.hi)}", f"{se_hc3:.2f} ({pval(pr.p)})", fld,
            num(pp.b), num(g25.b), f"{num(plc.b)} ({pval(plc.p)})"]) + r" \\")
    jl = inf[inf.spec.str.startswith("post-pre (journal")].iloc[0]
    head = r"""\begin{table}[tbp]
\centering
\caption{The same subfield-level specification estimated in six OpenAlex universes. Slope of growth on physical deployment (percentage points per year per standard deviation), domain fixed effects.}
\label{tab:ladder}
\footnotesize
\setlength{\tabcolsep}{1.5pt}
\begin{tabular}{@{}llllrrl@{}}
\toprule
 & \multicolumn{3}{c}{Principal, $g_{\mathrm{post}} \mid g_{\mathrm{pre}}, g_{\mathrm{covid}}$} & & & Pre placebo \\
\cmidrule(lr){2-4}
Universe (works 2025, M) & Slope [95\% CI] & SE HC3 ($P$) & SE field ($P$) & Post$-$pre & 2024--25 & 2015--19 ($P$) \\
\midrule
"""
    foot = r"""
\bottomrule
\end{tabular}
\par\smallskip
\begin{minipage}{\textwidth}\footnotesize
\textit{Note.} Estimates use the 314 to 318 subfields with at least 20 works in every year. $g$, annualised log growth (\%) over 2015--19 (pre), 2019--22 (covid) and 2022--25 (post). Intervals are marginal 95\% HC3 intervals. Field SEs use 34 SciNet fields and the reported field $P$ values use a normal reference. Placebo $P$ values use HC3. Universe 3 holds journals with more than 1,000 lifetime works; universe 5 is balanced on 2015--22 only and lets journals exit afterwards; universe 6 is the panel of 7,802 journals balanced through 2025. The balanced universes carry a negative pre-period placebo, so part of their positive post$-$pre contrast reverses a pre-trend; the principal specification conditions on $g_{\mathrm{pre}}$. With field fixed effects the balanced estimates fall to +0.27 and +0.28 (not significant) while the all-venue estimate stays negative ($-$1.91, $P$ = 0.022; Supplementary Table S3). The journal-level post$-$pre contrast on the balanced panel is """ + f"{num(jl.b)} (HC3 $P$ = {jl.p_hc3:.3f}; field-clustered $P$ = {jl.p_field_cluster:.3f})." + r"""
\end{minipage}
\end{table}
"""
    open(f"{TAB}/table3_estimand_ladder.tex", "w").write(head + "\n".join(rows) + foot)


table1()
table2()
table3()
print("tables written to", TAB)
for f in sorted(os.listdir(TAB)):
    print(" ", f)
