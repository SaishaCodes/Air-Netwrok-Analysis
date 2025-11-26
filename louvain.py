import networkx as nx
import community as community_louvain  # pip install python-louvain
import matplotlib.pyplot as plt
import pandas as pd
from collections import Counter
from pathlib import Path

def community_structure_analysis(graph_path='data/processed_data/network_graph.pkl'):
    # Step 1: Load the undirected graph
    import pickle
    with open(graph_path, 'rb') as f:
        G = pickle.load(f)
    print(f"Loaded graph with {G.number_of_nodes()} airports and {G.number_of_edges()} routes")

    # Step 2: Run Louvain community detection
    partition = community_louvain.best_partition(G)
    modularity = community_louvain.modularity(partition, G)
    print(f"Detected {len(set(partition.values()))} communities with modularity {modularity:.3f}")

    # Step 3: Assign community labels as node attributes
    nx.set_node_attributes(G, partition, 'community')

    # Step 4: Visualize communities
    pos = nx.spring_layout(G, seed=42)
    communities = [partition[node] for node in G.nodes()]
    plt.figure(figsize=(12,10))
    plt.title(f'Air Transportation Network Communities (Modularity = {modularity:.3f})')
    cmap = plt.get_cmap('tab20')
    nx.draw_networkx_nodes(G, pos, node_size=50,
                           node_color=communities, cmap=cmap)
    nx.draw_networkx_edges(G, pos, alpha=0.3)
    plt.axis('off')
    plt.show()

    # Step 5: Summarize and export results
    community_sizes = Counter(partition.values())
    print("Community sizes:")
    for cid, size in community_sizes.most_common():
        print(f"  Community {cid}: {size} airports")

    node_data = []
    for node in G.nodes():
        node_data.append({
            'airport_id': node,
            'iata_code': G.nodes[node].get('iata_code', ''),
            'community_id': partition[node]
        })
    df = pd.DataFrame(node_data)
    Path('data/results').mkdir(parents=True, exist_ok=True)
    df.to_csv('data/results/community_assignments.csv', index=False)
    print("Saved community assignments to data/results/community_assignments.csv")

if __name__ == "__main__":
    community_structure_analysis()
