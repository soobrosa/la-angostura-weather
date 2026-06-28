"""Daily rainfall in La Angostura (proxied by AEMET Teror-Osorio, 683 m,
~4 km away) for the previous 180 days. Outputs a self-contained HTML."""
import pandas as pd
import plotly.graph_objects as go

OUT = "rainfall_last_180d.html"
CSV = "la_angostura_teror_osorio_daily_10y.csv"
WINDOW_DAYS = 180

TER_C = "#268bd2"

df = pd.read_csv(CSV, parse_dates=["date"])
df = df.sort_values("date")

end = df["date"].max()
start = end - pd.Timedelta(days=WINDOW_DAYS - 1)
win = df[(df["date"] >= start) & (df["date"] <= end)].copy()

total = win["prcp_mm"].sum(skipna=True)
rainy_days = int((win["prcp_mm"] > 0).sum())
max_day = win.loc[win["prcp_mm"].idxmax()] if win["prcp_mm"].notna().any() else None

fig = go.Figure()
fig.add_trace(go.Bar(
    x=win["date"], y=win["prcp_mm"],
    marker_color=TER_C, opacity=0.85,
    name="daily rainfall",
    hovertemplate="%{x|%Y-%m-%d}<br>%{y:.1f} mm<extra></extra>",
))

subtitle_bits = [
    f"{start.date()} -> {end.date()}",
    f"total {total:.1f} mm",
    f"{rainy_days} rainy days",
]
if max_day is not None and pd.notna(max_day["prcp_mm"]):
    subtitle_bits.append(
        f"wettest {max_day['date'].date()} ({max_day['prcp_mm']:.1f} mm)"
    )

fig.update_layout(
    title=dict(
        text="La Angostura - daily rainfall, previous 180 days "
             "(Teror-Osorio, 683 m, ~4 km)<br>"
             f"<sub>{' | '.join(subtitle_bits)}</sub>",
        x=0.5, xanchor="center",
    ),
    height=520,
    width=1200,
    plot_bgcolor="white",
    paper_bgcolor="white",
    margin=dict(l=70, r=30, t=90, b=60),
    bargap=0.1,
    xaxis=dict(title="date", showgrid=True, gridcolor="#e8e8e8", zeroline=False),
    yaxis=dict(title="prcp (mm)", showgrid=True, gridcolor="#e8e8e8", zeroline=False),
)

fig.write_html(OUT, include_plotlyjs="cdn", full_html=True,
               config={"responsive": True, "displaylogo": False})
print(f"wrote {OUT}")
print(f"window: {start.date()} -> {end.date()} ({len(win)} days)")
print(f"total: {total:.1f} mm, rainy days: {rainy_days}")
