import sqlite3
import pandas as pd
from pathlib import Path

base_dir = Path(__file__).resolve().parent
csv_path = base_dir/ "eurozone_macro_data.csv"
db_path = base_dir/"eurozone_macro_data.db"

countries = [('U2','Eurozone'),('DE','Germany'),('FR','France'),('IT','Italy'),('ES','Spain')]
indicators = [('HICP','Harmonised Index of Consumer Prices'),('UNEMPLOYMENT','Unemployment Rate')]
final_df = pd.read_csv(csv_path)

conn = sqlite3.connect(db_path)
cursor = conn.cursor()
cursor.execute("PRAGMA foreign_keys = ON;")
cursor.execute("""
CREATE TABLE IF NOT EXISTS countries (
    country_code TEXT PRIMARY KEY,
    country_name TEXT NOT NULL
);
""")

cursor.execute("""
CREATE TABLE IF NOT EXISTS indicators (
    indicator_code TEXT PRIMARY KEY,
    indicator_name TEXT NOT NULL
);
""")

cursor.execute("""
CREATE TABLE IF NOT EXISTS eurozone_macro_data (
    observation_date DATE NOT NULL,
    value REAL NOT NULL,
    country_code TEXT NOT NULL,
    indicator_code TEXT NOT NULL,
    PRIMARY KEY (observation_date, country_code, indicator_code),
    FOREIGN KEY (country_code) REFERENCES countries(country_code),
    FOREIGN KEY (indicator_code) REFERENCES indicators(indicator_code)
);
""")

cursor.executemany(
    "INSERT OR IGNORE INTO countries (country_code, country_name) VALUES (?, ?)",
    countries
)
cursor.executemany(
    "INSERT OR IGNORE INTO indicators (indicator_code, indicator_name) VALUES (?, ?)",
    indicators
)

cursor.executemany(
    "INSERT OR IGNORE INTO eurozone_macro_data (observation_date, value, country_code, indicator_code) VALUES (?, ?, ?, ?)",
    final_df[['observation_date', 'value', 'country_code', 'indicator_code']].values.tolist()
)
cursor.execute("CREATE INDEX IF NOT EXISTS idx_observation_date ON eurozone_macro_data (observation_date);")


cursor.execute("""
create view if not EXISTS eurozone_macro_data_view as
select
    eurozone_macro_data.observation_date,
    eurozone_macro_data.value,
    countries.country_name,
    indicators.indicator_name

FROM eurozone_macro_data
JOIN countries ON eurozone_macro_data.country_code = countries.country_code
JOIN indicators ON eurozone_macro_data.indicator_code = indicators.indicator_code;
""")

conn.commit()
print("Data loaded into SQLite database successfully.")
print("Sample data from eurozone_macro_data table:")
sample_data = cursor.execute('SELECT * FROM eurozone_macro_data LIMIT 5').fetchall()
for row in sample_data:
    print(row)  
conn.close()
