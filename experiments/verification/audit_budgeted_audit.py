"""Independent raw-matrix reconstruction and exact sampling audit, no pilot import."""
import argparse,hashlib,itertools,json,math,sys
from pathlib import Path
import numpy as np
import pandas as pd

def main():
    p=argparse.ArgumentParser();p.add_argument('--batch',type=Path,required=True);p.add_argument('--out',type=Path,required=True);a=p.parse_args();a.out.mkdir(exist_ok=False);(a.out/'auditor_source.py').write_text(Path(__file__).read_text());cfg=json.loads((a.batch/'config.json').read_text());manifest=json.loads((a.batch/'manifest.json').read_text());assert manifest['status']=='complete';stats=pd.read_csv(a.batch/'case_budget_metrics.csv',float_precision='round_trip');points=pd.read_csv(a.batch/'paired_subset_estimates.csv.gz',float_precision='round_trip');assert len(stats)==2880 and len(points)==21888;count=0;checks=0
    for b in cfg['batches']:
        old=json.loads((Path(b['batch'])/'config.json').read_text())
        for seed in old['seeds']:
            for cohort in range(4):
                path=Path(b['batch'])/f'seed{seed}_cohort{cohort}'/'outcomes.csv';assert hashlib.sha256(path.read_bytes()).hexdigest()==cfg['input_hashes'][str(path)];f=pd.read_csv(path,float_precision='round_trip');accuracy=[]
                for policy in [b['policy'],'all']:
                    matrix=np.zeros((6,6))
                    for i in range(6):
                        for j in range(6):
                            v=f[(f.policy==policy)&(f.client_id==i)&(f.omitted==j)].sort_values('horizon');assert v.horizon.tolist()==list(range(1,11));matrix[i,j]=sum(v.accuracy)/10
                    accuracy.append(matrix)
                d=accuracy[0]-accuracy[1];target=sum(sum(d[i,j]-d[i,i] for j in range(6) if j!=i)/5 for i in range(6))/6;sub=stats[(stats.domain==b['domain'])&(stats.seed==seed)&(stats.cohort==cohort)];saved=points[(points.domain==b['domain'])&(points.seed==seed)&(points.cohort==cohort)];assert len(sub)==15
                columns=(d.sum(0)-6*d.diagonal())/5
                for k in cfg['budgets']:
                    sets=list(itertools.combinations(range(6),k));u=[];col=[]
                    for s in sets:
                        z=d[np.ix_(s,s)];uu=float((z.sum()-k*np.trace(z))/(k*(k-1)));cc=float(sum(sum(d[i,j] for i in range(6) if i!=j)/5-d[j,j] for j in s)/k);u.append(uu);col.append(cc)
                        for method,estimate in [('paired_kernel',uu),('paired_columns',cc)]:
                            row=saved[(saved.budget==k)&(saved.method==method)&(saved.subset=='-'.join(map(str,s)))].iloc[0];assert math.isclose(row.estimate,estimate,abs_tol=2e-14)
                            if k<6:
                                observed=sum(columns[j] for j in s)/6;rad=2*(6-k)/6;r=4*math.sqrt((1-(k-1)/6)*math.log(40)/(2*k));lo=max(-2,observed-rad,cc-r);hi=min(2,observed+rad,cc+r)
                            else:lo=hi=target
                            assert math.isclose(row.lower,lo,abs_tol=2e-14) and math.isclose(row.upper,hi,abs_tol=2e-14);checks+=1
                    for method,values in [('paired_kernel',u),('paired_columns',col)]:
                        row=sub[(sub.budget==k)&(sub.method==method)].iloc[0];values=np.asarray(values);assert abs(row.target_G-target)<2e-14;assert abs(row.bias-(values-target).mean())<2e-14;assert abs(row.mse-np.mean((values-target)**2))<1e-16
                        q=saved[(saved.budget==k)&(saved.method==method)];assert abs(row.certified_coverage-((q.lower<=target+1e-12)&(q.upper>=target-1e-12)).mean())<1e-14;assert abs(row.expected_certified_halfwidth-((q.upper-q.lower)/2).mean())<2e-14
                    columns0=(accuracy[0].sum(0)-6*accuracy[0].diagonal())/5;columns1=(accuracy[1].sum(0)-6*accuracy[1].diagonal())/5;variance=(1-k/6)*(columns0.var(ddof=1)+columns1.var(ddof=1))/k;row=sub[(sub.budget==k)&(sub.method=='uncoupled_columns')].iloc[0];assert abs(row.mse-variance)<1e-16 and abs(row.bias)<2e-14
                count+=1
    summary=json.loads((a.batch/'summary.json').read_text());assert count==192 and checks==21888
    for domain in ['brae','fltrust']:
        q=stats[(stats.domain==domain)&(stats.split=='evaluation')&(stats.budget==3)];u=q[q.method=='paired_kernel'];col=q[q.method=='paired_columns'];gate=cfg['gate'];ratio=float(u.mse.mean()/col.mse.mean()) if col.mse.mean()>0 else None
        components=dict(error=float((u.rmse<=cfg['absolute_error_target']).mean())>=gate['minimum_case_error_success_fraction'],relative_mse=ratio is not None and ratio<=gate['maximum_pooled_mse_ratio'],coverage=float(u.certified_coverage.min())>=gate['minimum_case_coverage'],precision=float((u.expected_certified_halfwidth<=cfg['halfwidth_target']).mean())>=gate['minimum_case_precision_success_fraction'])
        assert components==summary['gate_k3'][domain]['components'];assert all(components.values())==summary['gate_k3'][domain]['advance']
    assert summary['advance']==all(g['advance'] for g in summary['gate_k3'].values())
    result=dict(status='pass',cases=count,case_budget_method_rows=len(stats),paired_point_and_interval_reconstructions=checks,independent_uncoupled_variance_identities=192*5,all_input_hashes_match=True,frozen_gate_not_rescued=True,scope='Independent raw matrix and finite-design reconstruction; not external replication');(a.out/'summary.json').write_text(json.dumps(result,indent=2));print(json.dumps(result,indent=2))
if __name__=='__main__':main()
