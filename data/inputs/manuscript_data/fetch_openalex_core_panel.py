#!/usr/bin/env python3
"""
Fast IPv4 keep-alive OpenAlex CWTS-core peer-reviewed journals panel builder
(primary_location.source.is_core:true, type:article) across all 318 SciNet subfields (2015-2025).
"""
import os, sys, json, time, socket, ssl, http.client, urllib.parse
import pandas as pd
import numpy as np
import statsmodels.formula.api as smf

HERE = os.path.dirname(os.path.abspath(__file__))
SCINET_MAP = os.path.join(HERE, "../05_direction_of_science/openalex_topic_subfield_mapping.csv")
SCINET_FEATS = os.path.join(HERE, "../05_direction_of_science/scinet_318_subfields_features.csv")
OUT_DIR = os.path.join(HERE, "acquisition")
os.makedirs(OUT_DIR, exist_ok=True)
CACHE_PATH = f"{OUT_DIR}/openalex_cwts_core_cache.jsonl"
OUT_CSV = f"{OUT_DIR}/openalex_318_cwts_core_journals.csv"

MAILTO = "alejandro.ortega.26@ucl.ac.uk"
YEARS = list(range(2015, 2026))


class FastOpenAlex:
    def __init__(self):
        self.ips = ["104.20.26.229", "172.66.159.136"]
        self.ctx = ssl.create_default_context()
        self.conn = None
        self.last_ts = 0.0

    def connect(self):
        self.close()
        for attempt in range(12):
            ip = self.ips[attempt % len(self.ips)]
            try:
                sock = socket.create_connection((ip, 443), timeout=3.0)
                sock.settimeout(18.0)
                conn = http.client.HTTPSConnection("api.openalex.org", timeout=18)
                conn.sock = self.ctx.wrap_socket(sock, server_hostname="api.openalex.org")
                self.conn = conn
                return
            except Exception:
                time.sleep(0.25)
        raise RuntimeError("Cannot connect to api.openalex.org")

    def close(self):
        if self.conn is not None:
            try:
                self.conn.close()
            except Exception:
                pass
            self.conn = None

    def query_by_year(self, filt):
        path = (
            "/works?filter="
            + urllib.parse.quote(filt, safe=":,|>/-")
            + f"&group_by=publication_year&per_page=200&mailto={MAILTO}"
        )
        for attempt in range(6):
            wait = 0.13 - (time.time() - self.last_ts)
            if wait > 0:
                time.sleep(wait)
            if self.conn is None:
                self.connect()
            try:
                self.conn.request("GET", path, headers={
                    "Host": "api.openalex.org",
                    "User-Agent": f"bibliometric-measurement-audit/2.0 (mailto:{MAILTO})",
                    "Connection": "keep-alive",
                })
                r = self.conn.getresponse()
                raw = r.read().decode("utf-8", errors="replace")
                self.last_ts = time.time()
                if r.status == 200:
                    d = json.loads(raw)
                    return {str(g["key"]): int(g["count"]) for g in d.get("group_by", [])}
                elif r.status == 429:
                    time.sleep(1.5)
                else:
                    time.sleep(0.8 * (attempt + 1))
                    self.connect()
            except Exception:
                self.connect()
                time.sleep(0.5 * (attempt + 1))
        raise RuntimeError(f"Exhausted retries for {filt[:100]}")


def load_cache():
    c = {}
    if os.path.exists(CACHE_PATH):
        with open(CACHE_PATH) as f:
            for ln in f:
                ln = ln.strip()
                if ln:
                    rec = json.loads(ln)
                    c[rec["key"]] = rec["data"]
    return c


def append_cache(key, data):
    with open(CACHE_PATH, "a") as f:
        f.write(json.dumps({"key": key, "data": data}) + "\n")


