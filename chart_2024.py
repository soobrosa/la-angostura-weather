"""5-panel comparison chart for 2024: LPA airport vs Teror-Osorio."""
import matplotlib.pyplot as plt
import matplotlib.dates as mdates
import pandas as pd

YEAR = 2024
OUT = f"lpa_vs_teror_{YEAR}.png"

lpa = pd.read_csv("la_angostura_lpa_daily_10y.csv", parse_dates=["date"])
ter = pd.read_csv("la_angostura_teror_osorio_daily_10y.csv", parse_dates=["date"])
ter["wspd_kmh"] = ter["wspd_ms_mean"] * 3.6
ter["rhum_pct"] = ter["rhum_pct_mean"]

lpa = lpa[lpa["date"].dt.year == YEAR].set_index("date")
ter = ter[ter["date"].dt.year == YEAR].set_index("date")

plt.rcParams.update({
    "font.family": "DejaVu Sans",
    "axes.spines.top": False,
    "axes.spines.right": False,
    "axes.grid": True,
    "grid.color": "#e0e0e0",
    "grid.linewidth": 0.5,
})

LPA_C = "#d33682"
TER_C = "#268bd2"

fig, axes = plt.subplots(5, 1, figsize=(12, 13), sharex=True)

def line(ax, col_lpa, col_ter, lpa_label, ter_label, ylabel, title,
         lpa_fmt="-", ter_fmt="-", lw=1.0):
    ax.plot(lpa.index, lpa[col_lpa], lpa_fmt, color=LPA_C, lw=lw, label=lpa_label)
    ax.plot(ter.index, ter[col_ter], ter_fmt, color=TER_C, lw=lw, label=ter_label)
    ax.set_ylabel(ylabel)
    ax.set_title(title, loc="left", fontsize=11, fontweight="bold")
    ax.legend(loc="upper right", fontsize=9, frameon=False)

line(axes[0], "tmax_c", "tmax_c",
     "LPA airport (24 m)", "Teror-Osorio (683 m)",
     "tmax (degC)", f"Daily maximum temperature - {YEAR}")
line(axes[1], "tmin_c", "tmin_c",
     "LPA airport", "Teror-Osorio",
     "tmin (degC)", f"Daily minimum temperature - {YEAR}")
line(axes[2], "rhum_pct", "rhum_pct",
     "LPA airport", "Teror-Osorio",
     "relative humidity (%)", f"Mean daily humidity - {YEAR}")

# precipitation as bars side-by-side
ax = axes[3]
ax.bar(lpa.index, lpa["prcp_mm"], width=1.0, color=LPA_C, alpha=0.85, label="LPA airport")
ax.bar(ter.index, ter["prcp_mm"], width=1.0, color=TER_C, alpha=0.6, label="Teror-Osorio")
ax.set_ylabel("prcp (mm)")
ax.set_title(f"Daily precipitation - {YEAR}", loc="left", fontsize=11, fontweight="bold")
ax.legend(loc="upper right", fontsize=9, frameon=False)

line(axes[4], "wspd_kmh", "wspd_kmh",
     "LPA airport", "Teror-Osorio",
     "wind speed (km/h)", f"Daily mean wind - {YEAR}")

axes[-1].xaxis.set_major_locator(mdates.MonthLocator())
axes[-1].xaxis.set_major_formatter(mdates.DateFormatter("%b"))
axes[-1].set_xlabel("")

fig.suptitle(
    "Gran Canaria 2024: LPA airport (coast, 24 m) vs Teror-Osorio (683 m, ~4 km from La Angostura)",
    fontsize=12, y=0.995,
)
plt.tight_layout(rect=(0, 0, 1, 0.985))
plt.savefig(OUT, dpi=150, bbox_inches="tight", facecolor="white")
print(f"wrote {OUT}")
