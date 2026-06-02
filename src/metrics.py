import os
import pandas as pd
import networkx as nx

def compute_basic_metrics(G: nx.Graph):
    """
    Compute key network metrics.
    """
    if len(G.nodes) == 0:
        return {
            "num_nodes": 0,
            "num_edges": 0,
            "avg_degree": 0,
            "clustering": 0,
            "largest_component": 0
        }

    num_nodes = G.number_of_nodes()
    num_edges = G.number_of_edges()

    degrees = dict(G.degree())
    avg_degree = sum(degrees.values()) / num_nodes

    clustering = nx.average_clustering(G)

    largest_cc = max(nx.connected_components(G), key=len)
    largest_component_size = len(largest_cc)

    return {
        "num_nodes": num_nodes,
        "num_edges": num_edges,
        "avg_degree": avg_degree,
        "clustering": clustering,
        "largest_component": largest_component_size
    }


def compute_metrics_over_time(graphs, save_path=None):
    """
    Compute metrics for all time snapshots and optionally save results.
    """
    results = []

    for start, end, G in graphs:
        metrics = compute_basic_metrics(G)
        metrics["start"] = start
        metrics["end"] = end
        results.append(metrics)

    if save_path:
        df = pd.DataFrame(results)
        os.makedirs(os.path.dirname(save_path), exist_ok=True)
        df.to_csv(save_path, index=False)

    return results


def compute_burstiness(df):
    """
    Compute burstiness of interactions using inter-event times.
    """
    times = df["time_seconds"].sort_values().values

    if len(times) < 2:
        return 0

    inter_event_times = times[1:] - times[:-1]

    mean = inter_event_times.mean()
    std = inter_event_times.std()

    if std + mean == 0:
        return 0

    burstiness = (std - mean) / (std + mean)
    return burstiness