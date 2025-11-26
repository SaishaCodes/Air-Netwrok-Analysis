import pandas as pd

# Load your routes file (update filename as needed)
df = pd.read_excel('data/airports_standardized.xlsx', sheet_name='Routes')  # Or .csv format if using CSV

# Split the "Route" column into source and destination airports
df[['Source Station', 'Final Station']] = df['Route'].str.split('-', expand=True)

# Optional: Reorder columns as desired
df = df[['Source Station', 'Final Station', 'Route', 'Number of passengers']]

# Save as new file
df.to_excel('routes_with_stations.xlsx', index=False)
print("✓ File saved as routes_with_stations.xlsx with source/final station columns!")
