"""Fixed uncertainty alternatives and range-only information certificates.
No model training, baseline changes, or relaxed advancement criteria.
"""
import argparse,hashlib,importlib.metadata,itertools,json,math,platform,shutil,sys,time,traceback,gzip
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2];sys.path.insert(0,str(ROOT))
import numpy as np
import pandas as pd
from scipy.optimize import linprog
from scipy.stats import t
from experiments.pilot.budgeted_audit import column_values,kernel_estimate,load_case

def rho(n,k):return 1-(k-1)/n if k<=n/2 else (1-k/n)*(1+1/k)
def uncertainty(d,s):
    n=len(d);k=len(s);c=column_values(d);x=c[list(s)];mean=float(x.mean());center=float(x.sum()/n);radius=2*(n-k)/n;completion=(max(-2.,center-radius),min(2.,center+radius));u=kernel_estimate(d,s)
    r_h=4*math.sqrt(rho(n,k)*math.log(40)/(2*k));r_b=float(x.std(ddof=0))*math.sqrt(2*rho(n,k)*math.log(200)/k)+(7/3+3/math.sqrt(2))*4*math.log(200)/k
    loo=np.array([kernel_estimate(d,[j for j in s if j!=i]) for i in s]);pseudo=k*u-(k-1)*loo;se=math.sqrt((1-k/n)*(k-1)/k*float(np.sum((loo-loo.mean())**2)));r_j=float(t.ppf(.975,k-1)*se)
    index=np.array(list(itertools.product(range(k),repeat=k)));boot=u+math.sqrt(1-k/n)*(pseudo[index].mean(1)-u);b_low,b_high=np.quantile(boot,[.025,.975],method='inverted_cdf')
    return u,dict(improved_hoeffding=(max(completion[0],mean-r_h),min(completion[1],mean+r_h)),empirical_bernstein=(max(completion[0],mean-r_b),min(completion[1],mean+r_b)),jackknife_t=(max(-2.,u-r_j),min(2.,u+r_j)),pseudovalue_bootstrap=(max(-2.,float(b_low)),min(2.,float(b_high)))),dict(pseudovalue_mean=float(pseudo.mean()),loo=loo.tolist(),se=se)

def conformal_rank(m,alpha=.05):
    rank=math.ceil((m+1)*(1-alpha));return rank,rank>m

def lower_bound(n,k,alpha=.05):return (2/n)*max(0.,1-k/n-2*alpha)

def lp_components(c,k=3,alpha=.05):
    n=len(c);truth=float(c.mean());targets=[truth]
    for j in range(n):targets.extend([truth+(-2-float(c[j]))/n,truth+(2-float(c[j]))/n])
    grid=np.unique(targets);intervals=[(float(lo),float(hi)) for i,lo in enumerate(grid) for hi in grid[i:]];intervals.append((None,None));subsets=list(itertools.combinations(range(n),k));q=len(subsets);m=len(intervals);cover=np.zeros((len(targets),m));cost=np.zeros(m)
    for v,(lo,hi) in enumerate(intervals):
        if lo is not None:cover[:,v]=[(lo<=target<=hi) for target in targets];cost[v]=hi-lo
    eq=np.zeros((q,q*m));ineq=np.zeros((len(targets),q*m))
    for si,s in enumerate(subsets):
        cols=slice(si*m,(si+1)*m);eq[si,cols]=1;ineq[0,cols]=-cover[0]/q
        for j in range(n):
            if j not in s:ineq[1+2*j:3+2*j,cols]=-cover[1+2*j:3+2*j]/q
    rhs=-np.array([1-alpha]+[max(0.,1-alpha-k/n)]*(2*n));obj=np.tile(cost/q,q)
    return obj,eq,np.ones(q),ineq,rhs,targets,intervals,subsets

