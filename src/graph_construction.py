# graph_construction_undirected.py - UNDIRECTED VERSION
# STEP 2: Graph Construction - UNDIRECTED GRAPH
# Routes: source_airport_id, destination_airport_id, passenger_volume
# All edges are BIDIRECTIONAL (both directions at the same time)

import networkx as nx
import pandas as pd
import numpy as np
from pathlib import Path
import pickle

print("\n[LOG] Initializing Graph Construction Module (UNDIRECTED)")


class GraphBuilder:
    """Construct weighted, UNDIRECTED graphs from network data"""
    
    def __init__(self, airports_df, routes_df, verbose=True):
        """
        Initialize graph builder
        
        Args:
            airports_df: Airport nodes data
            routes_df: Route edges data (3 columns: source_airport_id, 
                      destination_airport_id, passenger_volume)
            verbose: Print progress messages
        """
        self.airports_df = airports_df
        self.routes_df = routes_df
        self.verbose = verbose
        self.G = None
        
        if verbose:
            print(f"[INIT] GraphBuilder initialized")
            print(f"  - Airports: {len(airports_df)}")
            print(f"  - Routes: {len(routes_df)}")
            print(f"  - Graph Type: UNDIRECTED (all edges bidirectional)")
            print(f"  - Route parameters: source_airport_id, destination_airport_id, passenger_volume")
    
    def create_weighted_directed_graph(self, weight_by='passenger_volume'):
        """
        Create weighted UNDIRECTED graph
        
        Args:
            weight_by: Column to use as edge weight ('passenger_volume')
        
        Returns:
            networkx.Graph: Weighted UNDIRECTED graph
            
        ✅ CHANGED: Now creates Graph (undirected) instead of DiGraph (directed)
        """
        
        if self.verbose:
            print(f"\n[LOG] Creating UNDIRECTED weighted graph")
            print(f"  Weight parameter: weight_by='{weight_by}'")
            print(f"  Edge behavior: ALL edges are BIDIRECTIONAL")
        
        # Validate weight_by parameter
        if weight_by != 'passenger_volume':
            if self.verbose:
                print(f"  ⚠ WARNING: Requested weight_by='{weight_by}'")
                print(f"    Your data ONLY has: passenger_volume")
                print(f"    Using passenger_volume instead")
            weight_by = 'passenger_volume'
        
        if weight_by not in self.routes_df.columns:
            print(f"  ✗ ERROR: Column '{weight_by}' not found in routes data")
            print(f"    Available columns: {list(self.routes_df.columns)}")
            return None
        
        # ================================================================
        # ✅ CHANGE: Create UNDIRECTED graph instead of directed
        # ================================================================
        self.G = nx.Graph()  # ✅ UNDIRECTED instead of DiGraph
        
        # Add nodes (airports)
        if self.verbose:
            print(f"  ✓ Adding {len(self.airports_df)} nodes (airports)")
        
        for idx, row in self.airports_df.iterrows():
            self.G.add_node(
                row['airport_id'],
                name=row['iata_code'],
                airport_name=row['airport_name'],
                city=row['city'],
                latitude=row['latitude'],
                longitude=row['longitude']
            )
        
        # ================================================================
        # ADD EDGES (ROUTES) WITH WEIGHT - UNDIRECTED
        # ================================================================
        
        if self.verbose:
            print(f"  ✓ Adding {len(self.routes_df)} edges (routes)")
            print(f"    Weight metric: {weight_by}")
            print(f"    Each route creates ONE undirected edge (bidirectional)")
        
        # Add edges with weights as UNDIRECTED
        # Each edge automatically works both directions
        for idx, row in self.routes_df.iterrows():
            src = row['source_airport_id']
            dst = row['destination_airport_id']
            weight = row[weight_by]
            
            # ✅ UNDIRECTED: Just add edge, works both ways automatically
            self.G.add_edge(
                src, dst,
                weight=weight,
                passenger_volume=row['passenger_volume']
            )
        
        if self.verbose:
            print(f"✓ UNDIRECTED graph created successfully")
            print(f"  - Nodes: {self.G.number_of_nodes()}")
            print(f"  - Edges: {self.G.number_of_edges()} (all bidirectional)")
            print(f"  - Edge weight: passenger_volume")
        
        return self.G
    
    def create_composite_weight(self):
        """
        Create composite weight for edges
        Works for UNDIRECTED graphs
        """
        
        if self.verbose:
            print(f"\n[LOG] Creating composite weights")
            print(f"  Basis: passenger_volume (only metric available)")
        
        # For each edge, normalize passenger volume
        max_passengers = self.routes_df['passenger_volume'].max()
        
        for u, v, data in self.G.edges(data=True):
            passenger_volume = data.get('passenger_volume', 0)
            
            # Normalize passenger volume to [0, 1]
            normalized_passenger = (passenger_volume / max_passengers 
                                   if max_passengers > 0 else 0)
            
            # ✅ Composite weight = normalized passenger_volume
            data['composite_weight'] = normalized_passenger
        
        if self.verbose:
            print(f"✓ Composite weights created (normalized to [0,1])")
    
    def print_graph_info(self):
        """Print comprehensive graph information"""
        
        if self.G is None:
            print("ERROR: Graph not created yet")
            return
        
        print(f"\n[LOG] UNDIRECTED Graph Information")
        print("-" * 70)
        
        # Basic stats
        print(f"Nodes (Airports):           {self.G.number_of_nodes()}")
        print(f"Edges (Routes):             {self.G.number_of_edges()}")
        print(f"Graph Type:                 UNDIRECTED (all edges bidirectional)")
        
        # Network metrics
        density = nx.density(self.G)
        print(f"Network Density:            {density:.6f}")
        
        # Connected components (simpler for undirected)
        num_components = nx.number_connected_components(self.G)
        print(f"Connected Components:       {num_components}")
        
        # Get largest connected component
        largest_cc = max(nx.connected_components(self.G), key=len)
        print(f"Largest Component Size:     {len(largest_cc)}")
        
        # Degree statistics
        degrees = [d for n, d in self.G.degree()]
        print(f"\nDegree Statistics:")
        print(f"  Min degree:                 {min(degrees)}")
        print(f"  Max degree:                 {max(degrees)}")
        print(f"  Average degree:             {np.mean(degrees):.2f}")
        print(f"  Median degree:              {np.median(degrees):.2f}")
        
        # Weight statistics
        weights = [d['weight'] for u, v, d in self.G.edges(data=True)]
        print(f"\nEdge Weight (Passenger Volume) Statistics:")
        print(f"  Min:                        {min(weights):,.0f}")
        print(f"  Max:                        {max(weights):,.0f}")
        print(f"  Average:                    {np.mean(weights):,.0f}")
        print(f"  Median:                     {np.median(weights):,.0f}")
        print(f"  Total:                      {sum(weights):,.0f}")
        
        # Diameter (for undirected)
        if nx.is_connected(self.G):
            diameter = nx.diameter(self.G)
            print(f"\nNetwork Diameter:           {diameter}")
        else:
            # For disconnected graph
            G_largest = self.G.subgraph(largest_cc)
            diameter = nx.diameter(G_largest)
            print(f"\nNetwork Diameter (largest component): {diameter}")
        
        # Additional undirected metrics
        avg_clustering = nx.average_clustering(self.G)
        print(f"Average Clustering Coeff:   {avg_clustering:.3f}")
        
        print("-" * 70)
    
    def export_edge_list(self, filepath='data/processed_data/network_edges.csv'):
        """
        Export edge list with weights
        For undirected graphs
        """
        
        if self.G is None:
            print("ERROR: Graph not created yet")
            return
        
        Path(filepath).parent.mkdir(parents=True, exist_ok=True)
        
        edges_data = []
        for u, v, data in self.G.edges(data=True):
            u_name = self.G.nodes[u]['name']
            v_name = self.G.nodes[v]['name']
            
            # ✅ For undirected, just list each edge once
            edges_data.append({
                'airport_1_id': u,
                'airport_1_iata': u_name,
                'airport_2_id': v,
                'airport_2_iata': v_name,
                'passenger_volume': data.get('passenger_volume', 0),
                'weight': data.get('weight', 0),
                'composite_weight': data.get('composite_weight', 0),
                'is_bidirectional': 'Yes (Undirected)'
            })
        
        edges_df = pd.DataFrame(edges_data)
        edges_df.to_csv(filepath, index=False)
        
        if self.verbose:
            print(f"✓ Edge list exported to: {filepath}")
            print(f"  Columns: airport_1_id, airport_1_iata, airport_2_id, airport_2_iata, passenger_volume, weight, composite_weight")
    
    def export_node_list(self, filepath='data/processed_data/network_nodes.csv'):
        """Export node list with attributes"""
        
        if self.G is None:
            print("ERROR: Graph not created yet")
            return
        
        Path(filepath).parent.mkdir(parents=True, exist_ok=True)
        
        nodes_data = []
        for node in self.G.nodes():
            node_data = self.G.nodes[node]
            degree = self.G.degree(node)  # ✅ Simpler for undirected (no in/out)
            
            nodes_data.append({
                'airport_id': node,
                'iata_code': node_data.get('name', ''),
                'airport_name': node_data.get('airport_name', ''),
                'city': node_data.get('city', ''),
                'latitude': node_data.get('latitude', 0),
                'longitude': node_data.get('longitude', 0),
                'degree': degree
            })
        
        nodes_df = pd.DataFrame(nodes_data)
        nodes_df.to_csv(filepath, index=False)
        
        if self.verbose:
            print(f"✓ Node list exported to: {filepath}")
    
    def save_graph(self, filepath='data/processed_data/network_graph.pkl'):
        """Save graph object as pickle"""
        
        if self.G is None:
            print("ERROR: Graph not created yet")
            return
        
        Path(filepath).parent.mkdir(parents=True, exist_ok=True)
        
        with open(filepath, 'wb') as f:
            pickle.dump(self.G, f)
        
        if self.verbose:
            print(f"✓ Graph saved to: {filepath}")


