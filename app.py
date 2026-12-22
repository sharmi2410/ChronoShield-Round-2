"""Member 3: ChronoShield dashboard. Run with: streamlit run app.py"""
import pandas as pd
import plotly.graph_objects as go
import streamlit as st

from modules.anomaly_detector import detect, evaluate, node_risk
from modules.data_generator import generate_data, node_names
from modules.defense_planner import recommend
from modules.graph_analyzer import build_graph, plot_network

st.set_page_config(page_title="ChronoShield", layout="wide")
st.title("ChronoShield")
st.caption("Multiverse-based cyber defense simulator. Synthetic data; the timelines are "
           "simulated possible outcomes, not predictions of the future.")

with st.sidebar:
    st.header("Attack scenario")
    n_nodes = st.slider("Number of nodes", 10, 20, 15)
    attacked = st.multiselect("Inject attack on", node_names(n_nodes), default=["Node 04"])
    seed = st.number_input("Random seed", 0, 9999, 42)
    st.header("Simulation")
    adaptive = st.toggle("Rogue AI adapts to the defense", value=True)
    spread = st.slider("Spread chance per link per step", 0.05, 0.60, 0.25, 0.05)
    delay = st.slider("Response delay (steps)", 0, 3, 1)
    steps = st.slider("Time steps", 3, 10, 6)
    weight = st.slider("Importance of keeping services running", 0.0, 3.0, 0.5, 0.1)

baseline, current = generate_data(n_nodes, tuple(attacked), seed=int(seed))
scored = detect(baseline, current)
risk = node_risk(scored)
compromised = risk.loc[risk.compromised, "node"].tolist()
graph = build_graph(n_nodes)

results = best = plan = reason = table = None
if compromised:
    best, plan, reason, table, results = recommend(
        graph, compromised, weight, spread_prob=spread, steps=steps, delay=delay, adaptive=adaptive)

st.subheader("1. Security overview")
worst = results["No Defense"]["infected"] / n_nodes if results else 0
level = "Normal" if not compromised else "High" if worst >= 0.5 else "Medium"
a, b, c = st.columns(3)
a.metric("Total nodes", n_nodes)
b.metric("Suspicious nodes", len(compromised))
c.metric("Threat level", level)

st.subheader("2. Threat detection (Isolation Forest)")
left, right = st.columns(2)
left.dataframe(risk, hide_index=True, width="stretch")
right.dataframe(scored[scored.anomaly == 1].sort_values("anomaly_score", ascending=False)
                .drop(columns=["anomaly", "is_attack"]), hide_index=True, width="stretch")
precision, recall = evaluate(scored)
st.caption(f"Against synthetic labels, per traffic window: precision {precision:.0%}, recall {recall:.0%}.")

st.subheader("3. Network map")
view = st.radio("Show timeline", list(results), horizontal=True) if results else None
st.plotly_chart(plot_network(graph, compromised,
                             results[view]["node_probability"] if results else None), width="stretch")
st.caption("Red: detected as compromised. Orange: 30% or higher infection chance. "
           "Green: lower risk. Larger circles are more critical nodes.")

if not results:
    st.success("No compromised node detected. Select a node in the sidebar to inject an attack.")
    st.stop()

st.subheader("4. Multiverse simulator")
fig = go.Figure([go.Scatter(y=r["history"], mode="lines+markers", name=n) for n, r in results.items()])
fig.update_layout(xaxis_title="Time step", yaxis_title="Average infected nodes", height=350)
st.plotly_chart(fig, width="stretch")
st.dataframe(pd.DataFrame(table), hide_index=True, width="stretch")

st.subheader("5. Defense recommendation")
st.success(f"Recommended: {best}")
st.write(reason)
labels = {"none": "Monitor only", "isolate": "Isolate", "restrict": "Restrict access"}
st.dataframe(pd.DataFrame([{"Compromised node": n, "Criticality": graph.nodes[n]["criticality"],
                            "Countermeasure": labels[a]} for n, a in plan.items()]), hide_index=True)

st.subheader("6. Attack history")
history = st.session_state.setdefault("history", [])
if st.button("Save this scenario to history"):
    history.append({"Compromised": ", ".join(compromised), "Response": best,
                    "Plan": ", ".join(f"{n}: {a}" for n, a in plan.items()),
                    "Adaptive attacker": adaptive, "Spread chance": spread, "Delay": delay})
if history:
    st.dataframe(pd.DataFrame(history), hide_index=True, width="stretch")
else:
    st.info("No scenarios saved in this session yet.")
