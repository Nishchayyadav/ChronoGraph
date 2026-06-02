# ChronoGraph

A Network Science course project that studies how a real-world interaction network evolves over time. The project builds temporal graph snapshots from timestamped interactions, computes network metrics across time, compares temporal and static views, and presents the results through a compact Streamlit dashboard.

## Preview

<p align="center">
  <img src="app/dashboard.png" alt="Streamlit Dashboard" width="800"/>
  <br>
  <em>Interactive Streamlit dashboard for temporal network analysis</em>
</p>

## Project Highlights

* Temporal graph construction using fixed time windows
* Snapshot-level metrics such as average degree, clustering, and largest connected component
* Burstiness analysis for interaction timing
* Structural evolution analysis including hub tracking and preferential attachment
* Static vs temporal comparison to show the effect of aggregation
* Interactive dashboard for exploring the network visually

## Dataset

The project uses the **CollegeMsg** temporal interaction dataset from SNAP. Each interaction is represented as a time-stamped edge, making it suitable for temporal network analysis.

## Repository Structure

```text
.
├── app
│   ├── favicon.png
│   └── streamlit_app.py
├── data
│   ├── processed
│   │   └── processed_data.csv
│   └── raw
│       └── CollegeMsg.txt
├── notebooks
│   └── experiments.ipynb
├── results
│   ├── outputs
│   │   └── metrics.csv
│   └── plots
│       ├── avg_degree.png
│       ├── clustering.png
│       ├── degree_dist.png
│       ├── lcc.png
│       ├── preferential_attachment.png
│       └── temporal_vs_static.png
└── src
    ├── analysis.py
    ├── metrics.py
    ├── plots.py
    ├── preprocessing.py
    └── temporal_graph.py
```

## Main Outputs

* `results/plots/avg_degree.png`
* `results/plots/clustering.png`
* `results/plots/lcc.png`
* `results/plots/degree_dist.png`
* `results/plots/preferential_attachment.png`
* `results/plots/temporal_vs_static.png`
* `results/outputs/metrics.csv`

## Key Components

* **`src/preprocessing.py`** — loads and cleans the raw temporal data
* **`src/temporal_graph.py`** — builds time-windowed graph snapshots
* **`src/metrics.py`** — computes metrics over time and burstiness
* **`src/analysis.py`** — performs structural and comparative analysis
* **`src/plots.py`** — creates the final visualizations
* **`app/streamlit_app.py`** — interactive dashboard for the project

## How to Use

1. Install the dependencies listed in `requirements.txt`.
2. Run the notebook in `notebooks/experiments.ipynb` for the full analysis workflow.
3. Launch the Streamlit app from `app/streamlit_app.py` to explore the results interactively.

## Course Relevance

The project covers key ideas from network science such as evolving networks, clustering, burstiness, scale-free structure, preferential attachment, and temporal vs static comparison.

## References

* Holme, P. and Saramäki, J. *Temporal Networks*.
* SNAP Dataset Collection: CollegeMsg temporal interaction data.