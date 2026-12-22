"""Member 2: network graph and visualisation."""
import networkx as nx
import numpy as np
import plotly.graph_objects as go

from .data_generator import node_names


def build_graph(n_nodes=15, seed=7):
    """Connected random network. Each node gets a criticality from 1 (low) to 5."""
    rng = np.random.default_rng(seed)
    g = nx.connected_watts_strogatz_graph(n_nodes, k=4, p=0.3, seed=seed)
    g = nx.relabel_nodes(g, dict(enumerate(node_names(n_nodes))))
    for node in g.nodes:
        g.nodes[node]["criticality"] = int(rng.integers(1, 6))
    return g


def plot_network(g, compromised=(), at_risk=None):
    """at_risk maps node -> probability of infection in the chosen timeline."""
    at_risk = at_risk or {}
    pos = nx.spring_layout(g, seed=3)
    ex, ey = [], []
    for a, b in g.edges:
        ex += [pos[a][0], pos[b][0], None]
        ey += [pos[a][1], pos[b][1], None]
    colors = []
    for n in g.nodes:
        if n in compromised:
            colors.append("#d62728")
        elif at_risk.get(n, 0) >= 0.3:
            colors.append("#ff9f1c")
        else:
            colors.append("#2ca02c")
    hover = [f"{n}<br>Criticality: {g.nodes[n]['criticality']}<br>"
             f"Infection chance: {100 if n in compromised else 100 * at_risk.get(n, 0):.0f}%"
             for n in g.nodes]
    fig = go.Figure([
        go.Scatter(x=ex, y=ey, mode="lines", line=dict(color="#999", width=1), hoverinfo="skip"),
        go.Scatter(x=[pos[n][0] for n in g.nodes], y=[pos[n][1] for n in g.nodes],
                   mode="markers+text", text=list(g.nodes), textposition="top center",
                   hovertext=hover, hoverinfo="text",
                   marker=dict(size=[16 + 4 * g.nodes[n]["criticality"] for n in g.nodes], color=colors)),
    ])
    fig.update_layout(showlegend=False, height=500, margin=dict(l=10, r=10, t=10, b=10),
                      xaxis=dict(visible=False), yaxis=dict(visible=False))
    return fig
