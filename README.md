# ✈️ Air Transportation Network Analysis

A comprehensive framework for analyzing air transportation networks using **Complex Network Theory**. This project implements structure-function interdependence analysis, vulnerability assessment under targeted and random attack scenarios, and flow-centric benchmarking to identify operational outliers.

---

## 📋 Table of Contents

- [Overview](#overview)
- [Project Structure](#project-structure)
- [Requirements](#requirements)
- [Installation](#installation)
- [Data Format](#data-format)
- [Usage](#usage)
- [Key Metrics](#key-metrics)
- [Analysis Methods](#analysis-methods)
- [Output Files](#output-files)
- [Interpreting Results](#interpreting-results)
- [Advanced Usage](#advanced-usage)
- [Troubleshooting](#troubleshooting)
- [References](#references)

---

## Overview

This framework models airports as **nodes** and flight routes as **edges** in a weighted, directed graph. It enables researchers and practitioners to:

- Detect **scale-free** and **small-world** properties in air networks
- Identify structurally critical airports via centrality analysis
- Simulate **targeted and random attack** scenarios for resilience testing
- Benchmark airports by comparing structural position against operational throughput
- Detect **community structure** within the network using modularity optimization

---

## Project Structure

```
air_network_analysis/
├── README.md
├── requirements.txt
├── main.py                          # Entry point — runs full pipeline
├── data/
│   ├── airports.xlsx                # ← Place your input data here
│   ├── processed_data/
│   │   ├── network_edges.csv
│   │   ├── network_nodes.csv
│   │   └── centrality_metrics.csv
│   └── results/
│       ├── vulnerability_analysis.csv
│       ├── benchmarking_results.csv
│       └── community_detection.csv
└── src/
    ├── 01_data_loader.py
    ├── 02_graph_construction.py
    ├── 03_structural_analysis.py
    ├── 04_centrality_analysis.py
    ├── 05_vulnerability_analysis.py
    ├── 06_benchmarking.py
    └── 07_visualization.py
```

---

## Requirements

- Python 3.8+
- pip packages listed in `requirements.txt`

| Package | Minimum Version |
|---|---|
| networkx | 2.6 |
| pandas | 1.3 |
| numpy | 1.21 |
| matplotlib | 3.4 |
| scipy | 1.7 |
| scikit-learn | 0.24 |
| openpyxl | 3.6 |

---

## Installation

```bash
# Clone the repository
git clone https://github.com/your-username/air-network-analysis.git
cd air-network-analysis

# Install dependencies
pip install -r requirements.txt
```

---

## Data Format

Place your `airports.xlsx` file in the `data/` directory. The file must contain **two sheets**:

### Sheet 1 — Airports

| Column | Type | Description |
|---|---|---|
| `airport_id` | Integer | Unique airport identifier |
| `airport_name` | String | Full name of the airport |
| `iata_code` | String | IATA 3-letter code (e.g. `JFK`) |
| `latitude` | Float | Geographic latitude |
| `longitude` | Float | Geographic longitude |
| `city` | String | City name |

### Sheet 2 — Routes

| Column | Type | Description |
|---|---|---|
| `source_airport_id` | Integer | Departure airport ID |
| `destination_airport_id` | Integer | Arrival airport ID |
| `num_airlines` | Integer | Number of unique carriers on route |
| `frequency` | Integer | Scheduled flights per week/month |
| `passenger_volume` | Integer | Actual passenger count |
| `distance_km` | Float | Geographic route distance (km) |

**Example row (Routes):**

```
1, 2, 5, 45, 15000, 3944
```

---

## Usage

### Run the Full Pipeline

```bash
python main.py
```

This executes all seven analysis steps sequentially:

1. Load and validate data
2. Construct weighted, directed graph
3. Calculate structural properties
4. Compute centrality metrics
5. Perform vulnerability assessment
6. Benchmark operational performance
7. Generate visualizations

### Run Individual Modules

```bash
python src/03_structural_analysis.py
python src/05_vulnerability_analysis.py
```

### Review Results

- Intermediate outputs → `data/processed_data/`
- Final analysis results → `data/results/`
- Visualizations → project root or a designated output directory

---

## Key Metrics

### Structural Metrics

| Metric | Description |
|---|---|
| Degree Centrality | Direct connectivity (in/out degree) |
| Betweenness Centrality | Frequency of appearing on shortest paths |
| Closeness Centrality | Average distance to all other nodes |
| PageRank | Weighted importance from incoming connections |
| Transportation Centrality | Flow through all possible paths |
| Clustering Coefficient | Local density of connections |
| Average Path Length | Network-wide efficiency indicator |

### Vulnerability Metrics

| Metric | Description |
|---|---|
| MCSA Ratio | Size of the maximum connected subgraph after node removal (0–1) |
| Global Network Efficiency (E) | System-wide performance post-attack |
| Component Count | Degree of network fragmentation |

### Benchmarking Metrics

| Metric | Description |
|---|---|
| Functional Efficiency Index | PageRank vs. actual throughput |
| Structural Criticality Index | Betweenness vs. traffic volume |
| Underutilization Score | High structure, low function |
| Congestion Score | Low structure, high function |

---

## Analysis Methods

### 1. Structural Analysis

- Power-law degree distribution fitting (scale-free detection)
- Small-world coefficient calculation (path length + clustering)
- Community detection via modularity optimization
- Global and local resilience metrics

### 2. Centrality Analysis

Correlates multiple centrality measures against real passenger volume to identify which structural metric best predicts operational importance:

- Standard: Degree, Closeness, Betweenness
- Flow-based: Weighted PageRank, Transportation Centrality

### 3. Vulnerability Assessment

Three attack scenarios simulate progressive node removal:

| Scenario | Strategy |
|---|---|
| Random Attack (RA) | Nodes removed at random |
| Degree Attack (DA) | Highest-degree nodes targeted first |
| Betweenness Attack (BA) | Structural bridges targeted first |

> **Interpretation:** A large gap between BA and RA degradation curves is a hallmark of scale-free vulnerability.

### 4. Flow-Centric Benchmarking

Classifies airports into four operational quadrants:

| Quadrant | Meaning |
|---|---|
| High PageRank / Low Throughput | Growth opportunity |
| Low PageRank / High Throughput | Congestion risk |
| High Betweenness / Low Throughput | Resilience investment priority |
| Low Betweenness / High Throughput | Healthy, efficient hub |

---

## Output Files

### Processed Data (`data/processed_data/`)

| File | Contents |
|---|---|
| `network_edges.csv` | Edge list with weights and route metrics |
| `network_nodes.csv` | Node properties and centrality scores |
| `centrality_metrics.csv` | Full centrality comparison table |

### Results (`data/results/`)

| File | Contents |
|---|---|
| `vulnerability_analysis.csv` | MCSA and efficiency at each removal step |
| `benchmarking_results.csv` | Operational outlier classifications |
| `community_detection.csv` | Community assignments and properties |

### Visualizations

| File | Description |
|---|---|
| `network_graph.png` | Full network layout |
| `degree_distribution.png` | Power-law fit analysis |
| `centrality_comparison.png` | Centrality vs. volume scatter plots |
| `vulnerability_curves.png` | MCSA and efficiency under each attack |
| `benchmarking_scatter.png` | Operational efficiency quadrant plot |
| `community_visualization.png` | Community structure map |

---

## Interpreting Results

**Vulnerability curves:**
- `MCSA Ratio` closer to 1.0 after removals → more resilient network
- BA drop >> RA drop → confirms scale-free topology with hub dependency

**Benchmarking outliers:**
1. **High PageRank, Low Throughput** → Invest in marketing or new route development
2. **Low PageRank, High Throughput** → Expand infrastructure and capacity
3. **High Betweenness, Low Throughput** → Priority for resilience investment
4. **Low Betweenness, High Throughput** → Well-functioning, efficient hub

---

## Advanced Usage

### Custom Attack Scenarios

Extend `src/05_vulnerability_analysis.py` to simulate:
- Combined multi-node removal
- Edge-based attacks (route disruptions)
- Cascading failure propagation

### Temporal Analysis

Run the pipeline on multiple time-period snapshots to:
- Track topological evolution over time
- Compare resilience across seasons or years

### Machine Learning Integration

Use centrality metrics as features for downstream ML tasks:
- Demand forecasting
- Delay prediction
- Capacity planning

---

## Troubleshooting

| Issue | Solution |
|---|---|
| `Sheet name not found` | Ensure `airports.xlsx` has exactly two sheets with the expected names |
| `NaN values in centrality calculation` | Check for isolated nodes; ensure all airports have at least one route |
| `Memory error on large networks` | Subset the network or switch to sparse matrix representations |

---

## References

1. Zanina, M., & Lillo, F. (2013). *Modelling the Air Transport with Complex Networks: a short review.*
2. Newman, M. E. J. (2003). *The structure and function of complex networks.* SIAM Review, 45(2), 167–256.
3. Barabási, A. L., & Albert, R. (1999). *Emergence of scaling in random networks.* Science, 286(5439), 509–512.
4. Wasserman, S., & Faust, K. (1994). *Social Network Analysis: Methods and Applications.* Cambridge University Press.

---

## License

This project is licensed under the MIT License. See [`LICENSE`](LICENSE) for details.
