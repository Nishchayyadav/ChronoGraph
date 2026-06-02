import sys
from pathlib import Path
sys.path.append(str(Path(__file__).resolve().parents[1]))

import time
import streamlit as st
import pandas as pd
import networkx as nx
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.ticker import ScalarFormatter

from src.preprocessing import load_data, preprocess_data
from src.temporal_graph import build_temporal_graphs
from src.metrics import compute_metrics_over_time, compute_burstiness
from src.analysis import build_static_graph, compare_static_temporal

# ═══════════════════════════════════════════════
#  PAGE CONFIG  (must be first Streamlit call)
# ═══════════════════════════════════════════════
st.set_page_config(
  page_title="Temporal Graph Analytics",
  page_icon="app/favicon.png",
    layout="wide",
    initial_sidebar_state="collapsed",
)

# ═══════════════════════════════════════════════
#  FONTS + GLOBAL CSS
# ═══════════════════════════════════════════════
st.markdown("""
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=Newsreader:ital,opsz,wght@0,6..72,400;0,6..72,500;1,6..72,400&family=Inter:wght@300;400;500;600&display=swap" rel="stylesheet">

<style>
/* ── Variables ─────────────────────────────── */
:root {
  --bg:       #121212;
  --surf:     #1a1a1a;
  --surf-hi:  #222222;
  --surf-hi2: #2c2c2c;
  --bdr:      #252525;
  --bdr-hi:   #363636;
  --txt:      #ffffff;
  --txt-sec:  #a3a3a3;
  --txt-mute: #555555;
  --font-primary: 'Newsreader', serif;
  --font-secondary: 'Inter', sans-serif;
}

/* ── Kill Streamlit chrome ─────────────────── */
header[data-testid="stHeader"],
[data-testid="stToolbar"],
[data-testid="collapsedControl"],
#MainMenu { display: none !important; }

/* ── Root backgrounds ──────────────────────── */
html, body,
[data-testid="stApp"],
[data-testid="stAppViewContainer"],
[data-testid="stMain"],
section.main { background: var(--bg) !important; }

/* No scroll */
html, body { overflow: hidden !important; height: 100vh !important; }
[data-testid="stAppViewContainer"] { overflow: hidden !important; height: 100vh !important; }

/* ── CRITICAL: Minimize all Streamlit padding ─ */
.main .block-container,
[data-testid="stAppViewBlockContainer"],
[data-testid="stMainBlockContainer"] {
  padding-top:    12px !important;
  padding-bottom: 10px !important;
  padding-left:   48px !important;
  padding-right:  48px !important;
  max-width:      100% !important;
  min-height:     100vh !important;
  display:        flex !important;
  flex-direction: column !important;
  justify-content: center !important;
  align-items:    center !important;
}

.main .block-container > div,
[data-testid="stAppViewBlockContainer"] > div,
[data-testid="stMainBlockContainer"] > div {
  width: 100% !important;
}

/* ── Kill element vertical gaps ────────────── */
.element-container { margin-top: 0 !important; margin-bottom: 6px !important; }
[data-testid="column"] { padding: 0 !important; }

/* ── Scrollbar ─────────────────────────────── */
::-webkit-scrollbar { width: 3px; height: 3px; }
::-webkit-scrollbar-track { background: var(--bg); }
::-webkit-scrollbar-thumb { background: var(--bdr-hi); }

.wb-title {
  font-family: var(--font-primary) !important;
  font-size: 24px;
  font-weight: 500;
  color: var(--txt);
  margin: 0 0 8px;
  line-height: 1.08;
}

.wb-desc {
  font-family: var(--font-secondary) !important;
  font-size: 15px;
  font-weight: 500;
  color: var(--txt-sec);
  margin: 0 0 6px;
  line-height: 1.5;
}

/* ─────────────── BUTTONS ────────────────── */
div[data-testid="stButton"] > button {
  background: var(--surf-hi) !important;
  color: var(--txt) !important;
  border: 1px solid var(--bdr-hi) !important;
  border-radius: 0 !important;
  font-family: var(--font-secondary) !important;
  font-size: 9px !important;
  text-transform: uppercase !important;
  letter-spacing: 0.12em !important;
  font-weight: 500 !important;
  padding: 5px 14px !important;
  height: auto !important;
  line-height: 1.4 !important;
  transition: background 0.2s, border-color 0.2s !important;
}
div[data-testid="stButton"] > button:hover {
  background: var(--surf-hi2) !important;
  border-color: #555 !important;
}

/* ─────────────── METRIC CARDS ───────────── */
.metrics-grid {
  display: grid;
  grid-template-columns: 1fr 1fr;
  gap: 6px;
  margin-bottom: 12px;
}
.mc {
  background: var(--surf-hi);
  border: 1px solid var(--bdr);
  padding: 11px 12px 12px;
  transition: background 0.25s;
}
.mc:hover { background: var(--surf-hi2); }
.mc-lbl {
  font-family: var(--font-secondary);
  font-size: 9px;
  text-transform: uppercase;
  letter-spacing: 0.14em;
  color: var(--txt-mute);
  font-weight: 600;
  display: block;
  margin-bottom: 8px;
}
.mc-val {
  font-family: var(--font-primary);
  font-size: 24px;
  font-weight: 500;
  color: var(--txt);
  line-height: 1;
  letter-spacing: -0.03em;
}

/* ─────────────── SECTION HEADS ──────────── */
.sec-head {
  display: flex;
  align-items: baseline;
  justify-content: space-between;
  padding-bottom: 2px;
  margin-bottom: 2px;
}
.sec-title {
  font-family: var(--font-primary) !important;
  font-size: 24px;
  font-weight: 500;
  color: var(--txt);
  margin: 0;
}
.sec-mono {
  font-family: var(--font-secondary);
  font-size: 10px;
  font-weight: 600;
  color: var(--txt-mute);
  text-transform: uppercase;
  letter-spacing: 0.12em;
}

.anim-foot {
  border-top: 1px solid var(--bdr);
  padding: 6px 14px 6px;
  font-size: 10px;
  color: var(--txt-sec);
  font-family: var(--font-secondary);
  line-height: 1.5;
  background: var(--surf);
}

.anim-gap {
  height: 1px;
}

/* ─────────────── GROWTH SECTION ─────────── */
.growth-head {
  display: flex;
  align-items: center;
  padding-top: 12px;
  padding-bottom: 10px;
  margin-top: 8px;
  margin-bottom: 10px;
}
.growth-title {
  font-family: var(--font-primary) !important;
  font-size: 24px;
  font-weight: 500;
  color: var(--txt);
  line-height: 1.2;
}

.right-shift {
  height: 7px;
}
</style>
""", unsafe_allow_html=True)

