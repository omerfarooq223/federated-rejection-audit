"""Separate actual native zero updates from shadow scores under mean controls."""
import json
from pathlib import Path
import pandas as pd
batch=Path('experiments/results/fltrust_transfer_external_v1');cfg=json.loads((batch/'config.json').read_text());rows=[]
for seed in cfg['seeds']:
 for cohort in range(4):
  d=batch/f'seed{seed}_cohort{cohort}';w=pd.read_csv(d/'warmup_events.csv');f=pd.read_csv(d/'events.csv')
  groups={'warmup_native':w,'continuation_native':f[(f.policy=='fltrust')&(f.horizon>0)],'mean_continuation_shadow':f[(f.policy=='all')&(f.horizon>0)],'forced_fork_shadow':f[f.horizon==0]}
  row=dict(seed=seed,cohort=cohort)
  for name,g in groups.items():
   grouping=['arm','round'] if 'arm' in g else ['round'];z=g.groupby(grouping).all_zero_scores.first();row[name+'_round_records']=int(z.sum())
   if name in ['warmup_native','continuation_native']:
    assert g[g.all_zero_scores].aggregation_weight.eq(0).all() and not g[g.all_zero_scores].retained.any()
  rows.append(row)
f=pd.DataFrame(rows);out=Path('analysis/fltrust_zero_support_v1');out.mkdir(exist_ok=False);f.to_csv(out/'cases.csv',index=False);s=dict(status='pass',counts={c:int(f[c].sum()) for c in f.columns if c.endswith('_round_records')},cases_with_native_zero_support=int(((f.warmup_native_round_records+f.continuation_native_round_records)>0).sum()),interpretation='Round records, not independent units. Native zero-support rounds are no-ops under author-code guards. Mean controls/forced fork can have all-zero shadow scores while still aggregating; do not count those as actual exclusion or no-op. All retained, no replacement.');(out/'summary.json').write_text(json.dumps(s,indent=2));print(json.dumps(s,indent=2))
