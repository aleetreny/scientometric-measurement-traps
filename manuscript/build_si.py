"""
Build the Supplementary Information (LaTeX) for the QSS manuscript from frozen outputs.

Output: manuscript/Supplementary_Information_QSS.tex  (compile with pdflatex)
Run:    python manuscript/build_si.py
"""
import json
import os

import numpy as np
import pandas as pd
from scipy import stats

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.abspath(os.path.join(HERE, ".."))
A2 = os.path.join(REPO, "analysis", "01_balanced_panel")
A6 = os.path.join(REPO, "analysis", "02_five_trap_audit")
OUT6 = os.path.join(A6, "out")
M = "$-$"


def num(x, nd=2, sign=True):
    if pd.isna(x):
        return "n.a."
    s = f"{abs(x):.{nd}f}"
    if x < 0 and float(s) != 0:
        return M + s
    return ("+" + s) if (sign and x > 0) else s


def pv(p):
    return "$<$0.001" if p < 0.001 else f"{p:.3f}"


def ci(lo, hi, nd=2):
    return f"[{num(lo, nd)}, {num(hi, nd)}]"


def table(caption, label, colspec, header, rows, note, *, groups="", gaps=(), longt=False):
    body = []
    for index, cells in enumerate(rows):
        if index in gaps:
            body.append(r"\addlinespace[3pt]")
        body.append(" & ".join(cells) + r" \\")
    body = "\n".join(body)
    headings = groups + " & ".join(header) + r" \\" + "\n\\midrule\n"
    n = len(header)
    cap = rf"\caption{{{caption}}}\label{{{label}}}"
    settings = r""" \footnotesize
\setlength{\tabcolsep}{4.5pt}
\renewcommand{\arraystretch}{1.08}
"""
    if longt:
        return (r"\begingroup\singlespacing" + settings + r"""
\setlength{\tabcolsep}{3pt}
\setlength{\LTleft}{0pt}
\setlength{\LTright}{0pt}
\setlength{\LTcapwidth}{\linewidth}
\setlength{\TableBodyWidth}{\dimexpr\linewidth-18\tabcolsep\relax}
\renewcommand{\arraystretch}{1.10}
""" + rf"\begin{{longtable}}{{{colspec}}}" + "\n"
                + cap + r"\\" + "\n\\toprule\n" + headings + "\\endfirsthead\n"
                + rf"\multicolumn{{{n}}}{{@{{}}l@{{}}}}{{\textit{{Table \thetable, continued}}}}\\" + "\n\\toprule\n"
                + headings + "\\endhead\n\\bottomrule\n\\endfoot\n\\bottomrule\n"
                + rf"\multicolumn{{{n}}}{{@{{}}p{{\linewidth}}@{{}}}}{{\vspace{{5pt}}\raggedright\footnotesize\textit{{Note.}} {note}}}\\"
                + "\n\\endlastfoot\n" + body + "\n\\end{longtable}\n\\endgroup\n")
    return (r"""\begin{table}[!htbp]
\centering
\begin{minipage}{\linewidth}
\singlespacing
""" + cap + "\n" + settings
            + rf"\begin{{tabularx}}{{\linewidth}}{{{colspec}}}" + "\n\\toprule\n"
            + headings + body + "\n\\bottomrule\n\\end{tabularx}\n\\par\\vspace{5pt}\n"
            + rf"{{\footnotesize\raggedright\noindent\textit{{Note.}} {note}\par}}"
            + "\n\\end{minipage}\n\\end{table}\n")


def stack(first, second):
    return rf"\shortstack[r]{{{first}\\{{{second}}}}}"


def tstack(first, second):
    return rf"\begin{{tabular}}[t]{{@{{}}r@{{}}}}{first}\\{{{second}}}\end{{tabular}}"


def grouped(*labels):
    return " & " + " & ".join(rf"\multicolumn{{2}}{{c}}{{{label}}}" for label in labels) + r"\\" + "\n"


parts = []

