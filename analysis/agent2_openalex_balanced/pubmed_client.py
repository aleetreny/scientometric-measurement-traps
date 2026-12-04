import json, os, time, urllib.parse, subprocess, random
CACHE = "data_pubmed/pubmed_cache.jsonl"
_c = {}
if os.path.exists(CACHE):
    for ln in open(CACHE):
        r = json.loads(ln); _c[r["q"]] = r["n"]
_last = [0.0]
def count(term):
    if term in _c: return _c[term]
    url = "https://eutils.ncbi.nlm.nih.gov/entrez/eutils/esearch.fcgi?" + urllib.parse.urlencode({"db": "pubmed", "term": term, "rettype": "count", "retmode": "json"})
    for a in range(25):
        w = 0.36 - (time.time() - _last[0])
        if w > 0: time.sleep(w)
        r = subprocess.run(["curl", "-4", "-s", "-m", "40", url], capture_output=True, text=True); _last[0] = time.time()
        try:
            n = int(json.loads(r.stdout)["esearchresult"]["count"]); break
        except Exception: time.sleep(0.4 + random.random() * (1.0 if a < 10 else 4.0))
    else: raise RuntimeError("pubmed fail " + term[:120])
    _c[term] = n
    with open(CACHE, "a") as f: f.write(json.dumps({"q": term, "n": n}) + "\n")
    return n
