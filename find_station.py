"""Locate the Meteostat station nearest to La Angostura (Santa Brigida, Gran Canaria)."""
from meteostat import stations, Point
import pandas as pd

LAT, LON = 28.0394, -15.5172  # La Angostura valley, Santa Brigida, Gran Canaria

pd.set_option("display.max_columns", None)
pd.set_option("display.width", 200)

nearby = stations.nearby(Point(LAT, LON), radius=120000, limit=15)
print(nearby.to_string())
print()
for sid in nearby.index[:3]:
    print(stations.meta(sid))
