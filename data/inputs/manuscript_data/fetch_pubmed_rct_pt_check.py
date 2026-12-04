#!/usr/bin/env python3
"""Fetch PubMed Publication Type [pt] RCT verification counts (2016-2025)
and their Kobak et al. (2025) LLM style-marker intersections.
Addresses the finding that exact phrase "randomized controlled trial"[tiab]
misses flagship phrasing like NEJM's "randomized, double-blind trial".
"""
import json, time, socket, urllib.request, urllib.parse
from pathlib import Path
import pandas as pd

# Force IPv4 to avoid macOS IPv6 stalls on NCBI
_orig_getaddrinfo = socket.getaddrinfo
def _ipv4_only(*args, **kwargs):
    res = _orig_getaddrinfo(*args, **kwargs)
    return [r for r in res if r[0] == socket.AF_INET] or res
socket.getaddrinfo = _ipv4_only

OUT_DIR = Path(__file__).resolve().parent / "acquisition"
OUT_DIR.mkdir(exist_ok=True)
CACHE = OUT_DIR / "pubmed_rct_pt_cache.json"
CSV_OUT = OUT_DIR / "pubmed_rct_pt_check.csv"

KOBAK = (
    '("delves"[tiab] OR "delving"[tiab] OR "intricate"[tiab] OR "meticulous"[tiab] '
    'OR "meticulously"[tiab] OR "underscores"[tiab] OR "underscoring"[tiab] '
    'OR "tapestry"[tiab] OR "pivotal"[tiab] OR "showcasing"[tiab] OR "realm"[tiab])'
)

QUERIES = {
    "rct_pt": '"Randomized Controlled Trial"[pt]',
    "db_rct_pt": '("double-blind"[tiab] AND "Randomized Controlled Trial"[pt])',
    "llm_rct_pt": f'("Randomized Controlled Trial"[pt] AND {KOBAK})',
    "llm_db_rct_pt": f'("double-blind"[tiab] AND "Randomized Controlled Trial"[pt] AND {KOBAK})',
}

YEARS = list(range(2016, 2026))


def esearch_count(term, year):
    q = f"({term}) AND {year}[dp]"
    url = (
        "https://eutils.ncbi.nlm.nih.gov/entrez/eutils/esearch.fcgi?"
        + urllib.parse.urlencode({"db": "pubmed", "term": q, "retmode": "json", "retmax": 0})
    )
    for attempt in range(5):
        try:
            req = urllib.request.Request(url, headers={"User-Agent": "bibliometric-measurement-audit/1.0"})
            with urllib.request.urlopen(req, timeout=20) as resp:
                data = json.loads(resp.read().decode("utf-8"))
                return int(data["esearchresult"]["count"])
        except Exception as e:
            time.sleep(1.5 * (attempt + 1))
    raise RuntimeError(f"Failed query {q}")


def main():
    cache = json.loads(CACHE.read_text()) if CACHE.exists() else {}
    rows = []
    for name, q in QUERIES.items():
        row = {"series": name}
        for yr in YEARS:
            key = f"{name}__{yr}"
            if key not in cache:
                cache[key] = esearch_count(q, yr)
                CACHE.write_text(json.dumps(cache, indent=2))
                time.sleep(0.42)
            row[str(yr)] = cache[key]
        rows.append(row)
    df = pd.DataFrame(rows)
    df.to_csv(CSV_OUT, index=False)
    print(df.to_string(index=False))


if __name__ == "__main__":
    main()
