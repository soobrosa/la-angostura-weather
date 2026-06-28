"""Interactive 5-panel comparison: LPA airport vs Teror-Osorio,
with a dropdown to pick the year. Outputs a self-contained HTML file."""
import pandas as pd
import plotly.graph_objects as go
from plotly.subplots import make_subplots

OUT = "lpa_vs_teror_interactive.html"

LPA_C = "#d33682"
TER_C = "#268bd2"

lpa = pd.read_csv("la_angostura_lpa_daily_10y.csv", parse_dates=["date"])
ter = pd.read_csv("la_angostura_teror_osorio_daily_10y.csv", parse_dates=["date"])
ter["wspd_kmh"] = ter["wspd_ms_mean"] * 3.6
ter["rhum_pct"] = ter["rhum_pct_mean"]

years = sorted(set(lpa["date"].dt.year) | set(ter["date"].dt.year))

PANELS = [
    ("tmax_c",   "tmax_c",   "tmax (degC)",            "Daily maximum temperature"),
    ("tmin_c",   "tmin_c",   "tmin (degC)",            "Daily minimum temperature"),
    ("rhum_pct", "rhum_pct", "relative humidity (%)",  "Mean daily humidity"),
    ("prcp_mm",  "prcp_mm",  "prcp (mm)",              "Daily precipitation"),
    ("wspd_kmh", "wspd_kmh", "wind speed (km/h)",      "Daily mean wind"),
]

fig = make_subplots(
    rows=5, cols=1, shared_xaxes=False, vertical_spacing=0.04,
    subplot_titles=[p[3] for p in PANELS],
)

# Build one trace pair per (year, panel). We'll toggle visibility via dropdown.
# Trace ordering: for each year, [lpa_p0, ter_p0, lpa_p1, ter_p1, ...]
n_panels = len(PANELS)
total_traces_per_year = n_panels * 2

for yr in years:
    l = lpa[lpa["date"].dt.year == yr]
    t = ter[ter["date"].dt.year == yr]
    for row, (col_lpa, col_ter, ylab, title) in enumerate(PANELS, start=1):
        is_bar = (col_lpa == "prcp_mm")
        if is_bar:
            fig.add_trace(go.Bar(
                x=l["date"], y=l[col_lpa], name="LPA airport (24 m)",
                marker_color=LPA_C, opacity=0.85, legendgroup="LPA",
                showlegend=(row == 1), visible=False,
            ), row=row, col=1)
            fig.add_trace(go.Bar(
                x=t["date"], y=t[col_ter], name="Teror-Osorio (683 m)",
                marker_color=TER_C, opacity=0.6, legendgroup="TER",
                showlegend=(row == 1), visible=False,
            ), row=row, col=1)
        else:
            fig.add_trace(go.Scatter(
                x=l["date"], y=l[col_lpa], mode="lines",
                name="LPA airport (24 m)", line=dict(color=LPA_C, width=1.2),
                legendgroup="LPA", showlegend=(row == 1), visible=False,
            ), row=row, col=1)
            fig.add_trace(go.Scatter(
                x=t["date"], y=t[col_ter], mode="lines",
                name="Teror-Osorio (683 m)", line=dict(color=TER_C, width=1.2),
                legendgroup="TER", showlegend=(row == 1), visible=False,
            ), row=row, col=1)

# Default to most recent full-ish year (2024 if present, else last).
default_year = 2024 if 2024 in years else years[-1]

def visibility_for(year):
    vis = [False] * (len(years) * total_traces_per_year)
    idx = years.index(year) * total_traces_per_year
    for k in range(total_traces_per_year):
        vis[idx + k] = True
    return vis

for i, tr in enumerate(fig.data):
    tr.visible = visibility_for(default_year)[i]

buttons = [
    dict(label=str(y), method="update",
         args=[{"visible": visibility_for(y)},
               {"title.text": title_for_year(y) if False else
                f"Gran Canaria {y}: LPA airport (coast, 24 m) vs Teror-Osorio (683 m, ~4 km from La Angostura)"}])
    for y in years
]

# y-axis labels
for row, (_, _, ylab, _) in enumerate(PANELS, start=1):
    fig.update_yaxes(title_text=ylab, row=row, col=1)

fig.update_layout(
    height=1100,
    width=1200,
    title=dict(
        text=f"Gran Canaria {default_year}: LPA airport (coast, 24 m) vs Teror-Osorio (683 m, ~4 km from La Angostura)",
        x=0.5, xanchor="center",
    ),
    plot_bgcolor="white",
    paper_bgcolor="white",
    legend=dict(orientation="h", yanchor="bottom", y=1.02, xanchor="right", x=1),
    barmode="overlay",
    updatemenus=[dict(
        type="dropdown",
        buttons=buttons,
        x=0.0, xanchor="left",
        y=1.08, yanchor="top",
        showactive=True,
        active=years.index(default_year),
    )],
    annotations=[
        *fig.layout.annotations,  # keep the subplot titles
        dict(x=0.0, y=1.115, xref="paper", yref="paper",
             text="<b>Year:</b>", showarrow=False, xanchor="right"),
    ],
    margin=dict(l=70, r=30, t=130, b=50),
)

for axis in fig.layout:
    if axis.startswith("xaxis") or axis.startswith("yaxis"):
        fig.layout[axis].showgrid = True
        fig.layout[axis].gridcolor = "#e8e8e8"
        fig.layout[axis].zeroline = False

fig.write_html(OUT, include_plotlyjs="cdn", full_html=True)
print(f"wrote {OUT} (default year shown: {default_year})")
