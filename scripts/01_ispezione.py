from pathlib import Path  # Import Path to manage folder paths safely across Windows/Mac/Linux
import pandas as pd  # Import pandas with the standard alias pd to work with tables

BASE_DIR = Path(__file__).resolve().parent.parent  # Move up from scripts/ to the root folder milan_airbnb_analyzer/
RAW_DIR = BASE_DIR / "data_raw"  # Point to the folder where you saved the downloaded raw files

pd.set_option("display.max_columns", None)  # Ask pandas not to hide columns when printing previews
pd.set_option("display.width", 1000)  # Widen the print line in the terminal to reduce line breaks

listings_path = RAW_DIR / "listings.csv.gz"  # Set the path for the detailed Airbnb listings file
print("=== LISTINGS.CSV.GZ ===")  # Print a visual header to separate the output of the first file
print("Righe, Colonne:", pd.read_csv(listings_path, compression="gzip", nrows=5).shape)  # Verify the file opens and show the preview shape
df_listings = pd.read_csv(listings_path, compression="gzip", low_memory=False)  # Load the entire listings.csv.gz decompressing the .gz on the fly
print("Numero totale colonne:", len(df_listings.columns))  # Print how many columns the file contains
print("Nomi colonne:", list(df_listings.columns))  # Print the exact list of all columns
print(df_listings.head(5))  # Print the first 5 rows to inspect real values and messy data

print("\n=== ALTRI FILE IN data_raw ===")  # Separator to inspect the other downloaded files
for file_path in sorted(RAW_DIR.iterdir()):  # Loop through all files in data_raw in alphabetical order
    if file_path.name == "listings.csv.gz":  # Skip listings.csv.gz because we already printed it above
        continue  # Move to the next file in the loop
    print(f"\nFile: {file_path.name}")  # Show the name of the found file
    if file_path.suffix == ".csv":  # Check if the file is a standard CSV
        df_other = pd.read_csv(file_path, sep=None, engine="python")  # Read the CSV attempting to auto-detect the separator (, or ;)
        print("Colonne:", list(df_other.columns))  # Print the column names of the public file
        print(df_other.head(5))  # Print the first 5 rows of the public file
    elif file_path.suffix == ".xlsx":  # Check if the file is an Excel spreadsheet
        df_other = pd.read_excel(file_path)  # Read the first Excel sheet
        print("Colonne:", list(df_other.columns))  # Print the column names
        print(df_other.head(5))  # Print the first 5 rows
    else:  # Handle non-tabular formats such as .geojson or .json
        print("Formato non tabellare (verificare struttura manualmente):", file_path.suffix)  # Warn without stopping the script
