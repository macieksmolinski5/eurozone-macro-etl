import pandas as pd
import sqlite3
import matplotlib.pyplot as plt

from pathlib import Path

from matplotlib.axes import Axes

ax1: Axes
ax2: Axes

db_path = Path(__file__).resolve().parent / "eurozone_macro_data.db"

with sqlite3.connect(db_path) as conn:
    df = pd.read_sql_query("SELECT * FROM eurozone_macro_data_view", conn)

df['observation_date'] = pd.to_datetime(df['observation_date'], format='%Y-%m-%d', errors='coerce')
df = df.sort_values("observation_date")

fig, (ax1, ax2) = plt.subplots(2, 1, figsize=(12, 9), sharex=True) 
df_hicp = df[df["indicator_name"] == "Harmonised Index of Consumer Prices"]
df_unemp = df[df["indicator_name"] == "Unemployment Rate"]
for country, group in df_hicp.groupby("country_name"):
    ax1.plot(group["observation_date"], group["value"], label=country)

ax1.axhline(2.0,linestyle ="--", color="black",label="ECB Target (2.0%)")

for country, group in df_unemp.groupby("country_name"):
    ax2.plot(group["observation_date"], group["value"], label=country)

ax1.set_title("Eurozone HICP Inflation (%)")
ax1.set_ylabel("%")
ax1.grid(True, alpha=0.3)
ax1.legend()

ax2.set_title("Unemployment Rate (%)")
ax2.set_ylabel("%")
ax2.grid(True, alpha=0.3)
ax2.legend()

output_path=Path(__file__).resolve().parent / "eurozone_macro_trends.png"

plt.tight_layout()
fig.savefig(output_path, dpi=300, bbox_inches="tight")