# ═══════════════════════════════════════════════
#  MATPLOTLIB THEME
# ═══════════════════════════════════════════════
plt.rcParams.update({
    "figure.facecolor": "#111111",
    "axes.facecolor":   "#0d0d0d",
    "axes.edgecolor":   "#252525",
    "xtick.color":      "#555",
    "ytick.color":      "#555",
  "xtick.labelsize":  10,
  "ytick.labelsize":  10,
  "axes.titlesize":   12,
  "axes.labelsize":   11,
    "grid.color":       "#1a1a1a",
    "text.color":       "#777",
    "lines.linewidth":  1.2,
  "font.family":      "Inter",
    "figure.dpi":       110,
})

# ═══════════════════════════════════════════════
#  DATA
# ═══════════════════════════════════════════════
@st.cache_data
def load_df():
    df = load_data("data/raw/CollegeMsg.txt")
    return preprocess_data(df)


# ═══════════════════════════════════════════════
#  GRAPH DRAW
# ═══════════════════════════════════════════════
def draw_graph(G, figsize=(5, 3.5)):
    fig, ax = plt.subplots(figsize=figsize)
    fig.patch.set_facecolor("#0d0d0d")
    ax.set_facecolor("#0d0d0d")
    ax.axis("off")
    ax.set_position([0, 0, 1, 1])   # zero whitespace

    if G.number_of_nodes() == 0:
        ax.text(0.5, 0.5, "Empty window", ha="center", va="center",
                color="#333", fontsize=9)
        return fig

    pos = nx.spring_layout(G, seed=42, iterations=24, k=0.55)
    deg = dict(G.degree())
    sizes = [max(5, min(120, deg.get(n, 1) * 9)) for n in G.nodes()]

    nx.draw_networkx_edges(G, pos, ax=ax,
                           edge_color="#2a2a2a", alpha=0.75, width=0.45)
    nx.draw_networkx_nodes(G, pos, ax=ax,
                           node_size=sizes, node_color="#c8c8c8",
                           alpha=0.88, linewidths=0)
    return fig


