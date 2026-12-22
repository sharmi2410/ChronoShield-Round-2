"""Member 1: synthetic network activity (no real traffic is used)."""
import numpy as np
import pandas as pd

FEATURES = ["bytes_sent_kb", "connections", "failed_logins", "unique_ports"]


def node_names(n):
    return [f"Node {i:02d}" for i in range(1, n + 1)]


def _normal(rng, size):
    return {
        "bytes_sent_kb": rng.normal(500, 100, size).clip(50),
        "connections": rng.poisson(20, size),
        "failed_logins": rng.poisson(0.5, size),
        "unique_ports": rng.poisson(4, size),
    }


def _attack(rng, size):
    return {
        "bytes_sent_kb": rng.normal(1100, 300, size).clip(50),
        "connections": rng.poisson(55, size),
        "failed_logins": rng.poisson(8, size),
        "unique_ports": rng.poisson(15, size),
    }


def generate_data(n_nodes=15, attacked=("Node 04",), windows=30, seed=42):
    """Return (baseline, current). Baseline is clean traffic used for training."""
    rng = np.random.default_rng(seed)
    names = node_names(n_nodes)

    baseline = pd.DataFrame(_normal(rng, n_nodes * windows * 4))

    frames = []
    for name in names:
        df = pd.DataFrame(_normal(rng, windows))
        df.insert(0, "window", range(windows))
        df.insert(0, "node", name)
        df["is_attack"] = 0
        if name in attacked:  # attack occupies the last third of the windows
            start = windows - windows // 3
            for col, values in _attack(rng, windows - start).items():
                df.loc[start:, col] = values
            df.loc[start:, "is_attack"] = 1
        frames.append(df)
    return baseline, pd.concat(frames, ignore_index=True)


if __name__ == "__main__":
    _, current = generate_data()
    current.to_csv("dataset/network_activity.csv", index=False)
    print("Saved dataset/network_activity.csv", current.shape)