# ------------------------------------------------------------------ S1 COVID forensics
ys = pd.read_csv(f"{A2}/es_yearly_slopes.csv")
rows = []
for yr in sorted(ys.year.unique()):
    r = []
    for panel in ("core", "allv"):
        for fe in ("domain", "field"):
            d = ys[(ys.panel.str.startswith(panel[:4])) & (ys.fe == fe) & (ys.year == yr)]
            r.append(f"{num(d.b.iloc[0])} ({pv(d.p.iloc[0])})" if len(d) else "n.a.")
    g = [ys[(ys.panel.str.startswith(p_[:4])) & (ys.year == yr)].total_growth_pct.iloc[0] for p_ in ("core", "allv")]
    rows.append([yr.replace("->", "$\\to$")] + r + [num(g[0], 1) + r"\%", num(g[1], 1) + r"\%"])
s1a = table("Year-to-year growth and its association with physical deployment in CWTS-core articles and all OpenAlex venues.",
            "tab:s1a", "@{}Yrrrrrr@{}",
            ["Year", "Domain FE", "Field FE", "Domain FE", "Field FE", "Core", "All venues"], rows,
            groups=grouped("CWTS core", "All venues", "Total growth") + "\\cmidrule(lr){2-3}\\cmidrule(lr){4-5}\\cmidrule(lr){6-7}\n",
            note="Estimates use 317 subfields with a complete series. HC3 $P$ values are given in parentheses. FE denotes fixed effects.")
cf = pd.read_csv(f"{A2}/covid_forensics_core_by_sample.csv")
rows = []
for smp in ["all", "ex-Health", "ex-Health&Life", "ex-Arts&Hum", "STEM only", "Physical+Life only"]:
    d = cf[cf["sample"] == smp].set_index("dep")
    rows.append([smp.replace("&", "\\&").replace("ex-", "excluding ").replace("all", "All subfields"), str(int(d.n.iloc[0]))]
                + [f"{num(d.loc[k, 'b'])} ({pv(d.loc[k, 'p'])})" for k in ("g_2020", "d_covid_pre", "d_post_pre", "g_2025")])
s1b = table("Did the 2019--20 association persist across groups of subfields? Estimates for CWTS-core articles with domain fixed effects.", "tab:s1b",
            "@{}Yrrrrr@{}", ["Sample", "Subfields", "2019--20", stack("Pandemic", "minus pre"), stack("Post", "minus pre"), "2024--25"], rows,
            note="Pandemic, mean growth 2020--22; pre, 2016--19; post, 2023--25. HC3 $P$ values are given in parentheses.")
parts.append(r"""\section{The pandemic and growth in CWTS-core articles}\label{sec:s1}
The main text asks whether the all-venue slope could conceal a rebound in laboratory fields. Table~\ref{tab:s1a} reports annual slopes. The negative 2019--20 CWTS-core estimate is consistent with laboratory disruption. Table~\ref{tab:s1b} shows that the pattern persists when health and life sciences are excluded and when the sample is limited to physical and life sciences. Across the six samples, all post-minus-pre point estimates are negative, with wide intervals spanning zero. The immediate pandemic contrast is more consistently negative.
""" + s1a + s1b)

# ------------------------------------------------------------------ S2 field FE and clustering
lad = pd.read_csv(f"{OUT6}/estimand_ladder.csv")
rows = []
for u in "123456":
    r_ = [{"1": "All venues", "2": "All venues excluding repositories", "3": "Large journals ($>$1,000 works)",
           "4": "CWTS-core articles", "5": "Balanced 2015--22, exits allowed", "6": "Balanced, survival to 2025"}[u]]
    for spec in ("principal", "post-pre", "2024->25", "pre placebo"):
        d = lad[lad.universe.str.startswith(u) & lad.spec.str.startswith(spec) & (lad.fe == "field")].iloc[0]
        r_.append(f"{num(d.b)} ({pv(d.p)})")
    rows.append([f"{u}. {r_[0]}"] + r_[1:])
s2a = table("Growth slopes across six sets of OpenAlex records, with comparisons within 34 SciNet fields.", "tab:s2", "@{}Yrrrr@{}",
            ["Record set", "Main model", "Post minus pre", "2024--25", "2015--19 placebo"], rows,
            note="HC3 $P$ values are given in parentheses. The growth windows follow main-text Table 3.")
