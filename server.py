#!/usr/bin/env python3
"""Dev server: serves files with Cache-Control: no-cache to prevent stale-cache issues.

/api/metar 在本機也能用：轉接 aviationweather.gov，輸出格式同 functions/api/metar.js（正式站的 Cloudflare Function）。
"""
import http.server
import json
import re
import time
import urllib.parse
import urllib.request

UPSTREAM = "https://aviationweather.gov/api/data/metar?ids={}&format=json&taf=true"
_cache = {}  # ids -> (時間, 回應位元組)；ponytail: 單機記憶體快取，同正式站 5 分鐘


def metar(ids):
    hit = _cache.get(ids)
    if hit and time.time() - hit[0] < 300:
        return hit[1]
    req = urllib.request.Request(UPSTREAM.format(ids), headers={"User-Agent": "SkyArchive/1.0 (local dev)"})
    with urllib.request.urlopen(req, timeout=10) as r:
        raw = r.read()
    rows = json.loads(raw) if raw.strip() else []
    out = [{
        "icao": str(x.get("icaoId") or x.get("stationId") or "").upper(),
        "raw": str(x.get("rawOb") or x.get("rawMetar") or "").strip(),
        "taf": str(x.get("rawTaf") or "").strip(),
        "time": x.get("obsTime"),
        "fltCat": str(x.get("fltCat") or ""),
    } for x in rows if x.get("rawOb") or x.get("rawMetar")]
    body = json.dumps(out).encode()
    _cache[ids] = (time.time(), body)
    return body


class NoCacheHandler(http.server.SimpleHTTPRequestHandler):
    def end_headers(self):
        self.send_header("Cache-Control", "no-cache, must-revalidate")
        super().end_headers()

    def do_GET(self):
        url = urllib.parse.urlsplit(self.path)
        if url.path != "/api/metar":
            return super().do_GET()
        q = urllib.parse.parse_qs(url.query).get("ids", [""])[0].upper()
        ids = ",".join([s for s in (p.strip() for p in q.split(",")) if re.fullmatch(r"[A-Z0-9]{4}", s)][:4])
        try:
            if not ids:
                raise ValueError("ids")
            body, code = metar(ids), 200
        except Exception as e:  # 上游失敗時回 502，前端顯示「暫時無法取得」
            body, code = json.dumps({"error": str(e)}).encode(), 400 if str(e) == "ids" else 502
        self.send_response(code)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def log_message(self, fmt, *args):
        pass  # suppress per-request noise


if __name__ == "__main__":
    http.server.test(HandlerClass=NoCacheHandler, port=8000)
