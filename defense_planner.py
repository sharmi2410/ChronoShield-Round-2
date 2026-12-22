"""Member 3: coordinate countermeasures and recommend the lowest-cost plan."""
from itertools import product

from .multiverse_engine import simulate

ACTIONS = ["none", "isolate", "restrict"]
# Share of a node's business value lost while each action is active
DISRUPTION = {"none": 0.0, "isolate": 1.0, "restrict": 0.3}
EXHAUSTIVE_LIMIT = 5  # try every combination up to this many compromised nodes


def recommend(g, compromised, disruption_weight=0.5, **sim):
    """Return (best_name, plan, reason, table, results)."""
    cache = {}

    def evaluate(actions):
        if actions not in cache:
            plan = {n: a for n, a in zip(compromised, actions) if a != "none"}
            result = simulate(g, compromised, plan, **sim)
            disruption = sum(DISRUPTION[a] * g.nodes[n]["criticality"]
                             for n, a in zip(compromised, actions))
            cost = result["damage"] + disruption_weight * disruption
            cache[actions] = (cost, disruption, result)
        return cache[actions]

    k = len(compromised)
    fixed = {"No Defense": ("none",) * k, "Node Isolation": ("isolate",) * k,
             "Access Restriction": ("restrict",) * k}

    if k <= EXHAUSTIVE_LIMIT:
        coordinated = min(product(ACTIONS, repeat=k), key=lambda a: evaluate(a)[0])
    else:  # too many combinations: improve one node at a time
        coordinated = min(fixed.values(), key=lambda a: evaluate(a)[0])
        improved = True
        while improved:
            improved = False
            for i in range(k):
                for action in ACTIONS:
                    trial = coordinated[:i] + (action,) + coordinated[i + 1:]
                    if evaluate(trial)[0] < evaluate(coordinated)[0]:
                        coordinated, improved = trial, True

    timelines = {**fixed, "Coordinated Plan": coordinated}
    table, results = [], {}
    for name, actions in timelines.items():
        cost, disruption, result = evaluate(actions)
        results[name] = result
        table.append({"Timeline": name,
                      "Expected infected nodes": round(result["infected"], 2),
                      "Attack damage": round(result["damage"], 2),
                      "Service disruption": round(disruption, 2),
                      "Total cost": round(cost, 2)})

    # On a tie, prefer the simpler uniform response over the coordinated plan
    best = min(timelines, key=lambda name: evaluate(timelines[name])[0])
    plan = dict(zip(compromised, timelines[best]))
    cost, base = evaluate(timelines[best])[0], evaluate(fixed["No Defense"])[0]
    reason = (f"{best} has the lowest total cost ({cost:.2f}) of the four timelines, "
              f"compared with {base:.2f} if nothing is done. "
              f"Total cost = attack damage + {disruption_weight} x service disruption.")
    return best, plan, reason, table, results