def lp_certificate(c):
    obj,eq,beq,ineq,b,targets,intervals,subsets=lp_components(c);solution=linprog(obj,A_ub=ineq,b_ub=b,A_eq=eq,b_eq=beq,bounds=(0,None),method='highs');assert solution.success,solution.message;x=solution.x;dual_eq=solution.eqlin.marginals;dual_ineq=solution.ineqlin.marginals;reduced=obj-eq.T@dual_eq-ineq.T@dual_ineq;dual=float(beq@dual_eq+b@dual_ineq)
    assert np.max(np.abs(eq@x-beq))<1e-7 and np.max(ineq@x-b)<1e-7 and x.min()>-1e-7 and reduced.min()>-1e-7 and dual_ineq.max()<1e-7 and abs(solution.fun-dual)<1e-7
    half=float(solution.fun/2);assert half+1e-7>=lower_bound(6,3)
    return dict(necessary_mean_halfwidth=half,analytic_floor=lower_bound(6,3),objective_width=float(solution.fun),dual_objective_width=dual,targets=targets,intervals=intervals,subsets=[list(s) for s in subsets],solution_sparse=[[int(i),float(x[i])] for i in np.flatnonzero(x>1e-12)],dual_eq=dual_eq.tolist(),dual_ineq=dual_ineq.tolist(),primal_max_equality_error=float(np.abs(eq@x-beq).max()),primal_max_inequality_violation=float(np.maximum(ineq@x-b,0).max()),minimum_reduced_cost=float(reduced.min()),solver_message=solution.message)

