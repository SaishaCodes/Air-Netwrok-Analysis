# link_prediction_route_optimization.py
# STEP 9: LINK PREDICTION & ROUTE OPTIMIZATION
# Predict missing/weak links and find best routes with low traffic & easy transportation

import pandas as pd
import numpy as np
import networkx as nx
from pathlib import Path
import pickle
from sklearn.metrics.pairwise import cosine_similarity
import warnings
warnings.filterwarnings('ignore')

print("\n" + "="*70)
print("STEP 9: LINK PREDICTION & ROUTE OPTIMIZATION")
print("Find Best Routes: Low Traffic + Easy Transportation")
print("="*70 + "\n")

# =========================================================================
# STEP 1: LOAD DATA
# =========================================================================

print("[LOG] Loading network graph and data...")

try:
    # Load graph
    with open('data/processed_data/network_graph.pkl', 'rb') as f:
        G = pickle.load(f)
    print(f"✓ Loaded graph: {G.number_of_nodes()} nodes, {G.number_of_edges()} edges")
    
    # Load edges
    edges_df = pd.read_csv('data/processed_data/network_edges.csv')
    print(f"✓ Loaded edges: {len(edges_df)} routes")
    
    # Load centrality
    centrality_df = pd.read_csv('data/processed_data/centrality_metrics.csv')
    print(f"✓ Loaded centrality: {len(centrality_df)} airports")
    
    # Load ML predictions
    predictions_df = pd.read_csv('data/results/ml_predictions.csv')
    print(f"✓ Loaded ML predictions: {len(predictions_df)} test routes")
    
except Exception as e:
    print(f"ERROR: {str(e)}")
    exit(1)

# =========================================================================
# STEP 2: IDENTIFY POSSIBLE LINK PREDICTIONS
# =========================================================================

print("\n" + "-"*70)
print("STEP 2: LINK PREDICTION ANALYSIS")
print("-"*70)

print("\n[LOG] Finding missing routes (link prediction opportunities)...")

# Get all airports
all_airports = set(G.nodes())
print(f"Total airports: {len(all_airports)}")

# Get existing routes
existing_edges = set()
for u, v in G.edges():
    # Store both directions as pair (for undirected)
    existing_edges.add((min(u, v), max(u, v)))

print(f"Existing routes: {len(existing_edges)}")

# Generate possible missing links
possible_missing_links = []
for i, airport1 in enumerate(all_airports):
    for airport2 in list(all_airports)[i+1:]:
        edge_pair = (min(airport1, airport2), max(airport1, airport2))
        if edge_pair not in existing_edges:
            possible_missing_links.append((airport1, airport2))

print(f"Possible missing links: {len(possible_missing_links)}")

# =========================================================================
# STEP 3: CALCULATE LINK PREDICTION SCORES
# =========================================================================

print("\n[LOG] Calculating link prediction scores...")
print("  Methods: Common Neighbors, Jaccard, Adamic-Adar, Preferential Attachment")

link_scores = []

for airport1, airport2 in possible_missing_links[:500]:  # Sample first 500 for performance
    
    # ✅ Common Neighbors: |N(u) ∩ N(v)|
    neighbors_u = set(G.neighbors(airport1))
    neighbors_v = set(G.neighbors(airport2))
    common_neighbors = len(neighbors_u & neighbors_v)
    
    # ✅ Jaccard Similarity: |N(u) ∩ N(v)| / |N(u) ∪ N(v)|
    union_size = len(neighbors_u | neighbors_v)
    jaccard = common_neighbors / union_size if union_size > 0 else 0
    
    # ✅ Adamic-Adar: Σ 1/log(|N(w)|) for w ∈ N(u) ∩ N(v)
    adamic_adar = 0
    for common_neighbor in (neighbors_u & neighbors_v):
        degree = G.degree(common_neighbor)
        if degree > 1:
            adamic_adar += 1 / np.log(degree)
    
    # ✅ Preferential Attachment: |N(u)| × |N(v)|
    pref_attach = len(neighbors_u) * len(neighbors_v)
    
    # Get airport names
    name1 = G.nodes[airport1].get('name', str(airport1))
    name2 = G.nodes[airport2].get('name', str(airport2))
    
    # Combined score (weighted average)
    combined_score = (common_neighbors * 0.25 + 
                     jaccard * 0.25 + 
                     adamic_adar * 0.25 + 
                     (np.log(pref_attach + 1) / 10) * 0.25)  # Log to normalize
    
    link_scores.append({
        'airport_1_id': airport1,
        'airport_1_iata': name1,
        'airport_2_id': airport2,
        'airport_2_iata': name2,
        'common_neighbors': common_neighbors,
        'jaccard_similarity': jaccard,
        'adamic_adar': adamic_adar,
        'preferential_attachment': pref_attach,
        'combined_score': combined_score
    })

link_pred_df = pd.DataFrame(link_scores)
link_pred_df = link_pred_df.sort_values('combined_score', ascending=False)

