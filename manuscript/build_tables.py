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
OUT6 = os.path.join(REPO, "analysis", "agent6_five_trap_audit", "out")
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
    ("OpenAlex balanced journal panel", "2 Dec 2026",
     "Journal records (\\texttt{counts\\_by\\_year}); $\\geq$50 works in every year 2015--2025; 2019/2015 and 2022/2019 volume ratios within [1/3, 3]",
     "Core corpus", "7,802 journals; 2.52\\,M works in 2025", "T1"),
    ("OpenAlex OQL exports", "4 Dec 2026",
     "Repository works by topic and year, 2015--2025; conference, book-series and unsourced works by topic, 2022 and 2025",
     "Core corpus; OQL text archived with each export", "48,175 topic-year rows (repositories)", "T1"),
    ("OpenAlex yearly totals", "4 Dec 2026",
     "Articles, preprints and conference papers by year and source type, 2015--2026",
     "Core corpus, pulled excluded; and all corpora with pulled works included", "12 years $\\times$ 6 source types", "T1, T2"),
    ("OpenAlex concept counts", "4 Dec 2026",
     "Title-abstract counts of NHANES, Mendelian randomisation, Global Burden of Disease, FAERS, UK Biobank and `delve', article or review, 2016--2025",
     "Core corpus", "6 series $\\times$ 10 years", "T1"),
    ("PubMed (E-utilities)", "4 Dec 2026",
     "\\texttt{\"randomized controlled trial\"[pt]}; phrase \\texttt{[tiab]} filter; broad \\texttt{[tiab]} filter; \\texttt{medline[sb]}; dataset and `delve' \\texttt{[tiab]} counts; by \\texttt{[dp]} and \\texttt{[edat]}, 2016--2025, and monthly \\texttt{[edat]}, Jan 2024--Nov 2026",
     "Full PubMed; MEDLINE subset flagged", "Yearly and monthly counts", "T1, T3"),
    ("PubMed editorial histories", "2 Dec 2026",
     "Received, accepted and Entrez dates for articles in 28 journals, publication years 2016--2026",
     "Sampled within journal and year", "48,458 records", "T5"),
    ("ClinicalTrials.gov", "2 Dec 2026",
     "Registrations with a valid start date, 2015--2025 starts; start to primary completion",
     "Withdrawn studies excluded; ongoing studies censored at the snapshot", "279,219 registrations; 151,760 completed", "T4, T5"),
    ("AEA RCT Registry", "2 Dec 2026",
     "Registered economics trials with start and end dates (field and digital interventions)",
     "Completed records with both dates", "549 records", "T4"),
    ("SciNet task database", "Version used in this study",
     "Subfield features \\texttt{physical\\_\\allowbreak deployment\\_\\allowbreak paper\\_hw}, \\texttt{log\\_wait\\_\\allowbreak paper\\_hw} and \\texttt{wait\\_hours\\_\\allowbreak paper\\_hw}",
     "LLM-generated task descriptions, hours-weighted", "318 subfields", "T1, T4"),
]


def table1():
    head = r"""\begin{landscape}\singlespacing
\centering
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
\textit{Note.} Query strings for the PubMed filters are given in Section 2.6. All OpenAlex counts refer to frozen extracts whose query text and SHA-256 checksums are in the data deposit. The 222,170 registry clock records comprise 151,760 ClinicalTrials.gov primary completions, 30,754 ClinicalTrials.gov results postings, 549 AEA trials and 39,107 PubMed submission-to-acceptance intervals.
\end{minipage}
\end{landscape}
"""
    open(f"{TAB}/table1_data_sources.tex", "w").write(head + body + foot)


# =============================================================== Table 2
def clean_value(v):
    v = str(v).replace("->", "$\\to$").replace("-", M).replace("+", "+")
    v = v.replace("$$\\to$$", "$\\to$")
    return v.replace(",", ", ").replace(",  ", ", ")


