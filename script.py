
# Create sample data structure for airports.xlsx to demonstrate
# This will help us understand the expected format

import pandas as pd
import numpy as np

# Create sample airports data
airports_sample = {
    'airport_id': [1, 2, 3, 4, 5, 6, 7, 8],
    'airport_name': ['JFK', 'LAX', 'ORD', 'DFW', 'ATL', 'DEN', 'SFO', 'SEA'],
    'iata_code': ['JFK', 'LAX', 'ORD', 'DFW', 'ATL', 'DEN', 'SFO', 'SEA'],
    'latitude': [40.64, 33.94, 41.88, 32.89, 33.64, 39.86, 37.62, 47.44],
    'longitude': [-73.78, -118.41, -87.62, -97.04, -84.43, -104.67, -122.38, -122.30],
    'city': ['New York', 'Los Angeles', 'Chicago', 'Dallas', 'Atlanta', 'Denver', 'San Francisco', 'Seattle']
}

# Create sample routes data
routes_sample = {
    'source_airport_id': [1, 1, 1, 2, 2, 2, 3, 3, 4, 5, 6, 7],
    'destination_airport_id': [2, 3, 5, 1, 4, 6, 1, 5, 2, 3, 4, 5],
    'num_airlines': [5, 4, 3, 5, 6, 2, 4, 3, 6, 2, 3, 4],
    'frequency': [45, 30, 20, 45, 50, 15, 30, 25, 50, 18, 22, 28],
    'passenger_volume': [15000, 8000, 5000, 15000, 18000, 3000, 8000, 6000, 18000, 4000, 5000, 7000],
    'distance_km': [3944, 2451, 1183, 3944, 1965, 2255, 2451, 2140, 1965, 1130, 2140, 1180]
}

airports_df = pd.DataFrame(airports_sample)
routes_df = pd.DataFrame(routes_sample)

print("Sample Airports Data:")
print(airports_df)
print("\n" + "="*80 + "\n")
print("Sample Routes Data:")
print(routes_df)
print("\n" + "="*80 + "\n")
print("Expected data structure created successfully!")
print(f"Airports shape: {airports_df.shape}")
print(f"Routes shape: {routes_df.shape}")
