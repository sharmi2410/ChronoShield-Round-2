"""Member 1: Isolation Forest detection and node risk scoring."""
from sklearn.ensemble import IsolationForest

from .data_generator import FEATURES

RECENT = 10        # number of latest windows used to judge a node
THRESHOLD = 50.0   # risk score (%) at which a node is marked compromised


def detect(baseline, current, contamination=0.01, seed=42):
    """Train on clean baseline traffic, then score the current traffic."""
    model = IsolationForest(n_estimators=200, contamination=contamination, random_state=seed)
    model.fit(baseline[FEATURES])
    out = current.copy()
    out["anomaly"] = (model.predict(out[FEATURES]) == -1).astype(int)
    out["anomaly_score"] = -model.score_samples(out[FEATURES])
    return out


def node_risk(scored):
    """Risk = percentage of a node's recent windows flagged as anomalous."""
    last = scored["window"].max()
    recent = scored[scored["window"] > last - RECENT]
    risk = (recent.groupby("node")["anomaly"].mean() * 100).rename("risk").reset_index()
    risk["compromised"] = risk["risk"] >= THRESHOLD
    return risk.sort_values("risk", ascending=False, ignore_index=True)


def evaluate(scored):
    """Precision and recall per traffic window, against the synthetic labels."""
    tp = int(((scored.anomaly == 1) & (scored.is_attack == 1)).sum())
    flagged, actual = int(scored.anomaly.sum()), int(scored.is_attack.sum())
    return (tp / flagged if flagged else 0.0), (tp / actual if actual else 0.0)