# ═══════════════════════════════════════════════
#  COMPACT LINE CHART
# ═══════════════════════════════════════════════
def line_chart(x, y, label, figsize=(6.5, 1.46)):
    fig, ax = plt.subplots(figsize=figsize)
    fig.patch.set_facecolor("#111111")
    ax.set_facecolor("#0d0d0d")
    fig.subplots_adjust(left=0.065, right=0.99, top=0.90, bottom=0.20)

    ax.plot(x, y, color="#dedede", linewidth=1.2, zorder=3)
    ax.fill_between(x, y, alpha=0.07, color="#fff")
    ax.set_title(label, fontsize=12, color="#7a7a7a", loc="left", pad=6)
    ax.tick_params(axis="both", labelsize=10)
    formatter = ScalarFormatter(useOffset=False)
    formatter.set_scientific(False)
    ax.xaxis.set_major_formatter(formatter)
    ax.ticklabel_format(axis="x", style="plain", useOffset=False)
    ax.grid(axis="y", color="#1a1a1a", linewidth=0.6, zorder=1)
    for sp in ["top", "right"]:
        ax.spines[sp].set_visible(False)
    ax.spines["left"].set_color("#252525")
    ax.spines["bottom"].set_color("#252525")
    return fig


def comparison_chart(temporal, static_val, figsize=(6.5, 1.56)):
  fig, ax = plt.subplots(figsize=figsize)
  fig.patch.set_facecolor("#111111")
  ax.set_facecolor("#0d0d0d")
  fig.subplots_adjust(left=0.065, right=0.965, top=0.85, bottom=0.20)

  xs = range(len(temporal))
  ax.plot(xs, temporal, color="#dedede", linewidth=1.2, zorder=3,
      label="Temporal LCC")
  ax.fill_between(xs, temporal, alpha=0.07, color="#fff")
  ax.axhline(y=static_val, linestyle="--", color="#444", linewidth=0.9,
         label=f"Static  {static_val}")
  ax.set_title("STATIC VS TEMPORAL  ·  largest connected component",
         fontsize=12, color="#7a7a7a", loc="left", pad=6)
  ax.tick_params(axis="both", labelsize=10)
  ax.legend(
    fontsize=10,
    framealpha=0,
    labelcolor="#555",
    loc="upper right",
    bbox_to_anchor=(0.985, 0.91),
    borderpad=0,
  )
  ax.grid(axis="y", color="#1a1a1a", linewidth=0.6, zorder=1)
  for sp in ["top", "right"]:
    ax.spines[sp].set_visible(False)
  ax.spines["left"].set_color("#252525")
  ax.spines["bottom"].set_color("#252525")
  return fig


# ═══════════════════════════════════════════════
#  PROCESS DATA
# ═══════════════════════════════════════════════
WINDOW_SIZE_SECONDS = 86400  # fixed at 1 day

df = load_df()

graphs     = build_temporal_graphs(df, WINDOW_SIZE_SECONDS)
results    = compute_metrics_over_time(graphs)
burst      = compute_burstiness(df)
G_static   = build_static_graph(df)
static_lcc, temporal_lcc = compare_static_temporal(G_static, graphs)
results_df = pd.DataFrame(results)

n_nodes     = len(set(df["source"]))
n_snapshots = len(graphs)
if "frame_idx" not in st.session_state:
    st.session_state.frame_idx = 0
if "is_playing" not in st.session_state:
  st.session_state.is_playing = False

# ═══════════════════════════════════════════════
#  TWO-COLUMN BODY
# ═══════════════════════════════════════════════
left_col, right_col = st.columns([7, 5], gap="medium")

total_snaps = len(graphs)
fidx        = st.session_state.frame_idx
if total_snaps > 0:
  _, _, G_idle = graphs[min(fidx, total_snaps - 1)]
else:
  G_idle = nx.Graph()

