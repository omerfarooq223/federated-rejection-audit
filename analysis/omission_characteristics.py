"""Descriptive diagnostic sensitivity/saturation; no post-hoc endpoint selection."""
from pathlib import Path
import json
import numpy as np
import pandas as pd
out=Path('analysis/omission_characteristics_v1');out.mkdir(exist_ok=False);results={}
for batch in ['fsdd_balanced_omission_v1','wisdm_balanced_omission_v1']:
    root=Path('experiments/results')/batch;s=pd.read_csv(root/'summary.csv');frames=[]
    for seed in s.seed:
        f=pd.read_csv(root/f'seed{seed}'/'outcomes.csv');f['seed']=seed;f['margin']=f.distance-f.cutoff;frames.append(f)
    f=pd.concat(frames,ignore_index=True);f['focal']=f.client_id==0
    g=f.groupby(['horizon','focal'])[['rejected','client_accuracy','client_loss','margin','cosine']].mean();g.to_csv(out/(batch+'_means.csv'))
    primary=f[f.horizon==30];rejects=primary.groupby('seed').rejected.sum()
    results[batch]=dict(mean_endpoint_focal_rejection=float(primary[primary.focal].rejected.mean()),mean_endpoint_other_rejection=float(primary[~primary.focal].rejected.mean()),mean_endpoint_focal_accuracy=float(primary[primary.focal].client_accuracy.mean()),mean_endpoint_other_accuracy=float(primary[~primary.focal].client_accuracy.mean()),all_cosines_pass=bool((f.cosine>=-.3).all()),seeds_all36_matrix_entries_zero=int((rejects==0).sum()),seeds_all36_matrix_entries_one=int((rejects==36).sum()),minimum_cosine=float(f.cosine.min()),mean_endpoint_focal_margin=float(primary[primary.focal].margin.mean()))
(out/'summary.json').write_text(json.dumps(results,indent=2));print(json.dumps(results,indent=2))
