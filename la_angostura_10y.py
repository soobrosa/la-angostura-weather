"""Last 10 years of daily weather for La Angostura (Santa Brigida, Gran Canaria)
from the closest Meteostat synoptic station: Gran Canaria Airport / Gando
(WMO 60030, ICAO GCLP, IATA LPA), ~17.7 km SE of La Angostura, elevation 23 m.

Variables: tmin, tmax (degC), rhum (%), prcp (mm), wspd (km/h).
"""
from datetime import datetime, timedelta, timezone
from meteostat import daily

STATION_ID = "60030"
END = datetime.now(timezone.utc).replace(hour=0, minute=0, second=0, microsecond=0, tzinfo=None)
START = END - timedelta(days=365 * 10 + 3)

OUT = "la_angostura_lpa_daily_10y.csv"

ts = daily(STATION_ID, START, END)
df = ts.fetch()

cols = ["tmin", "tmax", "rhum", "prcp", "wspd"]
df = df[cols].copy()
df.index.name = "date"
df = df.rename(columns={
    "tmin": "tmin_c",
    "tmax": "tmax_c",
    "rhum": "rhum_pct",
    "prcp": "prcp_mm",
    "wspd": "wspd_kmh",
})

df.to_csv(OUT, float_format="%.2f")

n = len(df)
print(f"Wrote {n} rows to {OUT}")
print(f"Range: {df.index.min().date()} -> {df.index.max().date()}")
print()
print("Coverage (non-null %):")
print((df.notna().mean() * 100).round(1).to_string())
print()
print("Annual summary:")
yr = df.copy()
yr["year"] = yr.index.year
agg = yr.groupby("year").agg(
    tmin_min=("tmin_c", "min"),
    tmin_mean=("tmin_c", "mean"),
    tmax_max=("tmax_c", "max"),
    tmax_mean=("tmax_c", "mean"),
    rhum_mean=("rhum_pct", "mean"),
    prcp_total=("prcp_mm", "sum"),
    wspd_mean=("wspd_kmh", "mean"),
    days=("tmin_c", "size"),
)
print(agg.round(1).to_string())
