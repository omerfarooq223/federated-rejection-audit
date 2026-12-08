"""Fit model-assisted audit prediction using historical data as development only.
No conformal validity is claimed from these reused data.
"""
import itertools,json,sys
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT))
import numpy as np
import pandas as pd
from experiments.pilot.budgeted_audit import load_case,kernel_estimate,column_values

def fit(f):
    mu=f.groupby('cohort').target.mean().to_dict();beta={}
    for k,g in f.groupby('budget'):
        offset=g.cohort.map(mu).to_numpy();x=g.estimate.to_numpy()-offset;y=g.target.to_numpy()-offset;beta[int(k)]=float(np.clip(np.dot(x,y)/(np.dot(x,x)+1e-12),0,1))
    return mu,beta

def main():
    out=ROOT/'analysis/predictive_audit_development_v1';out.mkdir(exist_ok=False);(out/'source.py').write_text(Path(__file__).read_text());cfg=json.loads((ROOT/'experiments/configs/budgeted_audit_pilot_v1.json').read_text());models={};summaries=[]
    for b in cfg['batches']:
        old=json.loads((ROOT/b['batch']/'config.json').read_text());rows=[]
        for seed in old['seeds']:
            for cohort in range(4):
                d,_=load_case(ROOT/b['batch']/f'seed{seed}_cohort{cohort}'/'outcomes.csv',b['policy']);truth=float(column_values(d).mean())
                for k in [2,3,4,5]:
                    for s in itertools.combinations(range(6),k):rows.append(dict(seed=seed,cohort=cohort,budget=k,subset='-'.join(map(str,s)),estimate=kernel_estimate(d,s),target=truth))
        f=pd.DataFrame(rows);f['oof_prediction']=np.nan
        for seed in old['seeds']:
            training=f[f.seed!=seed];q=f[f.seed==seed];mu,beta=fit(training);f.loc[q.index,'oof_prediction']=[mu[int(c)]+beta[int(k)]*(u-mu[int(c)]) for c,k,u in zip(q.cohort,q.budget,q.estimate)]
        f['oof_error']=f.target-f.oof_prediction;scales={}
        for (c,k),g in f.groupby(['cohort','budget']):scales[f'{c}:{k}']=max(.001,float(np.sqrt(np.mean(g.oof_error**2))))
        mu,beta=fit(f);models[b['domain']]=dict(mu=mu,beta=beta,scales=scales,source_cases=len(old['seeds'])*4,scope='All historical cases are development; leave-one-seed-family-out residual scales. No evaluation outcome reserved here.')
        f.to_csv(out/(b['domain']+'_development.csv.gz'),index=False,compression={'method':'gzip','mtime':0})
        # Feasibility only: all historical random prefix paths, no coverage certificate.
        normalized=[]
        for seed in old['seeds']:
            for c in range(4):
                q=f[(f.seed==seed)&(f.cohort==c)];lookup={(int(r.budget),r.subset):abs(r.oof_error)/scales[f'{c}:{int(r.budget)}'] for r in q.itertuples()}
                for order in itertools.permutations(range(6)):normalized.append(max(lookup[(k,'-'.join(map(str,sorted(order[:k]))))] for k in [2,3,4,5]))
        quantiles={str(p):float(np.quantile(normalized,p,method='higher')) for p in [.95,.975,.99]};budget={}
        for key,q in quantiles.items():
            budget[key]=[next((k for k in [2,3,4,5] if q*scales[f'{c}:{k}']<=.02),6) for c in range(4)]
        summaries.append(dict(domain=b['domain'],beta=beta,scales=scales,development_simultaneous_score_quantiles=quantiles,prospective_mean_column_budget_estimates={key:float(np.mean(value)) for key,value in budget.items()},budget_by_cohort=budget))
    (out/'models.json').write_text(json.dumps(models,indent=2));(out/'feasibility.json').write_text(json.dumps(summaries,indent=2));print(json.dumps(summaries,indent=2))
if __name__=='__main__':main()
