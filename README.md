# la-angostura-weather

Weather charts for La Angostura (Santa Brígida, Gran Canaria), built from two
daily climate records over a 10-year window:

- **LPA** — Gran Canaria Airport / Gando (Meteostat WMO 60030), ~17.7 km SE.
- **Teror-Osorio** — AEMET station C656V (683 m), ~4 km away.

## Data

| File | Source | Script |
|---|---|---|
| `la_angostura_lpa_daily_10y.csv` | Meteostat | `la_angostura_10y.py` |
| `la_angostura_teror_osorio_daily_10y.csv` | AEMET OpenData | `fetch_aemet_teror_osorio.py` |

The AEMET fetcher reads its OpenData JWT key from the `AEMET_API_KEY`
environment variable. Meteostat needs no key.

```bash
export AEMET_API_KEY="<your AEMET OpenData key>"
python3 fetch_aemet_teror_osorio.py
python3 la_angostura_10y.py
```

## Charts

| Script | Output |
|---|---|
| `chart_2024.py` | `lpa_vs_teror_2024.png` — 5-panel static comparison |
| `chart_interactive.py` | `lpa_vs_teror_interactive.html` — same, with a year dropdown |
| `rainfall_last_180d.py` | `rainfall_last_180d.html` — last 180 days of rainfall |
| `monthly_changes.py` | `monthly_changes.html` — year × month heatmaps |
| `compare_lpa_vs_teror.py` | console comparison over the shared window |
| `find_station.py` | lists Meteostat stations nearest La Angostura |

## Dependencies

`meteostat`, `pandas`, `numpy`, `plotly`, `matplotlib`.
