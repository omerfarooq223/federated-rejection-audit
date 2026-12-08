"""Independent standard-library reconstruction of decision and magnitude summaries."""
from pathlib import Path
from collections import defaultdict
import argparse,csv,json,math,statistics
ROOT=Path(__file__).resolve().parents[2]
def read(path):
 with path.open() as f:return list(csv.DictReader(f))
def main():
 p=argparse.ArgumentParser();p.add_argument('--out',type=Path,required=True);args=p.parse_args();args.out.mkdir(exist_ok=False)
 panels=defaultdict(list)
 for row in read(ROOT/'analysis/proxy_confirmation_v1/client_time_average.csv'):
  panels['har_'+row['rule']].append((float(row['U']),float(row['T'])))
 checked_raw=0
 for domain in ['fsdd','wisdm']:
  batch=ROOT/f'experiments/results/proxy_external_{domain}_v1';config=json.loads((batch/'config.json').read_text());events=[]
  for seed in config['seeds']:
   raw=read(batch/f'seed{seed}/outcomes.csv');assert len(raw)==360;checked_raw+=len(raw);groups=defaultdict(list)
   for row in raw:groups[(int(row['client_id']),int(row['arm'][4:]))].append(row)
   for cid in range(6):
    accuracy={j:math.fsum(float(r['client_accuracy']) for r in groups[cid,j])/10 for j in range(6)}
    rejection={j:math.fsum(int(r['rejected']) for r in groups[cid,j])/10 for j in range(6)}
    U=math.fsum(v for j,v in accuracy.items() if j!=cid)/5-accuracy[cid]
    T=rejection[cid]-math.fsum(v for j,v in rejection.items() if j!=cid)/5
    panels[domain].append((U,T))
 checked=0
 for row in read(ROOT/'analysis/reviewer_response_metrics_v1/cost_sensitivity.csv'):
  values=panels[row['panel']];margin=float(row['margin']);tol=float(row['rejection_tolerance']);cost=[(u,t) for u,t in values if u>=margin+1e-12];miss=[u for u,t in cost if t<=tol+1e-12];flags=sum(t>tol+1e-12 for _,t in values)
  assert int(row['observations'])==len(values) and int(row['costs'])==len(cost) and int(row['missed_costs'])==len(miss) and int(row['flagged'])==flags
  if miss:
   assert abs(float(row['missed_median'])-statistics.median(miss))<1e-14
   assert abs(float(row['missed_max'])-max(miss))<1e-14
  assert abs(float(row['matched_random_expected_captured'])-flags*len(cost)/len(values))<1e-14
  checked+=1
 result=dict(status='pass',sensitivity_rows=checked,external_raw_rows=checked_raw,panels={k:len(v) for k,v in panels.items()},scope='Finite-panel descriptive decision/magnitude reconstruction; no independence assigned to clients or rounds.')
 (args.out/'summary.json').write_text(json.dumps(result,indent=2));print(json.dumps(result,indent=2))
if __name__=='__main__':main()
