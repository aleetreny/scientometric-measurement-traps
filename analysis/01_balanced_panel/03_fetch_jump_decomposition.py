"""Decompose the 2022->2025 (esp. 2024->25) OpenAlex all-venue jump by type, is_core, DOAJ, source type, language, top sources, publishers.
Universe = the all-venue definition (type:article|preprint|conference-paper), global (SciNet maps 4,481/~4,516 topics)."""
import json, pandas as pd
from oa_client import OA, Cache
c = OA(); C = Cache("data_oa/jump_cache.jsonl")
BASE = "type:article|preprint|conference-paper"
def q(key, filt, by, paged=False):
    v = C.get(key)
    if v is None:
        v = c.group(filt, by, paged); C.put(key, v)
    return v
rows = []
for dim in ["type", "primary_location.source.type", "primary_location.source.is_core", "primary_location.source.is_in_doaj",
            "language", "open_access.oa_status", "has_doi", "primary_location.source.publisher_lineage", "primary_location.source.id"]:
    for y in [2019, 2022, 2023, 2024, 2025]:
        g = q(f"{dim}|{y}", f"publication_year:{y},{BASE}", dim)
        for k, (n, name) in g.items():
            rows.append(dict(dim=dim, year=y, key=k, name=name, n=n))
D = pd.DataFrame(rows); D.to_csv("jump_decomposition_raw.csv", index=False)
tot = q("total", f"publication_year:2015-2025,{BASE}", "publication_year")
print({k: v[0] for k, v in sorted(tot.items())})
pd.set_option("display.width", 250); pd.set_option("display.max_colwidth", 60)
for dim in D.dim.unique():
    P = D[D.dim == dim].pivot_table(index=["key", "name"], columns="year", values="n", aggfunc="sum").fillna(0)
    P["d2425"] = P[2025] - P[2024]; P["d2225"] = P[2025] - P[2022]
    P["share_of_jump_2425_%"] = 100 * P.d2425 / (int(tot["2025"][0]) - int(tot["2024"][0]))
    P = P.sort_values("d2425", ascending=False)
    print(f"\n=== {dim}  (sum of listed d2425 = {P.d2425.sum():,.0f})")
    print(P.head(25).round(1).to_string())
    P.to_csv(f"jump_by_{dim.replace('.', '_')}.csv")
