"""Retrospective exact-design feasibility pilot; no model training or mitigation."""
import argparse,hashlib,importlib.metadata,itertools,json,platform,shutil,sys,time,traceback
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2];sys.path.insert(0,str(ROOT))
import numpy as np
import pandas as pd
from scipy.stats import t

def column_values(d):
    n=len(d);return (d.sum(axis=0)-np.diag(d))/(n-1)-np.diag(d)

def kernel_estimate(d,s):
    return float(np.mean([(d[i,j]-d[i,i]+d[j,i]-d[j,j])/2 for i,j in itertools.combinations(s,2)]))

def interval(c,s,lo=-2.,hi=2.,alpha=.05):
    n=len(c);k=len(s);x=np.asarray(c)[list(s)];mean=float(x.mean())
    if k==n:return mean,mean
    center=float(x.sum()/n);rad=max(abs(lo),abs(hi))*(n-k)/n
    # Bounds here are symmetric: [-2,2] or [-1,1].
    assert lo==-hi
    r=(hi-lo)*np.sqrt((1-(k-1)/n)*np.log(2/alpha)/(2*k))
    return max(lo,center-rad,mean-r),min(hi,center+rad,mean+r)

def metrics(est,lows,highs,target,eps,margin):
    est=np.asarray(est);lows=np.asarray(lows);highs=np.asarray(highs);error=est-target
    true_decision=1 if target>margin else -1 if target< -margin else 0
    decisions=np.where(lows>margin,1,np.where(highs< -margin,-1,np.where((lows>=-margin)&(highs<=margin),0,2)))
    sign=lambda x:np.where(x>1e-12,1,np.where(x< -1e-12,-1,0))
    return dict(designs=int(est.size),bias=float(error.mean()),mse=float(np.mean(error**2)),rmse=float(np.sqrt(np.mean(error**2))),mean_absolute_error=float(np.abs(error).mean()),max_absolute_error=float(np.abs(error).max()),probability_absolute_error_le_0_01=float((np.abs(error)<=eps).mean()),point_sign_agreement=float((sign(est)==sign(target)).mean()),certified_coverage=float(((lows<=target+1e-12)&(highs>=target-1e-12)).mean()),expected_certified_halfwidth=float(((highs-lows)/2).mean()),certified_inconclusive_probability=float((decisions==2).mean()),certified_wrong_decision_probability=float(((decisions!=2)&(decisions!=true_decision)).mean()))

def one_case(d,accuracy,meta,cfg):
    n=len(d);c=column_values(d);truth=float(c.mean());rows=[];selected=[]
    for k in cfg['budgets']:
        subsets=list(itertools.combinations(range(n),k));est=np.array([c[list(s)].mean() for s in subsets]);kernel=np.array([kernel_estimate(d,s) for s in subsets]);bounds=np.array([interval(c,s) for s in subsets]);assert abs(est.mean()-truth)<1e-13 and abs(kernel.mean()-truth)<1e-13
        var=(1-k/n)*c.var(ddof=1)/k;assert np.isclose(np.mean((est-truth)**2),var,rtol=1e-10,atol=1e-18)
        plugin=[]
        for s in subsets:
            x=c[list(s)];r=0. if k==n else float(t.ppf(.975,k-1)*np.sqrt((1-k/n)*x.var(ddof=1)/k));plugin.append(float(x.mean()-r<=truth+1e-12 and truth<=x.mean()+r+1e-12))
        for method,values in [('paired_columns',est),('paired_kernel',kernel)]:
            r=dict(meta,budget=k,branches=2*k,exhaustive_branches=2*n,branch_saving=1-k/n,method=method,target_G=truth,**metrics(values,bounds[:,0],bounds[:,1],truth,cfg['absolute_error_target'],cfg['decision_reference']));r['uncertified_plugin_t_coverage']=float(np.mean(plugin)) if method=='paired_columns' else None;rows.append(r)
            for subset,v,(low,high) in zip(subsets,values,bounds):selected.append(dict(meta,budget=k,method=method,subset='-'.join(map(str,subset)),estimate=float(v),lower=float(low),upper=float(high)))
        native=column_values(accuracy[0]);mean=column_values(accuracy[1]);v0=np.array([native[list(s)].mean() for s in subsets]);v1=np.array([mean[list(s)].mean() for s in subsets]);b0=np.array([interval(native,s,-1.,1.,.025) for s in subsets]);b1=np.array([interval(mean,s,-1.,1.,.025) for s in subsets]);uncoupled=(v0[:,None]-v1[None,:]).ravel();low=(b0[:,0,None]-b1[None,:,1]).ravel();high=(b0[:,1,None]-b1[None,:,0]).ravel();assert abs(uncoupled.mean()-truth)<1e-13
        rows.append(dict(meta,budget=k,branches=2*k,exhaustive_branches=2*n,branch_saving=1-k/n,method='uncoupled_columns',target_G=truth,**metrics(uncoupled,low,high,truth,cfg['absolute_error_target'],cfg['decision_reference']),uncertified_plugin_t_coverage=None))
    return rows,selected

def load_case(path,policy):
    f=pd.read_csv(path,float_precision='round_trip');assert not f.duplicated(['policy','omitted','horizon','client_id']).any();assert len(f)==840
    a=[]
    for p in [policy,'all']:
        q=f[(f.policy==p)&(f.omitted>=0)];table=q.groupby(['client_id','omitted']).accuracy.mean().unstack('omitted').reindex(index=range(6),columns=range(6));assert table.shape==(6,6) and table.notna().all().all();a.append(table.to_numpy())
    a=np.stack(a);assert np.all((a>=0)&(a<=1));return a[0]-a[1],a

