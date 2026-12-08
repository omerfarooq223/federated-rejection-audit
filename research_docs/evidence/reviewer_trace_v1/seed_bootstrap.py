"""Descriptive seed-cluster bootstrap for fixed-panel missed-cost fractions."""

from collections import defaultdict
import json
from pathlib import Path

import numpy as np


HERE = Path(__file__).resolve().parent
rows = json.loads((HERE / "results/case_rows.json").read_text())
panels = defaultdict(lambda: defaultdict(lambda: [0, 0]))
for row in rows:
    case = row["case"]
    family = case.split("_cohort_")[0]
    qualifying = np.array(row["accuracy_costs"]) >= 0.02 + 1e-12
    missed = qualifying & (np.array(row["rejection_contrasts"]) <= 1e-12)
    counts = panels[row["panel"]][family]
    counts[0] += int(missed.sum())
    counts[1] += int(qualifying.sum())

rng = np.random.default_rng(20261129)
summary = {}
for name, clusters in panels.items():
    counts = np.array(list(clusters.values()))
    totals = counts[rng.integers(len(counts), size=(10000, len(counts)))].sum(axis=1)
    defined = totals[:, 1] > 0
    ratios = totals[defined, 0] / totals[defined, 1]
    summary[name] = {
        "seed_clusters": len(clusters),
        "missed_and_qualifying": counts.sum(axis=0).tolist(),
        "descriptive_percentile_interval": np.quantile(ratios, [0.025, 0.975]).tolist(),
        "undefined_resamples": int((~defined).sum()),
        "family_counts": dict(clusters),
    }
print(json.dumps(summary, indent=2))