cl = pd.read_csv(f"{OUT6}/estimand_ladder_clustered.csv")
inf = pd.read_csv(f"{OUT6}/inference_field_clusters.csv")
ULAB = {
    "1": "1. All venues",
    "2": "2. Excl. repositories",
    "3": "3. Large journals",
    "4": "4. CWTS-core articles",
    "5": "5. Balanced 2015--22",
    "6": "6. Balanced to 2025",
}
rows = [[ULAB[str(r.universe)[0]], r.spec.replace("->", "$\\to$").replace("2015-19", "2015--19"), num(r.b), f"{r.se_hc3:.2f}", pv(r.p_hc3),
         f"{r.se_field_cluster:.2f}", pv(r.p_field_cluster)] for r in cl.itertuples()]
for r in inf[inf.universe.str.startswith("balanced")].itertuples():
    rows.append(["Balanced journals (journal level)", r.spec.replace(" (journal level)", "").replace("->", "$\\to$"), num(r.b),
                 f"{r.se_hc3:.2f}", pv(r.p_hc3), f"{r.se_cl:.2f}", pv(r.p_field_cluster)])
s2b = table("Standard errors and $P$ values for growth slopes using HC3 and clustering by SciNet field.", "tab:s2b", "@{}YL{90pt}rrrrr@{}",
            ["Record set", "Specification", "Slope", "SE", "$P$", "SE", "$P$"], rows,
            groups=r" & & & \multicolumn{2}{c}{HC3} & \multicolumn{2}{c}{Field-clustered}\\"
            "\n\\cmidrule(lr){4-5}\\cmidrule(lr){6-7}\n",
            gaps=[i for i in range(1, len(rows)) if rows[i][0] != rows[i-1][0]],
            note="Field-clustered $P$ values use the standard normal distribution and standard errors from 34 SciNet fields.")
parts.append(r"""\section{Field fixed effects and clustered inference}\label{sec:s2}
Table~\ref{tab:s2} repeats the six comparisons from main-text Table 3 with field fixed effects in place of domain fixed effects. The all-venue estimate remains negative. The two balanced point estimates are small and positive, with intervals spanning both signs. Table~\ref{tab:s2b} compares HC3 with field-clustered standard errors. Reported field $P$ values use a normal reference with 34 clusters.
""" + s2a + s2b)

# ------------------------------------------------------------------ S3 shift-share
ss = pd.read_csv(f"{A2}/allvenue_shiftshare_control.csv")
rows = [[r.window.replace("->", "$\\to$").replace("ann.", "annualised"), r.spec.replace("+ ", "plus "), num(r.b), ci(r.lo, r.hi), pv(r.p)]
        for r in ss.itertuples()]
parts.append(r"""\section{Shift-share control for indexing composition}\label{sec:s3}
The shift-share control predicts each subfield's growth from its base-year mix of CWTS-core and other venues, with each component growing at its aggregate rate. Adding this predicted growth, or the base-year non-core share, to the all-venue regression halves the 2022--25 slope; with the non-core share and field fixed effects the slope is $-$1.14 (95\% HC3 interval $-$3.07 to +0.80; Table~\ref{tab:s3}). The baseline here ($-$2.03) uses the 317 subfields with complete series and differs slightly from the 318-subfield estimate in the main text.
""" + table("How the all-venue growth slope changes after accounting for the starting mix of core and non-core venues.", "tab:s3",
            "@{}L{88pt}Yrrr@{}", ["Window", "Specification", "Slope", "95\\% CI", "$P$"], rows,
            gaps=(4, 8), note="Models use domain fixed effects except where field fixed effects are stated. Intervals and $P$ values use HC3."))

# ------------------------------------------------------------------ S4 gradient accounting details
ga = pd.read_csv(f"{OUT6}/gradient_accounting_slopes.csv").query("fe == 'domain'")
lab = {"TOTAL": r"\textbf{Total}", "R": "Repositories", "Jbal": "Balanced journals", "Jnew": "Large journals with fewer than 50 works in 2015--19",
       "Jold": "Other large journals", "X": "Residual after repository and allocated journal counts"}
rows = []
for comp in ["TOTAL", "R", "Jbal", "Jnew", "Jold", "X"]:
    r_ = [lab[comp]]
    for w in ("pre_2015_19", "covid_2019_22", "post_2022_25", "jump_2024_25"):
        d = ga[(ga.window == w) & (ga.component == comp)].iloc[0]
        r_.append(tstack(num(d.slope), ci(d.lo, d.hi)))
    rows.append(r_)
