# visualization.py
# STEP 7: Visualization Module - FIXED FOR 3-COLUMN ROUTES
# Edge properties based on passenger_volume ONLY

import matplotlib.pyplot as plt
import networkx as nx
import numpy as np
from pathlib import Path
import pandas as pd

print("\n[LOG] Initializing Visualization Module")


class NetworkVisualizer:
    """Create visualizations of network analysis"""
    
    def __init__(self, G, verbose=True):
        """
        Initialize visualizer
        
        Args:
            G: NetworkX graph
            verbose: Print progress
        """
        self.G = G
        self.verbose = verbose
        Path('results/visualizations').mkdir(parents=True, exist_ok=True)
    
    def draw_network_graph(self, centrality_values, title='Network Graph', 
                          output_path='results/visualizations/network_graph.png'):
        """
        Draw network graph with nodes colored by centrality
        Edge width scaled by passenger_volume (ONLY metric)
        """
        if self.verbose:
            print("\n[LOG] Drawing network graph")
        
        try:
            fig, ax = plt.subplots(figsize=(16, 12))
            
            # Use spring layout
            pos = nx.spring_layout(self.G, k=2, iterations=50, seed=42)
            
            # Node sizes by centrality
            node_sizes = [centrality_values.get(node, 0.1) * 3000 + 100 
                         for node in self.G.nodes()]
            
            # Node colors by centrality
            node_colors = [centrality_values.get(node, 0) for node in self.G.nodes()]
            
            # Edge widths by passenger_volume (ONLY metric now)
            edges = self.G.edges()
            edge_widths = []
            for u, v in edges:
                # Scale passenger_volume for visibility
                weight = self.G[u][v].get('passenger_volume', 1)
                width = max(0.1, weight / 1000000)  # Scale to reasonable width
                edge_widths.append(width)
            
            # Draw nodes
            nodes = nx.draw_networkx_nodes(
                self.G, pos,
                node_size=node_sizes,
                node_color=node_colors,
                cmap=plt.cm.YlOrRd,
                alpha=0.8,
                ax=ax
            )
            
            # Draw edges with width based on passenger_volume
            edges = nx.draw_networkx_edges(
                self.G, pos,
                width=edge_widths,
                alpha=0.4,
                edge_color='gray',
                ax=ax
            )
            
            # Draw labels
            nx.draw_networkx_labels(
                self.G, pos,
                labels={node: self.G.nodes[node].get('name', str(node)) 
                       for node in self.G.nodes()},
                font_size=6,
                ax=ax
            )
            
            plt.title(title, fontsize=14, fontweight='bold')
            plt.colorbar(nodes, ax=ax, label='Centrality Value')
            ax.axis('off')
            plt.tight_layout()
            plt.savefig(output_path, dpi=150, bbox_inches='tight')
            plt.close()
            
            if self.verbose:
                print(f"  ✓ Network graph saved to {output_path}")
        
        except Exception as e:
            if self.verbose:
                print(f"  ⚠ Error drawing network graph: {e}")
    
    def plot_degree_distribution(self, output_path='results/visualizations/degree_distribution.png'):
        """Plot degree distribution"""
        
        if self.verbose:
            print("\n[LOG] Plotting degree distribution")
        
        try:
            degrees = [d for n, d in self.G.degree()]
            
            fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(14, 5))
            
            # Linear scale
            ax1.hist(degrees, bins=20, color='skyblue', edgecolor='black', alpha=0.7)
            ax1.set_xlabel('Degree')
            ax1.set_ylabel('Frequency')
            ax1.set_title('Degree Distribution (Linear Scale)')
            ax1.grid(alpha=0.3)
            
            # Log-log scale
            ax2.loglog(sorted(degrees, reverse=True), 'o', markersize=6, color='darkblue', alpha=0.6)
            ax2.set_xlabel('Degree (log scale)')
            ax2.set_ylabel('Frequency (log scale)')
            ax2.set_title('Degree Distribution (Log-Log Scale)')
            ax2.grid(alpha=0.3)
            
            plt.tight_layout()
            plt.savefig(output_path, dpi=150, bbox_inches='tight')
            plt.close()
            
            if self.verbose:
                print(f"  ✓ Degree distribution plot saved to {output_path}")
        
        except Exception as e:
            if self.verbose:
                print(f"  ⚠ Error plotting degree distribution: {e}")
    
    def plot_centrality_comparison(self, centrality_results,
                                  output_path='results/visualizations/centrality_comparison.png'):
        """Compare different centrality measures for top nodes"""
        
        if self.verbose:
            print("\n[LOG] Plotting centrality comparison")
        
        try:
            # Get top 10 nodes by PageRank
            pagerank = centrality_results.get('pagerank', {})
            top_nodes = sorted(pagerank.items(), key=lambda x: x[1], reverse=True)[:10]
            top_node_ids = [n for n, _ in top_nodes]
            
            # Get IATA codes
            node_labels = [self.G.nodes[n].get('name', str(n)) for n in top_node_ids]
            
            # Extract metrics for top nodes
            degree = centrality_results.get('degree', {})
            betweenness = centrality_results.get('betweenness', {})
            closeness = centrality_results.get('closeness', {})
            
            data = {
                'Degree': [degree.get(n, 0) for n in top_node_ids],
                'Betweenness': [betweenness.get(n, 0) for n in top_node_ids],
                'Closeness': [closeness.get(n, 0) for n in top_node_ids],
                'PageRank': [pagerank.get(n, 0) for n in top_node_ids]
            }
            
            df = pd.DataFrame(data, index=node_labels)
            
            # Normalize for comparison
            df_norm = (df - df.min()) / (df.max() - df.min())
            
            fig, ax = plt.subplots(figsize=(12, 6))
            df_norm.plot(kind='bar', ax=ax, width=0.8)
            
            ax.set_title('Centrality Metrics Comparison (Top 10 Airports by PageRank)', fontweight='bold')
            ax.set_xlabel('Airport')
            ax.set_ylabel('Normalized Centrality Value')
            ax.legend(title='Metric', loc='upper right')
            ax.grid(axis='y', alpha=0.3)
            plt.xticks(rotation=45, ha='right')
            plt.tight_layout()
            plt.savefig(output_path, dpi=150, bbox_inches='tight')
            plt.close()
            
            if self.verbose:
                print(f"  ✓ Centrality comparison plot saved to {output_path}")
        
        except Exception as e:
            if self.verbose:
                print(f"  ⚠ Error plotting centrality comparison: {e}")
    
    def plot_vulnerability_curves(self, vulnerability_results,
                                 output_path='results/visualizations/vulnerability_curves.png'):
        """Plot vulnerability analysis results"""
        
        if self.verbose:
            print("\n[LOG] Plotting vulnerability curves")
        
        try:
            fig, ax = plt.subplots(figsize=(12, 6))
            
            # Extract LCC sizes from different attacks
            if 'random_attack' in vulnerability_results:
                ra_lccs = vulnerability_results['random_attack'].get('lcc_sizes', [])
                ax.plot(ra_lccs, 'o-', label='Random Attack', linewidth=2, markersize=6)
            
            if 'degree_attack' in vulnerability_results:
                da_lccs = vulnerability_results['degree_attack'].get('lcc_sizes', [])
                ax.plot(da_lccs, 's-', label='Degree-Based Attack (Hubs)', linewidth=2, markersize=6)
            
            if 'betweenness_attack' in vulnerability_results:
                ba_lccs = vulnerability_results['betweenness_attack'].get('lcc_sizes', [])
                ax.plot(ba_lccs, '^-', label='Betweenness Attack (Critical)', linewidth=2, markersize=6)
            
            ax.set_xlabel('Nodes Removed (%)')
            ax.set_ylabel('Largest Connected Component Size')
            ax.set_title('Network Vulnerability Analysis: Attack Impact on Connectivity')
            ax.legend(loc='best')
            ax.grid(alpha=0.3)
            plt.tight_layout()
            plt.savefig(output_path, dpi=150, bbox_inches='tight')
            plt.close()
            
            if self.verbose:
                print(f"  ✓ Vulnerability curves plot saved to {output_path}")
        
        except Exception as e:
            if self.verbose:
                print(f"  ⚠ Error plotting vulnerability curves: {e}")
    
    def plot_benchmarking_scatter(self, benchmarking_results,
                                 output_path='results/visualizations/benchmarking_scatter.png'):
        """Plot structure vs function scatter plot"""
        
        if self.verbose:
            print("\n[LOG] Plotting benchmarking scatter")
        
        try:
            if benchmarking_results is None:
                print("  ⚠ No benchmarking results available")
                return
            
            df = benchmarking_results.copy()
            
            fig, ax = plt.subplots(figsize=(12, 8))
            
            # Define colors by classification
            colors = {
                'Healthy Hub': 'green',
                'Growth Opportunity': 'yellow',
                'Congested Hub': 'red',
                'Critical Bottleneck': 'orange',
                'Peripheral': 'gray'
            }
            
            for classification in df['classification'].unique():
                mask = df['classification'] == classification
                subset = df[mask]
                
                ax.scatter(subset['pagerank'], subset['passenger_volume'],
                          label=classification, s=100, alpha=0.6,
                          color=colors.get(classification, 'blue'))
            
            # Annotate some key airports
            for idx, row in df.nlargest(5, 'passenger_volume').iterrows():
                ax.annotate(row['iata_code'], 
                           (row['pagerank'], row['passenger_volume']),
                           xytext=(5, 5), textcoords='offset points', fontsize=8)
            
            ax.set_xlabel('PageRank (Structural Potential)', fontweight='bold')
            ax.set_ylabel('Passenger Volume (Actual Traffic)', fontweight='bold')
            ax.set_title('Airport Benchmarking: Structure-Function Relationship', fontweight='bold')
            ax.set_yscale('log')
            ax.legend(loc='best')
            ax.grid(alpha=0.3)
            plt.tight_layout()
            plt.savefig(output_path, dpi=150, bbox_inches='tight')
            plt.close()
            
            if self.verbose:
                print(f"  ✓ Benchmarking scatter plot saved to {output_path}")
        
        except Exception as e:
            if self.verbose:
                print(f"  ⚠ Error plotting benchmarking scatter: {e}")
    
    def print_visualization_summary(self):
        """Print visualization summary"""
        
        print("\n" + "="*70)
        print("VISUALIZATION SUMMARY")
        print("="*70)
        print("\nGenerated visualizations:")
        print("  1. network_graph.png - Network with nodes colored by centrality")
        print("  2. degree_distribution.png - Degree distribution analysis")
        print("  3. centrality_comparison.png - Comparison of centrality metrics")
        print("  4. vulnerability_curves.png - Attack impact analysis")
        print("  5. benchmarking_scatter.png - Structure vs function analysis")
        print("\nAll visualizations saved to: results/visualizations/")
        print("="*70 + "\n")