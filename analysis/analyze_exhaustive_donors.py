"""Exact policy expectations on all original eligible forks; exploratory reanalysis."""
import json
from pathlib import Path
import numpy as np
import pandas as pd
import torch
from experiments.verification.audit_digit_cases import validate_events,read
from experiments.pilot.omission import control_mixture
root=Path('experiments/results/fsdd_exhaustive_donors_v1');source=Path('experiments/results/fsdd_availability_confirmation_v1');out=Path('analysis/fsdd_exhaustive_donors_v1');out.mkdir(exist_ok=False)
m=json.loads((root/'manifest.json').read_text());cfg=json.loads((source/'manifest.json').read_text())['config'];assert m['status']=='complete';s=read(root/'summary.csv');assert len(s)==160 and (s.status=='no_trigger').sum()==6
pairs=[];all_rows=0
for r in s[s.status=='complete'].itertuples():
    d=root/r.source_scenario;f=read(d/'outcomes.csv');e=read(d/'events.csv');assign=json.loads((d/'assignments.json').read_text());fork=torch.load(d/'fork_state.pt',weights_only=False)
    arms=list(assign);validate_events(e,dict(cfg,arms=arms),fork,'uniform',{},interventions=False);all_rows+=len(e)
    assert all(len(k)==int(r.donors) for k in assign.values())
    old=read(source/r.source_scenario/'outcomes.csv');rule=json.loads((source/r.source_scenario/'interventions.json').read_text());hashes=json.loads((d/'final_hashes.json').read_text());oldhash=json.loads((source/r.source_scenario/'final_parameter_hashes.json').read_text())
    for a in ['swap_lowest','swap_highest','swap_random']:assert hashes[f"donor{rule['arms'][a]['omitted']}"]==oldhash[a]
    for h,g in f[f.client_id==0].groupby('horizon'):
        y=old[(old.arm=='reject')&(old.horizon==h)].iloc[0];values=g.rejected.to_numpy();sw=float(y.shadow_rejected-values.mean());ro=float(y.shadow_rejected-control_mixture(y.shadow_rejected,values));assert np.isclose(ro,len(values)/(len(values)+1)*sw)
        pairs.append(dict(seed=r.seed,horizon=int(h),donors=len(values),swap_exact=sw,random_omission_exact=ro,donor_min=float((y.shadow_rejected-values).min()),donor_max=float((y.shadow_rejected-values).max()),sampled_swap=float(y.shadow_rejected-old[(old.arm=='swap_random')&(old.horizon==h)].iloc[0].shadow_rejected)))
f=pd.DataFrame(pairs);f.to_csv(out/'exact_policy_trajectories.csv',index=False);at=f[f.horizon==30]
r=dict(status='pass',source_cases=160,eligible_forks=154,no_trigger=6,donor_branches=int(s.donors.fillna(0).sum()),audited_event_rows=all_rows,all_original_swap_arm_final_hashes_exact=True,mixture_identity_all_forks_horizons=True,endpoint=dict(exact_donor_average_mean=float(at.swap_exact.mean()),exact_random_omission_mean=float(at.random_omission_exact.mean()),exact_policy_advantage_mean=float((at.swap_exact-at.random_omission_exact).mean()),sampled_swap_mean=float(at.sampled_swap.mean()),donor_sensitive_forks=int((at.donor_min!=at.donor_max).sum()),positive_donor_average_forks=int((at.swap_exact>0).sum()),negative_donor_average_forks=int((at.swap_exact<0).sum())),scope='Deterministic enumeration on previously observed eligible forks, not independent confirmation or a specificity test')
(out/'summary.json').write_text(json.dumps(r,indent=2));print(json.dumps(r,indent=2))
