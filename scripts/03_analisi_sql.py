from pathlib import Path  # Manage folder paths safely across Windows/Mac/Linux
import sqlite3  # Built-in Python SQL module to create and query SQLite databases
import pandas as pd  # Used to read cleaned CSVs and export query results to CSV for Tableau

BASE_DIR = Path(__file__).resolve().parent.parent  # Move up from scripts/ to the project root folder
CLEAN_DIR = BASE_DIR / "data_clean"  # Folder containing the CSVs produced in Phase 2
SQL_DIR = BASE_DIR / "sql"  # Folder where we will save the SQLite database, .sql queries, and aggregated CSVs
SQL_DIR.mkdir(parents=True, exist_ok=True)  # Create sql/ if it does not exist yet

db_path = SQL_DIR / "milan_airbnb.db"  # Path to the local SQLite database file
conn = sqlite3.connect(db_path)  # Open (or create) the connection to the SQLite database

# --- 1. LOAD CLEANED CSVS INTO SQLITE ---
df_listings = pd.read_csv(CLEAN_DIR / "milano_listings_clean.csv")  # Read cleaned listings
df_presenze = pd.read_csv(CLEAN_DIR / "milano_presenze_clean.csv")  # Read DS215 monthly attendance
df_strutture = pd.read_csv(CLEAN_DIR / "milano_strutture_clean.csv")  # Read DS593 accommodation facilities

df_listings.to_sql("listings", conn, if_exists="replace", index=False)  # Create/overwrite SQL table listings
df_presenze.to_sql("presenze_mensili", conn, if_exists="replace", index=False)  # Create/overwrite table presenze_mensili
df_strutture.to_sql("strutture_ricettive", conn, if_exists="replace", index=False)  # Create/overwrite table strutture_ricettive

# --- 2. QUESTION 1: PROFITABILITY BY NEIGHBORHOOD (NIL) ---
query_d1 = """
WITH metriche_nil AS ( -- Create a temporary table with metrics for each neighborhood (NIL)
    SELECT
        neighbourhood_cleansed AS nil, -- Normalized neighborhood/NIL name
        COUNT(*) AS num_annunci, -- Total number of active/valid listings in the neighborhood
        ROUND(AVG(price_clean), 2) AS prezzo_medio_notte, -- Average nightly price
        ROUND(AVG(estimated_occupancy_l365d), 1) AS occupazione_media_gg, -- Estimated occupancy days over the last 365 days
        ROUND(AVG(estimated_revenue_calc), 0) AS fatturato_medio_annuo, -- Estimated average annual revenue per listing
        ROUND(SUM(estimated_revenue_calc), 0) AS fatturato_totale_nil -- Total estimated revenue for the neighborhood
    FROM listings -- Cleaned listings table
    GROUP BY neighbourhood_cleansed -- Group one row per neighborhood
    HAVING COUNT(*) >= 30 -- Exclude micro-neighborhoods with very few listings (less noisy for the investor)
)
SELECT
    nil, -- Neighborhood
    num_annunci, -- Supply volume
    prezzo_medio_notte, -- Estimated average ADR
    occupazione_media_gg, -- Average occupancy in days/year
    ROUND(occupazione_media_gg / 365.0 * 100, 1) AS tasso_occupazione_pct, -- Convert days into occupancy %
    fatturato_medio_annuo, -- Average revenue per listing
    fatturato_totale_nil -- Overall economic size of the NIL
FROM metriche_nil -- Read from the CTE computed above
ORDER BY fatturato_medio_annuo DESC -- Order from the most profitable neighborhood per single listing
LIMIT 15; -- Show top 15 neighborhoods
"""
df_d1 = pd.read_sql_query(query_d1, conn)  # Execute SQL query and load result into DataFrame
print("=== DOMANDA 1: TOP 15 QUARTIERI PER FATTURATO MEDIO ANNUO ===")  # Output header
print(df_d1)  # Print table in terminal
df_d1.to_csv(SQL_DIR / "report_d1_redditivita_nil.csv", index=False)  # Export for Tableau

