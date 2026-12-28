# Milan Real Estate & Short-Term Rental Investment Analyzer

End-to-end portfolio project examining **21,589 cleaned Airbnb listings in Milan** (September 2026) alongside **City of Milan Open Data** hospitality records (DS593, 2021–2025) to guide short-term rental investment decisions.

🔗 **Live Dashboard (Tableau Public):**  
[Explore the Interactive Dashboard](https://public.tableau.com/views/MilanRealEstateShort-TermRentalInvestmentAnalyzer/Dashboard1?:language=en-US&:sid=&:redirect=auth&:display_count=n&:origin=viz_share_link)

## Executive Summary & Key Findings

1. **Neighborhood Profitability (NIL):**
   - **Duomo** generates the highest average estimated annual revenue (**€22,465/year**, **€352.66/night**, 70.3 occupied days).
   - **Centrale** delivers the optimal balance between nightly price and occupancy (**€20,120/year**, **107.4 occupied days / 29.4% occupancy**).
   - **Buenos Aires – Venezia** (€16,330/year, 82.9 days) and **Maciachini – Maggiolina** (€14,899/year, 86.0 days) stand out as strong secondary options with lower entry costs.

2. **Market Competition & Property Mix:**
   - **Entire home/apt** units account for **88.3%** of all listings and earn roughly 3x more per year than private rooms.
   - **Multi-host operators** (3+ listings) hold **48.8%** of total market share through entire apartments alone.

3. **Supply Growth & Saturation:**
   - Non-hotel accommodations in Milan grew **from 6,928 (2021) to 29,973 (2025)** (+333%), whereas traditional hotels remained stable (**487 → 512**).

---

## Investor Recommendation

Target **entire apartments** (`Entire home/apt`) in high-turnover districts like **Centrale**, **Buenos Aires – Venezia**, or **Maciachini – Maggiolina**, standing out from multi-host agencies through interior design and automated self check-in. Avoid standalone private-room investments due to significantly lower annual returns.

---

## Tech Stack & Workflow

- **Data Sources:** Inside Airbnb (`listings.csv.gz`, `neighbourhoods.geojson`) and City of Milan Open Data (`DS593` facilities, `DS215` monthly tourist stays).
- **Data Cleaning (`Python`, `Pandas`, `NumPy`):** Stripped currency symbols, standardized NIL names, removed price outliers (€15–€2,500/night), and segmented hosts, narrowing **25,338 → 21,589** valid listings (0 duplicates, 0 null prices).
- **Business Queries (`SQL`, `SQLite`):** Stored clean datasets in `sql/milan_airbnb.db` and ran CTE queries to evaluate neighborhood yield, host share, and multi-year supply trends.
- **Visualization (`Tableau Public`):** Merged `neighbourhoods.geojson` with SQL summary outputs into a 1366×768 executive dashboard (`Milan_NIL_Map`, `Price_vs_Occupancy`, `Host_Competition`, `Supply_Growth_Trend`).

---

## Project Layout

```text
milan_airbnb_analyzer/
├── data_raw/        # Original downloads (.csv.gz, .geojson, Milan Open Data)
├── data_clean/      # Cleaned CSV files for SQL and BI
├── scripts/         # Python scripts (01_ispezione.py, 02_pulizia.py, 03_analisi_sql.py)
├── sql/             # SQLite database & aggregated CSV exports
└── README.md
```

*Note: Heavy raw and cleaned data files are excluded via `.gitignore`. Revenue and occupancy figures are estimates created for portfolio purposes.*

---

Built by **Mohamed Hamam**

