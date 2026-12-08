"""Post-hoc, within-case equal-budget comparison on archived omission runs."""
import argparse
from collections import Counter
import csv
import gzip
from itertools import combinations
import json
from math import comb
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
EPS = 1e-12
MARGIN = .02 + EPS


def read(path):
    opener = gzip.open if path.suffix == '.gz' else open
    with opener(path, 'rt', newline='') as stream:
        return list(csv.DictReader(stream))


def cases():
    config = json.loads((ROOT/'experiments/configs/proxy_confirmation_v1.json').read_text())
    primary = read(ROOT/'analysis/proxy_confirmation_v1/client_time_average.csv')
    external = read(ROOT/'analysis/reviewer_response_metrics_v1/external_client_contrasts.csv')
    for rule, queries in config['queries'].items():
        for query in queries:
            trial = query['trial_id']
            path = ROOT/f'experiments/results/proxy_confirmation_{rule}_v1/{trial}'
            decisions = {}
            for row in read(path/'events.csv.gz'):
                if row['policy'] == rule and int(row['horizon']) > 0:
                    index = tuple(int(row[k]) for k in ('client_id', 'omitted', 'horizon'))
                    decisions[index] = int(row['actual_rejected'] == 'True') if rule == 'brae' else int(float(row['score']) == 0)
            outcomes = [row for row in primary if row['rule'] == rule and row['trial_id'] == trial]
            yield 'UCI-HAR '+rule, trial, decisions, outcomes, {int(row['client_id']): int(row['test_examples']) for row in read(path/'outcomes.csv.gz')}
    for dataset in ('fsdd', 'wisdm'):
        root = ROOT/f'experiments/results/proxy_external_{dataset}_v1'
        config = json.loads((root/'config.json').read_text())
        for family, seed in enumerate(config['seeds']):
            rows = read(root/f'seed{seed}/outcomes.csv')
            decisions = {(int(r['client_id']), int(r['arm'][4:]), int(r['horizon'])): int(r['rejected']) for r in rows}
            outcomes = [r for r in external if r['panel'] == dataset and int(r['family_index']) == family]
            yield dataset.upper()+' BRAE', str(family), decisions, outcomes, {int(r['client_id']): int(r['test_examples']) for r in rows}


