"""PubMed condition x design yearly counts via the PubMed web 'results by year' timeline table (one request per query gives all years;
validated: "Asthma"[mh] 2019 = 4,628 on both the timeline and E-utilities esearch). Shared-IP E-utilities limits made per-year esearch infeasible."""
import pandas as pd, json, re, os, time, subprocess, urllib.parse, random
Q_OPEN8 = ('("NHANES"[tiab] OR "National Health and Nutrition Examination Survey"[tiab] OR "MIMIC-III"[tiab] OR "MIMIC-IV"[tiab] '
           'OR "Global Burden of Disease"[tiab] OR "eICU"[tiab] OR "FAERS"[tiab] OR "FDA Adverse Event Reporting System"[tiab] '
           'OR "CHARLS"[tiab] OR "China Health and Retirement Longitudinal Study"[tiab] OR "UK Biobank"[tiab] '
           'OR "Mendelian randomization"[tiab] OR "Mendelian randomisation"[tiab])')
SERIES = {"all": "", "rct": ' AND "Randomized Controlled Trial"[pt]', "open8": f" AND {Q_OPEN8}",
          "retro": ' AND "retrospective"[tiab]', "prosp": ' AND "prospective"[tiab]'}
ALIAS = {"Depressive Disorder, Major": "Major Depressive Disorder"}  # CT.gov uses the pre-2025 MeSH heading
CACHE = "data_pubmed/timeline_cache.jsonl"
cache = {}
if os.path.exists(CACHE):
    for ln in open(CACHE): r = json.loads(ln); cache[r["q"]] = r["years"]
def timeline(term):
    if term in cache: return cache[term]
    url = "https://pubmed.ncbi.nlm.nih.gov/?" + urllib.parse.urlencode({"term": term})
    for a in range(10):
        r = subprocess.run(["curl", "-4", "-s", "-m", "90", "-L", "-A", "Mozilla/5.0 (research; bibliometric-traps)", url], capture_output=True, text=True)
        s = r.stdout
        if 'id="timeline-table"' in s:
            i = s.find('id="timeline-table"'); seg = s[i:s.find("</table>", i)]
            yrs = {y: int(n.replace(",", "")) for y, n in re.findall(r"<td>\s*(\d{4})\s*</td>\s*<td>\s*([\d,]+)\s*</td>", seg)}
            break
        if "No results were found" in s or "results-amount" in s and "timeline-table" not in s:
            # single-result or no-result pages lack a timeline
            yrs = {}; break
        time.sleep(3 + 3 * a)
    else: raise RuntimeError("timeline fail " + term[:100])
    cache[term] = yrs
    with open(CACHE, "a") as f: f.write(json.dumps({"q": term, "years": yrs}) + "\n")
    time.sleep(1.2 + random.random())
    return yrs
import sys
S = pd.read_csv("ctgov_selected_conditions.csv")
if len(sys.argv) == 3:   # worker mode: python 10b... <k> <K> fills the cache for every K-th condition, no CSV
    k, K = int(sys.argv[1]), int(sys.argv[2])
    for i, term in enumerate(S.term):
        if i % K != k: continue
        for q in SERIES.values(): timeline(f'"{ALIAS.get(term, term)}"[mh]{q}')
        print(i, term, flush=True)
    raise SystemExit
rows = []
for i, term in enumerate(S.term):
    for k, q in SERIES.items():
        yrs = timeline(f'"{ALIAS.get(term, term)}"[mh]{q}')
        for y in range(2016, 2026): rows.append(dict(term=term, year=y, series=k, n=yrs.get(str(y), 0)))
    print(i, term, flush=True)
    pd.DataFrame(rows).to_csv("pubmed_condition_year_counts.csv", index=False)
print("done")