print(f"\n✓ Calculated scores for {len(link_pred_df)} possible routes")

# Save link predictions
Path('data/results').mkdir(parents=True, exist_ok=True)
link_pred_df.to_csv('data/results/link_predictions.csv', index=False)

print(f"\n[LOG] Top 10 Predicted Missing Routes (by connection potential):")
print("="*80)
print(link_pred_df.head(10)[['airport_1_iata', 'airport_2_iata', 'common_neighbors', 
                             'combined_score']].to_string(index=False))
print("="*80)

# =========================================================================
# STEP 4: FIND OPTIMAL ROUTES - LOW TRAFFIC & EASY TRANSPORTATION
# =========================================================================

print("\n" + "-"*70)
print("STEP 3: ROUTE OPTIMIZATION - FIND BEST ROUTES")
print("-"*70)

print("\n[LOG] Analyzing existing routes for optimization...")

# Add centrality info to edges
route_analysis = []

for idx, row in edges_df.iterrows():
    airport1_id = row['airport_1_id']
    airport2_id = row['airport_2_id']
    
    # Get airport names
    name1 = row['airport_1_iata']
    name2 = row['airport_2_iata']
    
    # Get traffic
    traffic = row['passenger_volume']
    
    # Get centrality for both airports
    cent1 = centrality_df[centrality_df['node_id'] == airport1_id].iloc[0] if len(centrality_df[centrality_df['node_id'] == airport1_id]) > 0 else None
    cent2 = centrality_df[centrality_df['node_id'] == airport2_id].iloc[0] if len(centrality_df[centrality_df['node_id'] == airport2_id]) > 0 else None
    
    if cent1 is not None and cent2 is not None:
        # Calculate "ease of transportation" (lower = easier)
        # Based on: closeness (reachability) + degree (connectivity)
        avg_closeness = (cent1['closeness'] + cent2['closeness']) / 2
        avg_degree = (cent1['degree'] + cent2['degree']) / 2
        avg_betweenness = (cent1['betweenness'] + cent2['betweenness']) / 2
        
        # Ease score: high closeness + high degree = easy to reach
        # (Normalized: lower is easier)
        ease_score = 1 - (avg_closeness + (avg_degree / avg_degree.max()))  # Inverted: lower = easier
        
        # Optimization score: low traffic × ease of transportation
        # Lower score = better (less congested + easy to reach)
        optimization_score = traffic * ease_score
        
        route_analysis.append({
            'airport_1_id': airport1_id,
            'airport_1_iata': name1,
            'airport_2_id': airport2_id,
            'airport_2_iata': name2,
            'passenger_volume': traffic,
            'avg_closeness': avg_closeness,
            'avg_degree': avg_degree,
            'avg_betweenness': avg_betweenness,
            'ease_score': ease_score,
            'optimization_score': optimization_score,
            'traffic_category': 'LOW' if traffic < edges_df['passenger_volume'].quantile(0.33) else 
                               'MEDIUM' if traffic < edges_df['passenger_volume'].quantile(0.67) else 'HIGH'
        })

route_opt_df = pd.DataFrame(route_analysis)
route_opt_df = route_opt_df.sort_values('optimization_score', ascending=True)  # Lower = better

print(f"\n✓ Analyzed {len(route_opt_df)} existing routes")

# Save route optimization
route_opt_df.to_csv('data/results/route_optimization.csv', index=False)

print(f"\n[LOG] Top 20 BEST Routes (Low Traffic + Easy Transportation):")
print("="*100)
best_routes = route_opt_df.head(20)[['airport_1_iata', 'airport_2_iata', 'passenger_volume', 
                                       'ease_score', 'optimization_score', 'traffic_category']]
print(best_routes.to_string(index=False))
print("="*100)

print(f"\n[LOG] Top 20 WORST Routes (High Traffic + Difficult Transportation):")
print("="*100)
worst_routes = route_opt_df.tail(20)[['airport_1_iata', 'airport_2_iata', 'passenger_volume', 
                                        'ease_score', 'optimization_score', 'traffic_category']]
print(worst_routes.to_string(index=False))
print("="*100)

# =========================================================================
# STEP 5: ROUTE RECOMMENDATIONS
# =========================================================================

print("\n" + "-"*70)
print("STEP 4: STRATEGIC RECOMMENDATIONS")
print("-"*70)

print("\n[LOG] Generating route recommendations...")

# ✅ RECOMMENDATION 1: Least Congested Routes
low_traffic_routes = route_opt_df[route_opt_df['traffic_category'] == 'LOW'].head(10)
print(f"\n✓ RECOMMENDATION 1: Least Congested Routes (Capacity for Growth)")
print(f"  Count: {len(low_traffic_routes)}")
for idx, row in low_traffic_routes.iterrows():
    print(f"    • {row['airport_1_iata']} ↔ {row['airport_2_iata']}: "
          f"{int(row['passenger_volume']):,} passengers (Ease: {row['ease_score']:.2f})")

