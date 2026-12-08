"""Descriptive exposure audit after mentor and peer comments. No new inference or primary changes."""
import hashlib,json
from pathlib import Path
import numpy as np
import pandas as pd
out=Path('analysis/reviewer_descriptives_v1');out.mkdir(exist_ok=False);summaries={}
for dataset in ['fsdd','wisdm']:
    root=Path('experiments/results')/f'{dataset}_balanced_confirmation_v1';m=json.loads((root/'manifest.json').read_text());assert m['status']=='complete'
    endpoints=pd.read_csv(Path('analysis/balanced_confirmation_v1')/f'{dataset}_seed_endpoints.csv');rows=[]
    for seed in m['config']['seeds']:
        p=json.loads((root/f'seed{seed}'/'provenance.json').read_text());ids=p['client_speakers'] if dataset=='fsdd' else p['client_subjects'];assert len(ids)==6 and len(set(ids))==6
        for j,i in enumerate(ids):rows.append(dict(seed=seed,participant=str(i),focal=j==0))
    f=pd.DataFrame(rows);g=f.groupby('participant').agg(cohort_exposures=('seed','size'),focal_exposures=('focal','sum'));assert g.cohort_exposures.sum()==512*6 and g.focal_exposures.sum()==512
    g.to_csv(out/f'{dataset}_participant_exposure.csv')
    summaries[dataset]=dict(cases=512,unique_observed_participants=len(g),unique_focal_participants=int((g.focal_exposures>0).sum()),maximum_focal_exposures=int(g.focal_exposures.max()),minimum_cohort_exposures=int(g.cohort_exposures.min()),maximum_cohort_exposures=int(g.cohort_exposures.max()),focal_T_mean=float(endpoints.focal_T.mean()),other_T_mean=float(endpoints.other_T.mean()),Z_mean=float(endpoints.Z.mean()),analysis_role='Descriptive audit after mentor and peer comments; no additional confidence decisions')
    assert np.isclose(summaries[dataset]['focal_T_mean']-summaries[dataset]['other_T_mean'],summaries[dataset]['Z_mean'])
(out/'summary.json').write_text(json.dumps(summaries,indent=2));print(json.dumps(summaries,indent=2))