T2_TEXT = {
    # (diagnostic_id, role) -> (short diagnostic, case, threshold, observed)
    ("D1a", "trap case"): ("Fixed-venue replication of a gradient", "OpenAlex physical-deployment gradient, 2022--25",
                           "Same sign, overlapping 95\\% CIs", f"{M}2.17 [{M}3.19, {M}1.14] vs +0.87 [+0.33, +1.40]"),
    ("D1a", "negative control"): ("Fixed-venue replication, pre-AI window", "Same gradient, 2015--19 placebo",
                                  "Same sign, overlapping 95\\% CIs", f"+0.30 [{M}0.34, +0.94] vs {M}0.49 [{M}0.88, {M}0.11]"),
    ("D1b", "trap case"): ("Gradient accounting, share of slope from stable venues", "OpenAlex gradient, 2022--25",
                           "$\\geq$ 0.5", f"{M}0.46"),
    ("D1c", "trap case"): ("Source-type wave detector", "OpenAlex repository works, 2025 $\\to$ 2026",
                           "$<$ +25\\% per year", "1,085,801 $\\to$ 2,098,075 (+93\\%)"),
    ("D1d", "replication"): ("Cross-database replication of counts", None, "$|$fold ratio $-$ 1$|$ $<$ 0.15", None),
    ("D1e", "trap case"): ("Cross-database replication of shares", "Five open-dataset share folds, 2022--25",
                           "$|$fold ratio $-$ 1$|$ $<$ 0.15", "0.295 (maximum)"),
    ("D2a", "trap case"): ("Corpus-definition sensitivity of growth", "OpenAlex global growth, 2024 $\\to$ 2025",
                           "$|$difference$|$ $<$ 1 pp", "+16.7\\% (core) vs +11.3\\% (all corpora)"),
    ("D3a", "trap case"): ("Recall of a text filter against an indexed gold standard",
                           "Phrase \\texttt{[tiab]} vs RCT \\texttt{[pt]}", "Recall $\\geq$ 0.8", "0.24 / 0.31 / 0.35 (2016 / 2022 / 2025)"),
    ("D3b", "trap case"): ("Recall drift over the comparison window", "Same, 2016 $\\to$ 2025", "$|$drift$|$ $<$ 3 pp",
                           "+11.6 pp"),
    ("D3c", "trap case"): ("Completeness of indexer-assigned fields, recent months",
                           "RCT \\texttt{[pt]} among broad \\texttt{[tiab]} hits, Jun--Nov 2026", "$\\geq$ 0.95 of the mature level",
                           "0.58"),
    ("D4a", "trap case"): ("Level calibration (median truth / median proxy)", "SciNet wait vs CT.gov KM, 16 subfields",
                           "Within [0.5, 2]", "20.6"),
    ("D4b", "trap case"): ("Scale fidelity (elasticity of log proxy on log truth)", "Same", "95\\% CI within [0.5, 2]",
                           f"0.31 [{M}0.01, 0.56]"),
    ("D4c", "trap case"): ("Rank validity (Pearson $r$, log scale)", "SciNet \\texttt{log\\_wait\\_paper\\_hw} vs CT.gov KM, 16 subfields",
                           "Lower 95\\% bound $\\geq$ 0.5", "0.57 [0.01, 0.83]"),
    ("D4d", "trap case"): ("Sign stability with the treatment across strata", "$r$(wait, physical deployment) within six domains",
                           "No sign reversal", f"{M}0.42 to +0.77"),
    ("D5a", "trap case"): ("Completed-only vs Kaplan--Meier median", "CT.gov start to primary completion, 2015--25 pooled",
                           "Ratio within [0.9, 1.1]", "432 vs 630 days"),
    ("D5a", "negative control"): ("Completed-only vs Kaplan--Meier median, mature cohorts", "CT.gov 2015--17 starts",
                                  "Ratio within [0.9, 1.1]", "0.968"),
    ("D5b", "trap case"): ("Cohort maturity (share censored)", "CT.gov 2023 / 2024 / 2025 starts", "$<$ 0.05",
                           "0.31 / 0.47 / 0.65"),
    ("D5c", "trap case"): ("Received-date completeness at the snapshot", "PubMed received dates, 28 journals",
                           "$\\geq$ 0.95 at the last month analysed", "0.58 at 6 months; 0.94 at 12 months"),
}
TRAP_LABEL = {"T1": "T1 Coverage and composition drift", "T2": "T2 Snapshot and corpus drift",
              "T3": "T3 Query-syntax recall drift and indexing lag", "T4": "T4 Proxy invalidity",
              "T5": "T5 Right-censoring and index-date lag"}


