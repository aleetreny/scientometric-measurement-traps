"""Minimal cached NCBI E-utilities esearch count client (no API key, <=3 req/s)."""
import json, os, subprocess, time, urllib.parse, urllib.request

HERE = os.path.dirname(os.path.abspath(__file__))
OFFLINE_REPLAY = os.environ.get("OFFLINE_REPLAY", "1") != "0"
CACHE = os.path.join(HERE, "..", "cache", "esearch_counts.jsonl")
_cache = {}
if os.path.exists(CACHE):
    for ln in open(CACHE):
        if ln.strip():
            r = json.loads(ln)
            _cache[r["q"]] = r["n"]
_last = [0.0]


def count(term):
    if term in _cache:
        return _cache[term]
    if OFFLINE_REPLAY:
        raise KeyError(f"Query missing from frozen PubMed replay cache: {term}")
    url = ("https://eutils.ncbi.nlm.nih.gov/entrez/eutils/esearch.fcgi?db=pubmed&rettype=count&retmode=json&term="
           + urllib.parse.quote(term))
    for a in range(10):
        w = 0.37 - (time.time() - _last[0])
        if w > 0:
            time.sleep(w)
        try:
            raw = subprocess.run(["curl", "-s", "-m", "30", url], capture_output=True, text=True).stdout
            d = json.loads(raw)
            _last[0] = time.time()
            if "esearchresult" in d and "count" in d["esearchresult"]:
                n = int(d["esearchresult"]["count"])
                _cache[term] = n
                acquisition_cache = os.path.join(HERE, "..", "acquisition", "esearch_counts.jsonl")
                os.makedirs(os.path.dirname(acquisition_cache), exist_ok=True)
                with open(acquisition_cache, "a") as f:
                    f.write(json.dumps({"q": term, "n": n, "ts": time.strftime("%Y-%m-%d")}) + "\n")
                return n
        except Exception:
            _last[0] = time.time()
        time.sleep(0.8 * (a + 1))
    raise RuntimeError("esearch failed: " + term)