def main():
    p=argparse.ArgumentParser();p.add_argument('--config',type=Path,required=True);p.add_argument('--out',type=Path,required=True);a=p.parse_args();cfg=json.loads(a.config.read_text());a.out.mkdir(exist_ok=False);start=time.perf_counter();shutil.copy2(a.config,a.out/'config.json');snap=a.out/'source_snapshot';snap.mkdir();sources=[Path(__file__),ROOT/'experiments/pilot/budgeted_audit.py',ROOT.parent/'research_docs/BUDGETED_AUDIT_STEP3_PROTOCOL.md',ROOT.parent/'research_docs/BUDGETED_AUDIT_INFORMATION_LIMIT.md'];source_hashes={str(p.relative_to(ROOT.parent)):hashlib.sha256(p.read_bytes()).hexdigest() for p in sources}
    for p in sources:shutil.copy2(p,snap/p.name)
    manifest=dict(status='running',config=cfg,config_sha256=hashlib.sha256(a.config.read_bytes()).hexdigest(),source_hashes=source_hashes,command=[sys.executable,*sys.argv],python=sys.version,platform=platform.platform(),packages={p:importlib.metadata.version(p) for p in ['numpy','pandas','scipy']},training_runs=0)
    try:
        rows=[];certificates=[];calibration={};old=json.loads((ROOT/cfg['previous_config']).read_text())
        for batch in old['batches']:
            prior=json.loads((ROOT/batch['batch']/'config.json').read_text())
            for si,seed in enumerate(prior['seeds']):
                split='development' if batch['domain']=='brae' and si<8 else 'evaluation'
                for cohort in range(4):
                    path=ROOT/batch['batch']/f'seed{seed}_cohort{cohort}'/'outcomes.csv';assert hashlib.sha256(path.read_bytes()).hexdigest()==cfg['input_hashes'][str(path.relative_to(ROOT))];d,_=load_case(path,batch['policy']);truth=float(column_values(d).mean());meta=dict(domain=batch['domain'],split=split,seed=seed,cohort=cohort)
                    for s in itertools.combinations(range(6),3):
                        u,intervals,detail=uncertainty(d,s);assert abs(detail['pseudovalue_mean']-u)<1e-13
                        for method,(lo,hi) in intervals.items():rows.append(dict(meta,method=method,subset='-'.join(map(str,s)),estimate=u,target=truth,lower=lo,upper=hi,covered=lo<=truth+1e-12 and truth<=hi+1e-12,halfwidth=(hi-lo)/2,uniform_case_certificate=method in ['improved_hoeffding','empirical_bernstein']))
                        if split=='development':calibration[seed]=max(calibration.get(seed,0.),abs(u-truth))
                    certificate=lp_certificate(column_values(d));certificate.update(meta);certificates.append(certificate)
                print(json.dumps(dict(domain=batch['domain'],seed=seed,status='methods_and_LPs_complete')),flush=True)
        scores=[dict(seed=int(seed),score=float(score)) for seed,score in calibration.items()];assert len(scores)==8;rank,infinite=conformal_rank(len(scores));assert infinite
        f=pd.DataFrame(rows);f.to_csv(a.out/'subset_intervals.csv.gz',index=False,compression={'method':'gzip','mtime':0});cases=f.groupby(['domain','split','seed','cohort','method'],as_index=False).agg(coverage=('covered','mean'),expected_halfwidth=('halfwidth','mean'),max_halfwidth=('halfwidth','max'));cases.to_csv(a.out/'case_metrics.csv',index=False)
        summary=[]
        old_gate=json.loads((ROOT/'experiments/results/budgeted_audit_pilot_v1/summary.json').read_text())['gate_k3']
        for (domain,split,method),g in cases.groupby(['domain','split','method']):
            certified=method in ['improved_hoeffding','empirical_bernstein'];components=dict(coverage=bool(g.coverage.min()>=.95-1e-12),precision=bool((g.expected_halfwidth<=.02+1e-12).mean()>=.8),uniform_certificate=certified,point_error=old_gate[domain]['components']['error'],relative_mse=old_gate[domain]['components']['relative_mse'])
            summary.append(dict(domain=domain,split=split,method=method,cases=len(g),minimum_case_coverage=float(g.coverage.min()),mean_case_coverage=float(g.coverage.mean()),cases_coverage_ge_0_95=int((g.coverage>=.95-1e-12).sum()),fraction_cases_halfwidth_le_0_02=float((g.expected_halfwidth<=.02+1e-12).mean()),mean_halfwidth=float(g.expected_halfwidth.mean()),uniform_case_certificate=certified,components=components,advance_original_gate=all(components.values())))
        table=pd.DataFrame(summary);table.to_csv(a.out/'method_summary.csv',index=False)
        with gzip.open(a.out/'lp_certificates.json.gz','wt') as z:json.dump(certificates,z)
        result=dict(status='complete',cases=192,methods=4,subset_interval_rows=len(f),case_method_rows=len(cases),conformal=dict(seed_groups=8,rank=rank,quantile='infinity',calibration_scores=scores,known_range_fallback=[-2,2],original_casewise_promise=False,scope='Group-exchangeability marginal promise differs from uniform per-case design guarantee; no cross-policy exchangeability assumed'),analytic_floors={str(k):lower_bound(6,k) for k in range(2,7)},LP=dict(cases=len(certificates),minimum_necessary_halfwidth=min(c['necessary_mean_halfwidth'] for c in certificates),maximum_necessary_halfwidth=max(c['necessary_mean_halfwidth'] for c in certificates),maximum_primal_error=max(c['primal_max_equality_error'] for c in certificates),maximum_duality_gap=max(abs(c['objective_width']-c['dual_objective_width']) for c in certificates)),census=dict(branches=12,halfwidth=0,nominal_saving=0,passes_original_budget=False),advance=any(row['advance_original_gate'] for row in summary if row['split']=='evaluation'),decision='No-go for informative uniformly valid range-only half-budget audit. Narrower resampling intervals are not certified; conformal changes the promise; census changes cost. No original criterion relaxed.')
        (a.out/'summary.json').write_text(json.dumps(result,indent=2));manifest.update(status='complete',exit_code=0);print(json.dumps(result,indent=2))
    except BaseException:
        manifest.update(status='failed',exit_code=1);(a.out/'failure.txt').write_text(traceback.format_exc());raise
    finally:
        manifest['wall_seconds']=time.perf_counter()-start;(a.out/'manifest.json').write_text(json.dumps(manifest,indent=2))
if __name__=='__main__':main()
