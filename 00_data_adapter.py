import pandas as pd
import numpy as np
from pathlib import Path

def adapt_airports(filepath='data/airports.xlsx', outpath='data/airports_standardized.xlsx'):
    """
    Convert raw airport data to standardized format.
    """
    if not Path(filepath).exists():
        print(f"ERROR: File {filepath} does not exist.")
        return None

    try:
        df = pd.read_excel(filepath, sheet_name=0)
    except Exception as e:
        print(f"ERROR: Could not load {filepath}: {e}")
        return None

    lookup = {col.lower().replace(' ', ''): col for col in df.columns}
    city_col = lookup.get('cityname', lookup.get('city', df.columns[0]))
    iata_col = lookup.get('iata', df.columns[1])
    name_col = lookup.get('name', df.columns[2])
    lat_col = lookup.get('lat', df.columns[3])
    lon_col = lookup.get('lon', df.columns[4])

    outdf = pd.DataFrame({
        'airport_id': np.arange(1, len(df) + 1),
        'airport_name': df[name_col],
        'iata_code': df[iata_col],
        'latitude': pd.to_numeric(df[lat_col], errors='coerce'),
        'longitude': pd.to_numeric(df[lon_col], errors='coerce'),
        'city': df[city_col]
    })

    if outdf['iata_code'].duplicated().any():
        print("WARNING: Duplicate IATA codes found:\n", outdf[outdf['iata_code'].duplicated(keep=False)])

    Path('data').mkdir(exist_ok=True)
    outdf.to_excel(outpath, sheet_name='Airports', index=False)
    print(f"Airports standardized and saved to {outpath}")

    return outdf

def adapt_routes(airports_path='data/airports_standardized.xlsx', original_xlsx='data/airports.xlsx'):
    """
    Convert routes from sheet 2 of airports.xlsx ([Route, Number of passengers]) to standard format.
    """
    if not Path(original_xlsx).exists():
        print(f"ERROR: File {original_xlsx} does not exist.")
        return None

    try:
        routes_df = pd.read_excel(original_xlsx, sheet_name=1)
    except Exception as e:
        print(f"ERROR: Could not load routes sheet from {original_xlsx}: {e}")
        return None

    if 'Route' not in routes_df.columns or 'Number of passengers' not in routes_df.columns:
        print("ERROR: Routes data must have 'Route' and 'Number of passengers' columns.")
        return None

    routes_df[['source_iata', 'destination_iata']] = routes_df['Route'].str.split('-', expand=True)

    airports_df = pd.read_excel(airports_path, sheet_name='Airports')
    iata_to_id = dict(zip(airports_df['iata_code'], airports_df['airport_id']))

    std_routes = []
    for _, row in routes_df.iterrows():
        src_id = iata_to_id.get(row['source_iata'])
        dst_id = iata_to_id.get(row['destination_iata'])
        if src_id is None or dst_id is None:
            print(f"WARNING: Could not map route {row['Route']} to airport ids, skipping.")
            continue
        std_routes.append({
            'source_airport_id': src_id,
            'destination_airport_id': dst_id,
            'num_airlines': 1,                  # Placeholder
            'frequency': 0,                     # Placeholder
            'passenger_volume': row['Number of passengers'],
            'distance_km': 0                    # Placeholder
        })

    routes_outdf = pd.DataFrame(std_routes)
    with pd.ExcelWriter(airports_path, mode='a', if_sheet_exists='replace') as writer:
        routes_outdf.to_excel(writer, sheet_name='Routes', index=False)
    print(f"Routes standardized and added as 'Routes' sheet to {airports_path}")
    return routes_outdf

def main():
    print("============= DATA ADAPTER TOOL =============\n")
    airports_df = adapt_airports()
    if airports_df is None or airports_df.empty:
        print("ERROR: Airports adaptation failed.")
        return False

    routes_df = adapt_routes()
    if routes_df is None or routes_df.empty:
        print("ERROR: Routes adaptation failed.")
        return False

    print("\n===== CONVERSION COMPLETE! =====")
    print("Output: data/airports_standardized.xlsx")
    print(" - Sheet 1: Airports")
    print(" - Sheet 2: Routes")
    return True

if __name__ == '__main__':
    success = main()
    if success:
        print("\n✓ Ready to run your analysis pipeline!")
    else:
        print("\n✗ Adapter failed - review errors above.")
