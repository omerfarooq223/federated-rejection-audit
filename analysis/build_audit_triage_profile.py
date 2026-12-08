"""Learn which known cohort queries require exact auditing.
Historical studies and v1 calibration are DEVELOPMENT; v1 validation is excluded.
"""
import hashlib,json
from pathlib import Path
import numpy as np
import pandas as pd
R=Path(__file__).resolve().parents[1];out=R/'analysis/triage_profile_v2';out.mkdir(exist_ok=False);(out/'source.py').write_text(Path(__file__).read_text());old=pd.read_csv(R/'experiments/results/budgeted_audit_pilot_v1/case_budget_metrics.csv',float_precision='round_trip');old=old[(old.method=='paired_kernel')&(old.budget==3)];profiles={};sources={}
for domain in ['brae','fltrust']:
    rows=[dict(seed=int(r.seed),cohort=int(r.cohort),G=float(r.target_G),source='historical') for r in old[old.domain==domain].itertuples()]
    root=R/f'experiments/results/predictive_audit_{domain}_v1'
    for p in sorted(root.glob('calibration_*/result.json')):
        r=json.loads(p.read_text());rows.append(dict(seed=r['seed'],cohort=r['cohort'],G=r['G'],source='v1_calibration'));sources[str(p.relative_to(R))]=hashlib.sha256(p.read_bytes()).hexdigest()
    assert sum(r['source']=='v1_calibration' for r in rows)==59;f=pd.DataFrame(rows);cohorts={}
    for c,g in f.groupby('cohort'):
        mu=float(g.G.mean());errors=[]
        for seed,h in g.groupby('seed'):
            training=g[g.seed!=seed];m=float(training.G.mean());errors.extend((h.G-m).to_numpy())
        scale=max(.001,float(np.sqrt(np.mean(np.array(errors)**2))));maxdev=float(np.abs(g.G-mu).max());cohorts[str(int(c))]=dict(mu=mu,scale=scale,eligible=maxdev<=.02,development_cases=len(g),maximum_development_error=maxdev)
    profiles[domain]=dict(cohorts=cohorts,scope='Known-cohort seed-query prediction, not actual measurement for forecast-mode queries; hard strata always exact. No v1 validation target in fit.');f.to_csv(out/f'{domain}_development.csv',index=False)
(out/'profiles.json').write_text(json.dumps(profiles,indent=2));(out/'provenance.json').write_text(json.dumps(dict(input_hashes=sources,historical_point_source='experiments/results/budgeted_audit_pilot_v1/case_budget_metrics.csv',historical_sha256=hashlib.sha256((R/'experiments/results/budgeted_audit_pilot_v1/case_budget_metrics.csv').read_bytes()).hexdigest(),eligibility_rule='maximum absolute development deviation from cohort mean≤.02',scale_rule='leave-one-seed-family-out RMS, floor.001',v1_validation_excluded=True),indent=2));print(json.dumps(profiles,indent=2))
