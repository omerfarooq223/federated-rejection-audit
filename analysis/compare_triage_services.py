"""Post-hoc service baselines; no candidate/profile/gate changed from these results."""
import argparse,json
from pathlib import Path
import numpy as np

def target(d):return float(np.mean([sum(d[i,j]-d[i,i] for j in range(6) if j!=i)/5 for i in range(6)]))
def main():
    p=argparse.ArgumentParser();p.add_argument('--out',type=Path,required=True);a=p.parse_args();a.out.mkdir(exist_ok=False);(a.out/'comparison_source.py').write_text(Path(__file__).read_text());R=Path(__file__).resolve().parents[1];results={}
    for domain in ['brae','fltrust']:
        root=R/f'experiments/results/triage_audit_{domain}_v2';assert json.loads((root/'manifest.json').read_text())['status']=='complete';cfg=json.loads((root/'config.json').read_text());profile=json.loads((root/'profile.json').read_text())[domain];scores=[]
        for row in cfg['queries'][domain]['calibration']:
            r=json.loads((root/row['trial_id']/'result.json').read_text());pc=profile['cohorts'][str(row['cohort'])];scores.append(abs(r['G']-pc['mu'])/pc['scale'])
        q=max(scores);rows=[]
        for method in ['always_exact','always_forecast_global','global_calibration_then_fallback','eligible_stratum_triage']:
            hits=0;widths=[];branches=[];errors=[]
            for row in cfg['queries'][domain]['evaluation']:
                path=root/row['trial_id'];truth=target(np.load(path/'paired_accuracy_difference.npy'));pc=profile['cohorts'][str(row['cohort'])]
                if method=='eligible_stratum_triage':
                    s=json.loads((path/'sealed_audit.json').read_text());val=s['estimate'];lo=s['lower'];hi=s['upper'];cost=s['branches']
                elif method=='always_exact' or (method=='global_calibration_then_fallback' and q*pc['scale']>.02):val=lo=hi=truth;cost=12
                else:val=pc['mu'];lo=max(-2,val-q*pc['scale']);hi=min(2,val+q*pc['scale']);cost=0
                hits+=lo-1e-12<=truth<=hi+1e-12;widths.append((hi-lo)/2);branches.append(cost);errors.append(val-truth)
            if method=='always_exact':expected=0.
            elif method=='always_forecast_global':expected=1.
            elif method=='global_calibration_then_fallback':expected=sum(q*p['scale']<=.02 for p in profile['cohorts'].values())/4
            else:expected=json.loads((root/'calibration.json').read_text())['expected_branch_saving']
            rows.append(dict(method=method,coverage=float(hits/60),max_halfwidth=max(widths),all_halfwidth_le_0_02=all(w<=.02+1e-12 for w in widths),expected_continuation_saving=expected,observed_continuation_saving=1-float(np.mean(branches))/12,RMSE=float(np.sqrt(np.mean(np.square(errors))))))
        results[domain]=dict(global_raw_score_threshold=q,services=rows)
    result=dict(status='complete',scope='Post-hoc descriptive baselines evaluated after the primary method was frozen; no method selection/tuning from these results, no superiority/novelty claim',results=results);(a.out/'summary.json').write_text(json.dumps(result,indent=2));print(json.dumps(result,indent=2))
if __name__=='__main__':main()
