# benchmarking_undirected.py
# STEP 6: Benchmarking Module - FIXED FOR UNDIRECTED GRAPHS
# Uses nx.Graph (not DiGraph)

import networkx as nx
import pandas as pd
import numpy as np
from pathlib import Path

print("\n[LOG] Initializing Benchmarking Analysis Module (UNDIRECTED)")


class BenchmarkingAnalyzer:
    """Benchmark operational performance against network structure"""
    
    def __init__(self, G, routes_df, centrality_results, verbose=True):
        """
        Initialize benchmarking analyzer
        
        Args:
            G: NetworkX UNDIRECTED graph (nx.Graph)
            routes_df: Routes data with passenger_volume (ONLY traffic metric)
            centrality_results: Centrality metrics dictionary
            verbose: Print progress
        """
        self.G = G
        self.routes_df = routes_df
        self.centrality_results = centrality_results
        self.verbose = verbose
        self.benchmarking_results = None
    
    def aggregate_passenger_volume(self):
        """
        Aggregate passenger volume by node
        Each node's traffic = sum of all incident passenger volumes
        (Only passenger_volume is used - no airlines or frequency)
        """
        if self.verbose:
            print("[LOG] Aggregating passenger volume by node")
        
        node_traffic = {}
        for node in self.G.nodes():
            node_traffic[node] = 0
        
        # Sum passenger_volume for both endpoints of each route
        for idx, row in self.routes_df.iterrows():
            source = int(row['source_airport_id'])
            dest = int(row['destination_airport_id'])
            volume = int(row['passenger_volume'])  # ONLY THIS - no airlines/frequency
            
            # ✅ FIXED: For undirected, count on both nodes
            if source in node_traffic:
                node_traffic[source] += volume
            if dest in node_traffic:
                node_traffic[dest] += volume
        
        return node_traffic
    
    def create_benchmarking_matrix(self):
        """
        Create benchmarking comparison matrix
        Uses ONLY passenger_volume for traffic metrics
        """
        if self.verbose:
            print("[LOG] Creating benchmarking matrix")
        
        # Get passenger volumes
        node_traffic = self.aggregate_passenger_volume()
        
        # Create data rows
        data = []
        for node in self.G.nodes():
            iata = self.G.nodes[node].get('name', '')
            name = self.G.nodes[node].get('airport_name', '')
            
            pagerank = self.centrality_results.get('pagerank', {}).get(node, 0)
            betweenness = self.centrality_results.get('betweenness', {}).get(node, 0)
            degree = self.centrality_results.get('degree', {}).get(node, 0)
            
            traffic = node_traffic.get(node, 0)  # ONLY passenger_volume
            
            # ✅ FIXED: For undirected, no in_degree/out_degree
            degree_value = self.G.degree(node)
            
            data.append({
                'node_id': node,
                'iata_code': iata,
                'airport_name': name,
                'pagerank': pagerank,
                'betweenness': betweenness,
                'degree_centrality': degree,
                'passenger_volume': traffic,
                'degree': degree_value  # ✅ FIXED: Single degree for undirected
            })
        
        df = pd.DataFrame(data)
        
        # Normalize for comparison
        pr_max = df['pagerank'].max()
        br_max = df['betweenness'].max()
        vol_max = df['passenger_volume'].max()
        
        df['pagerank_norm'] = df['pagerank'] / (pr_max + 1e-10)
        df['betweenness_norm'] = df['betweenness'] / (br_max + 1e-10)
        df['volume_norm'] = df['passenger_volume'] / (vol_max + 1e-10)
        
        # Calculate efficiency indices (Structure vs Function)
        df['functional_efficiency_index'] = np.where(
            df['pagerank_norm'] > 0,
            df['volume_norm'] / df['pagerank_norm'],
            0
        )
        
        df['structural_criticality_efficiency'] = np.where(
            df['betweenness_norm'] > 0,
            df['volume_norm'] / df['betweenness_norm'],
            0
        )
        
        self.benchmarking_results = df
        
        if self.verbose:
            print(f"  ✓ Benchmarking matrix created with {len(df)} airports")
        
        return df
    
    def classify_airports(self):
        """
        Classify airports based on structure-function relationship
        Uses ONLY passenger_volume for traffic comparison
        """
        if self.benchmarking_results is None:
            raise ValueError("Create benchmarking matrix first")
        
        if self.verbose:
            print("[LOG] Classifying airports")
        
        df = self.benchmarking_results.copy()
        
        # Calculate percentiles for thresholds
        pagerank_median = df['pagerank_norm'].median()
        volume_median = df['volume_norm'].median()
        betweenness_median = df['betweenness_norm'].median()
        
        # Classification logic
        def classify_node(row):
            pr = row['pagerank_norm']
            vol = row['volume_norm']
            bw = row['betweenness_norm']
            
            if bw > betweenness_median and vol < volume_median:
                return 'Critical Bottleneck'
            elif pr > pagerank_median and vol < volume_median:
                return 'Growth Opportunity'
            elif pr < pagerank_median and vol > volume_median:
                return 'Congested Hub'
            elif pr > pagerank_median and vol > volume_median:
                return 'Healthy Hub'
            else:
                return 'Peripheral'
        
        df['classification'] = df.apply(classify_node, axis=1)
        
        self.benchmarking_results = df
        
        if self.verbose:
            print("\n  Classification Summary:")
            for classification in df['classification'].unique():
                count = len(df[df['classification'] == classification])
                print(f"    - {classification}: {count} airports")
        
        return df
    
    def identify_outliers(self, percentile_threshold=90):
        """
        Identify significant outliers for policy attention
        Uses passenger_volume ONLY
        """
        if self.verbose:
            print(f"[LOG] Identifying outliers (threshold={percentile_threshold}th percentile)")
        
        df = self.benchmarking_results.copy()
        
        # Calculate threshold values
        pr_threshold = np.percentile(df['pagerank'], percentile_threshold)
        vol_threshold = np.percentile(df['passenger_volume'], percentile_threshold)
        bw_threshold = np.percentile(df['betweenness'], percentile_threshold)
        
        df['is_outlier'] = False
        df['outlier_type'] = ''
        
        # Type 1: High potential, low utilization
        high_pr_low_vol = (df['pagerank'] >= pr_threshold) & (df['passenger_volume'] < vol_threshold)
        df.loc[high_pr_low_vol, 'is_outlier'] = True
        df.loc[high_pr_low_vol, 'outlier_type'] = 'High-Potential Underutilized'
        
        # Type 2: High utilization, low structural support
        low_pr_high_vol = (df['pagerank'] < pr_threshold) & (df['passenger_volume'] >= vol_threshold)
        df.loc[low_pr_high_vol, 'is_outlier'] = True
        df.loc[low_pr_high_vol, 'outlier_type'] = 'Congested/Over-capacity'
        
        # Type 3: Critical structural bridges, low traffic
        high_bw_low_vol = (df['betweenness'] >= bw_threshold) & (df['passenger_volume'] < vol_threshold)
        df.loc[high_bw_low_vol, 'is_outlier'] = True
        df.loc[high_bw_low_vol, 'outlier_type'] = 'Critical Infrastructure'
        
        self.benchmarking_results = df
        
        if self.verbose:
            outlier_count = df['is_outlier'].sum()
            print(f"  ✓ Identified {outlier_count} outlier airports")
            for otype in df[df['is_outlier']]['outlier_type'].unique():
                count = len(df[(df['is_outlier']) & (df['outlier_type'] == otype)])
                print(f"    - {otype}: {count}")
        
        return df
    
    def export_benchmarking_results(self, output_path='data/results/benchmarking_results.csv',
                                   verbose=True):
        """Export benchmarking analysis"""
        if self.benchmarking_results is None:
            raise ValueError("Create benchmarking matrix first")
        
        export_cols = [
            'node_id', 'iata_code', 'airport_name',
            'pagerank', 'betweenness', 'degree_centrality',
            'passenger_volume', 'degree',
            'pagerank_norm', 'volume_norm',
            'functional_efficiency_index', 'classification',
            'is_outlier', 'outlier_type'
        ]
        
        df_export = self.benchmarking_results[export_cols].copy()
        df_export = df_export.sort_values('pagerank', ascending=False)
        
        Path(output_path).parent.mkdir(parents=True, exist_ok=True)
        df_export.to_csv(output_path, index=False)
        
        if verbose:
            print(f"✓ Benchmarking results exported to {output_path}")
        
        return df_export
    
    def print_benchmarking_summary(self):
        """Print benchmarking summary"""
        if self.benchmarking_results is None:
            raise ValueError("Create benchmarking matrix first")
        
        print("\n" + "="*70)
        print("AIRPORT BENCHMARKING AND PERFORMANCE ANALYSIS")
        print("="*70)
        
        df = self.benchmarking_results
        
        print(f"\nTOP 5 AIRPORTS BY PAGERANK (Structural Potential):")
        print("-" * 70)
        top_pr = df.nlargest(5, 'pagerank')[['iata_code', 'pagerank', 'passenger_volume', 'classification']]
        for idx, row in top_pr.iterrows():
            print(f"  {row['iata_code']:6} PageRank={row['pagerank']:7.4f}  "
                  f"Volume={int(row['passenger_volume']):10}  {row['classification']}")
        
        print(f"\nTOP 5 AIRPORTS BY PASSENGER VOLUME:")
        print("-" * 70)
        top_vol = df.nlargest(5, 'passenger_volume')[['iata_code', 'passenger_volume', 'pagerank', 'classification']]
        for idx, row in top_vol.iterrows():
            print(f"  {row['iata_code']:6} Volume={int(row['passenger_volume']):10}  "
                  f"PageRank={row['pagerank']:7.4f}  {row['classification']}")
        
        print(f"\nCLASSIFICATION SUMMARY:")
        print("-" * 70)
        for cls in sorted(df['classification'].unique()):
            count = len(df[df['classification'] == cls])
            print(f"  {cls:30} : {count:3} airports")
        
        print(f"\nOUTLIER ANALYSIS:")
        print("-" * 70)
        outliers = df[df['is_outlier']]
        print(f"  Total outliers identified: {len(outliers)}")
        for otype in sorted(outliers['outlier_type'].unique()):
            count = len(outliers[outliers['outlier_type'] == otype])
            airports = ', '.join(outliers[outliers['outlier_type'] == otype]['iata_code'].head(3))
            print(f"  - {otype:30}: {count} (e.g., {airports})")
        
        print("\n" + "="*70 + "\n")