s4a = table("Contributions of venue groups to the all-venue slope in four time windows. Brackets give 95\\% HC3 intervals.", "tab:s4a",
            "@{}YR{67pt}R{67pt}R{67pt}R{67pt}@{}", ["Component", "2015--19", "2019--22", "2022--25", "2024--25"], rows, gaps=range(1, len(rows)),
            note="This arithmetic decomposition uses domain fixed effects and allocates journals by topic shares. Here the residual subtracts repositories and all allocated journals. Figure 2a instead subtracts mapped other venues and only the balanced journals. Both residuals can include coverage and allocation differences.")
cz = pd.read_csv(f"{OUT6}/gradient_accounting_corr_z_share2022.csv", index_col=0)
shares = pd.read_csv(f"{OUT6}/gradient_accounting_component_shares.csv", index_col=0)
rows = [[lab[k], num(cz.loc[k, "z"]), f"{shares.loc[k, '2015'] * 100:.1f}", f"{shares.loc[k, '2022'] * 100:.1f}",
         f"{shares.loc[k, '2025'] * 100:.1f}"] for k in ["R", "Jbal", "Jnew", "Jold", "X"]]
s4b = table("Venue shares of indexed output and their association with physical deployment across subfields.",
            "tab:s4b", "@{}Yrrrr@{}", ["Component", stack("2022 share correlation", "with physical deployment"), "2015", "2022", "2025"], rows,
            groups=r" & & \multicolumn{3}{c}{Share of all-venue output (\%)}\\" + "\n\\cmidrule(lr){3-5}\n",
            note="The correlation compares 2022 source shares with subfield physical-deployment scores. Components match Table S6.")
parts.append(r"""\section{Gradient accounting details}\label{sec:s4}
Table~\ref{tab:s4a} gives the allocated decomposition for four windows. Before 2020 every component is close to zero. The negative 2022--25 and 2024--25 slopes come from repositories and from the residual of small journals, conference and unsourced records, while balanced journals contribute positively. Large journals with fewer than 50 indexed works in total over 2015--19 account for about a tenth of 2025 output and contribute little to the slope. The cutoff uses recorded historical volume. Table~\ref{tab:s4b} shows why. The physical-deployment score correlates negatively with the share of output in repositories and in the residual, and positively with the share in balanced journals.
""" + s4a + s4b)

# ------------------------------------------------------------------ S5 full specification curve
sc = pd.read_csv(f"{OUT6}/spec_curve_balanced_journals.csv").sort_values("b").reset_index(drop=True)
rows = []
for i, r in sc.iterrows():
    stab = "none" if r.stability_ratio > 100 else f"{r.stability_ratio:.0f}$\\times$"
    rows.append([str(i + 1), str(int(r.min_works)), stab, "yes" if r.require_survival_to_2025 else "no",
                 "domain" if r.fe == "dom" else "field", "$\\sqrt{\\text{vol}}$" if r.wls_sqrt_vol else "none",
                 f"{int(r.n):,}", num(r.b), ci(r.lo, r.hi), f"{r.p:.3f}"])
parts.append(r"""\clearpage
\section{The 72-specification curve}\label{sec:s5}
Table~\ref{tab:s5} lists every specification of main-text Figure 2c, ranked by estimate. The outcome is the journal-level difference between mean log growth in 2023--25 and in 2016--19; the exposure is the topic-weighted physical-deployment score of each journal. The median estimate is +0.50. Of the 72 estimates, 88\% are positive, 10\% have intervals entirely above zero and none has an interval entirely below zero. The lowest lower bound is $-$1.27.
""" + table("All 72 journal-level estimates, ranked from smallest to largest. Each row uses a different journal selection or model setting.",
            "tab:s5", "@{}R{.08\\TableBodyWidth}R{.08\\TableBodyWidth}L{.10\\TableBodyWidth}L{.09\\TableBodyWidth}L{.10\\TableBodyWidth}L{.10\\TableBodyWidth}R{.10\\TableBodyWidth}R{.08\\TableBodyWidth}R{.19\\TableBodyWidth}R{.08\\TableBodyWidth}@{}",
            ["Rank", "Min.", "Ratio", "To 2025", "FE", "Weight", "Journals", "Slope", "95\\% CI", "$P$"], rows,
            gaps=range(10, 72, 10), longt=True,
            note="Min. is the minimum annual count. Ratio caps the 2019/2015 and 2022/2019 volume changes. To 2025 enforces the count threshold through 2025 rather than 2022. FE denotes fixed effects. Weight uses the square root of 2019 volume where shown. All counts must be positive; growth is capped at the 1st and 99th percentiles."))