# --- 3. QUESTION 2: COMPETITION, PROPERTY TYPE, AND MULTI-HOST ---
query_d2 = """
SELECT
    room_type, -- Property type (Entire home/apt, Private room, etc.)
    host_type, -- Multi-host vs Single/small host
    COUNT(*) AS num_annunci, -- Listing count in the segment
    ROUND(COUNT(*) * 100.0 / SUM(COUNT(*)) OVER (), 1) AS quota_mercato_pct, -- % market share of the cleaned total
    ROUND(AVG(price_clean), 2) AS prezzo_medio_notte, -- Average nightly price
    ROUND(AVG(estimated_occupancy_l365d), 1) AS occupazione_media_gg, -- Average occupancy in days
    ROUND(AVG(estimated_revenue_calc), 0) AS fatturato_medio_annuo -- Estimated average annual revenue
FROM listings -- Listings table
GROUP BY room_type, host_type -- Cross-tabulate room type and host type
ORDER BY num_annunci DESC; -- Order by listing volume
"""
df_d2 = pd.read_sql_query(query_d2, conn)  # Execute Question 2 query
print("\n=== DOMANDA 2: ROOM_TYPE VS HOST_TYPE ===")  # Output header
print(df_d2)  # Print table
df_d2.to_csv(SQL_DIR / "report_d2_concorrenza_tipologia.csv", index=False)  # Export for Tableau

# --- 4. QUESTION 3: SATURATION (SUPPLY) VS DEMAND (HISTORICAL FLOWS/FACILITIES) ---
query_d3 = """
SELECT
    Anno AS anno, -- Reference year from the municipal dataset
    Tipo_struttura, -- Clean alias for facility type
    Numero_strutture, -- Number of registered facilities
    Numero_Letti, -- Total bed capacity
    Capienza_media -- Average beds per facility
FROM (
    SELECT
        Anno,
        "Tipo struttura" AS Tipo_struttura, -- Rename to avoid spaces in export
        "Numero strutture" AS Numero_strutture,
        "Numero Letti" AS Numero_Letti,
        "Capienza media" AS Capienza_media
    FROM strutture_ricettive -- DS593 table
)
ORDER BY anno DESC, Numero_strutture DESC; -- Order from most recent years
"""
df_d3 = pd.read_sql_query(query_d3, conn)  # Execute historical facilities query
print("\n=== DOMANDA 3: STRUTTURE RICETTIVE MILANO (DS593) ===")  # Output header
print(df_d3.head(15))  # Show first 15 rows
df_d3.to_csv(SQL_DIR / "report_d3_strutture_milano.csv", index=False)  # Export for Tableau

# Export also the full NIL table (without LIMIT 15) for the Tableau map
query_nil_full = """
SELECT
    neighbourhood_cleansed AS nil, -- Join key with neighbourhoods.geojson
    COUNT(*) AS num_annunci, -- Airbnb supply in the NIL
    SUM(CASE WHEN host_type = 'Multi-host' THEN 1 ELSE 0 END) AS annunci_multi_host, -- Multi-host count
    ROUND(SUM(CASE WHEN host_type = 'Multi-host' THEN 1 ELSE 0 END) * 100.0 / COUNT(*), 1) AS share_multi_host_pct, -- % agencies/multi-hosts
    ROUND(AVG(price_clean), 2) AS prezzo_medio_notte, -- Average price
    ROUND(AVG(estimated_occupancy_l365d), 1) AS occupazione_media_gg, -- Average occupancy
    ROUND(AVG(estimated_revenue_calc), 0) AS fatturato_medio_annuo, -- Estimated average revenue
    ROUND(SUM(estimated_revenue_calc), 0) AS fatturato_totale_nil -- Estimated total revenue
FROM listings
GROUP BY neighbourhood_cleansed;
"""
df_nil_full = pd.read_sql_query(query_nil_full, conn)  # Compute full dataset by neighborhood
df_nil_full.to_csv(SQL_DIR / "tableau_nil_summary.csv", index=False)  # Save CSV ready for the map

conn.close()  # Close SQLite connection cleanly
print("\nFile creati in sql/:", [p.name for p in sorted(SQL_DIR.iterdir())])  # Visual confirmation of export
