"""
MAIN EXECUTION FILE
===================
Orchestrates the complete air transportation network analysis pipeline.

Execution Flow:
1. Load and validate data
2. Construct weighted, directed graph
3. Analyze structural properties (scale-free, small-world)
4. Calculate centrality metrics
5. Assess network vulnerability
6. Benchmark operational performance
7. Generate visualizations
8. Produce final report

Usage:
    python main.py
"""

import sys
import os
from pathlib import Path
import pandas as pd
import time

# Create output directories
Path('data/processed_data').mkdir(parents=True, exist_ok=True)
Path('data/results').mkdir(parents=True, exist_ok=True)
Path('results/visualizations').mkdir(parents=True, exist_ok=True)

# Import modules
from src.data_loader import DataLoader
from src.graph_construction import GraphBuilder
from src.structural_analysis import StructuralAnalyzer
from src.centrality_analysis import CentralityAnalyzer
from src.vulnerability_analysis import VulnerabilityAnalyzer
from src.benchmarking import BenchmarkingAnalyzer
from src.visualization import NetworkVisualizer

def print_header(step_num, title):
    """Print formatted section header"""
    print("\n" + "="*70)
    print(f"STEP {step_num}: {title}")
    print("="*70 + "\n")


def main():
    """Main execution pipeline"""
    
    start_time = time.time()
    
    print("\n" + "="*70)
    print("AIR TRANSPORTATION NETWORK ANALYSIS")
    print("Structure-Function Interdependence | Vulnerability | Benchmarking")
    print("="*70)
    
    # ========================================================================
    # STEP 1: DATA LOADING AND VALIDATION
    # ========================================================================
    print_header(1, "DATA LOADING AND VALIDATION")
    
    try:
        loader = DataLoader('data/airports_standardized.xlsx')
        airports_df, routes_df = loader.load_data()
        
        if not loader.validate_data():
            print("ERROR: Data validation failed")
            sys.exit(1)
        
        loader.clean_data()
        loader.print_summary()
        
        print("✓ Step 1 completed successfully\n")
        
    except Exception as e:
        print(f"ERROR in Step 1: {str(e)}")
        sys.exit(1)
    
    # ========================================================================
    # STEP 2: GRAPH CONSTRUCTION
    # ========================================================================
    print_header(2, "GRAPH CONSTRUCTION")
    
    try:
        builder = GraphBuilder(airports_df, routes_df)
        G = builder.create_weighted_directed_graph(weight_by='num_airlines')
        builder.create_composite_weight()
        builder.print_graph_info()
        builder.export_edge_list()
        builder.export_node_list()
        builder.save_graph()
        
        print("✓ Step 2 completed successfully\n")
        
    except Exception as e:
        print(f"ERROR in Step 2: {str(e)}")
        sys.exit(1)
    
    # ========================================================================
    # STEP 3: STRUCTURAL ANALYSIS
    # ========================================================================
    print_header(3, "STRUCTURAL ANALYSIS")
    
    try:
        analyzer_struct = StructuralAnalyzer(G, verbose=True)
        analyzer_struct.analyze_degree_distribution()
        analyzer_struct.analyze_small_world()
        analyzer_struct.detect_communities()
        analyzer_struct.analyze_network_efficiency()
        analyzer_struct.print_structural_summary()
        analyzer_struct.export_communities()
        
        print("✓ Step 3 completed successfully\n")
        
    except Exception as e:
        print(f"ERROR in Step 3: {str(e)}")
        sys.exit(1)
    
    # ========================================================================
    # STEP 4: CENTRALITY ANALYSIS
    # ========================================================================
    print_header(4, "CENTRALITY ANALYSIS AND VALIDATION")
    
    try:
        analyzer_central = CentralityAnalyzer(G, routes_df, verbose=True)
        analyzer_central.calculate_degree_centrality()
        analyzer_central.calculate_betweenness_centrality()
        analyzer_central.calculate_closeness_centrality()
        analyzer_central.calculate_pagerank()
        analyzer_central.calculate_eigenvector_centrality()
        analyzer_central.validate_against_passenger_volume()
        analyzer_central.export_centrality_metrics()
        analyzer_central.print_validation_summary()
        
        print("✓ Step 4 completed successfully\n")
        
    except Exception as e:
        print(f"ERROR in Step 4: {str(e)}")
        sys.exit(1)
    
    # ========================================================================
    # STEP 5: VULNERABILITY ANALYSIS
    # ========================================================================
    print_header(5, "VULNERABILITY AND RESILIENCE ANALYSIS")
    
    try:
        analyzer_vuln = VulnerabilityAnalyzer(G, verbose=True)
        analyzer_vuln.simulate_random_attack(attack_fraction=0.5, steps=10)
        analyzer_vuln.simulate_degree_attack(attack_fraction=0.5, steps=10)
        analyzer_vuln.simulate_betweenness_attack(attack_fraction=0.5, steps=10)
        analyzer_vuln.compare_attack_scenarios()
        analyzer_vuln.export_vulnerability_analysis()
        analyzer_vuln.print_vulnerability_summary()
        
        print("✓ Step 5 completed successfully\n")
        
    except Exception as e:
        print(f"ERROR in Step 5: {str(e)}")
        sys.exit(1)
    
    # ========================================================================
    # STEP 6: BENCHMARKING ANALYSIS
    # ========================================================================
    print_header(6, "AIRPORT BENCHMARKING AND PERFORMANCE ANALYSIS")
    
    try:
        benchmarker = BenchmarkingAnalyzer(G, routes_df, 
                                          analyzer_central.centrality_results,
                                          verbose=True)
        benchmarker.create_benchmarking_matrix()
        benchmarker.classify_airports()
        benchmarker.identify_outliers()
        benchmarker.export_benchmarking_results()
        benchmarker.print_benchmarking_summary()
        
        print("✓ Step 6 completed successfully\n")
        
    except Exception as e:
        print(f"ERROR in Step 6: {str(e)}")
        sys.exit(1)
    
    # ========================================================================
    # STEP 7: VISUALIZATION
    # ========================================================================
    print_header(7, "VISUALIZATION AND GRAPHICS")
    
    try:
        visualizer = NetworkVisualizer(G, verbose=True)
        
        visualizer.draw_network_graph(
            analyzer_central.centrality_results['pagerank'],
            title='Air Transportation Network (Colored by PageRank - Structural Potential)'
        )
        
        visualizer.plot_degree_distribution()
        visualizer.plot_centrality_comparison(analyzer_central.centrality_results)
        visualizer.plot_vulnerability_curves(analyzer_vuln.results)
        visualizer.plot_benchmarking_scatter(benchmarker.benchmarking_results)
        visualizer.print_visualization_summary()
        
        print("✓ Step 7 completed successfully\n")
        
    except Exception as e:
        print(f"ERROR in Step 7: {str(e)}")
        sys.exit(1)
    
    # ========================================================================
    # FINAL SUMMARY AND REPORTING
    # ========================================================================
    print_header(8, "FINAL ANALYSIS REPORT")
    
    print("KEY FINDINGS:")
    print("-" * 70)
    
    # Structural findings
    if 'degree_distribution' in analyzer_struct.results:
        dd = analyzer_struct.results['degree_distribution']
        print(f"\n1. NETWORK STRUCTURE (Scale-Free Properties)")
        print(f"   Power-law exponent γ = {dd['gamma_exponent']:.3f}")
        print(f"   Classification: {'SCALE-FREE' if dd['is_scale_free'] else 'OTHER'}")
        print(f"   Implication: Network has hub-and-spoke structure with few major hubs")
    
    # Small-world findings
    if 'small_world' in analyzer_struct.results:
        sw = analyzer_struct.results['small_world']
        print(f"\n2. NETWORK CONNECTIVITY (Small-World Properties)")
        print(f"   Average path length = {sw['avg_path_length']:.3f}")
        print(f"   Clustering coefficient = {sw['avg_clustering']:.3f}")
        print(f"   Small-world measure σ = {sw['sigma']:.3f}")
        print(f"   Classification: {'SMALL-WORLD' if sw['is_small_world'] else 'OTHER'}")
        print(f"   Implication: Short paths enable efficient routing globally")
    
    # Community findings
    if 'communities' in analyzer_struct.results:
        comm = analyzer_struct.results['communities']
        print(f"\n3. COMMUNITY STRUCTURE")
        print(f"   Number of communities: {comm['num_communities']}")
        print(f"   Modularity score: {comm['modularity']:.3f}")
        print(f"   Implication: Network segments into {comm['num_communities']} regional clusters")
    
    # Centrality findings
    print(f"\n4. STRUCTURE-FUNCTION DISCONNECT")
    best_corr_metric = max(analyzer_central.validation_results.items(),
                          key=lambda x: abs(x[1]['spearman_correlation']))
    print(f"   Best flow predictor: {best_corr_metric[0].upper()}")
    print(f"   Correlation with passenger volume: {best_corr_metric[1]['spearman_correlation']:.3f}")
    print(f"   Implication: Flow-based metrics more accurate than structural metrics")
    
    # Vulnerability findings
    if 'comparison' in analyzer_vuln.results:
        comp = analyzer_vuln.results['comparison']
        print(f"\n5. VULNERABILITY ASSESSMENT")
        print(f"   Random attack MCSA: {comp['ra_final_mcsa']:.3f}")
        print(f"   Betweenness attack MCSA: {comp['ba_final_mcsa']:.3f}")
        print(f"   Vulnerability ratio: {comp['mcsa_ratio']:.3f}x")
        print(f"   Scale-free vulnerable: {comp['is_scale_free_vulnerable']}")
        if comp['is_scale_free_vulnerable']:
            print(f"   Implication: Network HIGHLY vulnerable to targeted attacks on key hubs")
        else:
            print(f"   Implication: Network has good resilience to targeted attacks")
    
    # Benchmarking findings
    print(f"\n6. PERFORMANCE BENCHMARKING")
    if benchmarker.benchmarking_results is not None:
        bf = benchmarker.benchmarking_results
        growth_ops = len(bf[bf['outlier_type'] == 'High-Potential Underutilized'])
        congested = len(bf[bf['outlier_type'] == 'Congested/Over-capacity'])
        critical = len(bf[bf['outlier_type'] == 'Critical Infrastructure'])
        print(f"   Growth opportunities identified: {growth_ops}")
        print(f"   Congested hubs identified: {congested}")
        print(f"   Critical infrastructure: {critical}")
        print(f"   Implication: Strategic investment priorities for network optimization")
    
    print("\n" + "-" * 70)
    print("\nOUTPUT FILES GENERATED:")
    print("  Data:")
    print("    - data/processed_data/network_edges.csv")
    print("    - data/processed_data/network_nodes.csv")
    print("    - data/processed_data/centrality_metrics.csv")
    print("  Results:")
    print("    - data/results/vulnerability_analysis.csv")
    print("    - data/results/benchmarking_results.csv")
    print("    - data/results/community_detection.csv")
    print("  Visualizations:")
    print("    - results/visualizations/network_graph.png")
    print("    - results/visualizations/degree_distribution.png")
    print("    - results/visualizations/centrality_comparison.png")
    print("    - results/visualizations/vulnerability_curves.png")
    print("    - results/visualizations/benchmarking_scatter.png")
    
    # Execution time
    elapsed_time = time.time() - start_time
    minutes = int(elapsed_time // 60)
    seconds = int(elapsed_time % 60)
    
    print("\n" + "="*70)
    print(f"ANALYSIS COMPLETE")
    print(f"Total execution time: {minutes}m {seconds}s")
    print("="*70 + "\n")
    
    return {
        'structural_analyzer': analyzer_struct,
        'centrality_analyzer': analyzer_central,
        'vulnerability_analyzer': analyzer_vuln,
        'benchmarker': benchmarker,
        'graph': G
    }


if __name__ == "__main__":
    results = main()
    print("✓ All analysis steps completed successfully!")