# ──────────────────────────────────────────────
#  LEFT
# ──────────────────────────────────────────────
with left_col:
  st.markdown('<h1 class="wb-title">Welcome Back,</h1>', unsafe_allow_html=True)
  st.markdown('<p class="wb-desc">This dashboard provides a concise overview of the network\'s temporal evolution.</p>', unsafe_allow_html=True)

  # Temporal evolution plots
  st.markdown("""
  <div class="growth-head">
    <h3 class="growth-title">Temporal Evolution</h3>
  </div>
  """, unsafe_allow_html=True)

  if not results_df.empty:
    # Row 1: two side-by-side plots (2 x 1)
    pcol1, pcol2 = st.columns(2, gap="small")
    snap_idx = range(1, len(results_df) + 1)
    with pcol1:
      f1 = line_chart(
        snap_idx,
        results_df["avg_degree"],
        "AVG DEGREE  ·  per snapshot",
        figsize=(5.4, 4.3),
      )
      st.pyplot(f1, use_container_width=True)
      plt.close(f1)

    with pcol2:
      f2 = line_chart(
        snap_idx,
        results_df["largest_component"],
        "LARGEST COMPONENT  ·  node count",
        figsize=(5.4, 4.3),
      )
      st.pyplot(f2, use_container_width=True)
      plt.close(f2)

  # Row 2: full-width plot (1 x 1), matched row height with row 1
  if temporal_lcc:
    f3 = comparison_chart(temporal_lcc, static_lcc, figsize=(10.8, 4.3))
    st.pyplot(f3, use_container_width=True)
    plt.close(f3)

# ──────────────────────────────────────────────
#  RIGHT
# ──────────────────────────────────────────────
with right_col:
  st.markdown('<div class="right-shift"></div>', unsafe_allow_html=True)

  # Network Summary (reduced to narrow column)
  st.markdown(f"""
  <div class="sec-head">
    <h3 class="sec-title">Network Summary</h3>
    <span class="sec-mono">Snapshot ID: #8492-B</span>
  </div>
  <div class="metrics-grid">
    <div class="mc">
      <span class="mc-lbl">Total Interactions</span>
      <span class="mc-val">{len(df):,}</span>
    </div>
    <div class="mc">
      <span class="mc-lbl">Unique Nodes</span>
      <span class="mc-val">{n_nodes:,}</span>
    </div>
    <div class="mc">
      <span class="mc-lbl">Snapshots</span>
      <span class="mc-val">{n_snapshots}</span>
    </div>
    <div class="mc">
      <span class="mc-lbl">Burstiness B</span>
      <span class="mc-val">{round(burst, 3)}</span>
    </div>
  </div>
  """, unsafe_allow_html=True)

  st.markdown('<div></div>', unsafe_allow_html=True)

  # Animation panel moved to plots position
  with st.container(border=True):
    head_l, head_r = st.columns([4, 1], gap="small", vertical_alignment="center")
    with head_l:
      st.markdown('<h3 class="sec-title">Snapshot Animation</h3>', unsafe_allow_html=True)
    with head_r:
      btn_label = "⏸ Pause" if st.session_state.is_playing else "▶ Play"
      if st.button(btn_label, key="play_btn", use_container_width=True):
        st.session_state.is_playing = not st.session_state.is_playing

    st.markdown('<div class="anim-gap"></div>', unsafe_allow_html=True)

    # Reserve a fixed visual area to prevent collapse/flicker between reruns
    frame_shell = st.container(height=505, border=False)
    with frame_shell:
      anim_frame = st.empty()


    anim_foot  = st.empty()

    # Current frame (shown both in play and pause modes)
    fig_idle = draw_graph(G_idle, figsize=(5, 3.45))
    anim_frame.pyplot(fig_idle, use_container_width=True)
    plt.close(fig_idle)

    anim_foot.markdown(f"""
    <div class="anim-foot">
      Nodes: {G_idle.number_of_nodes()}&nbsp;·&nbsp;
      Edges: {G_idle.number_of_edges()}&nbsp;·&nbsp;
      Snapshot {fidx + 1} of {total_snaps}
    </div>
    """, unsafe_allow_html=True)

# ═══════════════════════════════════════════════
#  ANIMATION LOOP  (updates left placeholders)
# ═══════════════════════════════════════════════
if st.session_state.is_playing and total_snaps > 0:
  if st.session_state.frame_idx < total_snaps - 1:
    st.session_state.frame_idx += 1
    time.sleep(0.04)
    st.rerun()
  else:
    st.session_state.is_playing = False