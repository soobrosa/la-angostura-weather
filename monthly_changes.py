"""Monthly aggregates of rainfall (sum) and median temperature for the two
stations, laid out as year x month heatmaps. Outputs a self-contained HTML
that is responsive on mobile (4 stacked panels)."""
import numpy as np
import pandas as pd
import plotly.graph_objects as go
from plotly.subplots import make_subplots

OUT = "monthly_changes.html"

MONTHS = ["Jan", "Feb", "Mar", "Apr", "May", "Jun",
          "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"]

# Minimum daily coverage to publish a monthly aggregate.
MIN_DAYS_RAIN = 25  # most months have 28-31; require ~80% coverage
MIN_DAYS_TEMP = 20


def monthly_grids(df, years):
    df = df.copy()
    df["year"] = df["date"].dt.year
    df["month"] = df["date"].dt.month
    df["tmed"] = (df["tmin_c"] + df["tmax_c"]) / 2

    rain = np.full((len(years), 12), np.nan)
    temp = np.full((len(years), 12), np.nan)
    rain_days = np.zeros_like(rain, dtype=int)
    temp_days = np.zeros_like(temp, dtype=int)

    for i, y in enumerate(years):
        for m in range(1, 13):
            sub = df[(df["year"] == y) & (df["month"] == m)]
            if sub.empty:
                continue
            rd = sub["prcp_mm"].notna().sum()
            td = sub["tmed"].notna().sum()
            rain_days[i, m - 1] = rd
            temp_days[i, m - 1] = td
            if rd >= MIN_DAYS_RAIN:
                rain[i, m - 1] = sub["prcp_mm"].sum(skipna=True)
            if td >= MIN_DAYS_TEMP:
                temp[i, m - 1] = sub["tmed"].median(skipna=True)
    return rain, temp, rain_days, temp_days


lpa = pd.read_csv("la_angostura_lpa_daily_10y.csv", parse_dates=["date"])
ter = pd.read_csv("la_angostura_teror_osorio_daily_10y.csv", parse_dates=["date"])

years = sorted(set(lpa["date"].dt.year) | set(ter["date"].dt.year))

lpa_rain, lpa_temp, lpa_rd, lpa_td = monthly_grids(lpa, years)
ter_rain, ter_temp, ter_rd, ter_td = monthly_grids(ter, years)

# Shared color scales across stations for fair comparison.
rain_max = np.nanmax(np.concatenate([lpa_rain.ravel(), ter_rain.ravel()]))
temp_min = np.nanmin(np.concatenate([lpa_temp.ravel(), ter_temp.ravel()]))
temp_max = np.nanmax(np.concatenate([lpa_temp.ravel(), ter_temp.ravel()]))


def hover(grid, days, unit):
    rows = []
    for i, y in enumerate(years):
        row = []
        for m in range(12):
            v = grid[i, m]
            d = days[i, m]
            if np.isnan(v):
                row.append(f"{MONTHS[m]} {y}<br>no data ({d} days)")
            else:
                if unit == "mm":
                    row.append(f"{MONTHS[m]} {y}<br>{v:.1f} mm total<br>{d} days of data")
                else:
                    row.append(f"{MONTHS[m]} {y}<br>{v:.1f} degC median<br>{d} days of data")
        rows.append(row)
    return rows


# Single-column layout works on both desktop and mobile. Plotly will scale
# the figure to the container width.
fig = make_subplots(
    rows=4, cols=1,
    shared_xaxes=False, shared_yaxes=False,
    vertical_spacing=0.06,
    subplot_titles=[
        "LPA airport (24 m) - monthly rainfall (mm)",
        "Teror-Osorio (683 m) - monthly rainfall (mm)",
        "LPA airport (24 m) - median temperature (degC)",
        "Teror-Osorio (683 m) - median temperature (degC)",
    ],
)

# Center each colorbar vertically on its subplot. With 4 rows + 0.06 spacing,
# each subplot is ~0.205 tall; centers approx at 0.895, 0.645, 0.395, 0.145.
CBAR_Y = [0.895, 0.645, 0.395, 0.145]
CBAR_LEN = 0.205

def add_heat(z, days, unit, colorscale, zmin, zmax, row):
    fig.add_trace(go.Heatmap(
        z=z, x=MONTHS, y=years, colorscale=colorscale,
        zmin=zmin, zmax=zmax,
        text=[[f"{v:.0f}" if (not np.isnan(v) and unit == "mm")
               else (f"{v:.1f}" if not np.isnan(v) else "")
               for v in r] for r in z],
        texttemplate="%{text}",
        textfont=dict(size=10),
        hovertext=hover(z, days, unit),
        hoverinfo="text",
        colorbar=dict(
            title=unit,
            x=1.02, xanchor="left",
            y=CBAR_Y[row - 1], yanchor="middle",
            len=CBAR_LEN,
            thickness=12,
        ),
    ), row=row, col=1)

add_heat(lpa_rain, lpa_rd, "mm",   "Blues",    0,        rain_max, 1)
add_heat(ter_rain, ter_rd, "mm",   "Blues",    0,        rain_max, 2)
add_heat(lpa_temp, lpa_td, "degC", "RdYlBu_r", temp_min, temp_max, 3)
add_heat(ter_temp, ter_td, "degC", "RdYlBu_r", temp_min, temp_max, 4)

fig.update_yaxes(
    autorange="reversed",
    tickmode="array", tickvals=years, ticktext=[str(y) for y in years],
)
fig.update_xaxes(tickmode="array", tickvals=MONTHS, ticktext=MONTHS)

fig.update_layout(
    autosize=True,
    height=1400,
    title=dict(
        text="Gran Canaria - monthly rainfall and median temperature, 2016-2026<br>"
             "<sub>blank cells = fewer than 25 (rain) / 20 (temp) days of valid data</sub>",
        x=0.5, xanchor="center",
    ),
    plot_bgcolor="white",
    paper_bgcolor="white",
    margin=dict(l=50, r=70, t=110, b=40),
)

# Use 100% width div + responsive config; inject viewport meta for mobile.
html = fig.to_html(
    include_plotlyjs="cdn",
    full_html=True,
    config={"responsive": True, "displaylogo": False},
    default_width="100%",
    default_height="1400px",
)

mobile_head = (
    '<meta name="viewport" content="width=device-width, initial-scale=1">'
    '<style>'
    'html,body{margin:0;padding:0;background:#fff;}'
    '.plotly-graph-div{width:100%!important;max-width:1300px;margin:0 auto;}'
    '@media (max-width:600px){'
    '  .plotly-graph-div{height:1800px!important;}'
    '}'
    '</style>'
)
html = html.replace("<head>", "<head>" + mobile_head, 1)

with open(OUT, "w") as f:
    f.write(html)
print(f"wrote {OUT}")
