"""Member 2: simulate the same attack under different responses."""
import numpy as np

TIMELINES = ["No Defense", "Node Isolation", "Access Restriction"]
RESTRICT_FACTOR = 0.25  # restriction cuts spread from detected nodes to 25%


REDIRECT_BOOST = 1.3  # adaptive attacker pushes harder on undefended links after the response


def simulate(g, compromised, plan, spread_prob=0.25, steps=6, delay=1, adaptive=True,
             runs=500, seed=1):
    """Monte Carlo simulation of one timeline.

    plan maps a compromised node to "isolate" or "restrict"; missing nodes get no action.
    The adaptive attacker prefers critical targets and, once the response starts,
    shifts effort to the links that are not defended.
    The same seed is used for every plan, so differences come from the response.
    """
    nodes = list(g.nodes)
    index = {n: i for i, n in enumerate(nodes)}
    links = [(index[a], index[b]) for a, b in g.to_directed().edges]
    src = np.array([a for a, _ in links])
    dst = np.array([b for _, b in links])
    crit = np.array([g.nodes[n]["criticality"] for n in nodes])
    bad = np.zeros(len(nodes), dtype=bool)
    bad[[index[n] for n in compromised]] = True

    factor = np.ones(len(nodes))
    for node, action in plan.items():
        factor[index[node]] = {"isolate": 0.0, "restrict": RESTRICT_FACTOR}[action]
    defense = np.minimum(factor[src], factor[dst])

    base = np.full(len(links), spread_prob)
    if adaptive:
        base = base * crit[dst] / crit.mean()

    draws = np.random.default_rng(seed).random((runs, steps, len(links)))
    infected = np.tile(bad, (runs, 1))
    history = [float(infected.sum(axis=1).mean())]
    for t in range(steps):
        prob = base.copy()
        if t >= delay and plan:
            prob *= defense
            if adaptive:
                prob[defense == 1] *= REDIRECT_BOOST
        hits = infected[:, src] & (draws[:, t, :] < np.clip(prob, 0, 0.95))
        new = infected.copy()
        for k in range(len(links)):
            new[:, dst[k]] |= hits[:, k]
        infected = new
        history.append(float(infected.sum(axis=1).mean()))
    chance = infected.mean(axis=0)
    return {
        "history": history,
        "node_probability": dict(zip(nodes, chance)),
        "infected": float(chance.sum()),
        "damage": float((chance * crit).sum()),
    }
