import pandas as pd

# Load both files
airports_file = "data/airports_standardized.xlsx"
routes_file = "data/routes.xlsx"

airports_df = pd.read_excel(airports_file, sheet_name=0)   # Assumes Airports is sheet 0
routes_df = pd.read_excel(routes_file)

# Write both to the same Excel file as two separate sheets
with pd.ExcelWriter(airports_file, mode='w') as writer:
    airports_df.to_excel(writer, sheet_name='Airports', index=False)
    routes_df.to_excel(writer, sheet_name='Routes', index=False)

print("✓ Both sheets merged into data/airports_standardized.xlsx")
