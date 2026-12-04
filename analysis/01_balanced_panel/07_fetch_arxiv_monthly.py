"""Monthly arXiv submission counts by category 2019-01..2025-12 via arXiv API totalResults (cat: includes cross-lists)."""
import subprocess, re, time, json, os, calendar
CATS = {"cs.CL": "digital", "cs.LG": "digital", "stat.ML": "digital", "econ.GN": "digital", "q-fin.ST": "digital",
        "hep-th": "theory", "math.AG": "theory", "math.PR": "theory", "gr-qc": "theory",
        "hep-ex": "experimental", "nucl-ex": "experimental", "physics.ins-det": "experimental", "cond-mat.mtrl-sci": "experimental",
        "physics.optics": "experimental", "astro-ph.GA": "observational", "astro-ph.EP": "observational", "astro-ph.SR": "observational",
        "q-bio.PE": "bio", "q-bio.NC": "bio", "physics.ao-ph": "observational"}
OUT = "data_arxiv/arxiv_monthly.jsonl"
done = set()
if os.path.exists(OUT):
    for ln in open(OUT): r = json.loads(ln); done.add((r["cat"], r["ym"]))
for y in range(2019, 2026):
    for mth in range(1, 13):
        last = calendar.monthrange(y, mth)[1]; ym = f"{y}-{mth:02d}"
        for cat in CATS:
            if (cat, ym) in done: continue
            url = (f"https://export.arxiv.org/api/query?search_query=cat:{cat}%20AND%20submittedDate:%5B{y}{mth:02d}010000%20TO%20{y}{mth:02d}{last}2359%5D&max_results=1")
            n = None
            for a in range(6):
                r = subprocess.run(["curl", "-4", "-s", "-m", "60", "-L", url], capture_output=True, text=True)
                mm = re.search(r"<opensearch:totalResults>(\d+)<", r.stdout)
                if mm: n = int(mm.group(1)); break
                time.sleep(5 * (a + 1))
            with open(OUT, "a") as f: f.write(json.dumps({"cat": cat, "grp": CATS[cat], "ym": ym, "n": n}) + "\n")
            time.sleep(3.1)
    print(y, flush=True)
