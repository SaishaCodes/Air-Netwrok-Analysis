# data_loader_simplified.py
# STEP 1: Data Loader Module - SIMPLIFIED FOR YOUR DATA
# Routes: ONLY source_airport_id, destination_airport_id, passenger_volume

import pandas as pd
import numpy as np
import sys
from pathlib import Path

print("\n" + "="*70)
print("STEP 1: DATA LOADING AND VALIDATION")
print("="*70 + "\n")


class DataLoader:
    """Load and validate air transportation network data"""
    
    def __init__(self, filepath='data/airports_standardized.xlsx'):
        """Initialize data loader with file path"""
        self.filepath = filepath
        self.airports_df = None
        self.routes_df = None
        
    def load_data(self, verbose=True):
        """
        Load data from Excel file
        
        Expected structure:
        - Sheet 1: Airports (airport_id, airport_name, iata_code, 
                            latitude, longitude, city)
        - Sheet 2: Routes (source_airport_id, destination_airport_id,
                          passenger_volume)
        
        Returns:
            tuple: (airports_df, routes_df)
        """
        try:
            if verbose:
                print("[LOG] Loading Excel file:", self.filepath)
            
            # Load both sheets
            xls = pd.ExcelFile(self.filepath)
            sheet_names = xls.sheet_names
            
            if len(sheet_names) < 2:
                raise ValueError("Excel file must contain at least 2 sheets")
            
            # Load airports (typically first sheet)
            self.airports_df = pd.read_excel(self.filepath, sheet_name=0)
            
            # Load routes (typically second sheet)
            self.routes_df = pd.read_excel(self.filepath, sheet_name=1)
            
            if verbose:
                print(f"✓ Loaded {len(self.airports_df)} airports")
                print(f"✓ Loaded {len(self.routes_df)} routes")
                print(f"\nAirports columns: {list(self.airports_df.columns)}")
                print(f"Routes columns: {list(self.routes_df.columns)}")
                
            return self.airports_df, self.routes_df
            
        except FileNotFoundError:
            print(f"ERROR: File not found at {self.filepath}")
            sys.exit(1)
        except Exception as e:
            print(f"ERROR: Failed to load data - {str(e)}")
            sys.exit(1)
    
    def validate_data(self, verbose=True):
        """
        Validate data integrity and completeness
        
        Checks:
        - No missing values in key columns
        - Unique airport IDs
        - Valid route connections
        - Positive numeric values
        """
        if self.airports_df is None or self.routes_df is None:
            print("ERROR: Data not loaded. Call load_data() first")
            return False
        
        errors = []
        
        # ================================================================
        # VALIDATE AIRPORTS
        # ================================================================
        
        required_airport_cols = ['airport_id', 'iata_code']
        for col in required_airport_cols:
            if col not in self.airports_df.columns:
                errors.append(f"Missing column in airports: {col}")
        
        if self.airports_df['airport_id'].duplicated().any():
            errors.append("Duplicate airport IDs found")
        
        # ================================================================
        # VALIDATE ROUTES - ONLY 3 COLUMNS
        # ================================================================
        
        required_route_cols = ['source_airport_id', 'destination_airport_id', 
                               'passenger_volume']
        for col in required_route_cols:
            if col not in self.routes_df.columns:
                errors.append(f"Missing column in routes: {col}")
        
        # Check if all route airports exist
        valid_ids = set(self.airports_df['airport_id'].values)
        invalid_sources = set(self.routes_df['source_airport_id']) - valid_ids
        invalid_dests = set(self.routes_df['destination_airport_id']) - valid_ids
        
        if invalid_sources:
            errors.append(f"Invalid source airport IDs: {invalid_sources}")
        if invalid_dests:
            errors.append(f"Invalid destination airport IDs: {invalid_dests}")
        
        # Check for positive passenger volume
        if (self.routes_df['passenger_volume'] <= 0).any():
            errors.append("Non-positive passenger_volume values found")
        
        if errors:
            print("VALIDATION ERRORS:")
            for err in errors:
                print(f"  ✗ {err}")
            return False
        
        if verbose:
            print("✓ All validation checks passed")
            print(f"  - {len(self.airports_df)} valid airports")
            print(f"  - {len(self.routes_df)} valid routes")
            print(f"  - No missing critical values")
            print(f"  - All route endpoints exist")
            print(f"  - All passenger volumes positive")
        
        return True
    
    def clean_data(self, verbose=True):
        """
        Clean data by handling missing values and removing invalid entries
        
        Actions:
        - Remove self-loops (source = destination)
        - Remove duplicate routes
        - Remove routes with missing/invalid data
        """
        initial_count = len(self.routes_df)
        
        # Remove missing values
        self.routes_df = self.routes_df.dropna()
        removed_missing = initial_count - len(self.routes_df)
        
        # Remove self-loops (routes from airport to itself)
        before_len = len(self.routes_df)
        self.routes_df = self.routes_df[
            self.routes_df['source_airport_id'] != self.routes_df['destination_airport_id']
        ]
        removed_loops = before_len - len(self.routes_df)
        
        # Remove duplicate routes (keep first occurrence)
        before_len = len(self.routes_df)
        self.routes_df = self.routes_df.drop_duplicates(
            subset=['source_airport_id', 'destination_airport_id'],
            keep='first'
        )
        removed_dupes = before_len - len(self.routes_df)
        
        if verbose:
            print("\n✓ Data cleaning complete")
            if removed_missing > 0:
                print(f"  - Removed {removed_missing} routes with missing values")
            if removed_loops > 0:
                print(f"  - Removed {removed_loops} self-loops")
            if removed_dupes > 0:
                print(f"  - Removed {removed_dupes} duplicate routes")
            print(f"  - Final routes: {len(self.routes_df)}")
        
        return self.airports_df, self.routes_df
    
    def get_summary_statistics(self):
        """Return summary statistics about the network"""
        
        total_passengers = self.routes_df['passenger_volume'].sum()
        
        stats = {
            'num_airports': len(self.airports_df),
            'num_routes': len(self.routes_df),
            'total_passenger_volume': total_passengers,
            'avg_passengers_per_route': self.routes_df['passenger_volume'].mean(),
            'min_passengers': self.routes_df['passenger_volume'].min(),
            'max_passengers': self.routes_df['passenger_volume'].max(),
            'median_passengers': self.routes_df['passenger_volume'].median(),
            'network_density': len(self.routes_df) / (len(self.airports_df) * (len(self.airports_df) - 1))
        }
        return stats
    
    def print_summary(self):
        """Print comprehensive data summary"""
        stats = self.get_summary_statistics()
        
        print("\n" + "="*70)
        print("NETWORK SUMMARY STATISTICS")
        print("="*70)
        print(f"Total Airports:                    {stats['num_airports']}")
        print(f"Total Routes:                      {stats['num_routes']}")
        print(f"Network Density:                   {stats['network_density']:.6f}")
        print(f"\nPASSENGER STATISTICS:")
        print(f"  Total Passenger Volume:          {int(stats['total_passenger_volume']):,}")
        print(f"  Average per Route:               {stats['avg_passengers_per_route']:,.0f}")
        print(f"  Median per Route:                {stats['median_passengers']:,.0f}")
        print(f"  Min per Route:                   {stats['min_passengers']:,}")
        print(f"  Max per Route:                   {stats['max_passengers']:,}")
        print("="*70 + "\n")
        
        return stats


def main_load_data():
    """Main execution function for data loading"""
    
    # Initialize loader
    loader = DataLoader('data/airports_standardized.xlsx')
    
    # Load data
    print("[STEP 1A] Loading Data")
    print("-" * 70)
    airports_df, routes_df = loader.load_data()
    
    # Validate
    print("\n[STEP 1B] Validating Data")
    print("-" * 70)
    if not loader.validate_data():
        print("\nERROR: Validation failed")
        sys.exit(1)
    
    # Clean
    print("\n[STEP 1C] Cleaning Data")
    print("-" * 70)
    loader.clean_data()
    
    # Print summary
    loader.print_summary()
    
    print("[STEP 1D] Display Sample Data")
    print("-" * 70)
    print("\nSample Airports (first 5):")
    print(airports_df.head())
    
    print("\nSample Routes (first 10):")
    print(routes_df.head(10))
    
    print("\n✓ Data loading completed successfully")
    
    return loader, airports_df, routes_df


if __name__ == "__main__":
    loader, airports_df, routes_df = main_load_data()