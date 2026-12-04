"""Word counts and prose checks for the QSS manuscript (main text, abstract, captions, cover letter, SI).

Checks: words per section; abstract <= 200 words; no em dashes; no colons in prose; no banned vocabulary.
Usage:  python manuscript/tools/check_manuscript.py manuscript/manuscript_qss.tex [other .tex/.md files]
"""
import re
import sys

BANNED = ["delve", "delves", "delving", "underscore", "underscores", "pivotal", "landscape", "tapestry", "nuanced",
          "multifaceted", "realm", "notably", "crucially", "crucial", "comprehensive", "intricate", "showcase",
          "showcasing", "meticulous", "moreover", "furthermore", "additionally", "noteworthy", "commendable",
          "leverage", "leveraging", "seamless", "groundbreaking", "unveil", "boasts", "invaluable"]


def strip_tex(t):
    t = re.sub(r"(?<!\\)%.*", "", t)
    t = re.sub(r"\\begin\{(figure|table|landscape|equation|thebibliography)\}.*?\\end\{\1\}", " ", t, flags=re.S)
    t = re.sub(r"\\input\{[^}]*\}", " ", t)
    t = re.sub(r"\$[^$]*\$", " X ", t)
    t = re.sub(r"\\(cite[pt]?|citealp|ref|label|eqref)\*?(\[[^]]*\])?\{[^}]*\}", " X ", t)
    t = re.sub(r"\\(url|href)\{[^}]*\}", " ", t)
    t = re.sub(r"\\(texttt|tx|textit|emph|textbf|section|subsection|caption)\*?\{", " ", t)
    t = re.sub(r"\\[a-zA-Z@]+\*?(\[[^]]*\])?", " ", t)
    t = re.sub(r"[{}~]", " ", t)
    return t


def words(t):
    return len(re.findall(r"[A-Za-z0-9][A-Za-z0-9'’.,%\-–/]*", t))


def prose_checks(raw, label, latex=True):
    issues = []
    if "—" in raw or (latex and "---" in raw):
        issues.append("EM DASH present")
    body = raw
    if latex:
        body = re.sub(r"\\begin\{thebibliography\}.*?\\end\{thebibliography\}", " ", body, flags=re.S)
        body = re.sub(r"(?<!\\)%.*", "", body)
        body = re.sub(r"\\(url|href|path)\{[^}]*\}", " ", body)
        body = re.sub(r"\\(texttt|tx)\{[^}]*\}", " ", body)
        body = re.sub(r"\$[^$]*\$", " ", body)
        body = re.sub(r"\\[a-zA-Z@]+(\[[^]]*\])?(\{[^}]*\})?", lambda m: m.group(0) if ":" not in m.group(0) else " ", body)
        pre = body.split("\\begin{document}")[-1] if "\\begin{document}" in body else body
        body = pre
    else:
        body = re.sub(r"https?://\S+", " ", body)
        body = re.sub(r"`[^`]*`", " ", body)
    for m in re.finditer(r"[A-Za-z\)\]][ ]?:(?!//)", body):
        ctx = body[max(0, m.start() - 40): m.end() + 30].replace("\n", " ")
        issues.append(f"COLON: ...{ctx}...")
    body = re.sub(r"\\(begin|end)\{landscape\}|pdflscape", " ", body)
    low = re.sub(r"`delve'|‘delve’|'delve'|\"delve\"|“delve”", "", body.lower())
    for w in BANNED:
        for m in re.finditer(r"\b" + w + r"\b", low):
            issues.append(f"BANNED '{w}': ...{low[max(0, m.start() - 30): m.end() + 30]}...".replace("\n", " "))
    print(f"\n== {label}: {len(issues)} issue(s)")
    for i in issues[:40]:
        print("   ", i)
    return issues


def main(paths):
    for p in paths:
        raw = open(p, encoding="utf-8").read()
        if p.endswith(".tex"):
            doc = raw.split("\\begin{document}", 1)[-1]
            ab = re.search(r"\\begin\{abstract\}(.*?)\\medskip", doc, re.S)
            if ab:
                print(f"{p}: abstract words = {words(strip_tex(ab.group(1)))}")
            secs = re.split(r"\\section\{", doc)
            total = 0
            for s in secs[1:]:
                title = s.split("}", 1)[0]
                text = s.split("\\section*{", 1)[0]
                n = words(strip_tex("{" + text))
                total += n
                print(f"   section '{title}': {n} words")
            if len(secs) > 1:
                print(f"   MAIN TEXT (numbered sections, excluding floats, captions, references): {total} words")
            caps = re.findall(r"\\caption\{(.*?)\}\n\\label", doc, re.S)
            print(f"   figure/table captions in main file: {sum(words(strip_tex(c)) for c in caps)} words")
            prose_checks(raw, p, latex=True)
        else:
            print(f"{p}: {words(raw)} words")
            prose_checks(raw, p, latex=False)


if __name__ == "__main__":
    main(sys.argv[1:])
