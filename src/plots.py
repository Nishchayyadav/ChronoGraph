import os
import matplotlib.pyplot as plt
import pandas as pd


def set_plot_style():
    """
    Configure global matplotlib style for consistent and professional plots.
    """
    plt.style.use("seaborn-v0_8-whitegrid")

    plt.rcParams.update({
        "figure.figsize": (8, 5),
        "figure.dpi": 120,
        "axes.titlesize": 14,
        "axes.labelsize": 12,
        "axes.titlepad": 12,
        "axes.labelpad": 10,
        "lines.linewidth": 2,
        "grid.alpha": 0.3,
        "legend.fontsize": 10
    })


def plot_metric_over_time(results, metric_name, save_path=None):
    """
    Plot a temporal metric across time windows.
    """
    set_plot_style()

    times = [r["start"] for r in results]
    values = [r[metric_name] for r in results]

    plt.figure()
    plt.plot(times, values, color="#4C72B0")

    plt.xlabel("Time")
    plt.ylabel(metric_name.replace("_", " ").title())
    plt.title(f"{metric_name.replace('_', ' ').title()} Over Time")

    plt.grid(True, linestyle="--", alpha=0.4)

    if save_path:
        os.makedirs(os.path.dirname(save_path), exist_ok=True)
        plt.savefig(save_path, bbox_inches="tight")

    plt.show()


def plot_degree_distribution(degrees, save_path=None):
    """
    Plot degree distribution using a histogram with log-scaled frequency axis.
    """
    set_plot_style()

    plt.figure()

    plt.hist(degrees, bins=50, color="#4C72B0", edgecolor="black", alpha=0.8)

    plt.xlabel("Degree")
    plt.ylabel("Frequency")
    plt.title("Degree Distribution")

    # Log scale for better visualization
    plt.yscale("log")

    plt.grid(True, linestyle="--", alpha=0.4)

    if save_path:
        os.makedirs(os.path.dirname(save_path), exist_ok=True)
        plt.savefig(save_path, bbox_inches="tight")

    plt.show()


def plot_temporal_vs_static(temporal_values, static_value, save_path=None):
    """
    Compare temporal metric values with a static reference using a line plot.
    """
    set_plot_style()

    plt.figure()

    plt.plot(temporal_values, label="Temporal", color="#1f77b4")
    plt.axhline(y=static_value, linestyle='--', color="#d62728", label="Static")

    plt.xlabel("Time Window")
    plt.ylabel("Largest Component Size")
    plt.title("Temporal vs Static Connectivity")

    plt.legend()
    plt.grid(True, linestyle="--", alpha=0.4)

    if save_path:
        os.makedirs(os.path.dirname(save_path), exist_ok=True)
        plt.savefig(save_path, bbox_inches="tight")

    plt.show()


def plot_preferential_attachment(x, y, save_path=None):
    """
    Plot preferential attachment by comparing previous vs new degree.
    """
    set_plot_style()

    plt.figure()
    plt.scatter(x, y, alpha=0.3, color="#4C72B0")

    plt.xlabel("Previous Degree")
    plt.ylabel("New Degree")
    plt.title("Preferential Attachment Check")

    plt.grid(True, linestyle="--", alpha=0.4)

    if save_path:
        import os
        os.makedirs(os.path.dirname(save_path), exist_ok=True)
        plt.savefig(save_path, bbox_inches="tight")

    plt.show()


def save_results(results, save_path):
    """
    Save computed metric results to a CSV file and return as a DataFrame.
    """
    df = pd.DataFrame(results)

    os.makedirs(os.path.dirname(save_path), exist_ok=True)
    df.to_csv(save_path, index=False)

    return df