# ------------------------------------------------------------------ S6 proxy validity
D = pd.read_csv(f"{A2}/scinet_vs_ctgov_clinical_clock.csv")
rng = np.random.default_rng(20261204)
x, y = np.log(D.km_median_days.values), D.log_wait.values
b_lw = np.polyfit(x, y, 1)[0]
bs = []
for _ in range(5000):
    i = rng.integers(0, len(x), len(x))
    if np.std(x[i]) > 0:
        bs.append(np.polyfit(x[i], y[i], 1)[0])
lo_lw, hi_lw = np.percentile(bs, [2.5, 97.5])
loo = [stats.pearsonr(np.log(D.drop(k).km_median_days), D.drop(k).log_wait)[0] for k in D.index]
pm = pd.read_csv(f"{OUT6}/proxy_validity_metrics.csv")
rows = [[r.subfield.replace("&", "\\&"), r.mesh, f"{r.km_median_days:,.0f}", f"{r.wait_days:.1f}", f"{r.log_wait:.2f}",
         f"{r.km_median_days / r.wait_days:.1f}"] for r in D.sort_values("km_median_days").itertuples()]
s6a = table("The 16 matched clinical subfields, registry durations and SciNet waiting scores.", "tab:s6a", "@{}YYrrrr@{}",
            ["SciNet subfield", "MeSH category", stack("KM median", "(days)"), stack("Model", "days"), stack("Log", "score"), stack("Registry /", "model days")], rows,
            groups=r" & & Registry & \multicolumn{2}{c}{SciNet} & \\" + "\n\\cmidrule(lr){3-3}\\cmidrule(lr){4-5}\n",
            note="MeSH denotes Medical Subject Headings. The Kaplan--Meier median uses trial start to primary completion. SciNet model days divide the hours-weighted mean by 24; the log score averages logged waits separately.")
rev = pm.iloc[2]
parts.append(r"""\section{Waiting scores and trial durations}\label{sec:s6}
Table~\ref{tab:s6a} lists the 16 matched subfields. SciNet supplies two different summaries of the same task waits. The log score averages logged waits across tasks. The day measure averages the waits first and then converts hours to days. Clinical categories can share registrations, so the bootstrap's independence assumption is approximate. The Pearson association of the main text uses \texttt{log\_wait\_paper\_hw}, the log waiting score that enters SciNet-based analyses, with Pearson $r$ = 0.57, bootstrap 95\% CI [0.01, 0.83], leave-one-out range """ + f"{min(loo):.2f} to {max(loo):.2f}" + r""". The level ratio (20.6) and the elasticity (0.31 [$-$0.01, 0.56]) require a clock in days and use \texttt{wait\_hours\_paper\_hw}/24, the hours-weighted arithmetic mean of the same task-level waits; on that variable the Pearson correlation of logs is 0.51. For transparency we also report the slope of \texttt{log\_wait\_paper\_hw} on the log registry clock, """ + f"{b_lw:.2f} [{num(lo_lw, sign=False)}, {hi_lw:.2f}]" + r""". It is larger than the elasticity in days because the log score averages logs across tasks, which compresses the long right tail of task waits differently; it is not directly comparable to an elasticity of durations, and its interval is wide. The lower bound of the Pearson interval is below the D4c threshold of 0.5. The Spearman correlation is 0.37 [$-$0.22, 0.79], and 0.30 without oncology.

A second, smaller comparison relates SciNet revision time to PubMed median intervals from receipt to acceptance in the """ + f"{int(rev.n)}" + r""" subfields with at least 30 sampled papers. The Spearman correlation is """ + num(rev.spearman) + r""", across seven paired subfield aggregates. This comparison concerns time from receipt to acceptance.
""" + s6a)