def convolve(left, right):
    result = [0] * (len(left) + len(right) - 1)
    for i, x in enumerate(left):
        for j, y in enumerate(right):
            result[i+j] += x*y
    return result


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--out', type=Path, required=True)
    args = parser.parse_args()
    args.out.mkdir(exist_ok=False)
    observations = []
    summaries = {}
    for panel, trial, d, rows, test_sizes in cases():
        assert len(d) == 360 and len(rows) == 6
        costs = set()
        flags = set()
        own_totals = {}
        contrast_totals = {}
        for row in rows:
            i = int(row['client_id'])
            own = [d[i,i,h] for h in range(1,11)]
            peers = [[d[i,j,h] for h in range(1,11)] for j in range(6) if j != i]
            differences = [a-b for peer in peers for a,b in zip(own,peer)]
            contrast_numerator = sum(differences)
            assert abs(float(row['T']) - contrast_numerator/50) < EPS
            cost = float(row['U']) >= MARGIN
            if cost:
                costs.add(i)
            if contrast_numerator > 0:
                flags.add(i)
            own_totals[i] = sum(own)
            contrast_totals[i] = contrast_numerator
            if contrast_numerator < 0:
                pattern = 'negative'
            elif contrast_numerator > 0:
                pattern = 'positive'
            elif any(differences):
                pattern = 'cancellation'
            elif sum(own) == 10:
                pattern = 'always rejected'
            elif sum(own) == 0:
                pattern = 'always retained'
            else:
                pattern = 'identical, varies by round'
            observations.append(dict(panel=panel,case=trial,client=i,participant=row['participant'],family=int(row['family_index']),cost=cost,miss=cost and contrast_numerator<=0,accuracy_cost=float(row['U']),pattern=pattern,test_examples=test_sizes[i]))
        budget = len(flags)
        subsets = list(combinations(range(6),budget))
        assert len(subsets) == comb(6,budget)
        random_counts = Counter(len(set(s) & costs) for s in subsets)
        analytic = [comb(len(costs),k)*comb(6-len(costs),budget-k) if k<=len(costs) and 0<=budget-k<=6-len(costs) else 0 for k in range(budget+1)]
        assert analytic == [random_counts[k] for k in range(budget+1)]
        highest = max(sum(own_totals[i] for i in s) for s in subsets)
        tied = [s for s in subsets if sum(own_totals[i] for i in s) == highest]
        absolute_counts = [len(set(s) & costs) for s in tied]
        summary = summaries.setdefault(panel, dict(cases=0,budget=0,costs=0,contrast_captured=0,random_expected=0.,absolute_expected=0.,absolute_min=0,absolute_max=0,random_counts=[1]))
        floor = summary.setdefault('one_per_case', dict(contrast_expected=0.,absolute_expected=0.,random_expected=0.))
        for name, scores in [('contrast', contrast_totals), ('absolute', own_totals)]:
            highest_score = max(scores.values())
            best = {i for i, score in scores.items() if score == highest_score}
            floor[name+'_expected'] += len(best & costs)/len(best)
        floor['random_expected'] += len(costs)/6
        summary['zero_budget_cases'] = summary.get('zero_budget_cases',0) + (budget == 0)
        summary['zero_budget_costs'] = summary.get('zero_budget_costs',0) + (len(costs) if budget == 0 else 0)
        summary['cases'] += 1
        summary['budget'] += budget
        summary['costs'] += len(costs)
        summary['contrast_captured'] += len(flags & costs)
        summary['random_expected'] += budget*len(costs)/6
        summary['absolute_expected'] += sum(absolute_counts)/len(tied)
        summary['absolute_min'] += min(absolute_counts)
        summary['absolute_max'] += max(absolute_counts)
        summary['random_counts'] = convolve(summary['random_counts'],analytic)
    for panel, result in summaries.items():
        pmf = result['random_counts']
        total = sum(pmf)
        assert abs(sum(i*n for i,n in enumerate(pmf))/total-result['random_expected']) < EPS
        result['reassignment_tail_at_observed'] = sum(pmf[result['contrast_captured']:])/total
        result['contrast_missed'] = result['costs']-result['contrast_captured']
        result['absolute_expected_missed'] = result['costs']-result['absolute_expected']
        panel_rows = [r for r in observations if r['panel']==panel]
        missed = [r for r in panel_rows if r['miss']]
        result['miss_patterns'] = dict(Counter(r['pattern'] for r in missed))
        result['miss_participant_counts'] = dict(Counter(r['participant'] for r in missed))
        result['miss_test_examples_range'] = [min(r['test_examples'] for r in missed),max(r['test_examples'] for r in missed)]
        result['max_misses_in_one_family'] = max(Counter(r['family'] for r in missed).values())
    with (args.out/'observations.csv').open('w',newline='') as stream:
        writer = csv.DictWriter(stream,fieldnames=list(observations[0]))
        writer.writeheader()
        writer.writerows(observations)
    result = {'status':'pass','scope':'Post-hoc description of fixed panels. Each six-client case uses the observed positive-contrast budget. Absolute rejection is own-arm frequency with uniform tie handling. Exact random distribution uses independent uniform subset reassignment per case, conditional on recorded costs and budgets. A separate one-client-per-case sensitivity ranks both scores and breaks ties uniformly. All comparisons concern completed branches.', 'panels':summaries}
    (args.out/'summary.json').write_text(json.dumps(result,indent=2)+'\n')
    for name,row in summaries.items():
        print(name,{k:v for k,v in row.items() if k!='random_counts'})


if __name__ == '__main__':
    main()
