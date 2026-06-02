import networkx as nx


def build_static_graph(df):
    """
    Build aggregated static graph.
    """
    G = nx.Graph()
    edges = list(zip(df["source"], df["target"]))
    G.add_edges_from(edges)
    return G


def degree_distribution(G: nx.Graph):
    """
    Return degree distribution.
    """
    degrees = [d for _, d in G.degree()]
    return degrees


def get_top_nodes(G: nx.Graph, k=5):
    """
    Get top-k nodes by degree.
    """
    degree_dict = dict(G.degree())
    sorted_nodes = sorted(degree_dict.items(), key=lambda x: x[1], reverse=True)
    return sorted_nodes[:k]


def compare_static_temporal(static_graph, temporal_graphs):
    """
    Compare static vs temporal largest component.
    """
    static_lcc = len(max(nx.connected_components(static_graph), key=len))

    temporal_lcc = []
    for _, _, G in temporal_graphs:
        if len(G.nodes) == 0:
            temporal_lcc.append(0)
        else:
            lcc = len(max(nx.connected_components(G), key=len))
            temporal_lcc.append(lcc)

    return static_lcc, temporal_lcc


def temporal_reachability(graphs):
    """
    Approximate temporal reachability: nodes reachable over time.
    """
    reachable = set()

    for _, _, G in graphs:
        for node in G.nodes():
            reachable.add(node)

    return len(reachable)


def track_hub_evolution(graphs):
    """
    Track highest-degree node over time.
    """
    hubs = []

    for start, end, G in graphs:
        if len(G.nodes) == 0:
            hubs.append((start, None, 0))
            continue

        degrees = dict(G.degree())
        top_node = max(degrees, key=degrees.get)

        hubs.append((start, top_node, degrees[top_node]))

    return hubs


def preferential_attachment_check(graphs):
    """
    Check if high-degree nodes tend to gain more edges.
    """
    growth = []

    prev_degrees = {}

    for _, _, G in graphs:
        current_degrees = dict(G.degree())

        for node, deg in current_degrees.items():
            prev = prev_degrees.get(node, 0)
            growth.append((prev, deg))

        prev_degrees = current_degrees

    return growth


def average_shortest_path(G):
    """
    Compute average shortest path (largest component only).
    """
    if len(G.nodes) == 0:
        return 0

    largest_cc = max(nx.connected_components(G), key=len)
    subgraph = G.subgraph(largest_cc)

    if len(subgraph.nodes) < 2:
        return 0

    return nx.average_shortest_path_length(subgraph)


def top_central_nodes(G, k=5):
    """
    Get top nodes by degree centrality.
    """
    centrality = nx.degree_centrality(G)
    sorted_nodes = sorted(centrality.items(), key=lambda x: x[1], reverse=True)
    return sorted_nodes[:k]    