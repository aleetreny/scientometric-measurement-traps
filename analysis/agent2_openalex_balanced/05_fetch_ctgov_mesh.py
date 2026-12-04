"""NCT -> MeSH condition terms (+ancestors) for interventional trials started 2015-2021 (ClinicalTrials.gov API v2)."""
import json, os, time, urllib.parse, subprocess
OUT = "data_ctgov/ctgov_mesh_2015_2021.jsonl"
for yr in range(2015, 2022):
    tag = f"data_ctgov/done_{yr}"
    if os.path.exists(tag): continue
    token = None; n = 0
    with open(OUT, "a") as f:
        while True:
            p = {"filter.advanced": f"AREA[StudyType]INTERVENTIONAL AND AREA[StartDate]RANGE[01/01/{yr},12/31/{yr}]",
                 "fields": "NCTId,ConditionBrowseModule", "pageSize": 1000}
            if token: p["pageToken"] = token
            url = "https://clinicaltrials.gov/api/v2/studies?" + urllib.parse.urlencode(p)
            for a in range(8):
                r = subprocess.run(["curl", "-4", "-s", "-m", "120", url], capture_output=True, text=True)
                try: d = json.loads(r.stdout); break
                except Exception: time.sleep(3 * (a + 1))
            for s in d.get("studies", []):
                cb = s.get("derivedSection", {}).get("conditionBrowseModule", {})
                f.write(json.dumps({"nct": s["protocolSection"]["identificationModule"]["nctId"], "yr": yr,
                                    "mesh": [(m.get("id"), m.get("term")) for m in cb.get("meshes", [])],
                                    "anc": [(m.get("id"), m.get("term")) for m in cb.get("ancestors", [])]}) + "\n")
                n += 1
            token = d.get("nextPageToken")
            if not token: break
    open(tag, "w").write(str(n)); print(yr, n, flush=True)
