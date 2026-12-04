"""IPv4-forced keep-alive OpenAlex client (pattern from manuscript_nhb/data/fetch_openalex_core_panel.py)."""
import json, time, socket, ssl, http.client, urllib.parse, os
MAILTO = "research@bibliometric-traps.org"
class OA:
    def __init__(self):
        self.ips = ["104.20.26.229", "172.66.159.136"]; self.ctx = ssl.create_default_context(); self.conn = None; self.last = 0.0
    def connect(self):
        self.close()
        for a in range(12):
            try:
                s = socket.create_connection((self.ips[a % 2], 443), timeout=4); s.settimeout(90)
                c = http.client.HTTPSConnection("api.openalex.org", timeout=90)
                c.sock = self.ctx.wrap_socket(s, server_hostname="api.openalex.org"); self.conn = c; return
            except Exception: time.sleep(0.3)
        raise RuntimeError("connect failed")
    def close(self):
        if self.conn:
            try: self.conn.close()
            except Exception: pass
        self.conn = None
    def get(self, path, params):
        params = dict(params); params["mailto"] = MAILTO
        q = "&".join(f"{k}={urllib.parse.quote(str(v), safe=':,|>/-<!*')}" for k, v in params.items())
        full = f"{path}?{q}"
        for a in range(14):
            w = 0.12 - (time.time() - self.last)
            if w > 0: time.sleep(w)
            if self.conn is None: self.connect()
            try:
                self.conn.request("GET", full, headers={"Host": "api.openalex.org", "User-Agent": f"bibliometric-traps-research/2.0 (mailto:{MAILTO})", "Connection": "keep-alive"})
                r = self.conn.getresponse(); raw = r.read().decode("utf-8", "replace"); self.last = time.time()
                if r.status == 200: return json.loads(raw)
                if r.status == 429: time.sleep(2 + a)
                elif r.status in (400, 403): raise RuntimeError(f"{r.status}: {raw[:300]}")
                else: time.sleep(0.8 * (a + 1)); self.connect()
            except RuntimeError: raise
            except Exception: self.connect(); time.sleep(0.5 * (a + 1))
        raise RuntimeError("retries exhausted " + full[:200])
    def group(self, filt, by, paged=False):
        """returns dict key->count; paged=True uses cursor paging through all groups"""
        out = {}; cursor = "*"
        while True:
            p = {"filter": filt, "group_by": by, "per_page": 200}
            if paged: p["cursor"] = cursor
            d = self.get("/works", p)
            for g in d.get("group_by", []): out[str(g["key"])] = (int(g["count"]), g.get("key_display_name"))
            if not paged: break
            cursor = d.get("meta", {}).get("next_cursor")
            if not cursor or not d.get("group_by"): break
        return out
class Cache:
    def __init__(self, path):
        self.path = path; self.d = {}
        if os.path.exists(path):
            for ln in open(path):
                if ln.strip(): r = json.loads(ln); self.d[r["k"]] = r["v"]
    def get(self, k): return self.d.get(k)
    def put(self, k, v):
        self.d[k] = v
        with open(self.path, "a") as f: f.write(json.dumps({"k": k, "v": v}) + "\n")
