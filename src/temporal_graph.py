import pandas as pd
import networkx as nx


def create_time_slices(df: pd.DataFrame, window_size: int):
    """
    Create time-based slices of the dataset.
    window_size is in seconds.
    """
    max_time = df["time_seconds"].max()
    slices = []

    start = 0
    while start <= max_time:
        end = start + window_size
        temp_df = df[(df["time_seconds"] >= start) & (df["time_seconds"] < end)]
        slices.append((start, end, temp_df))
        start = end

    return slices


def build_graph(edge_df: pd.DataFrame):
    """
    Build graph from edge list.
    """
    G = nx.Graph()
    edges = list(zip(edge_df["source"], edge_df["target"]))
    G.add_edges_from(edges)
    return G


def build_temporal_graphs(df: pd.DataFrame, window_size: int):
    """
    Returns list of graphs for each time window.
    """
    slices = create_time_slices(df, window_size)

    graphs = []
    for start, end, slice_df in slices:
        G = build_graph(slice_df)
        graphs.append((start, end, G))

    return graphs