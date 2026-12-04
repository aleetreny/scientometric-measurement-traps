"""Convert manuscript_qss.tex into a readable Markdown twin (manuscript_qss.md).

Handles the subset of LaTeX used in the manuscript: sections, natbib author-year citations, inline maths for
signs, figures (linked PNGs), the three table files (converted row by row), lists and the reference list.
Run:  python manuscript/tools/tex_to_md.py
"""
import os
import re

HERE = os.path.dirname(os.path.abspath(__file__))
MS = os.path.abspath(os.path.join(HERE, ".."))
src = open(os.path.join(MS, "manuscript_qss.tex"), encoding="utf-8").read()

# ------------------------------------------------------------------ citation labels from \bibitem[Author(year)]{key}
cites = {}
for lab, key in re.findall(r"\\bibitem\[(.+?)\]\{(.+?)\}", src):
    lab = lab.replace("~", " ").replace("{", "").replace("}", "")
    m = re.match(r"(.*)\((\d{4}[a-z]?)\)$", lab)
    cites[key] = (m.group(1).strip(), m.group(2))


def accents(t):
    for a, b in [(r"\'A", "Á"), (r"\'a", "á"), (r"\'e", "é"), (r"\'i", "í"), (r"\'o", "ó"), (r'\"o', "ö"), (r"\`e", "è"),
                 (r"\~n", "ñ"), (r"\'E", "É"), ("\\'{\\i}", "í")]:
        t = t.replace(a, b)
    return t


def cite(cmd, keys):
    ks = [k.strip() for k in keys.split(",")]
    if cmd == "citet":
        return "; ".join(f"{accents(cites[k][0])} ({cites[k][1]})" for k in ks)
    inner = "; ".join(f"{accents(cites[k][0])}, {cites[k][1]}" for k in ks)
    return inner if cmd == "citealp" else f"({inner})"


def inline(t):
    t = re.sub(r"`([A-Za-z]+)'", r"‘\1’", t)
    t = re.sub(r"\\(citet|citep|citealp)\{([^}]*)\}", lambda m: cite(m.group(1), m.group(2)), t)
    t = t.replace("$-$", "−").replace("\\ms", "−").replace("$\\pm$", "±").replace("$\\to$", "→").replace("$\\geq$", "≥")
    t = t.replace("$|$", "\\|").replace("\\allowbreak", "").replace("$/24$", "/24")
    t = t.replace("$<$", "<").replace("$>$", ">").replace("$\\times$", "×").replace("10$^{-14}$", "10⁻¹⁴")
    t = re.sub(r"\$r\$", "*r*", t)
    t = re.sub(r"\$P\$", "*P*", t)
    t = re.sub(r"\$n\$", "*n*", t)
    t = re.sub(r"\$z_s\$", "*z*ₛ", t)
    t = re.sub(r"\$\\beta\$", "β", t)
    t = re.sub(r"\\(tx|texttt)\{([^}]*)\}", lambda m: "`" + m.group(2).replace("\\_", "_") + "`", t)
    t = re.sub(r"\\(emph|textit)\{([^}]*)\}", r"*\2*", t)
    t = re.sub(r"\\textbf\{([^}]*)\}", r"**\1**", t)
    t = re.sub(r"\\url\{([^}]*)\}", r"<\1>", t)
    t = re.sub(r"Figure~\\ref\{fig:(\w+)\}", lambda m: "Figure " + FIG[m.group(1)], t)
    t = re.sub(r"Table~\\ref\{tab:(\w+)\}", lambda m: "Table " + TAB[m.group(1)], t)
    t = re.sub(r"Section~\\ref\{sec:(\w+)\}", lambda m: "Section " + SEC[m.group(1)], t)
    t = re.sub(r"Equation~\\ref\{eq:(\w+)\}", lambda m: "Equation " + EQ[m.group(1)], t)
    t = t.replace("\\%", "%").replace("\\&", "&").replace("~", " ").replace("--", "–").replace("``", "“").replace("''", "”")
    t = t.replace("\\ldots", "…").replace("\\_", "_").replace("\\,", " ").replace("\\quad", " ")
    t = re.sub(r"\\label\{[^}]*\}", "", t)
    return accents(t)


FIG = {"traps": "1", "coverage": "2", "snapshot": "3", "query": "4", "proxy": "5", "censoring": "6"}
TAB = {"data": "1", "stress": "2", "ladder": "3"}
SEC = {"intro": "1", "data": "2", "results": "3", "t1": "3.1", "t2": "3.2", "t3": "3.3", "t4": "3.4", "t5": "3.5",
       "stress": "4", "discussion": "5"}
EQ = {"principal": "1", "accounting": "2"}


