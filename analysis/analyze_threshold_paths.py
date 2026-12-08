"""Exploratory algebraic distance/cutoff decomposition of existing primary pairs."""
from pathlib import Path
import json
import numpy as np
import pandas as pd
root=Path('experiments/results/fsdd_availability_confirmation_v1');out=Path('analysis/fsdd_threshold_paths_v1');out.mkdir(exist_ok=False);s=pd.read_csv(root/'scenario_summary.csv');rows=[]
for r in s[s.status=='triggered'].itertuples():
    f=pd.read_csv(root/r.scenario/'outcomes.csv',float_precision='round_trip');g=f[f.horizon==30].set_index('arm');a=g.loc['reject'];b=g.loc['swap_random'];delta=int(a.shadow_rejected-b.shadow_rejected)
    dchange=float(b.distance-a.distance);qchange=float(b.cutoff-a.cutoff);marginchange=float((b.distance-b.cutoff)-(a.distance-a.cutoff));assert np.isclose(marginchange,dchange-qchange)
    # Factorial diagnostic on recorded scalar scores; no claim of causal natural mediation.
    combos={(i,j):int([a,b][i].distance>[a,b][j].cutoff or [a,b][i].cosine_margin<0) for i in [0,1] for j in [0,1]}
    assert combos[(0,0)]==a.shadow_rejected and combos[(1,1)]==b.shadow_rejected
    rows.append(dict(seed=r.seed,delta=delta,distance_change=dchange,cutoff_change=qchange,margin_change=marginchange,cosine_pass_reject=bool(a.cosine_margin>=0),cosine_pass_swap=bool(b.cosine_margin>=0),crossed_with_distance_only=combos[(0,0)]-combos[(1,0)],crossed_with_cutoff_only=combos[(0,0)]-combos[(0,1)],distance_pass_reject=bool(a.distance<=a.cutoff),distance_pass_swap=bool(b.distance<=b.cutoff)))
f=pd.DataFrame(rows);f.to_csv(out/'seed_decomposition.csv',index=False);positive=f[f.delta==1]
r=dict(status='pass',cases=len(f),positive_cases=len(positive),both_cosine_gates_pass_in_positive_cases=bool((positive.cosine_pass_reject&positive.cosine_pass_swap).all()),positive_distance_decreased=int((positive.distance_change<0).sum()),positive_cutoff_increased=int((positive.cutoff_change>0).sum()),positive_distance_only_crossings=int((positive.crossed_with_distance_only==1).sum()),positive_cutoff_only_crossings=int((positive.crossed_with_cutoff_only==1).sum()),interpretation='Algebraic score decomposition; client distance and cutoff are both endogenous to changed models. Hybrid scalar gates are diagnostics, not separately realizable model interventions or natural indirect effects.')
(out/'summary.json').write_text(json.dumps(r,indent=2));print(json.dumps(r,indent=2))
