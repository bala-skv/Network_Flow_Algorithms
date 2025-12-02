# Maximum Flow Algorithm Comparison Project

A comprehensive performance analysis and comparison of four maximum flow algorithms: **Ford-Fulkerson (DFS)**, **Edmonds-Karp (BFS)**, **Dinic's Algorithm**, and **Push-Relabel**.

## Table of Contents
- [Overview](#overview)
- [Algorithms Implemented](#algorithms-implemented)
- [Project Structure](#project-structure)
- [Requirements](#requirements)
- [Installation](#installation)
- [Usage](#usage)
- [Benchmark Graph Types](#benchmark-graph-types)
- [Testing](#testing)
- [Results and Visualization](#results-and-visualization)

## Overview

This project implements and benchmarks four classical maximum flow algorithms on various graph types to analyze their performance characteristics. Each algorithm is optimized and tested against different graph structures including dense, sparse, and bottleneck graphs.

## Algorithms Implemented

### 1. Ford-Fulkerson with DFS (`FordfulkersenDFS.py`)
- **Time Complexity:** O(E × |f|) where |f| is maximum flow
- **Strategy:** Depth-first search for augmenting paths
- **Best for:** Dense graphs with quick path discovery
- **Key Feature:** Early termination optimization

### 2. Edmonds-Karp with BFS (`EddieKarp.py`)
- **Time Complexity:** O(VE²)
- **Strategy:** Breadth-first search for shortest augmenting paths
- **Best for:** Guaranteed polynomial time on all graphs
- **Key Feature:** Shortest path guarantees prevent exponential behavior

### 3. Dinic's Algorithm (`dinic.py`)
- **Time Complexity:** O(V²E)
- **Strategy:** Level graph construction + blocking flows
- **Best for:** General-purpose with excellent average-case performance
- **Key Features:** Multiple paths per iteration, current edge optimization

### 4. Push-Relabel (`pushrelabel.py`)
- **Time Complexity:** O(V²√E)
- **Strategy:** Preflow-push with height labels
- **Best for:** Dense graphs, parallelizable operations
- **Key Features:** Gap heuristic, highest-label selection, global relabeling

## Project Structure

```
Project_AAD/
├── Algorithms/
│   ├── FordfulkersenDFS.py      # Ford-Fulkerson implementation
│   ├── EddieKarp.py              # Edmonds-Karp implementation
│   ├── dinic.py                  # Dinic's algorithm implementation
│   └── pushrelabel.py            # Push-Relabel implementation
├── dense_tests/                  # Dense graph test cases
├── mixed_sparse_tests/           # Moderately and very sparse graphs
├── very_sparse_tests/            # Very sparse graph test cases
├── bottleneck_tests/             # Bottleneck graph test cases
├── Testall.py                    # Main testing and benchmarking script
├── dense_graph_generator.py      # Dense graph generator
├── sparse_generator.py           # Sparse graph generator
├── very_sparse_generator.py      # Very sparse graph generator
├── bottleneck_generator.py       # Bottleneck graph generator
├── results_*.csv                 # Performance results
├── performance_plot_*.png        # Visualization plots
├── venv/                         # Virtual environment (created during setup)
└── README.md                     # This file
```

## Requirements

- **Python:** 3.8 or higher
- **Operating System:** Linux, macOS, or Windows
- **Dependencies:**
  - matplotlib (for plotting)
  - pandas (for data analysis)

## Installation

### 1. Clone the Repository

```bash
git clone git@github.com:bala-skv/Network_Flow_Algorithms.git
cd Network_Flow_Algorithms
```

**Note:** Large test files (>50MB) are excluded from the repository. You'll need to generate them locally using the provided generator scripts (see [Testing](#testing) section).

### 2. Create a Virtual Environment

```bash
python3 -m venv venv
```

### 3. Activate the Virtual Environment

**On Linux/macOS:**
```bash
source venv/bin/activate
```

**On Windows:**
```bash
venv\Scripts\activate
```

### 4. Install Dependencies

```bash
pip install matplotlib pandas
```

### 5. Verify Installation

```bash
python --version
pip list
```

You should see matplotlib and pandas in the installed packages.

## Usage

### Running Individual Algorithms

Each algorithm can be run standalone on a DIMACS format graph file:

```bash
# Ford-Fulkerson
python Algorithms/FordfulkersenDFS.py <graph_file.max>

# Edmonds-Karp
python Algorithms/EddieKarp.py <graph_file.max>

# Dinic's Algorithm
python Algorithms/dinic.py <graph_file.max>

# Push-Relabel
python Algorithms/pushrelabel.py <graph_file.max>
```

**Output Format:**
```
<execution_time_in_seconds>
<maximum_flow_value>
```

**Example:**
```bash
python Algorithms/EddieKarp.py dense_tests/dense_2pow8.max
```
Output:
```
0.123456
42
```

### Generating Test Graphs (First Time Setup)

**Note:** Large test files (>50MB) are not included in the repository. Generate them locally:

```bash
# Generate all test suites
python dense_graph_generator.py
python sparse_generator.py
python very_sparse_generator.py
python bottleneck_generator.py
```

This creates test files in respective directories (`dense_tests/`, `mixed_sparse_tests/`, etc.).

### Running Test Suites

The `Testall.py` script runs all algorithms on graph suites and generates performance reports:

```bash
# Activate virtual environment first
source venv/bin/activate

# Run test suites
python Testall.py dense           # Test on dense graphs
python Testall.py mod_sparse      # Test on moderately sparse graphs
python Testall.py very_sparse     # Test on very sparse graphs
python Testall.py bottleneck      # Test on bottleneck graphs
```

### Generating Plots from Results

After running tests, generate visualization plots:

```bash
python Testall.py plot_dense
python Testall.py plot_mod_sparse
python Testall.py plot_very_sparse
python Testall.py plot_bottleneck
```

This creates PNG files with performance comparison charts.

## Benchmark Graph Types

### Dense Graphs
- **Vertices:** 2^6 to 2^10 (64 to 1,024)
- **Density:** ~90% of maximum possible edges
- **Purpose:** Test performance on highly connected graphs

### Moderately Sparse Graphs
- **Vertices:** 2^15 to 2^20 (32,768 to 1,048,576)
- **Edge Factor:** ~8 × V
- **Purpose:** Simulate social network-like structures

### Very Sparse Graphs
- **Vertices:** 2^12 to 2^20 (4,096 to 1,048,576)
- **Edge Factor:** ~1.1 to 1.5 × V
- **Purpose:** Test on road network-like sparse graphs

### Bottleneck Graphs
- **Vertices:** 2^10 to 2^14 (1,024 to 16,384)
- **Structure:** Two dense components connected by a single capacity-1 edge
- **Max Flow:** Always 1 (guaranteed)
- **Purpose:** Worst-case scenario for augmenting path algorithms

## Testing

### Generate Test Graphs

Run individual generators:

```bash
python dense_graph_generator.py
python sparse_generator.py
python very_sparse_generator.py
python bottleneck_generator.py
```

### Run Complete Test Suite

```bash
# Make sure virtual environment is activated
source venv/bin/activate

# Run all test categories
python Testall.py dense
python Testall.py mod_sparse
python Testall.py very_sparse
python Testall.py bottleneck
```

### Understanding Test Output

The test runner displays:
- Graph dimensions (vertices, edges)
- Execution time for each algorithm
- Maximum flow value
- Speedup comparisons
- Average performance statistics

Example output:
```
================================================================================
MAXIMUM FLOW ALGORITHM PERFORMANCE COMPARISON
================================================================================
Graph      [Vertices,Edges]              Edmonds-Karp   Dinic         Push-Relabel  Ford-Fulkerson  Max Flow
           [O(VE²)]         [O(V²E)]      [O(V²√E)]     [O(E·f)]      Value
------------------------------------------------------------
Graph 1    [64,3,584]                    0.002341s      0.001892s     0.002156s     0.001234s       42
Graph 2    [128,14,336]                  0.012456s      0.008934s     0.009876s     0.007123s       156
...
```

## Results and Visualization

### CSV Results Files

Performance data is saved to:
- `results_dense.csv`
- `results_moderately_sparse.csv`
- `results_very_sparse.csv`
- `results_bottleneck.csv`

**CSV Format:**
```csv
timestamp,vertices,edges,edmonds_karp_time,dinic_time,pushrelabel_time,ford_fulkerson_time,max_flow,dinic_speedup,pushrelabel_speedup,ford_fulkerson_speedup
```

### Performance Plots

Plots are automatically generated showing:
1. **Performance vs Vertices:** Execution time comparison
2. **Speedup vs Edmonds-Karp:** Relative performance gains
3. **Performance vs Edges:** Edge count impact
4. **Side-by-Side Bar Chart:** Direct visual comparison

Files: `performance_plot_*.png`

## DIMACS Input Format

All algorithms accept standard DIMACS max-flow format:

```
c Comment lines (optional)
p max <vertices> <edges>
n <node_id> s                    # source node
n <node_id> t                    # sink node
a <from> <to> <capacity>         # arc/edge definition
```

**Example:**
```
c Simple 4-node graph
p max 4 5
n 1 s
n 4 t
a 1 2 10
a 1 3 5
a 2 3 2
a 2 4 7
a 3 4 8
```

## Deactivating Virtual Environment

When finished:

```bash
deactivate
```

## Troubleshooting

### Error: "externally-managed-environment"
- Solution: Use a virtual environment (see Installation steps)

### Import Error: "No module named 'matplotlib'"
- Solution: Activate virtual environment and install dependencies
```bash
source venv/bin/activate
pip install matplotlib pandas
```

### Permission Denied
- Solution: Ensure scripts are executable or run with `python` explicitly
```bash
python Testall.py dense
```

## Performance Summary

Based on benchmark results:

- **Dense Graphs:** Ford-Fulkerson (DFS) performs best (~9.5x faster than Edmonds-Karp)
- **Sparse Graphs:** Edmonds-Karp and Dinic's show competitive performance
- **Bottleneck Graphs:** All algorithms struggle, but Push-Relabel with gap heuristic performs relatively well
- **General Purpose:** Dinic's algorithm offers the best balance across all graph types

## Authors

BALA ,ARIJEET,GURSAHIB,ABHISHEK AND ASHISH
## License

This project is for educational purposes.
