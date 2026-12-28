from pathlib import Path  # Manage file paths safely across operating systems
import numpy as np  # Provide numerical functions such as np.nan for missing values
import pandas as pd  # Main library to load, clean, and save data tables

BASE_DIR = Path(__file__).resolve().parent.parent  # Move up from scripts/ to the project root folder
RAW_DIR = BASE_DIR / "data_raw"  # Folder containing the original downloaded files
CLEAN_DIR = BASE_DIR / "data_clean"  # Destination folder for the cleaned CSVs
CLEAN_DIR.mkdir(parents=True, exist_ok=True)  # Create data_clean/ if it doesn't exist yet, without raising errors

# --- 1. LOAD LISTINGS ---
listings_path = RAW_DIR / "listings.csv.gz"  # Path to the raw Airbnb Milan file
df = pd.read_csv(listings_path, compression="gzip", low_memory=False)  # Load all 90 columns and rows

# --- 2. CLEAN PRICE AND NUMERIC METRICS ---
df["price_clean"] = (  # Create the numeric nightly price column
    df["price"]  # Take the original text column (e.g., "$203.37")
    .astype(str)  # Convert everything to string to avoid errors on potential NaNs
    .str.replace("$", "", regex=False)  # Remove the dollar sign
    .str.replace("€", "", regex=False)  # Remove any potential euro sign
    .str.replace(",", "", regex=False)  # Remove thousands commas
    .str.strip()  # Remove leading/trailing whitespace
)
df["price_clean"] = pd.to_numeric(df["price_clean"], errors="coerce")  # Convert to float; invalid values become NaN

for col in [  # List of key numeric columns to normalize
    "accommodates",
    "bedrooms",
    "beds",
    "minimum_nights",
    "availability_365",
    "number_of_reviews",
    "estimated_occupancy_l365d",
    "estimated_revenue_l365d",
    "review_scores_rating",
    "calculated_host_listings_count",
]:
    df[col] = pd.to_numeric(df[col], errors="coerce")  # Enforce numeric type converting any dirty text to NaN

# --- 3. CLEAN TEXT AND CATEGORIES ---
df["neighbourhood_cleansed"] = (  # Normalize neighborhood/NIL name for consistent joins with GeoJSON and SQL
    df["neighbourhood_cleansed"].astype(str).str.strip().str.upper()  # Remove extra spaces and standardize to uppercase
)
df["room_type"] = df["room_type"].astype(str).str.strip()  # Clean extra spaces in property room type
df["host_type"] = np.where(  # Classify listing based on number of listings managed by the same host
    df["calculated_host_listings_count"] >= 3, "Multi-host", "Host singolo/piccolo"
)

# --- 4. FILTER OUTLIERS AND INACTIVE/INVALID LISTINGS ---
righe_iniziali = len(df)  # Save initial row count for the cleaning report
df_clean = df[  # Filter only listings useful for investment analysis
    df["price_clean"].notna()  # Exclude rows without a valid numeric price
    & (df["price_clean"] >= 15)  # Remove 0€ or unrealistic prices (below 15/night)
    & (df["price_clean"] <= 2500)  # Remove extreme outliers (above 2,500/night)
    & df["latitude"].notna()  # Require valid latitude for maps
    & df["longitude"].notna()  # Require valid longitude for maps
].copy()  # Create an independent copy to avoid SettingWithCopyWarning

# Calculate a backup revenue estimate if estimated_revenue_l365d is missing
df_clean["estimated_revenue_calc"] = np.where(  # Use official Airbnb figure if present, otherwise estimate price * occupancy
    df_clean["estimated_revenue_l365d"].notna(),
    df_clean["estimated_revenue_l365d"],
    df_clean["price_clean"] * df_clean["estimated_occupancy_l365d"].fillna(0),
)

# Select only useful columns for SQL and Tableau (lighter and cleaner)
colonne_utili = [  # Explicit list of columns to export
    "id",
    "name",
    "host_id",
    "host_name",
    "host_type",
    "calculated_host_listings_count",
    "neighbourhood_cleansed",
    "latitude",
    "longitude",
    "property_type",
    "room_type",
    "accommodates",
    "bedrooms",
    "beds",
    "price",
    "price_clean",
    "minimum_nights",
    "availability_365",
    "number_of_reviews",
    "estimated_occupancy_l365d",
    "estimated_revenue_l365d",
    "estimated_revenue_calc",
    "review_scores_rating",
    "license",
]
df_clean[colonne_utili].to_csv(CLEAN_DIR / "milano_listings_clean.csv", index=False)  # Save clean CSV without index column

# --- 5. CLEAN TOURISM DATASET (DS215) ---
ds215_path = RAW_DIR / "ds215_presenze_mensili.csv"  # Path to Milan Municipality monthly attendance file
df_turismo = pd.read_csv(ds215_path, sep=None, engine="python")  # Load CSV auto-detecting separator
df_turismo["anno"] = pd.to_numeric(df_turismo["anno"], errors="coerce")  # Convert year to numeric
df_turismo["presenze"] = pd.to_numeric(df_turismo["presenze"], errors="coerce")  # Convert attendance to numeric
df_turismo["mese_clean"] = df_turismo["mese"].astype(str).str.strip().str.lower()  # Normalize month names
df_turismo = df_turismo.dropna(subset=["anno", "presenze"])  # Remove any rows missing year or attendance
df_turismo.to_csv(CLEAN_DIR / "milano_presenze_clean.csv", index=False)  # Export clean tourism CSV

# --- 6. CLEAN ACCOMMODATION FACILITIES (DS593) ---
ds593_path = RAW_DIR / "ds593_strutture-ricettive-albe_bauu-t9nq.csv"  # Path to accommodation facilities file
df_strutture = pd.read_csv(ds593_path, sep=None, engine="python")  # Load facilities CSV
for col in ["Anno", "Numero strutture", "Numero Letti", "Capienza media"]:  # Numeric columns of DS593 dataset
    df_strutture[col] = pd.to_numeric(df_strutture[col], errors="coerce")  # Convert to numeric format
df_strutture.to_csv(CLEAN_DIR / "milano_strutture_clean.csv", index=False)  # Export clean facilities CSV

# --- 7. MANDATORY SANITY CHECK ---
print("=== SANITY CHECK LISTINGS ===")  # Quality check header
print(f"Righe iniziali: {righe_iniziali} -> Righe finali: {len(df_clean)}")  # Show how many rows remain
print("ID duplicati:", df_clean["id"].duplicated().sum())  # Verify no duplicate listings exist
print("Prezzi nulli (NaN):", df_clean["price_clean"].isna().sum())  # Must be 0
print("Min / Mediana / Max price_clean:", df_clean["price_clean"].min(), df_clean["price_clean"].median(), df_clean["price_clean"].max())  # Range check
print("Quartieri unici:", df_clean["neighbourhood_cleansed"].nunique())  # Number of unique NILs/neighborhoods
print("Distribuzione host_type:\n", df_clean["host_type"].value_counts())  # Count Multi-host vs single hosts
print("File salvati in data_clean/:", [p.name for p in sorted(CLEAN_DIR.iterdir())])  # Confirm the 3 CSVs exist