def main():
    mapping = pd.read_csv(SCINET_MAP)
    cache = load_cache()
    sf_groups = []
    for (dom, fld, sf), g in mapping.groupby(["domain", "field", "subfield"], sort=True):
        tids = sorted(g["topic_id"].unique().tolist())
        chunks = [tids[i:i+100] for i in range(0, len(tids), 100)]
        sf_groups.append((dom, fld, sf, chunks))

    total_chunks = sum(len(c) for _, _, _, c in sf_groups)
    done = 0
    client = FastOpenAlex()
    print(f"Fetching CWTS-core journal articles across 318 subfields ({total_chunks} chunks, cached={len(cache)})...", flush=True)
    for dom, fld, sf, chunks in sf_groups:
        for ci, ch in enumerate(chunks):
            key = f"core_j|{dom}|{fld}|{sf}|{ci}"
            if key in cache:
                done += 1
                continue
            ids_str = "|".join(f"T{x}" for x in ch)
            filt = f"primary_topic.id:{ids_str},publication_year:2015-2025,type:article,primary_location.source.is_core:true"
            by_yr = client.query_by_year(filt)
            cache[key] = by_yr
            append_cache(key, by_yr)
            done += 1
            if done % 40 == 0 or done == total_chunks:
                print(f"  progress {done}/{total_chunks}", flush=True)
    client.close()

    rows = []
    for dom, fld, sf, chunks in sf_groups:
        yr_sum = {y: 0 for y in YEARS}
        for ci in range(len(chunks)):
            d = cache.get(f"core_j|{dom}|{fld}|{sf}|{ci}", {})
            for y in YEARS:
                yr_sum[y] += d.get(str(y), 0)
        row = {"domain": dom, "field": fld, "subfield": sf}
        for y in YEARS:
            row[f"core_j_{y}"] = yr_sum[y]
        rows.append(row)

    df = pd.DataFrame(rows)
    df.to_csv(OUT_CSV, index=False)
    print(f"Saved {OUT_CSV} ({df.shape})", flush=True)

    for y in [2015, 2019, 2022, 2023, 2024, 2025]:
        print(f"  Total CWTS-core journal works {y}: {df[f'core_j_{y}'].sum():,}")
    rel_h = df[df["subfield"] == "Religious History"]
    if len(rel_h):
        print("  Religious History CWTS-core 2022->2025:", int(rel_h["core_j_2022"].iloc[0]), "->", int(rel_h["core_j_2025"].iloc[0]))

    feats = pd.read_csv(SCINET_FEATS)
    m = df.merge(feats, on=["domain", "field", "subfield"], how="inner", validate="one_to_one")
    m = m[(m["core_j_2015"] > 0) & (m["core_j_2019"] > 0) & (m["core_j_2022"] > 0) & (m["core_j_2025"] > 0)].copy()
    m["g_pre"] = 100.0 * (np.log(m["core_j_2019"]) - np.log(m["core_j_2015"])) / 4.0
    m["g_covid"] = 100.0 * (np.log(m["core_j_2022"]) - np.log(m["core_j_2019"])) / 3.0
    m["g_post"] = 100.0 * (np.log(m["core_j_2025"]) - np.log(m["core_j_2022"])) / 3.0
    for col in ["physical_deployment_paper_hw", "medium_materials_paper_hw", "medium_people_paper_hw", "log_wait_paper_hw"]:
        m["z_" + col] = (m[col] - m[col].mean()) / m[col].std()

    print(f"\n=== CWTS-CORE PEER-REVIEWED JOURNALS REGRESSION AUDIT (n={len(m)}) ===")
    print("Top 5 fastest subfields in CWTS-core 2022-25:")
    print(m.nlargest(5, "g_post")[["domain", "subfield", "core_j_2022", "core_j_2025", "g_post"]].to_string(index=False))

    specs = [
        ("Placebo 2015-19 (Domain FE)", m, "g_pre ~ z_physical_deployment_paper_hw + C(domain)", "z_physical_deployment_paper_hw"),
        ("Principal 2022-25 (Domain FE + pre + covid)", m, "g_post ~ z_physical_deployment_paper_hw + g_pre + g_covid + C(domain)", "z_physical_deployment_paper_hw"),
        ("Within-field 2022-25 (34-field FE + pre + covid)", m, "g_post ~ z_physical_deployment_paper_hw + g_pre + g_covid + C(field)", "z_physical_deployment_paper_hw"),
        ("Drop Arts & Humanities (DomFE + pre + covid)", m[m["domain"] != "Arts & Humanities"], "g_post ~ z_physical_deployment_paper_hw + g_pre + g_covid + C(domain)", "z_physical_deployment_paper_hw"),
        ("Only STEM (Phys+Life+Health+Formal)", m[m["domain"].isin(["Physical Sciences","Life Sciences","Health Sciences","Formal Sciences"])], "g_post ~ z_physical_deployment_paper_hw + g_pre + g_covid + C(domain)", "z_physical_deployment_paper_hw"),
        ("Min >= 200 works in 2022 (DomFE + pre + covid)", m[m["core_j_2022"] >= 200], "g_post ~ z_physical_deployment_paper_hw + g_pre + g_covid + C(domain)", "z_physical_deployment_paper_hw"),
        ("Winsorize 2.5/97.5 (DomFE + pre + covid)", m.assign(g_post=m["g_post"].clip(m["g_post"].quantile(0.025), m["g_post"].quantile(0.975))), "g_post ~ z_physical_deployment_paper_hw + g_pre + g_covid + C(domain)", "z_physical_deployment_paper_hw"),
        ("Materials-heavy proxy (DomFE + pre + covid)", m, "g_post ~ z_medium_materials_paper_hw + g_pre + g_covid + C(domain)", "z_medium_materials_paper_hw"),
        ("People-heavy proxy (DomFE + pre + covid)", m, "g_post ~ z_medium_people_paper_hw + g_pre + g_covid + C(domain)", "z_medium_people_paper_hw"),
        ("SciNet log_wait_paper_hw (DomFE + pre + covid)", m, "g_post ~ z_log_wait_paper_hw + g_pre + g_covid + C(domain)", "z_log_wait_paper_hw"),
    ]
    for label, sub, fml, v in specs:
        res = smf.ols(fml, data=sub).fit(cov_type="HC3")
        ci = res.conf_int().loc[v]
        print(f"  {label:48s} | n={int(res.nobs):3d} | b={res.params[v]:+6.3f} [{ci[0]:+6.2f},{ci[1]:+6.2f}] | P={res.pvalues[v]:.3g}")

    res_wls = smf.wls("g_post ~ z_physical_deployment_paper_hw + g_pre + g_covid + C(domain)", data=m, weights=m["core_j_2022"]).fit(cov_type="HC3")
    v = "z_physical_deployment_paper_hw"
    ci = res_wls.conf_int().loc[v]
    print(f"  {'WLS by 2022 core works (DomFE + pre + covid)':48s} | n={int(res_wls.nobs):3d} | b={res_wls.params[v]:+6.3f} [{ci[0]:+6.2f},{ci[1]:+6.2f}] | P={res_wls.pvalues[v]:.3g}")


if __name__ == "__main__":
    main()
