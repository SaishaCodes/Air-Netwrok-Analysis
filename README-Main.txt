# Air Transportation Network Analysis - Complete Project Guide

## Overview
This project implements a comprehensive analysis of air transportation networks using Complex Network Theory. It focuses on structure-function interdependence, vulnerability assessment, and flow-centric benchmarking.

## Project Structure

```
air_network_analysis/
├── README.md (this file)
├── data/
│   ├── airports.xlsx (INPUT: Your airport data)
│   ├── processed_data/
│   │   ├── network_edges.csv
│   │   ├── network_nodes.csv
│   │   └── centrality_metrics.csv
│   └── results/
│       ├── vulnerability_analysis.csv
│       ├── benchmarking_results.csv
│       └── community_detection.csv
├── src/
│   ├── 01_data_loader.py
│   ├── 02_graph_construction.py
│   ├── 03_structural_analysis.py
│   ├── 04_centrality_analysis.py
│   ├── 05_vulnerability_analysis.py
│   ├── 06_benchmarking.py
│   └── 07_visualization.py
└── main.py
```

## Expected Data Format (airports.xlsx)

### Sheet 1: Airports Data
| airport_id | airport_name | iata_code | latitude | longitude | city |
|-----------|-------------|-----------|----------|-----------|------|
| 1 | JFK | JFK | 40.64 | -73.78 | New York |

**Columns:**
- `airport_id`: Unique identifier for airport (Integer)
- `airport_name`: Full name of airport (String)
- `iata_code`: IATA airport code (String)
- `latitude`: Geographic latitude (Float)
- `longitude`: Geographic longitude (Float)
- `city`: City name (String)

### Sheet 2: Routes Data
| source_airport_id | destination_airport_id | num_airlines | frequency | passenger_volume | distance_km |
|------------------|----------------------|-------------|-----------|-----------------|------------|
| 1 | 2 | 5 | 45 | 15000 | 3944 |

**Columns:**
- `source_airport_id`: Starting airport ID (Integer)
- `destination_airport_id`: Destination airport ID (Integer)
- `num_airlines`: Number of unique carriers (Integer)
- `frequency`: Weekly/monthly scheduled flights (Integer)
- `passenger_volume`: Actual passenger counts (Integer)
- `distance_km`: Geographic distance (Float)

## Step-by-Step Execution Guide

### Step 1: Data Preparation
Place your `airports.xlsx` file in the `data/` directory with two sheets:
- Sheet 1: Airports information
- Sheet 2: Routes/connections information

### Step 2: Run Analysis Pipeline
```bash
python main.py
```

This will execute all analysis steps sequentially:
1. Load and validate data
2. Construct weighted, directed graph
3. Calculate structural properties
4. Compute centrality metrics
5. Perform vulnerability assessment
6. Benchmark operational performance
7. Generate visualizations

### Step 3: Review Results
- Check `data/processed_data/` for intermediate results
- Review `data/results/` for final analysis outputs
- View generated visualizations in the output directory

## Key Metrics Calculated

### Structural Metrics
- **Degree Centrality**: Direct connectivity measure
- **Betweenness Centrality**: Path criticality in network
- **Closeness Centrality**: Average distance to other nodes
- **PageRank**: Weighted importance based on incoming connections
- **Transportation Centrality**: Flow through all possible paths
- **Clustering Coefficient**: Local density of connections
- **Average Path Length**: Network efficiency measure

### Vulnerability Metrics
- **Maximum Connected Subgraph (MCSA)**: Network integrity after node removal
- **Global Network Efficiency (E)**: System-wide performance
- **Component Count**: Network fragmentation

### Benchmarking Metrics
- **Functional Efficiency Index**: PageRank vs Actual Throughput
- **Structural Criticality Index**: Betweenness vs Traffic Volume
- **Underutilization Score**: High structure, low function
- **Congestion Score**: Low structure, high function

## Analysis Methods

### 1. Structural Analysis
- Scale-free property detection (power-law distribution)
- Small-world characteristics (path length and clustering)
- Community detection using modularity optimization
- Network resilience metrics

