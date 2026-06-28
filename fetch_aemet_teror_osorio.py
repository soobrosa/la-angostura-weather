"""Fetch 10 years of daily climate values for AEMET station C656V
Teror - Osorio and write a CSV matching the Meteostat schema we already use.

Reads the AEMET OpenData JWT key from env var AEMET_API_KEY.
"""
import csv
import http.client
import json
import os
import sys
import time
import urllib.parse
import urllib.request
from datetime import date, timedelta

API_KEY = os.environ["AEMET_API_KEY"]
STATION = "C656V"
OUT_CSV = "la_angostura_teror_osorio_daily_10y.csv"

# AEMET caps daily-values queries at 6 months. Walk in ~180-day chunks.
START = date(2016, 5, 9)
END = date(2026, 5, 9)


def _build_chunks(start: date, end: date, days: int = 180):
    cur = start
    while cur <= end:
        nxt = min(cur + timedelta(days=days - 1), end)
        yield (f"{cur.isoformat()}T00:00:00UTC",
               f"{nxt.isoformat()}T23:59:59UTC")
        cur = nxt + timedelta(days=1)


CHUNKS = list(_build_chunks(START, END))

BASE = "https://opendata.aemet.es/opendata/api/valores/climatologicos/diarios/datos"


def _get_json(url: str, retries: int = 6) -> object:
    last_err = None
    for attempt in range(retries):
        req = urllib.request.Request(url, headers={"api_key": API_KEY,
                                                   "Accept": "application/json"})
        try:
            with urllib.request.urlopen(req, timeout=120) as r:
                raw = r.read()
        except urllib.error.HTTPError as e:
            if e.code in (429, 500, 502, 503, 504):
                wait = 2 ** attempt
                print(f"  http {e.code}, retrying in {wait}s", file=sys.stderr)
                time.sleep(wait)
                last_err = e
                continue
            raise
        except (urllib.error.URLError, TimeoutError, ConnectionError,
                http.client.RemoteDisconnected, http.client.BadStatusLine,
                OSError) as e:
            wait = 2 ** attempt
            print(f"  {e!r}, retrying in {wait}s", file=sys.stderr)
            time.sleep(wait)
            last_err = e
            continue
        for enc in ("utf-8", "latin-1", "iso-8859-15"):
            try:
                return json.loads(raw.decode(enc))
            except UnicodeDecodeError:
                continue
        raise RuntimeError("could not decode response")
    raise last_err  # type: ignore[misc]


def fetch_chunk(ini: str, fin: str) -> list[dict]:
    meta_url = f"{BASE}/fechaini/{ini}/fechafin/{fin}/estacion/{STATION}/"
    meta = _get_json(meta_url)
    if meta.get("estado") == 404 and "No hay datos" in meta.get("descripcion", ""):
        return []
    if meta.get("estado") != 200:
        raise RuntimeError(f"metadata response: {meta}")
    return _get_json(meta["datos"])


def to_float(v):
    if v is None or v == "":
        return None
    if isinstance(v, str):
        v = v.replace(",", ".").strip()
        if v in {"Ip", "Acum"}:  # AEMET trace-rain / accumulated flag
            return 0.0
    try:
        return float(v)
    except ValueError:
        return None


def main() -> None:
    rows = []
    for i, (ini, fin) in enumerate(CHUNKS, 1):
        print(f"[{i}/{len(CHUNKS)}] {ini[:10]} -> {fin[:10]}", file=sys.stderr)
        got = fetch_chunk(ini, fin)
        print(f"   {len(got)} rows", file=sys.stderr)
        rows.extend(got)
        time.sleep(0.5)

    # dedupe + sort by date
    by_date = {r["fecha"]: r for r in rows}
    rows = [by_date[k] for k in sorted(by_date)]

    fieldnames = ["date", "tmin_c", "tmax_c", "rhum_pct_mean",
                  "rhum_pct_min", "rhum_pct_max", "prcp_mm",
                  "wspd_ms_mean", "wgust_ms_max"]
    with open(OUT_CSV, "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=fieldnames)
        w.writeheader()
        for r in rows:
            w.writerow({
                "date": r["fecha"],
                "tmin_c": to_float(r.get("tmin")),
                "tmax_c": to_float(r.get("tmax")),
                "rhum_pct_mean": to_float(r.get("hrMedia")),
                "rhum_pct_min": to_float(r.get("hrMin")),
                "rhum_pct_max": to_float(r.get("hrMax")),
                "prcp_mm": to_float(r.get("prec")),
                "wspd_ms_mean": to_float(r.get("velmedia")),
                "wgust_ms_max": to_float(r.get("racha")),
            })

    print(f"wrote {len(rows)} rows to {OUT_CSV}")


if __name__ == "__main__":
    main()
