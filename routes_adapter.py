# routes_adapter_final.py
# FIXED - HANDLES FILE PERMISSION ISSUES

import pandas as pd
import numpy as np
from pathlib import Path
import os
import time

print("\n" + "="*70)
print("ROUTES ADAPTER - FINAL VERSION")
print("="*70 + "\n")


# ================================================================
# STEP 1: LOAD AIRPORTS
# ================================================================

def load_airports():
    """Load standardized airports to get IATA → ID mapping"""
    print("[STEP 1] Loading Airports")
    print("-" * 70)
    
    try:
        airports = pd.read_excel('data/airports_standardized.xlsx', sheet_name='Airports')
        print(f"✓ Loaded {len(airports)} airports")
        return airports
    except Exception as e:
        print(f"✗ ERROR: {e}")
        return None


# ================================================================
# STEP 2: LOAD AND PROCESS ROUTES
# ================================================================

def adapt_routes_simple(airports_df):
    """
    Load Routes from your Excel file and handle scientific notation
    """
    
    print("\n[STEP 2] Processing Routes")
    print("-" * 70)
    
    # Load routes sheet with dtype to force string reading
    try:
        routes_raw = pd.read_excel('data/airports_standardized.xlsx', sheet_name='Routes', dtype=str)
        print(f"✓ Loaded {len(routes_raw)} routes from Excel")
    except Exception as e:
        print(f"✗ ERROR loading Routes: {e}")
        return None
    
    # Strip whitespace from column names
    routes_raw.columns = routes_raw.columns.str.strip()
    print(f"✓ Columns found: {list(routes_raw.columns)}")
    
    # Display sample
    print("\nSample data (first 5 rows):")
    print(routes_raw.head())
    
    # ================================================================
    # CREATE IATA → ID MAPPING
    # ================================================================
    
    iata_to_id = dict(zip(airports_df['iata_code'], airports_df['airport_id']))
    print(f"\n✓ Created IATA→ID mapping ({len(iata_to_id)} airports)")
    
    # ================================================================
    # FIND COLUMN NAMES
    # ================================================================
    
    source_col = None
    dest_col = None
    pass_col = None
    
    for col in routes_raw.columns:
        col_lower = col.lower()
        if 'source' in col_lower:
            source_col = col
        elif 'destination' in col_lower or 'dest' in col_lower:
            dest_col = col
        elif 'passenger' in col_lower:
            pass_col = col
    
    # Fallback to column positions
    if source_col is None:
        source_col = routes_raw.columns[0]
    if dest_col is None:
        dest_col = routes_raw.columns[1]
    if pass_col is None:
        pass_col = routes_raw.columns[3]
    
    print(f"\n✓ Column mapping:")
    print(f"  Source      ← {source_col}")
    print(f"  Destination ← {dest_col}")
    print(f"  Passengers  ← {pass_col}")
    
    # ================================================================
    # CLEAN DATA - HANDLE SCIENTIFIC NOTATION
    # ================================================================
    
    # Extract and clean
    routes_simple = pd.DataFrame({
        'source_code': routes_raw[source_col].astype(str).str.strip().str.upper(),
        'dest_code': routes_raw[dest_col].astype(str).str.strip().str.upper(),
        'passengers_raw': routes_raw[pass_col].astype(str).str.strip()
    })
    
    # Map IATA codes to airport IDs
    routes_simple['source_airport_id'] = routes_simple['source_code'].map(iata_to_id)
    routes_simple['destination_airport_id'] = routes_simple['dest_code'].map(iata_to_id)
    
    # ================================================================
    # PARSE PASSENGER VOLUME - HANDLE SCIENTIFIC NOTATION
    # ================================================================
    
    def parse_passengers(val):
        try:
            float_val = float(val)
            return int(float_val)
        except:
            return None
    
    routes_simple['passenger_volume'] = routes_simple['passengers_raw'].apply(parse_passengers)
    
    print(f"\n✓ Parsed passenger numbers (handling scientific notation)")
    
    # ================================================================
    # FINAL DATAFRAME - ONLY 3 COLUMNS
    # ================================================================
    
    standardized_routes = routes_simple[[
        'source_airport_id',
        'destination_airport_id',
        'passenger_volume'
    ]].copy()
    
    # Remove invalid routes (missing airport IDs or passenger volume)
    initial_count = len(standardized_routes)
    standardized_routes = standardized_routes.dropna()
    removed_invalid = initial_count - len(standardized_routes)
    
    if removed_invalid > 0:
        print(f"⚠ Removed {removed_invalid} routes with invalid data")
    
    # Remove self-loops
    before_selfloop = len(standardized_routes)
    standardized_routes = standardized_routes[
        standardized_routes['source_airport_id'] != standardized_routes['destination_airport_id']
    ]
    removed_selfloop = before_selfloop - len(standardized_routes)
    
    if removed_selfloop > 0:
        print(f"⚠ Removed {removed_selfloop} self-loops (airport to itself)")
    
    # Convert to integer
    standardized_routes['source_airport_id'] = standardized_routes['source_airport_id'].astype(int)
    standardized_routes['destination_airport_id'] = standardized_routes['destination_airport_id'].astype(int)
    standardized_routes['passenger_volume'] = standardized_routes['passenger_volume'].astype(int)
    
    print(f"\n✓ Final routes: {len(standardized_routes)}")
    print("\nSample standardized routes (first 10):")
    print(standardized_routes.head(10))
    
    print(f"\nRoute Statistics:")
    print(f"  Total routes: {len(standardized_routes)}")
    print(f"  Min passengers: {standardized_routes['passenger_volume'].min():,}")
    print(f"  Max passengers: {standardized_routes['passenger_volume'].max():,}")
    print(f"  Mean passengers: {standardized_routes['passenger_volume'].mean():,.0f}")
    print(f"  Total passengers: {standardized_routes['passenger_volume'].sum():,}")
    
    return standardized_routes


