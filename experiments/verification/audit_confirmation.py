"""Full geometry/age/weight and model-path checks for all new confirmation cases."""
import json,sys
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2];sys.path.insert(0,str(ROOT))
import numpy as np
import torch
import pandas as pd
from experiments.verification.audit_digit_cases import validate_events,read
from experiments.pilot.natural import FSDDSimulation
from experiments.pilot.causal import State
from experiments.pilot.sensitivity import run_case
root=ROOT/'experiments/results/fsdd_availability_confirmation_v1';out=ROOT/'analysis/fsdd_confirmation_audit_v1';out.mkdir(exist_ok=False)
cfg=json.loads((root/'manifest.json').read_text())['config'];s=read(root/'scenario_summary.csv');checks=[];replayed=False
for r in s.itertuples():
    d=root/r.scenario;summary=json.loads((d/'summary.json').read_text());warm=read(d/'warmup_events.csv');end=int(warm['round'].max())
    validate_events(warm.assign(arm='reject',horizon=warm['round']-1),dict(cfg,arms=['reject'],horizon=end-1),{'staleness':np.zeros(6)},'uniform',summary,interventions=False)
    if r.status=='no_trigger':assert end==20;continue
    fork=torch.load(d/'fork_state.pt',weights_only=False);events=read(d/'branch_events.csv');validate_events(events,cfg,fork,'uniform',summary,interventions=False)
    if summary['delta_swap_random']:
        sim=FSDDSimulation(cfg,r.seed,'uniform');state=State(**fork);prep=sim.prepare(state);rules=json.loads((d/'interventions.json').read_text())['arms']
        reject,_=sim.apply(state,prep,rules['reject']['kept']);swap,_=sim.apply(state,prep,rules['swap_random']['kept']);norm=float(sum(((reject.params[k].double()-swap.params[k].double())**2).sum() for k in reject.params).sqrt());assert norm>0
        age=reject.clone();age.staleness+=np.arange(6)+17
        aa,_=sim.apply(reject,sim.prepare(reject));bb,_=sim.apply(age,sim.prepare(age));assert all(torch.equal(aa.params[k],bb.params[k]) for k in aa.params)
        checks.append(dict(seed=r.seed,immediate_model_l2=norm,age_only_next_model_exact=True))
        if not replayed:
            dest=out/'positive_replay';assert run_case(sim,dest,10)==summary
            for f in ['warmup_events.csv','branch_events.csv','outcomes.csv']:pd.testing.assert_frame_equal(read(d/f),read(dest/f),check_exact=True)
            replayed=True
pd.DataFrame(checks).to_csv(out/'positive_model_path_checks.csv',index=False)
result=dict(status='pass',cases=len(s),positive_matched_swap_model_paths=len(checks),geometry_age_weights_all_cases_checked=True,positive_exact_replay=replayed)
(out/'summary.json').write_text(json.dumps(result,indent=2));print(json.dumps(result,indent=2))