# ✅ RECOMMENDATION 2: Easiest to Reach
easy_reach = route_opt_df.nsmallest(10, 'ease_score')
print(f"\n✓ RECOMMENDATION 2: Easiest to Reach Routes (Best Connectivity)")
print(f"  Count: {len(easy_reach)}")
for idx, row in easy_reach.iterrows():
    print(f"    • {row['airport_1_iata']} ↔ {row['airport_2_iata']}: "
          f"Ease: {row['ease_score']:.2f} (Traffic: {int(row['passenger_volume']):,})")

# ✅ RECOMMENDATION 3: Underutilized but Well-Connected
underutilized = route_opt_df[(route_opt_df['traffic_category'] == 'LOW') & 
                              (route_opt_df['ease_score'] < 0.5)].head(10)
print(f"\n✓ RECOMMENDATION 3: Underutilized but Well-Connected (Expansion Opportunities)")
print(f"  Count: {len(underutilized)}")
for idx, row in underutilized.iterrows():
    print(f"    • {row['airport_1_iata']} ↔ {row['airport_2_iata']}: "
          f"{int(row['passenger_volume']):,} passengers, Ease: {row['ease_score']:.2f}")

# ✅ RECOMMENDATION 4: Bottleneck Routes
bottlenecks = route_opt_df.nlargest(10, 'avg_betweenness')
print(f"\n✓ RECOMMENDATION 4: Critical Bottleneck Routes (Infrastructure Priority)")
print(f"  Count: {len(bottlenecks)}")
for idx, row in bottlenecks.iterrows():
    print(f"    • {row['airport_1_iata']} ↔ {row['airport_2_iata']}: "
          f"Betweenness: {row['avg_betweenness']:.4f}, Traffic: {int(row['passenger_volume']):,}")

# =========================================================================
# STEP 6: LINK PREDICTION RECOMMENDATIONS
# =========================================================================

print("\n" + "-"*70)
print("STEP 5: NEW ROUTE OPPORTUNITIES (Link Predictions)")
print("-"*70)

print(f"\n[LOG] Top 15 Recommended New Routes (Based on Network Structure):")
print("="*80)
print(link_pred_df.head(15)[['airport_1_iata', 'airport_2_iata', 'common_neighbors', 
                             'jaccard_similarity', 'combined_score']].to_string(index=False))
print("="*80)

print(f"\n✓ INTERPRETATION:")
print(f"  • Common Neighbors: Number of shared connections (higher = more synergy)")
print(f"  • Jaccard Similarity: Overlap of connections (higher = better fit)")
print(f"  • Combined Score: Overall likelihood of successful new route")

# =========================================================================
# STEP 7: SUMMARY REPORT
# =========================================================================

print("\n" + "="*70)
print("LINK PREDICTION & ROUTE OPTIMIZATION SUMMARY")
print("="*70)

print(f"\n📊 ANALYSIS RESULTS:")
print(f"  • Total airports in network: {len(all_airports)}")
print(f"  • Existing routes: {len(existing_edges)}")
print(f"  • Possible new routes: {len(possible_missing_links):,}")
print(f"  • Analyzed routes: {len(route_opt_df)}")

print(f"\n🎯 KEY FINDINGS:")

# Traffic distribution
print(f"  Traffic Distribution:")
print(f"    - Low traffic: {len(route_opt_df[route_opt_df['traffic_category']=='LOW'])} routes")
print(f"    - Medium traffic: {len(route_opt_df[route_opt_df['traffic_category']=='MEDIUM'])} routes")
print(f"    - High traffic: {len(route_opt_df[route_opt_df['traffic_category']=='HIGH'])} routes")

# Optimal routes
optimal_count = len(route_opt_df[route_opt_df['optimization_score'] < route_opt_df['optimization_score'].quantile(0.25)])
print(f"  Optimal routes (bottom 25%): {optimal_count}")

# Congested routes
congested_count = len(route_opt_df[route_opt_df['optimization_score'] > route_opt_df['optimization_score'].quantile(0.75)])
print(f"  Congested routes (top 25%): {congested_count}")

print(f"\n💡 STRATEGIC OPPORTUNITIES:")
print(f"  1. {len(low_traffic_routes)} routes with low traffic - perfect for growth")
print(f"  2. {len(easy_reach)} routes with excellent connectivity")
print(f"  3. {len(underutilized)} underutilized but well-positioned routes")
print(f"  4. {len(bottlenecks)} critical bottleneck routes needing infrastructure investment")
print(f"  5. {min(15, len(link_pred_df))} new route opportunities identified")

print(f"\n📁 OUTPUT FILES GENERATED:")
print(f"  - data/results/link_predictions.csv (Top {len(link_pred_df)} possible new routes)")
print(f"  - data/results/route_optimization.csv (Analysis of all {len(route_opt_df)} routes)")

print("\n" + "="*70)
print("✓ LINK PREDICTION & ROUTE OPTIMIZATION COMPLETE")
print("="*70 + "\n")