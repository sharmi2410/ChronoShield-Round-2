# ChronoShield
Multiverse-based predictive cyber defense simulator.

## Run
    pip install -r requirements.txt
    python -m modules.data_generator     # writes dataset/network_activity.csv
    streamlit run app.py

## How it works
1. Synthetic traffic is generated for 10-20 nodes, with an attack injected on chosen nodes.
2. An Isolation Forest trained on clean traffic flags anomalous windows.
3. A node is compromised if at least 50% of its last 10 windows are flagged.
4. The same attack is simulated 500 times under No Defense, Node Isolation,
   Access Restriction and a Coordinated Plan that picks an action for each compromised node.
   With more than 5 compromised nodes the plan is found by stepwise improvement, so it may not be optimal.
6. The adaptive attacker (on by default) prefers critical targets and shifts to undefended links.
   It is a rule-based model, not a learning AI.
7. The response with the lowest (attack damage + weight x service disruption) is recommended.

## Files and owners
- Member 1: modules/data_generator.py, modules/anomaly_detector.py
- Member 2: modules/graph_analyzer.py, modules/multiverse_engine.py
- Member 3: modules/defense_planner.py, app.py

## Limitations
- All data is synthetic, and attack traffic differs clearly from normal traffic, so
  detection scores here do not indicate performance on real networks.
- Spread chance, restriction strength, attacker redirect boost, criticality and disruption costs are assumed values.
- Timelines are simulated possible outcomes, not predictions.
- Attack history lasts only for the browser session.