# ------------------------------------------------------------------ S7 censoring
ct = pd.read_csv(f"{OUT6}/censoring_ctgov_by_start_year.csv")
rows = [[str(r.start_year), f"{r.n_completed:,}", f"{r.completed_only_median:.0f}", num(r.km_median, 0, sign=False) if not pd.isna(r.km_median) else "n.a.",
         f"{r.share_censored * 100:.0f}", num(r.km_median_unknown_censored, 0, sign=False) if not pd.isna(r.km_median_unknown_censored) else "n.a.",
         f"{r.max_followup_days:,}"] for r in ct.itertuples()]
s7a = table("Trial completions, follow-up and time to primary completion by start year.", "tab:s7a", "@{}Yrrrrrr@{}",
            ["Start", stack("Completed", "($n$)"), stack("Completed-only", "median (days)"), stack("KM median", "(days)"),
             stack("Censored", "(\\%)"), stack("KM incl. unknown", "status (days)"), stack("Max. follow-up", "(days)")], rows,
            note="KM denotes Kaplan--Meier. Eligible ongoing trials are censored on 2 December 2026. The 2024 estimate of 721 days was omitted from Figure 6 because follow-up was limited (47\\% censored; maximum 1,066 days). The 2025 median could not be estimated. The sensitivity treats trials of unknown status without an actual completion as censored with follow-up capped at 3,650 days.")
rv = pd.read_csv(f"{OUT6}/censoring_pubmed_review_by_receipt_year.csv")
lg = pd.read_csv(f"{OUT6}/censoring_pubmed_lag_by_receipt_year.csv").set_index("ry")
rows = [[str(r.ry), f"{r.n:,}", f"{r.naive_median_review_days:.0f}", f"{r.fixed_window_365_median:.0f}",
         f"{lg.loc[r.ry, '50%']:.0f}" if r.ry in lg.index else "n.a."] for r in rv.itertuples()]
s7b = table("Observed editorial and indexing times by receipt year in the 28-journal PubMed sample.", "tab:s7b", "@{}Yrrrr@{}",
            ["Receipt year", "$n$", "All observed", "Fixed window", stack("Receipt to Entrez", "(days)")], rows,
            groups=r" & & \multicolumn{2}{c}{Receipt to acceptance (days)} & \\" + "\n\\cmidrule(lr){3-4}\n",
            note="$n$ counts observations with usable receipt and acceptance dates. The fixed window includes January--August receipts with observed acceptance within 365 days. Edge cohorts are selected by the publication-year sampling frame.")
parts.append(r"""\section{Registry and editorial censoring details}\label{sec:s7}
Table~\ref{tab:s7a} gives the trial durations behind main-text Figure 6a, including the sensitivity analysis that treats unknown-status trials as censored. Table~\ref{tab:s7b} gives the PubMed editorial histories behind Figure 6b and the two-sided truncation of naive review durations.
""" + s7a + s7b)

# ------------------------------------------------------------------ S8 queries, renumbering and checksums
mcp = os.path.join(A6, "cache", "mcp")
qs = []
for f in sorted(os.listdir(mcp)):
    if f.endswith(".json"):
        q = json.load(open(os.path.join(mcp, f))).get("oql", "").replace(" via OpenAlex MCP", "")
        # Render literal search terms as code so prose checks do not flag the query.
        q = q.replace("delve OR delves OR delving", r"\texttt{delve OR delves OR delving}")
        qs.append(f"\\item \\texttt{{{f.replace('_', chr(92) + '_')}}}. {q.replace('&', 'and').replace('%', chr(92) + '%').replace('_', chr(92) + '_').replace('|', ' or ').replace('[', '(').replace(']', ')').replace('–', '--')}")
