"""Compare the LPA (Gran Canaria Airport) Meteostat record with the
Teror-Osorio AEMET record over the shared 10-year window."""
import pandas as pd

pd.set_option("display.width", 200)
pd.set_option("display.max_columns", None)

lpa = pd.read_csv("la_angostura_lpa_daily_10y.csv", parse_dates=["date"])
ter = pd.read_csv("la_angostura_teror_osorio_daily_10y.csv", parse_dates=["date"])

# Normalise units to match LPA (km/h) for wind comparison.
ter["wspd_kmh"] = ter["wspd_ms_mean"] * 3.6
ter["rhum_pct"] = ter["rhum_pct_mean"]
ter = ter.rename(columns={"prcp_mm": "prcp_mm_t",
                          "tmin_c": "tmin_c_t",
                          "tmax_c": "tmax_c_t"})

ter_keep = ter[["date", "tmin_c_t", "tmax_c_t", "rhum_pct",
                "prcp_mm_t", "wspd_kmh"]].rename(columns={
    "tmin_c_t": "tmin_c", "tmax_c_t": "tmax_c", "prcp_mm_t": "prcp_mm",
})

print("=== Teror-Osorio (C656V, 683 m, ~4 km NW of La Angostura) ===")
print(f"Rows: {len(ter)}  Range: {ter['date'].min().date()} -> {ter['date'].max().date()}")
print()
print("Coverage (non-null %):")
print((ter_keep.set_index('date').notna().mean() * 100).round(1).to_string())
print()

print("Annual summary - Teror-Osorio:")
t = ter_keep.set_index("date").copy()
t["year"] = t.index.year
agg = t.groupby("year").agg(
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
print()

# --- Diff vs LPA ---
lpa = lpa.set_index("date")
ter_keep = ter_keep.set_index("date")
common = lpa.index.intersection(ter_keep.index)
print(f"=== Diff vs LPA (over {len(common)} shared days) ===")

l = lpa.loc[common]
r = ter_keep.loc[common]

diff = pd.DataFrame({
    "tmin_c": r["tmin_c"] - l["tmin_c"],
    "tmax_c": r["tmax_c"] - l["tmax_c"],
    "rhum_pct": r["rhum_pct"] - l["rhum_pct"],
    "prcp_mm": r["prcp_mm"] - l["prcp_mm"],
    "wspd_kmh": r["wspd_kmh"] - l["wspd_kmh"],
})
summary = pd.DataFrame({
    "lpa_mean": l[["tmin_c", "tmax_c", "rhum_pct", "prcp_mm", "wspd_kmh"]].mean(),
    "teror_mean": r[["tmin_c", "tmax_c", "rhum_pct", "prcp_mm", "wspd_kmh"]].mean(),
})
summary["teror_minus_lpa"] = summary["teror_mean"] - summary["lpa_mean"]
print(summary.round(2).to_string())
print()

# Annual totals/means side-by-side
ly = l.copy(); ly["year"] = ly.index.year
ry = r.copy(); ry["year"] = ry.index.year
side = pd.DataFrame({
    "tmin_mean_LPA":  ly.groupby("year")["tmin_c"].mean(),
    "tmin_mean_Ter":  ry.groupby("year")["tmin_c"].mean(),
    "tmax_mean_LPA":  ly.groupby("year")["tmax_c"].mean(),
    "tmax_mean_Ter":  ry.groupby("year")["tmax_c"].mean(),
    "rhum_mean_LPA":  ly.groupby("year")["rhum_pct"].mean(),
    "rhum_mean_Ter":  ry.groupby("year")["rhum_pct"].mean(),
    "prcp_sum_LPA":   ly.groupby("year")["prcp_mm"].sum(),
    "prcp_sum_Ter":   ry.groupby("year")["prcp_mm"].sum(),
    "wspd_mean_LPA":  ly.groupby("year")["wspd_kmh"].mean(),
    "wspd_mean_Ter":  ry.groupby("year")["wspd_kmh"].mean(),
})
print("Annual side-by-side (LPA airport vs Teror-Osorio):")
print(side.round(1).to_string())
