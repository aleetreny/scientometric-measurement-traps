"""Quarterly arXiv submission counts (cat: incl. cross-lists) 2019Q1-2025Q4 via arXiv API totalResults (max_results=1; max_results=0 returns 1)."""
import subprocess, re, time, json, os
CATS = {"cs.CL": "digital", "cs.LG": "digital", "econ.GN": "digital", "hep-th": "theory", "math.AG": "theory", "gr-qc": "theory",
        "hep-ex": "experimental", "nucl-ex": "experimental", "cond-mat.mtrl-sci": "experimental", "physics.ins-det": "experimental",
        "astro-ph.GA": "observational", "q-bio.PE": "bio"}
OUT = "data_arxiv/arxiv_quarterly.jsonl"
Q = {1: ("0101", "0331"), 2: ("0401", "0630"), 3: ("0701", "0930"), 4: ("1001", "1231")}
done = set()
if os.path.exists(OUT):
    for ln in open(OUT): r = json.loads(ln); done.add((r["cat"], r["yq"]))
for y in range(2019, 2026):
    for q, (a, b) in Q.items():
        for cat in CATS:
            yq = f"{y}Q{q}"
            if (cat, yq) in done: continue
            url = f"https://export.arxiv.org/api/query?search_query=cat:{cat}%20AND%20submittedDate:%5B{y}{a}0000%20TO%20{y}{b}2359%5D&max_results=1"
            n = None
            for k in range(8):
                r = subprocess.run(["curl", "-4", "-s", "-m", "60", "-L", url], capture_output=True, text=True)
                mm = re.search(r"<opensearch:totalResults>(\d+)<", r.stdout)
                if mm: n = int(mm.group(1)); break
                time.sleep(4)
            with open(OUT, "a") as f: f.write(json.dumps({"cat": cat, "grp": CATS[cat], "yq": yq, "n": n}) + "\n")
            time.sleep(3.0)
    print(y, flush=True)
