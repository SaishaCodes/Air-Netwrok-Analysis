import pandas as pd
import random

# Path to your Airports Excel file (edit path if needed!)
airports_file = 'data/airports_standardized.xlsx'

# Read Airports sheet (make sure the correct sheet name)
airports_df = pd.read_excel(airports_file, sheet_name='Airports')
airport_ids = airports_df['airport_id'].tolist()

routes_data = []

# Parameters for route generation
ROUTES_PER_AIRPORT = 4         # Average number of outgoing routes per airport
MIN_AIRLINES = 1
MAX_AIRLINES = 3
MIN_FREQUENCY = 8
MAX_FREQUENCY = 35
MIN_PASSENGERS = 1000
MAX_PASSENGERS = 50000
MIN_DISTANCE = 200
MAX_DISTANCE = 3000

for source_id in airport_ids:
    possible_destinations = [aid for aid in airport_ids if aid != source_id]
    num_routes = min(ROUTES_PER_AIRPORT, len(possible_destinations))
    dest_ids = random.sample(possible_destinations, num_routes)
    for dest_id in dest_ids:
        routes_data.append({
            'source_airport_id': source_id,
            'destination_airport_id': dest_id,
            'num_airlines': random.randint(MIN_AIRLINES, MAX_AIRLINES),
            'frequency': random.randint(MIN_FREQUENCY, MAX_FREQUENCY),
            'passenger_volume': random.randint(MIN_PASSENGERS, MAX_PASSENGERS),
            'distance_km': random.randint(MIN_DISTANCE, MAX_DISTANCE)
        })

routes_df = pd.DataFrame(routes_data)

# Save routes to new Excel file: routes.xlsx OR as a Routes sheet in airports.xlsx
routes_df.to_excel('data/routes.xlsx', index=False)
print(f"✓ Created data/routes.xlsx with {len(routes_df)} routes.")

# OPTIONAL: To add to existing airports Excel as a new sheet 'Routes'
with pd.ExcelWriter(airports_file, mode='a', if_sheet_exists='replace') as writer:
    # This line will replace the Routes sheet if it already exists
    routes_df.to_excel(writer, sheet_name='Routes', index=False)
    print(f"✓ Added/updated 'Routes' sheet inside {airports_file}")