# ================================================================
# STEP 3: SAVE OUTPUT - WITH ERROR HANDLING
# ================================================================

def save_routes(routes_df):
    """Save standardized routes to Excel with proper error handling"""
    
    print("\n[STEP 3] Saving Routes")
    print("-" * 70)
    
    output_file = 'data/airports_standardized.xlsx'
    
    # ================================================================
    # FIX: CREATE NEW FILE INSTEAD OF APPENDING TO LOCKED FILE
    # ================================================================
    
    # Load existing Airports sheet to preserve it
    try:
        airports = pd.read_excel(output_file, sheet_name='Airports')
        print(f"✓ Loaded existing Airports sheet ({len(airports)} rows)")
    except Exception as e:
        print(f"⚠ Could not load existing Airports sheet: {e}")
        airports = None
    
    # Write to a new file (or overwrite)
    try:
        with pd.ExcelWriter(output_file, engine='openpyxl') as writer:
            if airports is not None:
                airports.to_excel(writer, sheet_name='Airports', index=False)
                print(f"✓ Wrote Airports sheet ({len(airports)} rows)")
            
            routes_df.to_excel(writer, sheet_name='Routes', index=False)
            print(f"✓ Wrote Routes sheet ({len(routes_df)} rows)")
        
        print(f"\n✓ Saved to: {output_file}")
        print(f"  Columns: source_airport_id, destination_airport_id, passenger_volume")
        
        return output_file
    
    except PermissionError:
        print(f"\n⚠ Permission Denied: The Excel file is open in another program")
        print(f"  SOLUTION: Close the file in Excel and try again")
        print(f"  Alternative: Save to a different filename:")
        
        alt_file = 'data/airports_routes_final.xlsx'
        try:
            with pd.ExcelWriter(alt_file, engine='openpyxl') as writer:
                if airports is not None:
                    airports.to_excel(writer, sheet_name='Airports', index=False)
                routes_df.to_excel(writer, sheet_name='Routes', index=False)
            
            print(f"\n✓ Saved to alternative file: {alt_file}")
            print(f"  (You can rename this to airports_standardized.xlsx later)")
            return alt_file
        
        except Exception as e2:
            print(f"✗ Error saving to alternative file: {e2}")
            return None
    
    except Exception as e:
        print(f"✗ ERROR saving file: {e}")
        return None


# ================================================================
# MAIN EXECUTION
# ================================================================

def main():
    print("\n" + "="*70)
    print("SIMPLE ROUTES ADAPTER - FINAL")
    print("="*70)
    
    # Step 1: Load airports
    airports = load_airports()
    if airports is None:
        print("✗ Failed to load airports")
        return False
    
    # Step 2: Process routes
    routes = adapt_routes_simple(airports)
    if routes is None or len(routes) == 0:
        print("✗ Failed to process routes")
        return False
    
    # Step 3: Save
    output_file = save_routes(routes)
    if output_file is None:
        return False
    
    # ================================================================
    # SUMMARY
    # ================================================================
    
    print("\n" + "="*70)
    print("✓ ROUTES ADAPTER COMPLETE")
    print("="*70)
    
    print(f"\n📊 OUTPUT STRUCTURE:")
    print(f"  source_airport_id | destination_airport_id | passenger_volume")
    print(f"  ──────────────────────────────────────────────────────────")
    
    # Show sample
    print(f"\nSample (showing 5 routes):")
    for idx, row in routes.head(5).iterrows():
        print(f"  {row['source_airport_id']:3d}              | {row['destination_airport_id']:3d}                  | {row['passenger_volume']:,}")
    
    print(f"\n✓ Ready for graph analysis!")
    print(f"  - Centrality measures (PageRank, Betweenness, etc.)")
    print(f"  - Link prediction for best routes")
    print(f"  - Social network analysis")
    print(f"\n📁 Output file: {output_file}")
    
    return True


if __name__ == "__main__":
    success = main()
    if not success:
        print("\n✗ Adapter failed")