def table_md(path, number):
    t = open(path, encoding="utf-8").read()
    cap = re.search(r"\\caption(?:of\{table\})?\{(.*?)\}\s*(\\label|\\\\)", t, re.S)
    rows = []
    for ln in t.splitlines():
        if "&" in ln and ln.rstrip().endswith("\\\\") and "multicolumn" not in ln and "cmidrule" not in ln:
            cells = []
            for cell in re.split(r"(?<!\\)&", ln.rstrip()[:-2]):
                cell = re.sub(r"\\shortstack(?:\[[clr]\])?\{(.*)\}$", r"\1", cell.strip())
                cell = cell.replace(r"\\", "<br>").replace("{(", "(").replace(")}", ")")
                cell = cell.replace("{[", "[").replace("]}", "]")
                cells.append(inline(cell))
            rows.append(cells)
    note = re.search(r"\\textit\{Note\.\}\s*(.*?)(?:\\par\}|\}\\\\)\s*$", t, re.M)
    out = [f"**Table {number}.** {inline(cap.group(1)) if cap else ''}", ""]
    if rows:
        seen, uniq = set(), []
        for r in rows:  # drop repeated longtable headers
            k = tuple(r)
            if k in seen and r == rows[0]:
                continue
            seen.add(k)
            uniq.append(r)
        n = max(len(r) for r in uniq)
        out.append("| " + " | ".join(uniq[0] + [""] * (n - len(uniq[0]))) + " |")
        out.append("|" + "---|" * n)
        for r in uniq[1:]:
            out.append("| " + " | ".join(r + [""] * (n - len(r))) + " |")
    if note:
        out += ["", "*Note.* " + inline(note.group(1).strip())]
    return "\n".join(out) + "\n"


body = src.split("\\begin{document}", 1)[1]
md = []
title = re.search(r"\\title\{\\textbf\{(.*?)\}\}", src).group(1)
md += [f"# {title}", "", "Alejandro Treny Ortega, University College London, London, United Kingdom", ""]
ab = re.search(r"\\noindent (.*?)\n\n\\medskip\n\\noindent\\textbf\{Keywords\.\} (.*?)\n", body, re.S)
md += ["## Abstract", "", ab.group(1).strip(), "", f"**Keywords.** {ab.group(2).strip()}", ""]
main = body.split("\\linenumbers", 1)[1].split("\\begin{thebibliography}")[0]
tabfiles = {"table1_data_sources": "1", "table2_stress_test": "2", "table3_estimand_ladder": "3"}
sec_n = 0
sub_n = 0
for block in re.split(r"\n\s*\n", main):
    b = block.strip()
    if not b:
        continue
    b = "\n".join(l for l in b.splitlines() if not l.strip().startswith(("%", "\\Needspace{", "\\FloatBarrier")) and l.strip() not in ("\\nolinenumbers", "\\linenumbers", "\\singlespacing"))
    if not b.strip():
        continue
    for tf, n in tabfiles.items():
        if f"\\input{{tables/{tf}.tex}}" in b:
            md.append(table_md(os.path.join(MS, "tables", tf + ".tex"), n))
            b = b.replace(f"\\input{{tables/{tf}.tex}}", "").strip()
    if not b:
        continue
    m = re.match(r"\\section\*?\{(.*?)\}", b)
    if m:
        if b.startswith("\\section*"):
            md.append(f"## {inline(m.group(1))}")
        else:
            sec_n += 1
            sub_n = 0
            md.append(f"## {sec_n} {inline(m.group(1))}")
        rest = b[m.end():].strip()
        if rest:
            md.append(inline(re.sub(r"\\label\{[^}]*\}", "", rest)).strip())
        continue
    m = re.match(r"\\subsection\{(.*?)\}", b)
    if m:
        sub_n += 1
        md.append(f"### {sec_n}.{sub_n} {inline(m.group(1))}")
        rest = b[m.end():].strip()
        if rest:
            md.append(inline(re.sub(r"\\label\{[^}]*\}", "", rest)).strip())
        continue
    if b.startswith("\\begin{figure}"):
        f = re.search(r"Fig\d_[A-Za-z_]+", b).group(0)
        cap = re.search(r"\\caption\{(.*)\}\s*\\label\{fig:(\w+)\}", b, re.S)
        md.append(f"![Figure {FIG[cap.group(2)]}](../figures/final/{f}.png)\n\n**Figure {FIG[cap.group(2)]}.** {inline(cap.group(1))}")
        continue
    if "\\begin{equation}" in b:
        pre, eq = b.split("\\begin{equation}", 1)
        eq, post = eq.split("\\end{equation}", 1)
        eq = re.sub(r"\\label\{[^}]*\}", "", eq).strip()
        md.append(inline(pre.strip()) + f"\n\n$$\n{eq}\n$$\n\n" + inline(post.strip()))
        continue
    if "\\begin{enumerate}" in b:
        pre, lst = b.split("\\begin{enumerate}", 1)
        lst, post = lst.split("\\end{enumerate}", 1)
        lst = re.sub(r"^\[[^\n]*\]", "", lst.strip())
        items = [inline(i.strip()) for i in lst.split("\\item")[1:]]
        lab = "RQ" if "RQ" in b else "T"
        md.append(inline(pre.strip()) + "\n\n" + "\n".join(f"- **{lab}{k + 1}.** {it}" for k, it in enumerate(items))
                  + ("\n\n" + inline(post.strip()) if post.strip() else ""))
        continue
    md.append(inline(b))

refs = re.findall(r"\\bibitem\[.*?\]\{.*?\}\n(.*?)(?=\n\n\\bibitem|\n\n\\end\{thebibliography\})", src, re.S)
md += ["## References", ""] + [inline(r.strip()) + "\n" for r in refs]
out = "\n\n".join(x for x in md if x is not None)
out = re.sub(r"\n{3,}", "\n\n", out)
open(os.path.join(MS, "manuscript_qss.md"), "w", encoding="utf-8").write(out)
left = sorted(set(re.findall(r"\\[a-zA-Z]+", out)))
print("written manuscript_qss.md;", len(out.split()), "words; leftover LaTeX commands:", left[:30])
