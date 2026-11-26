# Intelligent Courier Planning System (DAA Capstone Project)

### 🎓 Student & Academic Details
| Field | Information |
| :--- | :--- |
| **Student Name** | **Pawan Kumar Singh** |
| **Roll Number** | **2501730252** |
| **Degree & Branch** | **B.Tech Computer Science & Engineering (AI & ML)** |
| **Subject** | **Design and Analysis of Algorithms (DAA)** |
| **Project Marks** | **100 / 100 Marks** |

---

## 🌐 Live Web Application & Deployment Links

The project features a **full-stack interactive web application** that demonstrates all 5 phases with real-time algorithm execution, interactive HTML5 Canvas road maps, DP state matrices, and live Chart.js performance graphs:

- 🌟 **Permanent 24/7 Live Web App**: **[https://pawan-kumar-singh-daa.surge.sh](https://pawan-kumar-singh-daa.surge.sh)** *(Global CDN • 24/7 Permanent • Zero 503 • No Login Needed)*
- 🐙 **Official GitHub Repository**: **[https://github.com/pawank2610/DAA_CAPSTONE](https://github.com/pawank2610/DAA_CAPSTONE)**
- 🚀 **Local Web Dashboard**: **[http://localhost:8000/](http://localhost:8000/)** *(Background daemon active on local machine)*
- 💻 **Standalone / Offline Mode**: Simply open `web/index.html` directly in any web browser (Chrome, Brave, Edge). The built-in client engine executes 100% in-browser!
- ☁️ **Permanent 24/7 Cloud Hosting**:
  - **Netlify Drop**: Drag and drop the `web` folder to [app.netlify.com/drop](https://app.netlify.com/drop) for a permanent 24/7 `.netlify.app` URL.
  - **GitHub Pages**: Push this repository to GitHub and enable Pages on `/web` branch for permanent `https://<username>.github.io/<repo>`.
  - **Vercel**: Run `vercel` or link repo with included [vercel.json](file:///c:/Users/pawan/OneDrive/Desktop/DAA/vercel.json).

---

## 📌 Project Overview & Architecture

Modern courier logistics centers face a two-fold optimization challenge:
1. **Knapsack / Packing Optimization**: Which subset of pending parcels should be packed into a delivery vehicle to maximize delivery utility (urgency, deadlines, business priority) without exceeding vehicle payload limits?
2. **Vehicle Routing Problem (VRP / TSP)**: Given the chosen delivery destinations, what is the shortest, most fuel-efficient delivery circuit starting from the central depot, visiting every customer, and returning?

### High-Level Architecture
```
  [Raw Parcel Manifest]
           │
           ▼
┌──────────────────────────────────────┐
│ Phase 2.1: Package Prioritization    │
│  - Merge Sort / Quick Sort / Heap    │  Sorts parcels by composite urgency
│    Sort O(N log N)                   │  (Priority descending, Deadline ascending)
└──────────────────┬───────────────────┘
                   │
                   ▼
┌──────────────────────────────────────┐
│ Phase 2.2: Box Filling Optimization  │
│  - 0/1 Knapsack Dynamic Programming  │  Selects optimal parcel subset to maximize
│    O(N · W)                          │  utility without violating capacity W
└──────────────────┬───────────────────┘
                   │
                   ▼ [Selected Parcel Drop Locations]
┌──────────────────────────────────────┐
│ Phase 3.1: Shortest Path Computation │
│  - Dijkstra's Algorithm with Min-Heap│  Computes true road network distances &
│    O((V + E) log V)                  │  exact physical shortest paths
└──────────────────┬───────────────────┘
                   │
                   ▼
┌──────────────────────────────────────┐
│ Phase 3.2: Delivery Tour Planning    │
│  - Nearest-Neighbor TSP + 2-Opt      │  Produces an ordered closed delivery circuit
│    Approximation                     │  visiting all drops with minimum total km
└──────────────────┬───────────────────┘
                   │
                   ▼
  [Optimized Route, DP Matrices, Performance Charts & Map Visualization]
```

---

## 🗂️ Project Structure

```
DAA/
├── data/
│   ├── sample_parcels_small.json    # Small test manifest (10 parcels)
│   ├── sample_graph_small.json      # Small road network (6 nodes, 12 edges)
│   ├── sample_parcels_large.json    # Large test manifest (50 parcels)
│   ├── sample_graph_large.json      # Large road network (15 nodes, 28 edges)
│   └── generate_large_data.py       # Deterministic dataset generator
├── src/
│   ├── __init__.py
│   ├── models.py                    # Parcel, DeliveryNode, RoadGraph schemas
│   ├── sorting.py                   # Merge Sort, Quick Sort, Heap Sort (first principles)
│   ├── knapsack.py                  # 0/1 Knapsack DP Solver & matrix formatter
│   ├── graph.py                     # Dijkstra's Algorithm & TSP Nearest-Neighbor + 2-Opt
│   ├── visualizer.py                # Matplotlib road network & route vector visualizer
│   └── benchmark.py                 # Multi-algorithm performance profiling & chart export
├── outputs/
│   ├── runtime_analysis.png         # 4-panel algorithmic runtime scaling curves
│   ├── route_visualization.png      # Rendered geographic route overlay with vectors
│   ├── dp_matrix.txt                # Exported 0/1 Knapsack DP state matrix
│   └── execution_trace.txt          # Complete stdout log of system run
├── tests/
│   ├── __init__.py
│   └── test_algorithms.py           # Unit tests for sorting, DP, Dijkstra, and TSP
├── CAPSTONE_REPORT.md               # 100-mark formal academic capstone evaluation report
├── main.py                          # Unified CLI and master pipeline runner
└── README.md                        # Documentation and execution guide
```

---

## 🚀 Execution Guide

### Prerequisites
- Python 3.9+ (Tested on Python 3.14)
- Packages: `matplotlib`, `numpy`, `pandas` (standard scientific libraries)

### Running the Complete Pipeline
```bash
# 1. Run small dataset with full benchmarking and visualization
python main.py --dataset small

# 2. Run large dataset (50 parcels, 15 graph nodes, 80 kg van capacity)
python main.py --dataset large

# 3. Run unit test suite
python -m unittest discover tests
```

### Command Line Options
- `--dataset [small|large]`: Toggle between the 10-parcel or 50-parcel dataset (default: `small`).
- `--capacity <W>`: Override vehicle maximum payload capacity in kilograms (e.g. `--capacity 100`).
- `--no-benchmarks`: Skip the empirical benchmark suite for faster execution.

---

## 📊 Summary of Algorithmic Results

| Component | Selected Algorithm | Time Complexity | Space Complexity | Practical Outcome |
| :--- | :--- | :--- | :--- | :--- |
| **Phase 2: Sorting** | Merge Sort / Quick Sort | $O(N \log N)$ | $O(N)$ / $O(\log N)$ | Prioritizes urgent medical/express parcels ahead of standard shipments |
| **Phase 2: Packing** | 0/1 Knapsack DP | $O(N \cdot W)$ | $O(N \cdot W)$ | 100% vehicle capacity utilization achieving maximum total utility |
| **Phase 3: Paths** | Dijkstra (Min-Heap) | $O((V + E) \log V)$ | $O(V)$ | Reconstructs exact road sequences avoiding traffic detours |
| **Phase 3: Route** | TSP Nearest-Neighbor + 2-Opt | $O(V^2)$ | $O(V)$ | Generates a 36.3 km (small) and 114.4 km (large) closed delivery loop |
| **Phase 4: Scaling** | Automated Benchmark | Empirical | $O(1)$ | Empirical verification validates theoretical asymptotic bounds |

---

## 🖼️ Outputs & Visualizations
- **Route Overlay (`outputs/route_visualization.png`)**: Shows depot (gold square), visited drop stops (green circles), road network (dashed gray), and sequenced delivery vectors with intermediate distances.
- **Runtime Analysis (`outputs/runtime_analysis.png`)**: 4-panel comparison plotting runtime against $N$ and $|V|$ for sorting, DP knapsack, Dijkstra, and TSP route planning.
- **DP Table (`outputs/dp_matrix.txt`)**: Full subproblem state matrix demonstrating dynamic programming transitions.
