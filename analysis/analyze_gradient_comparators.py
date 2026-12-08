"""Budget/source checks and descriptive paired-seed comparator summaries."""
import json
from pathlib import Path
import pandas as pd
import torch
from experiments.pilot.causal import parameter_digest
root=Path('experiments/results/gradient_comparators_v1');out=Path('analysis/gradient_comparators_v1');out.mkdir(exist_ok=False)
m=json.loads((root/'manifest.json').read_text());assert m['status']=='complete' and m['runs']==50
f=pd.read_csv(root/'summary.csv');assert len(f)==50 and not f.duplicated(['seed','threat','method']).any()
for r in f.itertuples():
    d=root/f'seed{r.seed}_{r.threat}_{r.method}';t=pd.read_csv(d/'trajectory.csv');assert len(t)==100 and t.step.tolist()==list(range(1,101))
    assert parameter_digest(torch.load(d/'final_params.pt',weights_only=True))==r.final_sha256
    last=t.iloc[-1]
    for k in ['accuracy','macro_f1','minority_accuracy','worst_speaker_accuracy']:assert abs(last[k]-getattr(r,k))<1e-14
assert (f.groupby('seed').batches_sha256.nunique()==1).all() and (f.groupby('seed').initial_sha256.nunique()==1).all()
metrics=['accuracy','macro_f1','minority_accuracy','worst_speaker_accuracy'];group=f.groupby(['threat','method'])[metrics].agg(['mean','std','min','max']);group.to_csv(out/'descriptives.csv')
paired=[]
for (seed,threat),g in f.groupby(['seed','threat']):
    base=g.set_index('method').loc['mean']
    for r in g.itertuples():paired.append(dict(seed=seed,threat=threat,method=r.method,**{k+'_minus_mean':getattr(r,k)-base[k] for k in metrics}))
pd.DataFrame(paired).to_csv(out/'paired_differences.csv',index=False)
result=dict(status='pass',runs=50,steps_per_run=100,client_gradients_per_run=600,common_batches_and_initialization=True,final_hashes_checked=True,scope='Descriptive fixed-five-seed synchronous gradient adaptations; no SOTA/theory or multi-epoch baseline equivalence claim',means={f'{a}/{b}':{k:float(g[k].mean()) for k in metrics} for (a,b),g in f.groupby(['threat','method'])})
(out/'summary.json').write_text(json.dumps(result,indent=2));print(json.dumps(result,indent=2))