def main_build_graph(airports_df, routes_df):
    """Main execution function for UNDIRECTED graph construction"""
    
    print("\n[STEP 2] GRAPH CONSTRUCTION (UNDIRECTED)")
    print("="*70)
    
    # Create builder
    builder = GraphBuilder(airports_df, routes_df, verbose=True)
    
    # Build UNDIRECTED graph
    G = builder.create_weighted_directed_graph(weight_by='passenger_volume')
    
    if G is None:
        print("ERROR: Graph construction failed")
        return None, None
    
    # Create composite weights
    builder.create_composite_weight()
    
    # Print info
    builder.print_graph_info()
    
    # Export
    builder.export_edge_list()
    builder.export_node_list()
    builder.save_graph()
    
    print("\n✓ UNDIRECTED graph construction completed successfully")
    
    return builder, G


if __name__ == "__main__":
    print("ERROR: Run this from main.py")
    print("Usage: from src.graph_construction import GraphBuilder")


# ================================================================
# DIFFERENCES: DIRECTED vs UNDIRECTED
# ================================================================

"""
DIRECTED (Original - DiGraph):
  - Each route creates ONE directed edge: A → B
  - To go back (B → A), need another route in reverse
  - Degree = in_degree + out_degree
  - Used for: one-way flows, directional relationships
  
  Example: DEL → BOM (one way)
           Need separate route for BOM → DEL

UNDIRECTED (New - Graph):
  - Each route creates ONE undirected edge: A ↔ B
  - Automatically works both ways
  - Degree = just degree (single value)
  - Used for: symmetric relationships, roads, networks
  
  Example: DEL ↔ BOM (works both ways automatically)
           No need for reverse route

DIFFERENCES IN ANALYSIS:
  
  Centrality Measures:
  - Directed: in_degree, out_degree separate
  - Undirected: degree only
  
  Paths:
  - Directed: can have different paths A→B vs B→A
  - Undirected: same path always works both ways
  
  Connected Components:
  - Directed: weakly_connected vs strongly_connected
  - Undirected: just connected_components
  
  Best For:
  - Directed: Air traffic (specific routes), directed flows
  - Undirected: Flight connections (can fly both ways), trade
"""