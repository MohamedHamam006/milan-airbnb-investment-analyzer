# Milan Real Estate & Short-Term Rental Investment Analyzer

Interactive end-to-end portfolio project analyzing **21,589 cleaned Milan Airbnb listings** (Inside Airbnb snapshot, September 2026) combined with **Open Data Comune di Milano** hospitality records (DS593, 2021–2025) to answer three core real-estate investment questions.

🔗 **Live Dashboard (Tableau Public):**  
[Explore the Interactive Dashboard](https://public.tableau.com/views/MilanRealEstateShort-TermRentalInvestmentAnalyzer/Dashboard1?:language=en-US&:sid=&:redirect=auth&:display_count=n&:origin=viz_share_link)

---

## Executive Summary & Key Findings

1. **Profitability by Neighborhood (NIL):**
   - **Duomo** leads in average estimated annual revenue (**€22,465/year**, avg price **€352.66/night**, 70.3 occupied days).
   - **Centrale** offers the strongest *price-to-occupancy sweet spot* (**€20,120/year**, **107.4 occupied days / 29.4% occupancy**).
   - Secondary high-efficiency areas like **Buenos Aires – Venezia** (€16,330/year, 82.9 days) and **Maciachini – Maggiolina** (€14,899/year, 86.0 days) provide strong rotation at lower entry prices.

2. **Competition & Property Strategy:**
   - **Entire home/apt** listings dominate the market (**88.3%** combined share), generating ~3x more annual revenue than private rooms.
   - **Multi-host operators** (3+ listings) control **48.8%** of the entire market via entire-home listings alone, raising the bar on pricing strategy, design, and guest experience.

3. **Supply Saturation vs. Market Trend:**
   - Extra-hotel accommodations in Milan surged **from 6,928 (2021) to 29,973 (2025)** (+333%), while traditional hotels stayed nearly flat (**487 → 512** structures).

---

## Investor Recommendation

Focus on **entire apartments** (`Entire home/apt`) in balanced high-rotation corridors such as **Centrale**, **Buenos Aires – Venezia**, or **Maciachini – Maggiolina**, differentiating via interior design and frictionless self check-in to compete with professional multi-host agencies. Avoid pure private-room plays as a standalone investment.

---

## Project Architecture & Tech Stack

- **Data Sources:** Inside Airbnb (`listings.csv.gz`, `neighbourhoods.geojson`) & Open Data Comune di Milano (`DS593` accommodation structures, `DS215` monthly tourist presences).
- **Data Cleaning & Validation (`Python`, `Pandas`, `NumPy`):**
  - Cleaned currency strings (`$`, `€`, `,`), normalized neighborhood names, filtered extreme outliers (€15–€2,500/night), and classified hosts (`Multi-host` vs `Single/Small host`).
  - Reduced raw dataset from **25,338 → 21,589** validated listings (0 duplicates, 0 null prices).
- **Business Analysis (`SQL`, `SQLite`):**
  - Loaded clean tables into `sql/milan_airbnb.db` and executed CTE/aggregation queries for NIL profitability, host competition, and historical supply growth.
- **Data Visualization (`Tableau Public`):**
  - Joined `neighbourhoods.geojson` with SQL-aggregated KPIs to build an interactive 1366×768 executive dashboard (`Milan_NIL_Map`, `Price_vs_Occupancy`, `Host_Competition`, `Supply_Growth_Trend`).

---

## Repository Structure

```text
milan_airbnb_analyzer/
├── data_raw/        # Raw downloads (Airbnb .csv.gz, .geojson & Milan Open Data)
├── data_clean/      # Cleaned CSV datasets ready for SQL/BI
├── scripts/
│   ├── 01_ispezione.py
│   ├── 02_pulizia.py
│   └── 03_analisi_sql.py
├── sql/             # SQLite DB & aggregated CSV outputs for Tableau Public
└── README.md
```

*Note: Raw `.csv.gz` and heavy local files are excluded from GitHub. Estimates are built for educational and portfolio purposes.*

---
Built by **Mohamed Hamam**