### 2. Centrality Analysis
Compares multiple centrality measures:
- **Standard Measures**: Degree, Closeness, Betweenness
- **Flow Measures**: Weighted PageRank, Transportation Centrality
- **Correlation Analysis**: Against actual passenger volume

### 3. Vulnerability Assessment
Three attack scenarios:
- **Random Attack (RA)**: Random node removal
- **Degree Attack (DA)**: Target high-degree nodes
- **Betweenness Attack (BA)**: Target structural bridges

### 4. Benchmarking
Identifies airports based on:
- High PageRank / Low Throughput: Growth potential
- Low PageRank / High Throughput: Congestion risk
- High Betweenness / Low Throughput: Infrastructure bottleneck
- Low Betweenness / High Throughput: Resilient hub

## Interpreting Results

### Vulnerability Analysis
- **MCSA Ratio**: Higher value = more resilient (range 0-1)
- **Network Efficiency Drop**: Smaller drop = more robust
- Compare BA vs RA: BA drop >> RA drop indicates scale-free vulnerability

### Benchmarking Outliers
1. **High PageRank, Low Throughput**: Invest in marketing/new routes
2. **Low PageRank, High Throughput**: Expand capacity/infrastructure
3. **High Betweenness, Low Throughput**: Priority for resilience investment
4. **Low Betweenness, High Throughput**: Healthy, efficient hub

## Requirements

```
networkx>=2.6
pandas>=1.3
numpy>=1.21
matplotlib>=3.4
scipy>=1.7
scikit-learn>=0.24
openpyxl>=3.6
```

Install with:
```bash
pip install -r requirements.txt
```

## Output Files Generated

### Processed Data
- `network_edges.csv`: Edge list with weights and metrics
- `network_nodes.csv`: Node properties and centrality scores
- `centrality_metrics.csv`: Comprehensive centrality comparison

### Results
- `vulnerability_analysis.csv`: Attack scenario results
- `benchmarking_results.csv`: Operational performance outliers
- `community_detection.csv`: Community assignments and properties

### Visualizations
- `network_graph.png`: Full network visualization
- `degree_distribution.png`: Power-law analysis
- `centrality_comparison.png`: Metric correlation plots
- `vulnerability_curves.png`: Attack impact visualization
- `benchmarking_scatter.png`: Operational efficiency plots
- `community_visualization.png`: Community structure map

## Advanced Usage

### Custom Attack Scenarios
Modify `05_vulnerability_analysis.py` to add:
- Combined attacks (multiple node removal)
- Edge-based attacks (route disruptions)
- Cascading failure simulations

### Temporal Analysis
Extend to time-series by:
- Running analysis on multiple time periods
- Comparing topological evolution
- Tracking resilience changes

### Integration with ML
Use centrality metrics as features for:
- Demand forecasting
- Delay prediction
- Capacity planning

## Troubleshooting

### Issue: "Sheet name not found"
**Solution**: Ensure Excel file has two sheets. Rename them to match expected names in `01_data_loader.py`

### Issue: "NaN values in centrality calculation"
**Solution**: Ensure all nodes are connected. Add isolated node connections or increase data

### Issue: "Memory error with large networks"
**Solution**: Subset the network or use sparse matrix representations

## References

1. Zanina, M., & Lillo, F. (2013). "Modelling the Air Transport with Complex Networks: a short review"
2. Newman, M. E. J. (2003). "The structure and function of complex networks"
3. Barabási, A. L., & Albert, R. (1999). "Emergence of scaling in random networks"
4. Wasserman, S., & Faust, K. (1994). "Social Network Analysis"

## Author Notes

This framework is designed for:
- ✅ Graph and social network analysis
- ✅ Transportation network research
- ✅ Infrastructure vulnerability assessment
- ✅ Benchmarking operational efficiency
- ✅ Community detection in large networks

Adapt the weighting schema and attack scenarios based on your specific research questions.

## Next Steps

After running the basic analysis:
1. Validate results against domain knowledge
2. Compare with published benchmarks
3. Extend to temporal dynamics
4. Integrate ML for predictive modeling
5. Develop policy recommendations

For questions or customizations, refer to individual script documentation.
