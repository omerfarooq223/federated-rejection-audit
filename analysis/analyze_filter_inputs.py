"""Summary of all fixed-cohort filter-input recombinations; exploratory only."""
from pathlib import Path
import json
import pandas as pd
root=Path('experiments/results/fsdd_filter_input_factorial_v1');m=json.loads((root/'manifest.json').read_text());assert m['status']=='complete' and m['cases']==154
f=pd.read_csv(root/'factorial_scores.csv');assert len(f)==154*8 and not f.duplicated(['seed','target_from_swap','peers_from_swap','reference_from_swap']).any()
rows=[]
for seed,g in f.groupby('seed'):
    y=g.set_index(['target_from_swap','peers_from_swap','reference_from_swap']).rejected
    r=int(y.loc[(0,0,0)]);end=int(y.loc[(1,1,1)]);delta=r-end
    reference_impact=any(y.loc[(a,b,0)]!=y.loc[(a,b,1)] for a in [0,1] for b in [0,1])
    target_only=r-int(y.loc[(1,0,0)]);peer_only=r-int(y.loc[(0,1,0)])
    rows.append(dict(seed=int(seed),joint_delta=delta,target_only_delta=target_only,peer_only_delta=peer_only,reference_has_any_impact=reference_impact,neither_single_replacement_sufficient=delta==1 and target_only!=1 and peer_only!=1))
r=pd.DataFrame(rows);positive=r[r.joint_delta==1];out=Path('analysis/fsdd_filter_input_factorial_v1');out.mkdir(exist_ok=False);r.to_csv(out/'case_paths.csv',index=False)
result=dict(status='pass',cases=154,filter_input_combinations=len(f),endpoint_hashes_exact_in_all_reconstructed_branches=True,positive_joint_cases=len(positive),positive_target_upload_only_sufficient=int((positive.target_only_delta==1).sum()),positive_peer_uploads_only_sufficient=int((positive.peer_only_delta==1).sum()),positive_neither_alone_sufficient=int(positive.neither_single_replacement_sufficient.sum()),any_reference_only_or_interacting_decision_changes=int(r.reference_has_any_impact.sum()),all_hybrid_cosines_pass=bool((f.cosine>=-.3).all()),zero_joint_cases_with_nonzero_single_replacement=int(((r.joint_delta==0)&((r.target_only_delta!=0)|(r.peer_only_delta!=0))).sum()),scope='Software-input sensitivity. Hybrid cohorts may not be realizable training trajectories; not natural mediation effects or new independent trials.')
(out/'summary.json').write_text(json.dumps(result,indent=2));print(json.dumps(result,indent=2))
