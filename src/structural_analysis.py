# structural_analysis.py
# STEP 3: Structural Analysis - FIXED FOR 3-COLUMN ROUTES
# Analyzes scale-free, small-world, community structure

import networkx as nx
import numpy as np
from pathlib import Path
import pandas as pd
from scipy import stats

print("\n[LOG] Initializing Structural Analysis Module")


class StructuralAnalyzer:
    """Analyze network structural properties"""
    
    def __init__(self, G, verbose=True):
        """
        Initialize structural analyzer
        
        Args:
            G: NetworkX graph
            verbose: Print progress
        """
        self.G = G
        self.verbose = verbose
        self.results = {}
        
    def analyze_degree_distribution(self):
        """
        Analyze degree distribution for scale-free properties
        Scale-free networks follow power-law: P(k) ~ k^(-γ)
        """
        if self.verbose:
            print("\n[LOG] Analyzing degree distribution")
        
        # Calculate degrees
        degrees = [d for n, d in self.G.degree()]
        
        # Fit to power law
        if len(degrees) > 10:
            # Use log-log fitting
            degrees_sorted = np.sort(degrees)[::-1]
            degrees_sorted = degrees_sorted[degrees_sorted > 0]
            
            log_x = np.log(np.arange(1, len(degrees_sorted) + 1))
            log_y = np.log(degrees_sorted)
            
            # Linear fit in log-log space
            coeffs = np.polyfit(log_x, log_y, 1)
            gamma_exponent = -coeffs[0]  # Negative slope = gamma
            r_squared = np.corrcoef(log_x, log_y)[0, 1] ** 2
            
            is_scale_free = (2.0 <= gamma_exponent <= 3.0) and (r_squared > 0.7)
        else:
            gamma_exponent = 0
            r_squared = 0
            is_scale_free = False
        
        self.results['degree_distribution'] = {
            'degrees': degrees,
            'gamma_exponent': gamma_exponent,
            'r_squared': r_squared,
            'is_scale_free': is_scale_free,
            'mean_degree': np.mean(degrees),
            'median_degree': np.median(degrees),
            'max_degree': np.max(degrees),
            'min_degree': np.min(degrees)
        }
        
        if self.verbose:
            print(f"  ✓ Degree distribution analyzed")
            print(f"    Power-law exponent γ = {gamma_exponent:.3f}")
            print(f"    R² fit = {r_squared:.3f}")
            print(f"    Scale-free: {'YES' if is_scale_free else 'NO'}")
        
        return self.results['degree_distribution']
    
    def analyze_small_world(self):
        """
        Analyze small-world properties
        Small-world: high clustering + short path lengths
        """
        if self.verbose:
            print("\n[LOG] Analyzing small-world properties")
        
        # Convert to undirected for path calculations
        G_undirected = self.G.to_undirected()
        
        # Get largest connected component
        largest_cc = max(nx.connected_components(G_undirected), key=len)
        G_sub = G_undirected.subgraph(largest_cc).copy()
        
        # Average clustering coefficient
        avg_clustering = nx.average_clustering(G_sub)
        
        # Average shortest path length
        try:
            avg_path_length = nx.average_shortest_path_length(G_sub)
        except:
            avg_path_length = float('inf')
        
        # Random graph baseline
        n = G_sub.number_of_nodes()
        m = G_sub.number_of_edges()
        p = 2 * m / (n * (n - 1))
        
        G_random = nx.erdos_renyi_graph(n, p)
        
        try:
            random_avg_path = nx.average_shortest_path_length(G_random)
            random_avg_clustering = nx.average_clustering(G_random)
        except:
            random_avg_path = float('inf')
            random_avg_clustering = 0
        
        # Small-world coefficient σ = (C/C_rand) / (L/L_rand)
        if random_avg_path > 0 and random_avg_clustering > 0:
            sigma = (avg_clustering / random_avg_clustering) / (avg_path_length / random_avg_path)
        else:
            sigma = 0
        
        is_small_world = sigma > 1
        
        self.results['small_world'] = {
            'avg_clustering': avg_clustering,
            'avg_path_length': avg_path_length,
            'random_clustering': random_avg_clustering,
            'random_path_length': random_avg_path,
            'sigma': sigma,
            'is_small_world': is_small_world,
            'largest_component_size': len(largest_cc)
        }
        
        if self.verbose:
            print(f"  ✓ Small-world analysis complete")
            print(f"    Clustering coefficient = {avg_clustering:.3f}")
            print(f"    Average path length = {avg_path_length:.3f}")
            print(f"    Small-world coefficient σ = {sigma:.3f}")
            print(f"    Small-world: {'YES' if is_small_world else 'NO'}")
        
        return self.results['small_world']
    
    def detect_communities(self):
        """
        Detect communities using Louvain algorithm
        Communities = regional airport clusters
        """
        if self.verbose:
            print("\n[LOG] Detecting communities")
        
        from networkx.algorithms import community
        
        # Convert to undirected for community detection
        G_undirected = self.G.to_undirected()
        
        # Louvain community detection
        communities = list(community.greedy_modularity_communities(G_undirected))
        
        # Calculate modularity
        modularity = community.modularity(G_undirected, communities)
        
        # Create community mapping
        node_to_community = {}
        for comm_id, comm_nodes in enumerate(communities):
            for node in comm_nodes:
                node_to_community[node] = comm_id
        
        self.results['communities'] = {
            'num_communities': len(communities),
            'modularity': modularity,
            'communities': communities,
            'node_to_community': node_to_community,
            'community_sizes': [len(c) for c in communities]
        }
        
        if self.verbose:
            print(f"  ✓ Communities detected")
            print(f"    Number of communities: {len(communities)}")
            print(f"    Modularity: {modularity:.3f}")
            print(f"    Sizes: {sorted([len(c) for c in communities], reverse=True)}")
        
        return self.results['communities']
    
    def analyze_network_efficiency(self):
        """
        Analyze global and local network efficiency
        Efficiency measures how well information flows
        """
        if self.verbose:
            print("\n[LOG] Analyzing network efficiency")
        
        # Global efficiency: average inverse shortest path
        G_undirected = self.G.to_undirected()
        
        total_nodes = G_undirected.number_of_nodes()
        efficiency_sum = 0
        
        # Sample nodes if too large
        if total_nodes > 100:
            sample_nodes = np.random.choice(list(G_undirected.nodes()), 100, replace=False)
        else:
            sample_nodes = list(G_undirected.nodes())
        
        for source in sample_nodes:
            lengths = nx.single_source_shortest_path_length(G_undirected, source)
            for target, length in lengths.items():
                if source != target and length > 0:
                    efficiency_sum += 1.0 / length
        
        max_pairs = len(sample_nodes) * (len(sample_nodes) - 1)
        global_efficiency = efficiency_sum / max_pairs if max_pairs > 0 else 0
        
        # Network density as additional metric
        density = nx.density(G_undirected)
        
        self.results['efficiency'] = {
            'global_efficiency': global_efficiency,
            'density': density
        }
        
        if self.verbose:
            print(f"  ✓ Efficiency analysis complete")
            print(f"    Global efficiency: {global_efficiency:.3f}")
            print(f"    Network density: {density:.3f}")
        
        return self.results['efficiency']
    
    def print_structural_summary(self):
        """Print comprehensive structural summary"""
        
        print("\n" + "="*70)
        print("STRUCTURAL ANALYSIS SUMMARY")
        print("="*70)
        
        if 'degree_distribution' in self.results:
            dd = self.results['degree_distribution']
            print(f"\n1. DEGREE DISTRIBUTION (Scale-Free Analysis)")
            print(f"   Power-law exponent γ = {dd['gamma_exponent']:.3f}")
            print(f"   R² goodness of fit = {dd['r_squared']:.3f}")
            print(f"   Scale-free: {dd['is_scale_free']}")
            print(f"   Mean degree: {dd['mean_degree']:.2f}")
            print(f"   Max degree: {dd['max_degree']}")
        
        if 'small_world' in self.results:
            sw = self.results['small_world']
            print(f"\n2. SMALL-WORLD PROPERTIES")
            print(f"   Average clustering: {sw['avg_clustering']:.3f}")
            print(f"   Average path length: {sw['avg_path_length']:.3f}")
            print(f"   Small-world coefficient σ: {sw['sigma']:.3f}")
            print(f"   Small-world: {sw['is_small_world']}")
        
        if 'communities' in self.results:
            comm = self.results['communities']
            print(f"\n3. COMMUNITY STRUCTURE")
            print(f"   Number of communities: {comm['num_communities']}")
            print(f"   Modularity: {comm['modularity']:.3f}")
            print(f"   Sizes: {sorted(comm['community_sizes'], reverse=True)}")
        
        if 'efficiency' in self.results:
            eff = self.results['efficiency']
            print(f"\n4. NETWORK EFFICIENCY")
            print(f"   Global efficiency: {eff['global_efficiency']:.3f}")
            print(f"   Network density: {eff['density']:.6f}")
        
        print("\n" + "="*70 + "\n")
    
    def export_communities(self, output_path='data/results/community_detection.csv'):
        """Export community assignments"""
        
        if 'communities' not in self.results:
            print("ERROR: Run detect_communities() first")
            return
        
        node_to_community = self.results['communities']['node_to_community']
        
        data = []
        for node, comm_id in node_to_community.items():
            iata = self.G.nodes[node].get('name', '')
            airport_name = self.G.nodes[node].get('airport_name', '')
            data.append({
                'node_id': node,
                'iata_code': iata,
                'airport_name': airport_name,
                'community_id': comm_id
            })
        
        df = pd.DataFrame(data)
        Path(output_path).parent.mkdir(parents=True, exist_ok=True)
        df.to_csv(output_path, index=False)
        
        if self.verbose:
            print(f"✓ Communities exported to {output_path}")