def main():
    p=argparse.ArgumentParser();p.add_argument('--config',type=Path,required=True);p.add_argument('--out',type=Path,required=True);a=p.parse_args();cfg=json.loads(a.config.read_text());a.out.mkdir(exist_ok=False);start=time.perf_counter();sources=[Path(__file__),ROOT.parent/'research_docs/BUDGETED_AUDIT_DERIVATION.md',ROOT.parent/'research_docs/BUDGETED_AUDIT_PLAN.md'];manifest=dict(status='running',command=[sys.executable,*sys.argv],config=cfg,config_sha256=hashlib.sha256(a.config.read_bytes()).hexdigest(),python=sys.version,platform=platform.platform(),packages={x:importlib.metadata.version(x) for x in ['numpy','pandas','scipy']},source_hashes={str(x.relative_to(ROOT.parent)):hashlib.sha256(x.read_bytes()).hexdigest() for x in sources},device='cpu',training_runs=0);shutil.copy2(a.config,a.out/'config.json');snap=a.out/'source_snapshot';snap.mkdir()
    for source in sources:shutil.copy2(source,snap/source.name)
    try:
        results=[];designs=[];inputs={}
        for b in cfg['batches']:
            old=json.loads((ROOT/b['batch']/'config.json').read_text());reference=pd.read_csv(ROOT/b['reference'],float_precision='round_trip');n=0
            for si,seed in enumerate(old['seeds']):
                split='development' if b['domain']=='brae' and si<8 else 'evaluation'
                for cohort in range(4):
                    path=ROOT/b['batch']/f'seed{seed}_cohort{cohort}'/'outcomes.csv';h=hashlib.sha256(path.read_bytes()).hexdigest();rel=str(path.relative_to(ROOT));assert cfg['input_hashes'][rel]==h;inputs[rel]=h;d,acc=load_case(path,b['policy']);meta=dict(domain=b['domain'],split=split,seed=seed,cohort=cohort);rows,values=one_case(d,acc,meta,cfg);target=float(reference[(reference.seed==seed)&(reference.cohort==cohort)].G.mean());assert abs(rows[0]['target_G']-target)<1e-13;results.extend(rows);designs.extend(values);n+=1
            print(json.dumps(dict(domain=b['domain'],cases=n,status='enumerated')),flush=True)
        f=pd.DataFrame(results);f.to_csv(a.out/'case_budget_metrics.csv',index=False);pd.DataFrame(designs).to_csv(a.out/'paired_subset_estimates.csv.gz',index=False,compression={'method':'gzip','mtime':0});aggregate=[]
        for (domain,split,budget,method),q in f.groupby(['domain','split','budget','method']):
            aggregate.append(dict(domain=domain,split=split,budget=int(budget),method=method,cases=len(q),pooled_rmse=float(np.sqrt(q.mse.mean())),mean_case_rmse=float(q.rmse.mean()),fraction_case_rmse_le_0_01=float((q.rmse<=cfg['absolute_error_target']).mean()),mean_certified_coverage=float(q.certified_coverage.mean()),minimum_case_certified_coverage=float(q.certified_coverage.min()),mean_certified_halfwidth=float(q.expected_certified_halfwidth.mean()),fraction_cases_expected_halfwidth_le_0_02=float((q.expected_certified_halfwidth<=cfg['halfwidth_target']).mean()),mean_inconclusive_probability=float(q.certified_inconclusive_probability.mean()),mean_uncertified_plugin_t_coverage=None if method!='paired_columns' else float(q.uncertified_plugin_t_coverage.mean()),maximum_absolute_design_bias=float(q.bias.abs().max())))
        table=pd.DataFrame(aggregate);table.to_csv(a.out/'budget_summary.csv',index=False);gates={}
        for domain in ['brae','fltrust']:
            q=f[(f.domain==domain)&(f.split=='evaluation')&(f.budget==3)];u=q[q.method=='paired_kernel'];col=q[q.method=='paired_columns'];ratio=float(u.mse.mean()/col.mse.mean()) if col.mse.mean()>0 else None
            g=dict(cases=len(u),fraction_case_rmse_le_0_01=float((u.rmse<=.01).mean()),pooled_mse_ratio_to_paired_columns=ratio,minimum_case_coverage=float(u.certified_coverage.min()),fraction_cases_expected_halfwidth_le_0_02=float((u.expected_certified_halfwidth<=.02).mean()));g['components']=dict(error=g['fraction_case_rmse_le_0_01']>=.8,relative_mse=ratio is not None and ratio<=.5,coverage=g['minimum_case_coverage']>=.95,precision=g['fraction_cases_expected_halfwidth_le_0_02']>=.8);g['advance']=all(g['components'].values());gates[domain]=g
        summary=dict(status='complete',cases=192,case_budget_method_rows=len(f),paired_subset_rows=len(designs),independent_sampling_designs=int(f[f.method=='uncoupled_columns'].designs.sum()),paired_designs_per_estimator=int(f[f.method=='paired_columns'].designs.sum()),max_absolute_bias=float(f.bias.abs().max()),budgets=cfg['budgets'],gate_k3=gates,advance=all(g['advance'] for g in gates.values()),scope='Retrospective exact finite-case design study. Coverage over sampled omission subsets, not new seeds/people. No per-client estimator/scalability/population claim.',input_hashes=inputs)
        (a.out/'summary.json').write_text(json.dumps(summary,indent=2));manifest.update(status='complete',exit_code=0);print(json.dumps({k:v for k,v in summary.items() if k!='input_hashes'},indent=2))
    except BaseException:
        manifest.update(status='failed',exit_code=1);(a.out/'failure.txt').write_text(traceback.format_exc());raise
    finally:
        manifest['wall_seconds']=time.perf_counter()-start;(a.out/'manifest.json').write_text(json.dumps(manifest,indent=2))
if __name__=='__main__':main()
