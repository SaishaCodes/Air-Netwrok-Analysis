# centrality_analysis_undirected.py
# STEP 4: Centrality Analysis - FIXED FOR UNDIRECTED GRAPHS
# Works with nx.Graph (not DiGraph)

import networkx as nx
import numpy as np
import pandas as pd
from pathlib import Path
from scipy.stats import spearmanr

print("\n[LOG] Initializing Centrality Analysis Module (UNDIRECTED)")


class CentralityAnalyzer:
    """Calculate and validate centrality metrics for UNDIRECTED graphs"""
    
    def __init__(self, G, routes_df, verbose=True):
        """
        Initialize centrality analyzer
        
        Args:
            G: NetworkX UNDIRECTED graph (nx.Graph)
            routes_df: Routes dataframe with passenger_volume (ONLY metric)
            verbose: Print progress
        """
        self.G = G
        self.routes_df = routes_df
        self.verbose = verbose
        self.centrality_results = {}
        self.validation_results = {}
    
    def calculate_degree_centrality(self):
        """Calculate degree centrality: normalized node degree"""
        
        if self.verbose:
            print("\n[LOG] Calculating degree centrality")
        
        degree_cent = nx.degree_centrality(self.G)
        self.centrality_results['degree'] = degree_cent
        
        if self.verbose:
            print(f"  ✓ Degree centrality calculated")
            print(f"    Range: {min(degree_cent.values()):.4f} - {max(degree_cent.values()):.4f}")
        
        return degree_cent
    
    def calculate_betweenness_centrality(self):
        """Calculate betweenness: node's role in connecting others"""
        
        if self.verbose:
            print("\n[LOG] Calculating betweenness centrality")
        
        betweenness_cent = nx.betweenness_centrality(self.G)
        self.centrality_results['betweenness'] = betweenness_cent
        
        if self.verbose:
            print(f"  ✓ Betweenness centrality calculated")
            print(f"    Range: {min(betweenness_cent.values()):.4f} - {max(betweenness_cent.values()):.4f}")
        
        return betweenness_cent
    
    def calculate_closeness_centrality(self):
        """Calculate closeness: average distance to other nodes"""
        
        if self.verbose:
            print("\n[LOG] Calculating closeness centrality")
        
        closeness_cent = nx.closeness_centrality(self.G)
        self.centrality_results['closeness'] = closeness_cent
        
        if self.verbose:
            print(f"  ✓ Closeness centrality calculated")
            print(f"    Range: {min(closeness_cent.values()):.4f} - {max(closeness_cent.values()):.4f}")
        
        return closeness_cent
    
    def calculate_pagerank(self):
        """Calculate PageRank: recursive node importance"""
        
        if self.verbose:
            print("\n[LOG] Calculating PageRank")
        
        pagerank = nx.pagerank(self.G, weight='weight')
        self.centrality_results['pagerank'] = pagerank
        
        if self.verbose:
            print(f"  ✓ PageRank calculated")
            print(f"    Range: {min(pagerank.values()):.4f} - {max(pagerank.values()):.4f}")
        
        return pagerank
    
    def calculate_eigenvector_centrality(self):
        """Calculate eigenvector: importance via connections to important nodes"""
        
        if self.verbose:
            print("\n[LOG] Calculating eigenvector centrality")
        
        try:
            eigenvector_cent = nx.eigenvector_centrality(self.G, max_iter=1000, weight='weight')
            self.centrality_results['eigenvector'] = eigenvector_cent
            
            if self.verbose:
                print(f"  ✓ Eigenvector centrality calculated")
                print(f"    Range: {min(eigenvector_cent.values()):.4f} - {max(eigenvector_cent.values()):.4f}")
        except:
            if self.verbose:
                print(f"  ⚠ Eigenvector centrality failed (using zeros)")
            self.centrality_results['eigenvector'] = {node: 0 for node in self.G.nodes()}
        
        return self.centrality_results['eigenvector']
    
    def validate_against_passenger_volume(self):
        """
        Validate centrality metrics against actual passenger volume
        
        KEY: Only passenger_volume is used (no num_airlines or frequency)
        Works for both DIRECTED and UNDIRECTED graphs
        """
        
        if self.verbose:
            print("\n[LOG] Validating centrality metrics against passenger volume")
        
        # Aggregate passenger volume per node (sum of all incident edges)
        node_traffic = {}
        for node in self.G.nodes():
            node_traffic[node] = 0
        
        for idx, row in self.routes_df.iterrows():
            source = int(row['source_airport_id'])
            dest = int(row['destination_airport_id'])
            volume = int(row['passenger_volume'])
            
            # ✅ FIXED: For undirected, count once on both nodes
            if source in node_traffic:
                node_traffic[source] += volume
            if dest in node_traffic:
                node_traffic[dest] += volume
        
        # Correlate each centrality metric with passenger volume
        for metric_name, metric_values in self.centrality_results.items():
            
            # Create aligned arrays
            metric_array = np.array([metric_values.get(node, 0) for node in sorted(self.G.nodes())])
            traffic_array = np.array([node_traffic.get(node, 0) for node in sorted(self.G.nodes())])
            
            # Calculate Spearman correlation (rank-based, more robust)
            if len(metric_array) > 3:
                correlation, p_value = spearmanr(metric_array, traffic_array)
            else:
                correlation = 0
                p_value = 1
            
            self.validation_results[metric_name] = {
                'spearman_correlation': correlation,
                'p_value': p_value,
                'is_significant': p_value < 0.05
            }
            
            if self.verbose:
                print(f"\n  {metric_name.upper()} Centrality:")
                print(f"    Correlation with passenger_volume: {correlation:.4f}")
                print(f"    P-value: {p_value:.6f}")
                print(f"    Significant: {p_value < 0.05}")
        
        return self.validation_results
    
    def export_centrality_metrics(self, output_path='data/processed_data/centrality_metrics.csv'):
        """
        Export centrality metrics for all nodes
        
        ✅ FIXED: For undirected graphs (no in_degree/out_degree)
        """
        
        if self.verbose:
            print("\n[LOG] Exporting centrality metrics")
        
        data = []
        for node in self.G.nodes():
            degree = self.G.degree(node)  # ✅ FIXED: Just degree for undirected
            
            row = {
                'node_id': node,
                'iata_code': self.G.nodes[node].get('name', ''),
                'airport_name': self.G.nodes[node].get('airport_name', ''),
                'degree': degree,  # ✅ FIXED: Single degree value
                'degree_centrality': self.centrality_results.get('degree', {}).get(node, 0),
                'betweenness': self.centrality_results.get('betweenness', {}).get(node, 0),
                'closeness': self.centrality_results.get('closeness', {}).get(node, 0),
                'pagerank': self.centrality_results.get('pagerank', {}).get(node, 0),
                'eigenvector': self.centrality_results.get('eigenvector', {}).get(node, 0)
            }
            data.append(row)
        
        df = pd.DataFrame(data)
        Path(output_path).parent.mkdir(parents=True, exist_ok=True)
        df.to_csv(output_path, index=False)
        
        if self.verbose:
            print(f"  ✓ Centrality metrics exported to {output_path}")
        
        return df
    
    def print_validation_summary(self):
        """Print validation summary"""
        
        print("\n" + "="*70)
        print("CENTRALITY VALIDATION SUMMARY")
        print("="*70)
        print("\nValidation against PASSENGER VOLUME (only metric available):")
        print("-"*70)
        
        for metric_name, results in self.validation_results.items():
            print(f"\n{metric_name.upper()}:")
            print(f"  Correlation with passenger_volume: {results['spearman_correlation']:7.4f}")
            print(f"  P-value:                            {results['p_value']:7.6f}")
            print(f"  Significant:                        {'YES' if results['is_significant'] else 'NO'}")
        
        # Best predictor
        best_metric = max(self.validation_results.items(),
                         key=lambda x: abs(x[1]['spearman_correlation']))
        
        print(f"\n" + "="*70)
        print(f"BEST FLOW PREDICTOR: {best_metric[0].upper()}")
        print(f"Correlation: {best_metric[1]['spearman_correlation']:.4f}")
        print("="*70 + "\n")