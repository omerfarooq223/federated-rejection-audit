"""Check archive-based reporting comparisons with ranking and hypergeometric formulas."""
import argparse
from collections import Counter, defaultdict
import json
from pathlib import Path
import sys

import numpy as np
from scipy.stats import hypergeom

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
from analysis.compare_rejection_summaries import cases, MARGIN, EPS


def tie_weighted_capture(scores, costs, budget):
    if budget == 0:
        return 0.
    cutoff = sorted(scores, reverse=True)[budget-1]
    above = scores > cutoff
    tied = scores == cutoff
    return float(np.sum(costs & above) + (budget-np.sum(above))*np.sum(costs & tied)/np.sum(tied))


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--analysis', type=Path, required=True)
    args = parser.parse_args()
    recorded = json.loads((args.analysis/'summary.json').read_text())['panels']
    assert len(recorded) == 4
    aggregates = defaultdict(Counter)
    distributions = defaultdict(lambda: np.array([1.]))
    raw_decisions = 0
    for panel, _, decisions, rows, _ in cases():
        values = np.array([[[decisions[i,j,h] for h in range(1,11)] for j in range(6)] for i in range(6)])
        raw_decisions += values.size
        own = values[np.arange(6),np.arange(6),:].sum(axis=1)
        signed = 6*own-values.sum(axis=(1,2))
        cost = np.array([float(row['U']) >= MARGIN for row in sorted(rows,key=lambda row:int(row['client_id']))])
        budget = int(np.sum(signed > 0))
        count = int(np.sum(cost))
        agg = aggregates[panel]
        agg['cases'] += 1
        agg['costs'] += count
        agg['budget'] += budget
        agg['contrast_captured'] += int(np.sum(cost & (signed>0)))
        agg['absolute_expected'] += tie_weighted_capture(own,cost,budget)
        agg['one_absolute'] += tie_weighted_capture(own,cost,1)
        agg['one_contrast'] += tie_weighted_capture(signed,cost,1)
        agg['zero_budget_cases'] += (budget==0)
        agg['zero_budget_costs'] += count if budget==0 else 0
        distributions[panel] = np.convolve(distributions[panel],hypergeom.pmf(np.arange(budget+1),6,count,budget))
    for panel, agg in aggregates.items():
        expected = recorded[panel]
        for field in ('cases','costs','budget','contrast_captured','absolute_expected','zero_budget_cases','zero_budget_costs'):
            assert abs(agg[field]-expected[field]) < EPS,(panel,field)
        assert abs(agg['one_absolute']-expected['one_per_case']['absolute_expected']) < EPS
        assert abs(agg['one_contrast']-expected['one_per_case']['contrast_expected']) < EPS
        pmf = distributions[panel]
        np.testing.assert_allclose(pmf,np.array([x/sum(expected['random_counts']) for x in expected['random_counts']]),rtol=1e-12,atol=EPS)
    print(json.dumps(dict(status='pass',cases=sum(row['cases'] for row in aggregates.values()),raw_binary_decisions=raw_decisions,panels=len(aggregates),verification='Independent cutoff-tie formula and hypergeometric PMF on the same archived inputs.')))


if __name__ == '__main__':
    main()
