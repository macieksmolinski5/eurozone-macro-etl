# Eurozone Macroeconomic ETL & Analysis Pipeline

## Project Overview
The goal of this project was to build an end-to-end pipeline to fetch macroeconomic data from the official ECB Data Portal API for four major Eurozone economies (Germany, Italy, France, and Spain) as well as the Eurozone aggregate, tracking two key indicators: HICP inflation and the unemployment rate. The next stage involved processing the data with pandas and building a relational SQLite database, followed by trend analysis in SQL and final data visualization in Python using matplotlib.


## Tech Stack & Architecture
- **Extract & Transform (`01_extract_transform.py`):** Fetches macroeconomic data via HTTP requests (`requests`) from the official ECB Data Portal REST API, cleans date formats and numerical values using `pandas`, maps country and indicator codes, and exports the cleaned dataset to `eurozone_macro_data.csv`.
- **Load & Modeling (`02_load_to_sql.py`):** Designs a relational SQLite database in Third Normal Form (3NF) by normalizing data into dimension tables (`countries`, `indicators`) and a fact table (`eurozone_macro_data`) with primary and foreign key constraints (`PRAGMA foreign_keys = ON`). Creates an index on `observation_date` for faster filtering and builds the `eurozone_macro_data_view` analytical view using OS-independent `pathlib` paths.
- **SQL Analytics (`analytics.sql`):** Performs time-series analysis directly in SQL on `eurozone_macro_data_view` utilizing Common Table Expressions (CTEs) and window functions: `ROW_NUMBER()` to identify historical peak values per country and `LAG()` to calculate month-over-month (MoM) dynamics.
- **Visualization (`03_visualize.py`):** Queries data from the SQLite view into `pandas`, builds a two-panel subplot with a shared timeline in `matplotlib`, overlays the ECB inflation target reference line (`2.0%` via `axhline`), and exports the final chart at 300 DPI.

## Key Findings
![Eurozone Macro Trends](eurozone_macro_trends.png)

- **2022 Inflation Surge:** HICP inflation peaked in the second half of 2022—reaching highs in Italy (~12.6%), Germany (~11.6%), and across the Eurozone aggregate (~10.6%), while France remained noticeably lower (~7.1%) due to government energy price caps.
- **Disinflation & 2026 Rebound:** Rapid disinflation toward the ECB's 2.0% target occurred throughout 2023–2024, followed by a renewed upward rebound in 2026—most pronounced in Italy (~5.6%) and Spain (~5.0%).
- **Labor Market Resilience:** Despite the energy shock and ECB monetary policy tightening, unemployment did not surge—Spain recorded a steady decline from ~15.9% in early 2021 to ~10.3%, while Germany maintained the lowest and most stable rate in the group (3.0%–4.1%).

## How to Run
1. Install dependencies: `pip install -r requirements.txt`
2. Run scripts in order: `01_extract_transform.py` -> `02_load_to_sql.py` -> `03_visualize.py`