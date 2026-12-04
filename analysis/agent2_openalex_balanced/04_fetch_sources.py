"""Pull OpenAlex journal sources (type:journal, lifetime works_count>1000) with counts_by_year + top-25 topics.
No API key => no cursor paging; use page=N (<=10,000 results) over works_count slices."""
import json, os
from oa_client import OA
c = OA(); OUT = "data_oa/sources_journals.jsonl"
SLICES = ["1001-1500", "1501-2500", "2501-6000", "6001-20000", ">20000"]
done = set()
if os.path.exists(OUT):
    for ln in open(OUT):
        r = json.loads(ln); done.add((r["slice"], r["page"]))
for sl in SLICES:
    page = 1
    while True:
        if (sl, page) in done: page += 1; continue
        d = c.get("/sources", {"filter": f"type:journal,works_count:{sl}", "per_page": 200, "page": page,
                               "select": "id,display_name,issn_l,is_core,is_in_doaj,works_count,counts_by_year,topics,host_organization_name,country_code"})
        cnt = d["meta"]["count"]
        if cnt > 10000: raise SystemExit(f"slice {sl} too big {cnt}")
        with open(OUT, "a") as f:
            f.write(json.dumps({"slice": sl, "page": page, "count": cnt, "results": d["results"]}) + "\n")
        if page * 200 >= cnt or not d["results"]: break
        page += 1
    print(sl, cnt, flush=True)
print("done")