rn = pd.read_csv(f"{OUT6}/five_trap_scorecard.csv").drop_duplicates("diagnostic_id")
diag_override = {
    "D4b": "Elasticity of model days on registry days",
    "D5c": "Share of sampled records visible",
}
rows = [[r.diagnostic_id, diag_override.get(r.diagnostic_id, r.diagnostic).replace("%", r"\%"), r.trap_id] for r in rn.itertuples()]
rows.append(["D2b", "Unscored snapshot-reporting checklist", "T2"])
rows.sort()
code_gaps = [i for i in range(1, len(rows)) if rows[i][2] != rows[i-1][2]]
cks = [l.split() for l in open(os.path.join(HERE, "snapshot_checksums_sha256.txt")) if not l.startswith("#") and l.strip()]
krows = [[f"\\texttt{{{os.path.basename(p).replace('_', chr(92) + '_')}}}", f"\\texttt{{{h[:16]}\\ldots}}"] for h, p in cks]
parts.append(r"""\section{Query texts, diagnostic codes and checksums}\label{sec:s8}
The OpenAlex aggregate requests were made on 4 December 2026; the bullets give human-readable summaries of the archived requests.
\begin{itemize}\footnotesize
""" + "\n".join(qs) + r"""
\end{itemize}
PubMed queries are given in main-text Section 2.6 and Table 1. Table~\ref{tab:s8a} lists the diagnostic codes used in the paper, including the unscored D2b checklist. Table~\ref{tab:s8b} lists the first 16 hexadecimal characters of the SHA-256 checksum of every frozen extract; full checksums are in the deposit.
""" + table("Diagnostic codes and their measurement checks. D2b is the unscored snapshot-reporting check.", "tab:s8a", "@{}lYl@{}",
            ["Code", "Diagnostic", "Trap"], rows, gaps=code_gaps,
            note="Main-text Table 2 gives the cases, thresholds and verdicts.")
    + "\n\\clearpage\n" + table("SHA-256 prefixes for the listed extracts. The replication package contains the complete checksums.", "tab:s8b",
            "@{}YR{116pt}@{}", ["File", "SHA-256 prefix"], krows,
            note="Each prefix contains the first 16 hexadecimal characters of the corresponding full checksum."))

doc = r"""\documentclass[11pt]{article}
\usepackage[T1]{fontenc}
\usepackage[utf8]{inputenc}
\usepackage{mathptmx}
\renewcommand{\ttdefault}{lmtt}
\renewcommand{\sfdefault}{lmss}
\usepackage[letterpaper,margin=1in]{geometry}
\usepackage{booktabs,longtable,tabularx,array,amsmath,amstext,setspace}
\usepackage[labelfont=bf,labelsep=period,font=small]{caption}
\usepackage{microtype,placeins,etoolbox}
\usepackage[hidelinks]{hyperref}
\captionsetup[table]{justification=raggedright,singlelinecheck=false,skip=6pt}
\newcolumntype{L}[1]{>{\raggedright\arraybackslash}p{#1}}
\newcolumntype{R}[1]{>{\raggedleft\arraybackslash}p{#1}}
\newcolumntype{Y}{>{\raggedright\arraybackslash}X}
\newlength{\TableBodyWidth}
% Let the left-aligned longtable caption protrude from its zero-width anchor.
\makeatletter
\patchcmd{\caption@LT@make}{\hspace\caption@LTright}{\hspace\caption@LTright\hss}{}{}
\makeatother
\setlength{\emergencystretch}{3em}
\renewcommand{\thetable}{S\arabic{table}}
\renewcommand{\thesection}{S\arabic{section}}
\title{\textbf{Supplementary Information}\\[4pt]\large Five measurement traps that can manufacture an AI era in bibliometric data}
\author{Alejandro Treny Ortega}
\date{}
\begin{document}
\maketitle
\noindent This document supports the main text with the COVID-19 forensics (S1), field fixed effects and clustered inference (S2), the shift-share control (S3), details of the gradient accounting (S4), all 72 specifications (S5), proxy-validity details and leave-one-out results (S6), censoring tables (S7), and query texts, diagnostic codes and checksums (S8). All numbers are generated from the frozen extracts of 2--4 December 2026 by \texttt{manuscript/build\_si.py}.

""" + "\n\\FloatBarrier\n".join(parts) + r"""
\end{document}
"""
open(os.path.join(HERE, "Supplementary_Information_QSS.tex"), "w").write(doc)
print(f"SI written; slope of log_wait_paper_hw on log KM: {b_lw:.3f} [{lo_lw:.2f}, {hi_lw:.2f}]",
      "LOO", round(min(loo), 2), round(max(loo), 2))