def table2():
    sc = pd.read_csv(f"{OUT6}/five_trap_scorecard_renumbered.csv")
    assert len(sc) == 19 and (sc.verdict_short == "FAIL").sum() == 15
    lines = []
    cur = None
    for _, r in sc.iterrows():
        if r.trap_id != cur:
            if cur is not None:
                lines.append(r"\addlinespace[3pt]")
            lines.append(r"\multicolumn{6}{@{}l}{\textit{" + TRAP_LABEL[r.trap_id] + r"}} \\")
            cur = r.trap_id
        key = (r.diagnostic_id, r.role)
        diag, case, thr, obs = T2_TEXT[key]
        if r.diagnostic_id == "D1d":
            if "delve" in r.case:
                case, obs = "`delve' count decline, 2024 $\\to$ 2025", "0.49 vs 0.53"
            else:
                case, obs = "Five open-dataset count folds, 2022--25", "0.095 (maximum)"
        verdict = r.verdict_short
        if r.role == "negative control":
            verdict += " (control)"
        elif r.role == "replication":
            verdict += " (replication)"
        lines.append(f"{r.diagnostic_id} & {diag} & {case} & {thr} & {obs} & {verdict} \\\\")
    head = r"""\begin{landscape}\singlespacing
\footnotesize
\renewcommand{\arraystretch}{1.1}
\setlength{\LTcapwidth}{\linewidth}
\begin{longtable}{@{}l>{\raggedright\arraybackslash}p{5.0cm}>{\raggedright\arraybackslash}p{5.1cm}>{\raggedright\arraybackslash}p{3.5cm}>{\raggedright\arraybackslash}p{4.3cm}>{\raggedright\arraybackslash}p{2.2cm}@{}}
\caption{The Five-Trap Stress Test. Nineteen pre-declared diagnostics, ordered along the measurement pipeline, with thresholds and observed values.}\label{tab:stress}\\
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
\textit{Note.} FAIL means the trap is present in the case examined. Fifteen diagnostics fail; two negative controls (D1a on the pre-AI window, D5a on mature cohorts) and two cross-database replications (D1d) pass. Thresholds were fixed before the diagnostics were computed on the cases. D2b, a reporting checklist (snapshot date, corpus, pulled and parts flags, known upstream rule changes), is part of the protocol but is not scored. KM, Kaplan--Meier; CT.gov, ClinicalTrials.gov; pp, percentage points.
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
\setlength{\tabcolsep}{2.6pt}
\begin{tabular}{@{}llllrrl@{}}
\toprule
 & \multicolumn{3}{c}{Principal, $g_{\mathrm{post}} \mid g_{\mathrm{pre}}, g_{\mathrm{covid}}$} & Post & & Pre placebo \\
\cmidrule(lr){2-4}
Universe (works 2025, M) & Slope [95\% CI] & SE HC3 ($P$) & SE field ($P$) & $-$pre & 2024--25 & 2015--19 ($P$) \\
\midrule
"""
    foot = r"""
\bottomrule
\end{tabular}
\par\smallskip
\begin{minipage}{\textwidth}\footnotesize
\textit{Note.} Estimates use the 314 to 318 subfields with at least 20 works in every year. $g$, annualised log growth (\%) over 2015--19 (pre), 2019--22 (covid) and 2022--25 (post). SE field, standard errors clustered on the 34 SciNet fields, reported for the universes whose subfield panels are stored in the replication package (1 and 4); n.a. marks universes whose re-aggregation needs the topic crosswalk (see Data Availability). Post$-$pre, 2024--25 and placebo columns show HC3 point estimates. Universe 3 holds journals with more than 1,000 lifetime works; universe 5 is balanced on 2015--22 only and lets journals exit afterwards; universe 6 is the panel of 7,802 journals balanced through 2025. The balanced universes carry a negative pre-period placebo, so part of their positive post$-$pre contrast reverses a pre-trend; the principal specification conditions on $g_{\mathrm{pre}}$. With field fixed effects the balanced estimates fall to +0.27 and +0.28 (not significant) while the all-venue estimate stays negative ($-$1.91, $P$ = 0.022; Supplementary Table S3). The journal-level post$-$pre contrast on the balanced panel is """ + f"{num(jl.b)} (HC3 $P$ = {jl.p_hc3:.3f}; field-clustered $P$ = {jl.p_field_cluster:.3f})." + r"""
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
